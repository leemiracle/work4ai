# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to the **Grokking Deep Reinforcement Learning (GDRL)** repository, a comprehensive educational codebase that accompanies the Manning book of the same name. The repository contains Jupyter notebooks implementing reinforcement learning algorithms from classical tabular methods through modern deep RL approaches. All code runs in a pre-configured Docker environment with GPU support, eliminating environment setup complexity.

This overview covers the repository's educational structure, Docker-based development environment, notebook organization, and data persistence patterns. For detailed setup instructions, see [Getting Started](#1.1). For architecture details, see [System Architecture](#1.2). For environment-specific documentation, see [Environment Setup](#2).

**Sources**: [README.md:1-26]()

---

## Educational Context

The repository serves as the practical companion to *Grokking Deep Reinforcement Learning*, providing executable implementations of 13 chapters worth of RL algorithms. The educational progression follows a pedagogically sound trajectory:

| Chapter Range | Focus Area | Algorithm Type | Key Implementations |
|--------------|------------|----------------|---------------------|
| Chapters 2-7 | Classical RL | Tabular Methods | Policy/Value Iteration, SARSA, Q-Learning, Eligibility Traces |
| Chapters 8-10 | Deep Value-Based RL | Neural Network Function Approximation | DQN, DDQN, Dueling DQN, PER |
| Chapters 11-12 | Deep Policy-Based RL | Policy Gradients & Actor-Critic | REINFORCE, A3C, DDPG, PPO, SAC |

The repository emphasizes **reproducibility** through containerization and **learning-by-doing** through interactive Jupyter notebooks. Each notebook contains both algorithm implementations and inline analysis of results.

**Sources**: [README.md:20-144]()

---

## Repository Structure

### High-Level Organization

```mermaid
graph TB
    Root["Repository Root<br/>github.com/mimoralea/gdrl"]
    
    Root --> Docker["docker/<br/>Dockerfile, configs"]
    Root --> Notebooks["notebooks/<br/>Jupyter notebooks"]
    Root --> Docs["README.md<br/>LICENSE"]
    
    Notebooks --> Ch02["chapter_02/<br/>chapter-02.ipynb"]
    Notebooks --> Ch03["chapter_03/<br/>chapter-03.ipynb"]
    Notebooks --> Ch04["chapter_04/<br/>chapter-04.ipynb"]
    Notebooks --> Ch05["chapter_05/<br/>chapter-05.ipynb"]
    Notebooks --> Ch06["chapter_06/<br/>chapter-06.ipynb"]
    Notebooks --> Ch07["chapter_07/<br/>chapter-07.ipynb"]
    Notebooks --> Ch08["chapter_08/<br/>chapter-08.ipynb"]
    Notebooks --> Ch09["chapter_09/<br/>chapter-09.ipynb"]
    Notebooks --> Ch10["chapter_10/<br/>chapter-10.ipynb"]
    Notebooks --> Ch11["chapter_11/<br/>chapter-11.ipynb"]
    Notebooks --> Ch12["chapter_12/<br/>chapter-12.ipynb"]
    
    Notebooks --> Results["results/<br/>Experimental outputs"]
    
    Results --> DQN["dqn/<br/>*.npy files"]
    Results --> DDQN["ddqn/<br/>*.npy files"]
    Results --> PER["per/<br/>*.npy files"]
    Results --> DDPG["ddpg/<br/>*.npy files"]
    Results --> Dueling["dueling_ddqn/<br/>*.npy files"]
    
    Ch02 --> EnvDefs["MDP Environments:<br/>BanditWalk, SlipperyWalk<br/>FrozenLake, Gridworld"]
    Ch03 --> Planning["Planning Methods:<br/>policy_evaluation<br/>policy_improvement<br/>value_iteration"]
    Ch06 --> Control["Control Methods:<br/>SARSA, Q-Learning<br/>Double Q-Learning"]
    Ch09 --> DQNImpl["DQN Implementations:<br/>DQN class, ReplayBuffer<br/>EGreedyStrategy"]
    Ch11 --> PolicyGrad["Policy Gradients:<br/>REINFORCE, A3C<br/>Actor-Critic"]
```

**Sources**: [README.md:48-144](), [.gitignore:70-71]()

### Notebook Organization Pattern

Each chapter notebook follows a consistent structure:

1. **Imports and Setup**: Load libraries, define utility functions
2. **Environment Creation**: Configure Gym environments with wrappers
3. **Algorithm Implementation**: Define agent classes, neural networks, training loops
4. **Training Execution**: Run experiments with metric tracking
5. **Results Persistence**: Save metrics as `.npy` files to `results/` directory
6. **Analysis and Visualization**: Load results, generate plots, display agent videos

Notebooks are self-contained but share common utility functions across chapters for consistency.

**Sources**: [README.md:48-144]()

---

## Docker-Based Development Environment

### Container Architecture

The repository uses Docker to provide a reproducible environment with GPU support. The pre-built image `mimoralea/gdrl:v0.14` contains all dependencies pre-installed.

```mermaid
graph TB
    Host["Host Machine<br/>Developer's Computer"]
    
    Host -->|"docker pull"| Registry["Docker Hub<br/>mimoralea/gdrl:v0.14"]
    Host -->|"docker run"| Container["Docker Container<br/>Ubuntu 16.04 + CUDA 10.1"]
    
    Container -->|"starts on port 8888"| Jupyter["Jupyter Server<br/>Password: gdrl"]
    Container -->|"mounts volume"| Mount["-v notebooks/:/mnt/notebooks/"]
    
    Mount -->|"bidirectional sync"| HostNotebooks["Host: notebooks/<br/>Editable workspace"]
    Mount -->|"bidirectional sync"| ContainerNotebooks["Container: /mnt/notebooks/<br/>Execution environment"]
    
    Jupyter -->|"accesses"| ContainerNotebooks
    
    subgraph "Container Runtime Dependencies"
        Container --> PyTorch["PyTorch 1.x + GPU"]
        Container --> Gym["OpenAI Gym<br/>+ atari, box2d"]
        Container --> CustomEnvs["Custom Environments:<br/>gym-bandits<br/>gym-walk<br/>gym-aima"]
        Container --> Scientific["Scientific Stack:<br/>numpy, pandas<br/>matplotlib, seaborn"]
    end
    
    subgraph "GPU Support Optional"
        Host -.->|"nvidia-docker or --gpus all"| CUDA["NVIDIA GPU<br/>CUDA 10.1"]
        CUDA -.->|"enabled in container"| PyTorch
    end
```

**Sources**: [README.md:3-18]()

### Access Method

Users interact with the system through a web browser:

| Component | Value | Description |
|-----------|-------|-------------|
| URL | `http://localhost:8888` | Jupyter server endpoint |
| Password | `gdrl` | Server authentication |
| Mount Point | `$PWD/notebooks/:/mnt/notebooks/` | Volume mapping |
| Port Mapping | `8888:8888` | Host:Container port binding |

The volume mount ensures that all notebook edits and generated results persist on the host filesystem, surviving container restarts.

**Sources**: [README.md:12-18]()

---

## Algorithm Coverage

### Tabular RL Track (Chapters 2-7)

The classical RL portion covers algorithms for finite state and action spaces:

**Planning Methods (Chapter 3)**:
- `policy_evaluation()`: Iterative policy evaluation
- `policy_improvement()`: Policy improvement step
- Policy Iteration and Value Iteration algorithms

**Prediction Methods (Chapter 5)**:
- Monte-Carlo prediction (first-visit and every-visit variants)
- Temporal-Difference learning: TD(0), n-step TD, TD(λ)

**Control Methods (Chapters 6-7)**:
- On-policy: SARSA, SARSA(λ) with replacing/accumulating traces
- Off-policy: Q-Learning, Q(λ), Double Q-Learning
- Model-based: Dyna-Q, Trajectory Sampling

**Sources**: [README.md:59-107]()

### Deep RL Track (Chapters 8-12)

The deep learning portion implements neural network-based algorithms:

```mermaid
graph LR
    subgraph "Value-Based Methods Ch 8-10"
        NFQ["NFQ<br/>Neural Fitted Q"]
        DQN["DQN<br/>Experience Replay<br/>Target Network"]
        DDQN["DDQN<br/>Double Q-Learning"]
        Dueling["Dueling DQN<br/>Value/Advantage<br/>Decomposition"]
        PER["Prioritized<br/>Experience Replay<br/>Importance Sampling"]
        
        NFQ --> DQN
        DQN --> DDQN
        DDQN --> Dueling
        DDQN --> PER
    end
    
    subgraph "Policy-Based Methods Ch 11-12"
        REINFORCE["REINFORCE<br/>Monte-Carlo<br/>Policy Gradient"]
        VPG["VPG<br/>Value Function<br/>Baseline"]
        A3C["A3C<br/>Asynchronous<br/>Actor-Critic"]
        A2C["A2C<br/>Synchronous<br/>Actor-Critic"]
        GAE["GAE<br/>Generalized Advantage<br/>Estimation"]
        
        REINFORCE --> VPG
        VPG --> A3C
        A3C --> A2C
        A2C --> GAE
    end
    
    subgraph "Advanced Methods Ch 12"
        DDPG["DDPG<br/>Deterministic<br/>Policy Gradient"]
        TD3["TD3<br/>Twin Delayed<br/>DDPG"]
        SAC["SAC<br/>Soft Actor-Critic<br/>Entropy Maximization"]
        PPO["PPO<br/>Proximal Policy<br/>Optimization"]
        
        A2C --> DDPG
        DDPG --> TD3
        A2C --> SAC
        A2C --> PPO
    end
```

**Sources**: [README.md:108-141]()

### Neural Network Architectures

Deep RL implementations define several neural network classes:

| Network Class | Purpose | Chapters |
|--------------|---------|----------|
| `FCQ` | Fully-connected Q-network for value-based methods | 8-10 |
| `FCDuelingQ` | Dueling architecture with value/advantage streams | 10 |
| `FCDAP` | Discrete action policy network | 11 |
| `FCDP` | Continuous action policy network | 12 |
| `FCQV` | Critic network for actor-critic methods | 11-12 |

These classes use PyTorch and typically consist of 2-3 fully-connected layers with ReLU activations.

**Sources**: [README.md:108-141]()

---

## Data Flow and Results Persistence

### Training to Analysis Pipeline

```mermaid
graph LR
    subgraph "Training Phase in Notebook"
        Train["Training Loop<br/>n_episodes iterations"]
        Metrics["Metric Collection<br/>rewards, durations<br/>success_rate"]
        
        Train --> Metrics
    end
    
    subgraph "Aggregation"
        Metrics --> Stats["Statistical Summary<br/>max, min, mean"]
    end
    
    subgraph "Persistence results/ directory"
        Stats --> NPY["numpy.save<br/>Algorithm-specific subdirs"]
        
        NPY --> DQNFiles["results/dqn/<br/>max_rt.npy<br/>mean_sec.npy<br/>min_r.npy"]
        NPY --> DDQNFiles["results/ddqn/<br/>max_rt.npy<br/>mean_sec.npy<br/>min_r.npy"]
        NPY --> PERFiles["results/per/<br/>max_rt.npy<br/>mean_sec.npy<br/>min_r.npy"]
        NPY --> DDPGFiles["results/ddpg/<br/>max_rt.npy<br/>mean_sec.npy<br/>min_r.npy"]
    end
    
    subgraph "Analysis Phase in Notebook"
        NPY --> Load["numpy.load"]
        Load --> Viz["Plotting & Comparison<br/>matplotlib/seaborn"]
    end
```

**Sources**: [README.md:1-145]()

### Metric Naming Convention

Results files follow a semantic naming pattern:

| Filename Pattern | Meaning | Description |
|-----------------|---------|-------------|
| `max_rt.npy` | Maximum Return | Best cumulative reward achieved |
| `mean_sec.npy` | Mean Seconds | Average episode duration |
| `min_r.npy` | Minimum Reward | Worst single-step reward |
| `max_r.npy` | Maximum Reward | Best single-step reward |
| `mean_rt.npy` | Mean Return | Average cumulative reward |

The separation of training and analysis phases enables iterative experimentation without re-running expensive training jobs.

**Sources**: [README.md:1-145]()

---

## Key Design Patterns

### Environment Wrapper Pattern

Notebooks use factory functions to create configured environments:

- `get_make_env_fn()`: Returns environment factory with seeding, rendering, and recording configuration
- Custom wrappers: `DiscountedCartPole`, `MCCartPole`, `RenderUint8`
- `Monitor` wrapper: Records episode videos to `video_dir/`

For details, see [Environment Wrappers and Utilities](#6).

**Sources**: [README.md:1-145]()

### Checkpoint and Evaluation Pattern

Agent classes implement common methods:

- `save_checkpoint()`: Persist model weights to `checkpoint_dir/`
- `get_cleaned_checkpoints()`: Manage checkpoint retention
- `evaluate()`: Test agent performance without exploration
- `demo_last()`: Load final checkpoint for visualization
- `demo_progression()`: Show learning progression across checkpoints

For details, see [Model Checkpointing and Evaluation](#7.2).

**Sources**: [README.md:1-145]()

---

## Quick Start Reference

To begin using the repository:

1. **Clone**: `git clone --depth 1 https://github.com/mimoralea/gdrl.git && cd gdrl`
2. **Pull Image**: `docker pull mimoralea/gdrl:v0.14`
3. **Run Container**: 
   - Mac/Linux: `docker run -it --rm -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14`
   - Windows: `docker run -it --rm -p 8888:8888 -v %CD%/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14`
   - With GPU: Add `--gpus all` after `--rm`
4. **Access**: Open browser to `http://localhost:8888` with password `gdrl`

For comprehensive setup instructions, see [Getting Started](#1.1).

**Sources**: [README.md:7-18]()

---

## License

The repository is distributed under the BSD 3-Clause License, permitting modification and redistribution with attribution.

**Sources**: [LICENSE:1-30]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/fix-permissions](docker/fix-permissions)
- [docker/jupyter_notebook_config.py](docker/jupyter_notebook_config.py)
- [docker/start-notebook.sh](docker/start-notebook.sh)
- [docker/start-singleuser.sh](docker/start-singleuser.sh)
- [docker/start.sh](docker/start.sh)

</details>



This document provides step-by-step instructions for setting up and running the GDRL (Grokking Deep Reinforcement Learning) educational environment. It covers repository cloning, Docker image acquisition, container execution, and initial access to the Jupyter notebook server.

For information about the underlying architecture and how components interact, see [System Architecture](#1.2). For details about the Docker environment configuration and dependencies, see [Docker Environment](#2.1).

---

## Prerequisites

The GDRL system requires Docker to run. GPU acceleration is optional but recommended for deep RL chapters (8-12).

| Requirement | Purpose | Notes |
|-------------|---------|-------|
| Docker | Container runtime | Required for all users |
| nvidia-docker or `--gpus` flag | GPU acceleration | Required only for GPU support |
| Git | Repository cloning | Standard installation sufficient |

**Installation Notes:**
- Docker installation instructions vary by operating system. Search for "installing docker on [your OS]" for platform-specific guidance.
- GPU support requires NVIDIA Docker runtime or Docker 19.03+ with `--gpus` flag support.
- No Python environment setup is required on the host system—all dependencies are containerized.

**Sources:** [README.md:3-5]()

---

## Repository Setup

### Clone the Repository

```bash
git clone --depth 1 https://github.com/mimoralea/gdrl.git && cd gdrl
```

The `--depth 1` flag performs a shallow clone, fetching only the latest commit without full history. This reduces download size and clone time.

**Directory Structure After Cloning:**

```
gdrl/
├── docker/                    # Container configuration files
│   ├── Dockerfile
│   ├── jupyter_notebook_config.py
│   ├── start-notebook.sh
│   ├── start.sh
│   └── fix-permissions
├── notebooks/                 # Educational content (mounted in container)
│   ├── chapter_02/
│   ├── chapter_03/
│   └── ...
├── README.md
├── LICENSE
└── .gitignore
```

**Sources:** [README.md:8-9]()

---

## Docker Image Acquisition

### Pull Pre-built Image

```bash
docker pull mimoralea/gdrl:v0.14
```

This downloads the pre-configured image containing:
- CUDA 10.1 + cuDNN (GPU support)
- Miniconda Python environment
- PyTorch with GPU bindings
- OpenAI Gym + custom environments
- Jupyter Notebook server
- All scientific computing dependencies

The image is approximately 5GB. Download time depends on network speed.

**Image Version:** The tag `v0.14` specifies the exact image version, ensuring reproducibility across different installations.

**Sources:** [README.md:10-11]()

---

## Container Execution

### Startup Commands

The container startup command varies by operating system and GPU requirements:

**Mac or Linux (CPU only):**
```bash
docker run -it --rm -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

**Windows (CPU only):**
```bash
docker run -it --rm -p 8888:8888 -v %CD%/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

**With GPU Support (any OS):**
```bash
# Using nvidia-docker:
nvidia-docker run -it --rm -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14

# Or using Docker 19.03+ --gpus flag:
docker run -it --rm --gpus all -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

### Command Flag Explanation

| Flag | Purpose |
|------|---------|
| `-it` | Interactive terminal; keeps container running |
| `--rm` | Automatically remove container when stopped |
| `-p 8888:8888` | Map host port 8888 to container port 8888 |
| `-v "$PWD"/notebooks/:/mnt/notebooks/` | Mount local `notebooks/` to container `/mnt/notebooks/` |
| `--gpus all` | Grant container access to all host GPUs |

**Volume Mounting:** The `-v` flag creates a bidirectional mount. Changes made in Jupyter notebooks persist to the host filesystem, and host file modifications are immediately visible in the container.

**Sources:** [README.md:12-17]()

---

## Container Startup Flow

```mermaid
graph TD
    Start["docker run command executed"] --> CheckJupyterHub{"JUPYTERHUB_API_TOKEN<br/>environment variable set?"}
    
    CheckJupyterHub -->|"Yes"| SingleUser["Execute start-singleuser.sh"]
    CheckJupyterHub -->|"No"| CheckLab{"JUPYTER_ENABLE_LAB<br/>environment variable set?"}
    
    SingleUser --> StartScript1["Execute start.sh with<br/>jupyterhub-singleuser"]
    CheckLab -->|"Yes"| LabStart["Execute start.sh with<br/>jupyter lab"]
    CheckLab -->|"No"| NotebookStart["Execute start.sh with<br/>jupyter notebook"]
    
    LabStart --> StartScript2["start.sh processes hooks"]
    NotebookStart --> StartScript2
    StartScript1 --> StartScript2
    
    StartScript2 --> CheckRoot{"Running as root?"}
    
    CheckRoot -->|"Yes"| UserSetup["Configure NB_USER, NB_UID, NB_GID<br/>Run fix-permissions<br/>Execute as NB_USER"]
    CheckRoot -->|"No"| DirectExec["Execute command directly"]
    
    UserSetup --> RunHooks["Run hooks in<br/>/usr/local/bin/before-notebook.d"]
    DirectExec --> RunHooks
    
    RunHooks --> StartJupyter["Start Jupyter Server<br/>IP: 0.0.0.0<br/>Port: 8888"]
    
    StartJupyter --> LoadConfig["Load jupyter_notebook_config.py<br/>Password: sha1:ad3f500ecc93..."]
    
    LoadConfig --> ServerReady["Server listening on<br/>http://localhost:8888"]
    
    style StartJupyter fill:#f9f9f9
    style LoadConfig fill:#f9f9f9
    style ServerReady fill:#f9f9f9
```

**Sources:** [docker/start-notebook.sh:1-16](), [docker/start.sh:1-150](), [docker/jupyter_notebook_config.py:10-14]()

---

## Accessing Jupyter Server

### Connect to Jupyter

After executing the `docker run` command, the terminal displays output similar to:

```
[I 12:34:56.789 NotebookApp] The Jupyter Notebook is running at:
[I 12:34:56.789 NotebookApp] http://localhost:8888/
```

**Access Steps:**

1. Open a web browser
2. Navigate to the URL shown in terminal output (typically `http://localhost:8888`)
3. When prompted for password, enter: `gdrl`

**Password Configuration:** The password hash is defined in [docker/jupyter_notebook_config.py:14]() as:
```
c.NotebookApp.password = 'sha1:ad3f500ecc93:b573bc1c5450b57ecbc0795b90371515d4dbb281'
```

This SHA-1 hash corresponds to the plaintext password `gdrl`.

**Sources:** [README.md:18](), [docker/jupyter_notebook_config.py:14]()

---

## Jupyter Configuration Details

```mermaid
graph LR
    Config["jupyter_notebook_config.py"] --> IP["NotebookApp.ip = '0.0.0.0'<br/>Listen on all interfaces"]
    Config --> Port["NotebookApp.port = 8888<br/>Default port binding"]
    Config --> Browser["NotebookApp.open_browser = False<br/>No auto-browser launch"]
    Config --> Password["NotebookApp.password = 'sha1:...'<br/>Password: gdrl"]
    Config --> Trash["FileContentsManager.delete_to_trash = False<br/>Direct deletion (no trash)"]
    
    Cert["GEN_CERT environment variable"] -->|"If set"| SSLGen["Generate self-signed certificate<br/>jupyter_data_dir()/notebook.pem"]
    SSLGen --> SSLConfig["NotebookApp.certfile = pem_file<br/>Enable HTTPS"]
    
    style Config fill:#f9f9f9
    style Cert fill:#f9f9f9
```

**Sources:** [docker/jupyter_notebook_config.py:10-40]()

---

## File Persistence and Volume Mounting

```mermaid
graph TB
    subgraph "Host Filesystem"
        HostNotebooks["./notebooks/<br/>(on host machine)"]
    end
    
    subgraph "Docker Container"
        ContainerMount["/mnt/notebooks/<br/>(inside container)"]
        JupyterProcess["Jupyter Server Process<br/>Working directory: /mnt/notebooks"]
    end
    
    HostNotebooks <-->|"Bidirectional mount<br/>-v flag"| ContainerMount
    ContainerMount <--> JupyterProcess
    
    JupyterProcess --> ReadWrite["All notebook edits, results,<br/>and checkpoints persist to host"]
    
    style HostNotebooks fill:#f9f9f9
    style ContainerMount fill:#f9f9f9
```

**Persistence Behavior:**

| Action | Result |
|--------|--------|
| Edit notebook in Jupyter | Changes written to host `./notebooks/` directory |
| Create new file in Jupyter | New file appears in host `./notebooks/` directory |
| Delete container (`--rm` flag) | All notebook files remain on host filesystem |
| Save training results | `.npy` files persist in `./notebooks/results/` on host |
| Save model checkpoints | `.tar` checkpoint files persist on host |

**Critical Note:** Only files within the mounted `/mnt/notebooks/` directory persist. Files created elsewhere in the container are lost when the container stops.

**Sources:** [README.md:14-16]()

---

## Verification Steps

### Confirm Successful Setup

After accessing Jupyter at `http://localhost:8888`:

1. **Verify Notebook Directory:** The file browser should display folders:
   - `chapter_02/`
   - `chapter_03/`
   - `chapter_04/`
   - ... (continuing through `chapter_12/`)
   - `results/`

2. **Test Notebook Execution:** Open `chapter_02/chapter-02.ipynb` and execute the first cell to verify Python kernel is operational.

3. **Verify GPU Availability (if using GPU):** Execute in a notebook cell:
   ```python
   import torch
   print(torch.cuda.is_available())  # Should print True if GPU accessible
   print(torch.cuda.device_count())   # Should print number of GPUs
   ```

4. **Check Volume Mount:** Create a test file in Jupyter and verify it appears in the host `./notebooks/` directory.

---

## Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Port 8888 already in use | Another service using port 8888 | Change port mapping: `-p 8889:8888` and access at `http://localhost:8889` |
| GPU not detected in container | nvidia-docker not installed or `--gpus` flag missing | Install nvidia-docker or add `--gpus all` flag |
| Permission denied on notebooks directory | Host directory permissions incompatible | Check host directory permissions; container runs as user with UID 1000 by default |
| Container exits immediately | Insufficient memory | Increase Docker memory allocation in Docker Desktop settings |
| Cannot access localhost:8888 | Port not properly mapped | Verify `-p 8888:8888` flag is present in docker run command |

---

## Next Steps

After successful setup and verification:

1. **Start Learning Path:** Begin with Chapter 2 (MDP Foundations) at `notebooks/chapter_02/chapter-02.ipynb`. See [MDP Foundations](#3.1) for details.

2. **Understand Architecture:** Review [System Architecture](#1.2) to understand how notebooks, training loops, and result persistence interact.

3. **Explore Environment Setup:** See [Docker Environment](#2.1) for details about installed packages and dependencies.

4. **Review Utility Functions:** Familiarize yourself with shared utilities documented in [Utility Functions and Helpers](#3.7).

**Sources:** [README.md:26-144]()

---

## Stopping the Container

To stop the Jupyter server and container:

1. **In terminal where container is running:** Press `Ctrl+C` twice
2. **Alternative method:** Run `docker stop <container_id>` from another terminal

The `--rm` flag ensures the container is automatically removed after stopping. All work saved in `/mnt/notebooks/` persists on the host filesystem.

**Sources:** [README.md:12-17]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/fix-permissions](docker/fix-permissions)
- [docker/jupyter_notebook_config.py](docker/jupyter_notebook_config.py)
- [docker/start-notebook.sh](docker/start-notebook.sh)
- [docker/start-singleuser.sh](docker/start-singleuser.sh)
- [docker/start.sh](docker/start.sh)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Grokking Deep Reinforcement Learning (GDRL) educational system. It covers the Docker containerization strategy, Jupyter notebook execution environment, notebook organization by chapter, component interaction patterns, and data flow from training to analysis.

For step-by-step setup instructions, see [Getting Started](#1.1). For detailed Docker dependencies and library versions, see [Dependencies and Libraries](#2.3). For algorithm-specific implementations, see [Classical Reinforcement Learning](#3) and [Deep Reinforcement Learning](#4).

**Sources**: [README.md:1-145]()

---

## Container-Based Architecture

The system uses Docker to provide a reproducible, GPU-enabled execution environment. The architecture isolates dependencies and ensures consistent behavior across different host systems.

### Container Runtime Architecture

```mermaid
graph TB
    subgraph Host["Host System"]
        User["User"] -->|"docker run"| Docker["Docker Engine"]
        Docker -->|"pulls"| Image["mimoralea/gdrl:v0.14"]
        HostFS["Host: notebooks/"]
    end
    
    subgraph Container["Container Runtime"]
        Image -->|"creates"| ContainerInst["Container Instance"]
        ContainerInst -->|"binds :8888"| Port["Port 8888"]
        ContainerInst -->|"mounts volume"| ContainerFS["/mnt/notebooks/"]
        ContainerInst -->|"runs"| StartScript["start-notebook.sh"]
        
        StartScript -->|"checks"| HubCheck{"JUPYTERHUB_API_TOKEN?"}
        HubCheck -->|"no"| LabCheck{"JUPYTER_ENABLE_LAB?"}
        LabCheck -->|"yes"| JupyterLab["jupyter lab"]
        LabCheck -->|"no"| JupyterNotebook["jupyter notebook"]
        HubCheck -->|"yes"| SingleUser["start-singleuser.sh"]
        
        JupyterNotebook -->|"loads"| Config["jupyter_notebook_config.py"]
        Config -->|"password: gdrl"| Server["Jupyter Server"]
        Config -->|"ip: 0.0.0.0"| Server
        Config -->|"port: 8888"| Server
    end
    
    subgraph Access["User Access"]
        User -->|"http://localhost:8888"| Browser["Web Browser"]
        Browser <-->|"HTTP"| Port
        Port <-->|"forwards"| Server
    end
    
    HostFS <-->|"bidirectional sync"| ContainerFS
```

**Container Startup Flow Diagram**

The container startup follows a specific sequence controlled by shell scripts. The primary entry point is `start-notebook.sh`, which determines whether to launch JupyterHub single-user mode or standalone Jupyter.

| Startup Component | File | Purpose |
|-------------------|------|---------|
| Main Entry | `start-notebook.sh` | Detects execution mode (Hub vs standalone) |
| Hub Mode | `start-singleuser.sh` | Configures JupyterHub integration |
| Common Logic | `start.sh` | Handles user permissions, environment setup |
| Server Config | `jupyter_notebook_config.py` | Sets IP, port, password, SSL options |
| Permissions | `fix-permissions` | Ensures proper file ownership for non-root user |

**Sources**: [README.md:12-18](), [docker/start-notebook.sh:1-17](), [docker/jupyter_notebook_config.py:1-41](), [docker/start.sh:1-151](), [docker/start-singleuser.sh:1-44](), [docker/fix-permissions:1-36]()

### Volume Mounting Strategy

The system uses volume mounting to create a bidirectional link between the host's `notebooks/` directory and the container's `/mnt/notebooks/` directory. This ensures:

- **Persistence**: All notebook modifications, results, and checkpoints survive container restarts
- **Editability**: Users can modify notebooks with external editors on the host
- **Portability**: Notebooks remain independent of container lifecycle

```mermaid
graph LR
    subgraph HostSystem["Host System"]
        GitRepo["Git Repository<br/>gdrl/"]
        NotebooksHost["notebooks/<br/>chapter_XX/"]
        ResultsHost["notebooks/results/<br/>algorithm_name/"]
    end
    
    subgraph DockerContainer["Docker Container"]
        MountPoint["/mnt/notebooks/"]
        WorkingDir["Jupyter Working Directory"]
        Execution["Notebook Execution"]
    end
    
    GitRepo --> NotebooksHost
    NotebooksHost <-->|"mount -v"| MountPoint
    MountPoint --> WorkingDir
    WorkingDir --> Execution
    Execution -->|"writes .npy files"| MountPoint
    Execution -->|"saves checkpoints"| MountPoint
    MountPoint <-->|"persists"| ResultsHost
```

**Volume Mount Persistence Diagram**

The mount command varies by operating system:
- **Mac/Linux**: `docker run -v "$PWD"/notebooks/:/mnt/notebooks/`
- **Windows**: `docker run -v %CD%/notebooks/:/mnt/notebooks/`

**Sources**: [README.md:13-16]()

---

## Notebook Organization Structure

The educational content is organized into 13 chapters (Chapters 1 and 13 are concept-only, without notebooks). Each notebook is self-contained but follows a consistent structure.

### Chapter-Based Organization

```mermaid
graph TB
    subgraph Notebooks["notebooks/ Directory"]
        Ch2["chapter_02/<br/>chapter-02.ipynb"]
        Ch3["chapter_03/<br/>chapter-03.ipynb"]
        Ch4["chapter_04/<br/>chapter-04.ipynb"]
        Ch5["chapter_05/<br/>chapter-05.ipynb"]
        Ch6["chapter_06/<br/>chapter-06.ipynb"]
        Ch7["chapter_07/<br/>chapter-07.ipynb"]
        Ch8["chapter_08/<br/>chapter-08.ipynb"]
        Ch9["chapter_09/<br/>chapter-09.ipynb"]
        Ch10["chapter_10/<br/>chapter-10.ipynb"]
        Ch11["chapter_11/<br/>chapter-11.ipynb"]
        Ch12["chapter_12/<br/>chapter-12.ipynb"]
        Results["results/<br/>dqn/ ddqn/ per/ ddpg/"]
    end
    
    subgraph TabularTrack["Tabular RL Track"]
        Ch2 -->|"MDPs"| Ch3
        Ch3 -->|"Planning"| Ch4
        Ch4 -->|"Exploration"| Ch5
        Ch5 -->|"Prediction"| Ch6
        Ch6 -->|"Control"| Ch7
        Ch7 -.->|"Efficiency"| DeepRL
    end
    
    subgraph DeepRL["Deep RL Track"]
        Ch8["Ch8: NFQ Baseline"]
        Ch9["Ch9: DQN/DDQN"]
        Ch10["Ch10: Dueling/PER"]
        Ch11["Ch11: REINFORCE/A3C"]
        Ch12["Ch12: DDPG/TD3/SAC/PPO"]
    end
    
    Ch7 --> Ch8
    Ch8 --> Ch9
    Ch9 --> Ch10
    Ch9 --> Ch11
    Ch10 --> Ch12
    Ch11 --> Ch12
    
    Ch9 -.->|"saves metrics"| Results
    Ch10 -.->|"saves metrics"| Results
    Ch12 -.->|"saves metrics"| Results
```

**Notebook Learning Progression Diagram**

The curriculum follows a structured progression from foundational concepts to advanced algorithms:

| Chapter Range | Track | Focus | Key Algorithms |
|---------------|-------|-------|----------------|
| Ch 2-7 | Tabular RL | Finite state/action spaces | PI, VI, MC, TD, SARSA, Q-Learning, Dyna-Q |
| Ch 8-10 | Value-Based Deep RL | Q-learning with function approximation | NFQ, DQN, DDQN, Dueling DQN, PER |
| Ch 11-12 | Policy-Based Deep RL | Policy gradients and actor-critic | REINFORCE, VPG, A3C, A2C, DDPG, TD3, SAC, PPO |

**Sources**: [README.md:26-144]()

---

## Component Interaction Model

The system follows a layered architecture where notebooks orchestrate interactions between environments, agents, and utilities.

### Core Component Interaction Flow

```mermaid
graph TB
    subgraph UserLayer["User Interaction Layer"]
        Browser["Web Browser<br/>localhost:8888"]
        JupyterUI["Jupyter Notebook UI"]
    end
    
    subgraph ExecutionLayer["Notebook Execution Layer"]
        NotebookCell["Notebook Cells<br/>.ipynb"]
        UtilImports["Utility Imports<br/>policy_evaluation<br/>decay_schedule<br/>print_policy"]
    end
    
    subgraph AlgorithmLayer["Algorithm Implementation Layer"]
        ModelDef["Model Definitions<br/>FCQ, FCDuelingQ<br/>FCDP, FCDAP"]
        StrategyDef["Strategy Definitions<br/>EGreedy, SoftMax<br/>NormalNoise"]
        AgentDef["Agent Definitions<br/>DQN, DDQN<br/>REINFORCE, DDPG"]
        BufferDef["Replay Buffer<br/>Experience Storage"]
    end
    
    subgraph EnvironmentLayer["Environment Layer"]
        GymEnv["Gym Environment<br/>CartPole, FrozenLake<br/>SlipperyWalk"]
        MonitorWrap["Monitor Wrapper<br/>Video Recording"]
        CustomEnv["Custom Environments<br/>gym-bandits<br/>gym-walk<br/>gym-aima"]
    end
    
    subgraph TrainingLayer["Training Loop Layer"]
        EpisodeLoop["Episode Loop<br/>for ep in episodes"]
        InteractionStep["interaction_step()<br/>state, action, reward"]
        OptimizeModel["optimize_model()<br/>Loss computation"]
        Optimizer["PyTorch Optimizer<br/>Adam, RMSprop"]
        MetricsTrack["Metrics Tracking<br/>rewards, durations"]
    end
    
    subgraph PersistenceLayer["Persistence Layer"]
        Checkpoint["save_checkpoint()<br/>*.tar files"]
        VideoSave["Video Files<br/>*.mp4"]
        NumpySave["numpy.save()<br/>results/*.npy"]
    end
    
    Browser <--> JupyterUI
    JupyterUI <--> NotebookCell
    NotebookCell --> UtilImports
    NotebookCell --> ModelDef
    NotebookCell --> StrategyDef
    NotebookCell --> AgentDef
    
    AgentDef --> ModelDef
    AgentDef --> StrategyDef
    AgentDef --> BufferDef
    AgentDef <--> GymEnv
    GymEnv --> MonitorWrap
    GymEnv --> CustomEnv
    
    AgentDef --> EpisodeLoop
    EpisodeLoop --> InteractionStep
    InteractionStep --> OptimizeModel
    OptimizeModel --> Optimizer
    Optimizer --> ModelDef
    EpisodeLoop --> MetricsTrack
    
    MetricsTrack --> NumpySave
    AgentDef --> Checkpoint
    MonitorWrap --> VideoSave
```

**Component Interaction and Data Flow Diagram**

**Sources**: README.md, diagram sources from provided context

### Agent-Environment Interaction Cycle

The core RL loop follows a standard pattern across all implementations:

```mermaid
graph LR
    Agent["Agent<br/>policy network"]
    Environment["Environment<br/>Gym interface"]
    Buffer["Replay Buffer<br/>experiences"]
    
    Agent -->|"action"| Environment
    Environment -->|"state, reward, done"| Agent
    Agent -->|"store transition"| Buffer
    Buffer -->|"sample batch"| Agent
    Agent -->|"update parameters"| Agent
```

**Standard RL Interaction Loop**

Each agent implementation follows this pattern:
1. **Observation**: Agent receives state from environment
2. **Action Selection**: Agent chooses action using current policy (with exploration)
3. **Step Execution**: Environment transitions to next state, returns reward
4. **Experience Storage**: Transition stored in replay buffer (for off-policy methods)
5. **Model Update**: Agent optimizes model parameters using stored experiences

**Sources**: Context from provided diagrams

---

## Data Flow Architecture

The system separates training (expensive computation) from analysis (visualization and comparison), enabling iterative experimentation.

### Training to Analysis Pipeline

```mermaid
graph TB
    subgraph Training["Training Phase"]
        Notebook["Chapter Notebook<br/>chapter-XX.ipynb"]
        AgentTrain["Agent Training<br/>n_episodes loop"]
        MetricCollect["Metric Collection<br/>rewards, durations<br/>success_rate"]
        ModelSave["Model Checkpoints<br/>checkpoint_dir/model.ep.tar"]
        VideoRecord["Episode Recording<br/>video_dir/*.mp4"]
    end
    
    subgraph Aggregation["Statistical Aggregation"]
        ComputeStats["Compute Statistics<br/>over episodes"]
        MaxCalc["max_rt, max_sec, max_r"]
        MinCalc["min_rt, min_sec, min_r"]
        MeanCalc["mean_rt, mean_sec, mean_r"]
    end
    
    subgraph Persistence["Results Persistence"]
        DQNResults["results/dqn/<br/>max_*.npy, mean_*.npy"]
        DDQNResults["results/ddqn/<br/>max_*.npy, mean_*.npy"]
        PERResults["results/per/<br/>max_*.npy, mean_*.npy"]
        DDPGResults["results/ddpg/<br/>max_*.npy, mean_*.npy"]
        DuelingResults["results/dueling_ddqn/<br/>max_*.npy, mean_*.npy"]
    end
    
    subgraph Analysis["Analysis Phase"]
        AnalysisNB["Analysis Notebook<br/>or notebook section"]
        LoadArrays["numpy.load()<br/>load metrics"]
        LoadCheckpoint["load checkpoint<br/>for demonstration"]
        LoadVideo["get_gif_html()<br/>video conversion"]
        Plotting["matplotlib/seaborn<br/>performance plots"]
        Visualization["Inline Display<br/>learning curves"]
    end
    
    Notebook --> AgentTrain
    AgentTrain --> MetricCollect
    AgentTrain --> ModelSave
    AgentTrain --> VideoRecord
    
    MetricCollect --> ComputeStats
    ComputeStats --> MaxCalc
    ComputeStats --> MinCalc
    ComputeStats --> MeanCalc
    
    MaxCalc --> DQNResults
    MaxCalc --> DDQNResults
    MaxCalc --> PERResults
    MaxCalc --> DDPGResults
    MaxCalc --> DuelingResults
    
    MinCalc --> DQNResults
    MeanCalc --> DQNResults
    
    DQNResults --> LoadArrays
    DDQNResults --> LoadArrays
    PERResults --> LoadArrays
    ModelSave --> LoadCheckpoint
    VideoRecord --> LoadVideo
    
    LoadArrays --> AnalysisNB
    LoadCheckpoint --> AnalysisNB
    LoadVideo --> AnalysisNB
    
    AnalysisNB --> Plotting
    Plotting --> Visualization
```

**Training to Analysis Data Flow Diagram**

### Results Directory Structure

The `results/` directory organizes metrics by algorithm, following a consistent naming convention:

```
notebooks/
├── results/
│   ├── dqn/
│   │   ├── max_rt.npy          # Maximum return across episodes
│   │   ├── mean_rt.npy         # Mean return across episodes
│   │   ├── min_rt.npy          # Minimum return across episodes
│   │   ├── max_sec.npy         # Maximum episode duration (seconds)
│   │   ├── mean_sec.npy        # Mean episode duration (seconds)
│   │   └── ...
│   ├── ddqn/
│   │   ├── max_rt.npy
│   │   └── ...
│   ├── per/
│   │   ├── max_rt.npy
│   │   └── ...
│   ├── ddpg/
│   │   └── ...
│   └── dueling_ddqn/
│       └── ...
```

**Metric Naming Convention**:
- `rt`: Returns (cumulative rewards over episode)
- `sec`: Seconds (episode duration)
- `r`: Rewards (step-level rewards)
- `s`: States (state space metrics)
- `t`: Time/timesteps (step counters)

**Sources**: Context from provided diagrams and file listings

### Persistence and Loading Pattern

The system uses NumPy's binary format (`.npy`) for efficient storage and loading of numerical data:

| Operation | Code Pattern | Purpose |
|-----------|--------------|---------|
| Save Results | `numpy.save('results/alg/metric.npy', array)` | Persist metrics after training |
| Load Results | `data = numpy.load('results/alg/metric.npy')` | Load metrics for analysis |
| Save Checkpoint | `torch.save(state_dict, 'checkpoint_dir/model.ep.tar')` | Persist model weights |
| Load Checkpoint | `model.load_state_dict(torch.load(path))` | Restore model for evaluation |

This separation enables:
- **Reproducible Research**: Results can be loaded without re-training
- **Comparative Analysis**: Multiple algorithms can be compared side-by-side
- **Progressive Demonstration**: Model checkpoints at different training stages can be visualized
- **Efficient Iteration**: Analysis code can be modified without expensive re-computation

**Sources**: Context from provided diagrams

---

## Algorithm Taxonomy and Implementation

The system implements algorithms across two major paradigms: model-based and model-free learning.

### Algorithm Classification

```mermaid
graph TB
    Root["RL Algorithms<br/>in GDRL"]
    
    Root --> ModelKnowledge{"Model Knowledge"}
    
    ModelKnowledge -->|"Known Dynamics"| ModelBased["Model-Based<br/>Chapter 3"]
    ModelKnowledge -->|"Unknown Dynamics"| ModelFree["Model-Free<br/>Chapters 4-12"]
    
    ModelBased --> Planning["Planning Methods<br/>Policy Iteration<br/>Value Iteration"]
    ModelBased --> LearnedModel["Learned Models<br/>Dyna-Q<br/>Trajectory Sampling"]
    
    ModelFree --> Tabular["Tabular Methods<br/>Chapters 4-7"]
    ModelFree --> DeepRL["Deep RL<br/>Chapters 8-12"]
    
    Tabular --> TabPrediction["Prediction<br/>MC, TD, TD-lambda"]
    Tabular --> TabControl["Control<br/>SARSA, Q-Learning<br/>Double Q-Learning"]
    
    DeepRL --> ValueBased["Value-Based<br/>Q-Function Approximation"]
    DeepRL --> PolicyBased["Policy-Based<br/>Policy Gradient"]
    
    ValueBased --> DQNFamily["DQN Family<br/>DQN, DDQN<br/>Dueling DQN, PER"]
    
    PolicyBased --> StochasticPolicy["Stochastic Policies<br/>REINFORCE, VPG<br/>A3C, A2C"]
    PolicyBased --> DeterministicPolicy["Deterministic Policies<br/>DDPG, TD3"]
    PolicyBased --> HybridPolicy["Hybrid Approaches<br/>SAC, PPO"]
    
    TabControl --> LearningMode{"Learning Mode"}
    LearningMode -->|"On-Policy"| OnPolicy["SARSA<br/>SARSA-lambda"]
    LearningMode -->|"Off-Policy"| OffPolicy["Q-Learning<br/>Q-lambda<br/>Double Q-Learning"]
    
    DQNFamily --> OffPolicyDeep["Off-Policy<br/>Experience Replay"]
    StochasticPolicy --> OnPolicyDeep["Mostly On-Policy<br/>Episode Rollouts"]
    DeterministicPolicy --> OffPolicyAC["Off-Policy<br/>Replay Buffer"]
```

**Algorithm Taxonomy by Learning Paradigm**

### Implementation Pattern Mapping

Each algorithm category follows specific implementation patterns:

| Category | Key Classes | Training Mode | Memory Structure |
|----------|-------------|---------------|------------------|
| Planning | Functions in notebooks | Batch (full sweep) | State-value tables |
| Tabular Control | Functions in notebooks | On/Off-policy episodes | Q-value tables |
| Value-Based Deep | `DQN`, `DDQN` agent classes | Off-policy with replay | `ReplayBuffer` |
| Policy Gradient | `REINFORCE`, `VPG` agent classes | On-policy episodes | Episode trajectories |
| Actor-Critic | `A3C`, `A2C`, `DDPG` agent classes | Mixed | Replay buffer or rollouts |

**Sources**: [README.md:44-144]()

---

## System Integration Points

The architecture defines clear integration points for extending or modifying the system:

### Extension Points

| Integration Point | Location | Purpose | Example Customization |
|-------------------|----------|---------|----------------------|
| Environment Creation | Notebook cells with `gym.make()` | Add new environments | Custom MDP implementations |
| Model Architecture | Network class definitions (`FCQ`, `FCDP`) | Modify neural network structure | Different layer sizes, architectures |
| Exploration Strategy | Strategy classes (`EGreedy`, `SoftMax`) | Change action selection | New exploration methods |
| Agent Logic | Agent class methods (`optimize_model`) | Modify learning algorithm | Alternative loss functions |
| Utility Functions | Top-level function definitions | Share common operations | New plotting or evaluation methods |
| Results Storage | `numpy.save()` calls in training loops | Change persistence format | Different serialization methods |

**Sources**: Context from provided diagrams and architectural understanding

---

This architecture provides a modular, reproducible environment for deep reinforcement learning education, with clear separation between infrastructure (Docker), execution (Jupyter), learning content (notebooks), and data management (results persistence).

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/fix-permissions](docker/fix-permissions)
- [docker/jupyter_notebook_config.py](docker/jupyter_notebook_config.py)
- [docker/start-notebook.sh](docker/start-notebook.sh)
- [docker/start-singleuser.sh](docker/start-singleuser.sh)
- [docker/start.sh](docker/start.sh)

</details>



## Purpose and Scope

This page documents the Docker-based environment setup for the Grokking Deep Reinforcement Learning (GDRL) repository. The environment provides a reproducible execution platform with pre-configured dependencies, GPU support, and a Jupyter notebook server for running all educational content.

**Note:** Running code outside the Docker container is not supported. The entire system is designed around Docker containerization to ensure consistency across different host systems.

For detailed information about specific aspects of the environment:
- Docker image contents and CUDA configuration: see [Docker Environment](#2.1)
- Jupyter server settings and security: see [Jupyter Configuration](#2.2)
- Python packages and RL libraries: see [Dependencies and Libraries](#2.3)

---

## Docker-Based Architecture

The repository uses a pre-built Docker image (`mimoralea/gdrl:v0.14`) that encapsulates all dependencies, configurations, and runtime requirements. This approach eliminates environment-related issues and provides GPU acceleration support through NVIDIA Docker.

### Container Lifecycle

```mermaid
graph TD
    Host["Host System<br/>(Mac/Linux/Windows)"] -->|clone| Repo["git clone gdrl"]
    Repo -->|docker pull| Registry["Docker Hub<br/>mimoralea/gdrl:v0.14"]
    Registry -->|create| Container["Docker Container<br/>Ubuntu 16.04 + CUDA 10.1"]
    
    Container -->|mounts volume| NotebooksVol["$PWD/notebooks/<br/>↔<br/>/mnt/notebooks/"]
    Container -->|exposes port| Port["8888:8888<br/>(Jupyter)"]
    Container -->|executes| StartScript["start-notebook.sh"]
    
    StartScript -->|sources| StartMain["start.sh"]
    StartMain -->|runs hooks| Hooks["start-notebook.d/"]
    StartMain -->|configures user| UserSetup["NB_USER/NB_UID/NB_GID"]
    StartMain -->|launches| JupyterCmd["jupyter notebook"]
    
    JupyterCmd -->|loads config| JupyterConfig["jupyter_notebook_config.py"]
    JupyterConfig -->|sets| Password["Password: gdrl"]
    JupyterConfig -->|binds| IPPort["0.0.0.0:8888"]
    
    NotebooksVol -.->|persistent storage| Host
```

**Sources:** [README.md:8-18](), [docker/start-notebook.sh:1-17](), [docker/start.sh:1-151](), [docker/jupyter_notebook_config.py:10-14]()

### Volume Mounting Strategy

The container uses a bidirectional volume mount to persist notebook changes and results:

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `$PWD/notebooks/` (Mac/Linux) | `/mnt/notebooks/` | Workspace for all chapter notebooks |
| `%CD%/notebooks/` (Windows) | `/mnt/notebooks/` | Workspace for all chapter notebooks |

This ensures that:
- Code modifications persist beyond container lifecycle
- Experimental results (`.npy` files) are saved to the host
- Model checkpoints are accessible after container shutdown
- Video recordings remain available for analysis

**Sources:** [README.md:14-16]()

---

## Runtime Configuration Files

The Docker environment includes several configuration and startup scripts that orchestrate the container initialization:

```mermaid
graph LR
    subgraph "Entry Point"
        StartNotebook["start-notebook.sh<br/>(Line 1-17)"]
    end
    
    subgraph "Main Orchestration"
        StartMain["start.sh<br/>(Line 1-151)"]
        RunHooks["run-hooks function<br/>(Line 14-37)"]
    end
    
    subgraph "User Management"
        CheckRoot{{"id -u == 0?"}}
        SetUsername["usermod -l $NB_USER<br/>(Line 47)"]
        SetUID["usermod -u $NB_UID<br/>(Line 81)"]
        SetGID["groupadd -g $NB_GID<br/>(Line 88)"]
        ChownHome["chown $NB_UID:$NB_GID<br/>(Line 54)"]
    end
    
    subgraph "Permissions"
        FixPerms["fix-permissions<br/>(Line 1-36)"]
        FindChgrp["find + chgrp $NB_GID<br/>(Line 26)"]
        FindChmod["find + chmod g+rwX<br/>(Line 27)"]
    end
    
    subgraph "Jupyter Launch"
        JupyterConfig["jupyter_notebook_config.py"]
        NotebookApp["NotebookApp.ip = 0.0.0.0<br/>(Line 11)"]
        NotebookPort["NotebookApp.port = 8888<br/>(Line 12)"]
        NotebookPass["NotebookApp.password = sha1:...<br/>(Line 14)"]
    end
    
    StartNotebook -->|"sources"| StartMain
    StartMain -->|"executes"| RunHooks
    StartMain --> CheckRoot
    CheckRoot -->|"yes"| SetUsername
    SetUsername --> SetUID
    SetUID --> SetGID
    SetGID --> ChownHome
    ChownHome -->|"preserves write access"| FixPerms
    FixPerms --> FindChgrp
    FixPerms --> FindChmod
    CheckRoot -->|"launches as $NB_USER"| JupyterConfig
    JupyterConfig --> NotebookApp
    JupyterConfig --> NotebookPort
    JupyterConfig --> NotebookPass
```

**Sources:** [docker/start-notebook.sh:1-17](), [docker/start.sh:1-151](), [docker/fix-permissions:1-36](), [docker/jupyter_notebook_config.py:10-14]()

### Configuration Parameters

#### Jupyter Server Configuration

The `jupyter_notebook_config.py` file defines core Jupyter settings:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `c.NotebookApp.ip` | `'0.0.0.0'` | Bind to all interfaces (required for container access) |
| `c.NotebookApp.port` | `8888` | Jupyter service port |
| `c.NotebookApp.open_browser` | `False` | Disable auto-browser launch (headless) |
| `c.NotebookApp.password` | `'sha1:ad3f500ecc93:...'` | Pre-hashed password for `'gdrl'` |
| `c.FileContentsManager.delete_to_trash` | `False` | Direct deletion (no trash folder) |

**Sources:** [docker/jupyter_notebook_config.py:10-17]()

#### User and Permission Management

The `start.sh` script handles dynamic user configuration:

| Environment Variable | Default | Purpose |
|---------------------|---------|---------|
| `$NB_USER` | `jovyan` | Username inside container |
| `$NB_UID` | Container user ID | User ID mapping for file permissions |
| `$NB_GID` | Container group ID | Group ID mapping for file permissions |
| `$CHOWN_HOME` | Not set | Whether to change ownership of home directory |
| `$GRANT_SUDO` | Not set | Whether to grant sudo access to user |

The script performs these operations (when running as root):
1. **Username update:** [docker/start.sh:47]() changes `jovyan` to `$NB_USER`
2. **UID mapping:** [docker/start.sh:81]() sets user ID to `$NB_UID`
3. **GID mapping:** [docker/start.sh:88-89]() creates group with `$NB_GID`
4. **Home ownership:** [docker/start.sh:53-54]() ensures correct permissions

**Sources:** [docker/start.sh:42-96]()

---

## Startup Sequence

The container initialization follows a precise sequence to ensure proper configuration before Jupyter launches:

```mermaid
sequenceDiagram
    participant Docker
    participant StartNotebook as start-notebook.sh
    participant StartMain as start.sh
    participant Hooks as Hook Scripts
    participant UserMgmt as User Management
    participant FixPerms as fix-permissions
    participant Jupyter as Jupyter Notebook

    Docker->>StartNotebook: Execute entry point
    StartNotebook->>StartNotebook: Check JUPYTERHUB_API_TOKEN
    StartNotebook->>StartMain: Source start.sh with jupyter notebook
    
    StartMain->>Hooks: run-hooks /usr/local/bin/start-notebook.d
    Hooks-->>StartMain: Complete
    
    StartMain->>StartMain: Check if root (id -u == 0)
    
    alt Running as Root
        StartMain->>UserMgmt: Update jovyan username to $NB_USER
        UserMgmt-->>StartMain: Complete
        
        StartMain->>UserMgmt: Set UID to $NB_UID
        UserMgmt-->>StartMain: Complete
        
        StartMain->>UserMgmt: Set GID to $NB_GID
        UserMgmt-->>StartMain: Complete
        
        opt CHOWN_HOME == 1
            StartMain->>FixPerms: chown /home/$NB_USER
            FixPerms->>FixPerms: find + chgrp $NB_GID
            FixPerms->>FixPerms: find + chmod g+rwX
            FixPerms-->>StartMain: Permissions fixed
        end
        
        StartMain->>Hooks: run-hooks /usr/local/bin/before-notebook.d
        Hooks-->>StartMain: Complete
        
        StartMain->>Jupyter: exec sudo -E -H -u $NB_USER jupyter notebook
    else Not Root
        StartMain->>Hooks: run-hooks /usr/local/bin/before-notebook.d
        Hooks-->>StartMain: Complete
        
        StartMain->>Jupyter: exec jupyter notebook
    end
    
    Jupyter->>Jupyter: Load jupyter_notebook_config.py
    Jupyter->>Jupyter: Bind to 0.0.0.0:8888
    Jupyter->>Jupyter: Set password (sha1 hash)
    Jupyter-->>Docker: Server ready at http://localhost:8888
```

**Sources:** [docker/start-notebook.sh:7-16](), [docker/start.sh:39-150](), [docker/fix-permissions:20-34]()

### Hook Execution

The `start.sh` script implements a hook system using the `run-hooks` function [docker/start.sh:14-37](). This function:

1. Checks if hook directory exists
2. Iterates through all files in the directory
3. For `*.sh` files: sources them directly
4. For executable files: runs them as commands
5. Ignores non-executable files

Hook directories processed:
- `/usr/local/bin/start-notebook.d/` — before user/permission setup
- `/usr/local/bin/before-notebook.d/` — immediately before Jupyter launch

This extensibility mechanism allows custom initialization scripts without modifying core startup files.

**Sources:** [docker/start.sh:14-37](), [docker/start.sh:39](), [docker/start.sh:103](), [docker/start.sh:147]()

---

## Access and Usage

### Container Execution

To start the environment, users run the Docker container with appropriate volume mounts and port mappings:

**Mac/Linux:**
```bash
docker run -it --rm -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

**Windows:**
```bash
docker run -it --rm -p 8888:8888 -v %CD%/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

**With GPU support (NVIDIA Docker):**
```bash
docker run -it --rm --gpus all -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14
```

**Sources:** [README.md:12-17]()

### Docker Run Flags

| Flag | Purpose |
|------|---------|
| `-it` | Interactive terminal (required for seeing output) |
| `--rm` | Remove container after exit (keeps host clean) |
| `-p 8888:8888` | Map container port 8888 to host port 8888 |
| `-v <host>:<container>` | Mount host directory into container |
| `--gpus all` | Enable all GPU devices (requires nvidia-docker) |

### Accessing Jupyter

After container startup, the terminal displays a URL similar to:
```
http://127.0.0.1:8888/?token=...
```

Users access the Jupyter interface by:
1. Opening a browser to `http://localhost:8888`
2. Entering password: `gdrl` (pre-configured in [docker/jupyter_notebook_config.py:14]())
3. Navigating to chapter notebooks in the file browser

The password is hashed using SHA-1 (`sha1:ad3f500ecc93:b573bc1c5450b57ecbc0795b90371515d4dbb281`), which corresponds to the plaintext password `"gdrl"`.

**Sources:** [README.md:18](), [docker/jupyter_notebook_config.py:14]()

---

## SSL Certificate Generation

The Jupyter configuration includes optional SSL certificate generation for HTTPS access:

```mermaid
graph TD
    CheckEnv{{"GEN_CERT<br/>env var set?"}}
    GetDataDir["jupyter_data_dir()<br/>(Line 21)"]
    CreateDir["os.makedirs(dir_name)<br/>(Line 24)"]
    CatchEEXIST{{"errno == EEXIST?"}}
    GenCert["openssl req -new -newkey rsa:2048<br/>(Line 31-37)"]
    ChmodPem["os.chmod(pem_file, S_IRUSR | S_IWUSR)<br/>(Line 39)"]
    SetCert["c.NotebookApp.certfile = pem_file<br/>(Line 40)"]
    SkipSSL["Use HTTP only"]
    
    CheckEnv -->|"yes"| GetDataDir
    CheckEnv -->|"no"| SkipSSL
    GetDataDir --> CreateDir
    CreateDir --> CatchEEXIST
    CatchEEXIST -->|"yes, dir exists"| GenCert
    CatchEEXIST -->|"no"| GenCert
    GenCert --> ChmodPem
    ChmodPem --> SetCert
```

The SSL generation logic [docker/jupyter_notebook_config.py:20-40]():
1. Checks for `GEN_CERT` environment variable
2. Determines Jupyter data directory path
3. Creates directory if it doesn't exist (handles `EEXIST` exception)
4. Generates self-signed certificate with OpenSSL (2048-bit RSA, 365-day validity)
5. Restricts certificate file permissions to owner read/write only
6. Configures Jupyter to use the generated certificate

This feature is disabled by default. Users must explicitly set `GEN_CERT=1` when starting the container to enable HTTPS.

**Sources:** [docker/jupyter_notebook_config.py:19-40]()

---

## Environment Variables Reference

The startup scripts recognize several environment variables for customization:

| Variable | Used In | Default | Purpose |
|----------|---------|---------|---------|
| `JUPYTERHUB_API_TOKEN` | start-notebook.sh:7 | Not set | Triggers single-user JupyterHub mode |
| `JUPYTER_ENABLE_LAB` | start-notebook.sh:11 | Not set | Launch JupyterLab instead of Notebook |
| `NB_USER` | start.sh:47 | `jovyan` | Container username |
| `NB_UID` | start.sh:81 | Default UID | User ID for permission mapping |
| `NB_GID` | start.sh:88 | Default GID | Group ID for permission mapping |
| `NB_GROUP` | start.sh:88 | `$NB_USER` | Group name (falls back to username) |
| `CHOWN_HOME` | start.sh:52 | Not set | Change ownership of `/home/$NB_USER` |
| `CHOWN_HOME_OPTS` | start.sh:54 | Not set | Options for chown command |
| `CHOWN_EXTRA` | start.sh:56 | Not set | Comma-separated list of extra directories to chown |
| `CHOWN_EXTRA_OPTS` | start.sh:58 | Not set | Options for extra chown operations |
| `GRANT_SUDO` | start.sh:93 | Not set | Grant sudo access to `$NB_USER` |
| `CONDA_DIR` | start.sh:94 | Environment-specific | Conda installation directory |
| `GEN_CERT` | jupyter_notebook_config.py:20 | Not set | Generate SSL certificate for HTTPS |

**Sources:** [docker/start-notebook.sh:7-12](), [docker/start.sh:46-96](), [docker/jupyter_notebook_config.py:20]()

---

## Permission Management Details

The `fix-permissions` script ensures correct file ownership and permissions for mounted volumes:

```mermaid
graph TD
    Script["fix-permissions script<br/>(bash)"]
    Args["$@ - directories to fix"]
    
    Script --> FindOps["find operations on each directory"]
    
    FindOps --> Find1["find: files not group $NB_GID<br/>or not g+rwX"]
    Find1 --> Chgrp["exec chgrp $NB_GID"]
    Find1 --> ChmodFiles["exec chmod g+rwX"]
    
    FindOps --> Find2["find: directories only<br/>without setuid/setgid"]
    Find2 --> ChmodDirs["exec chmod +6000<br/>(set setuid + setgid)"]
    
    Chgrp -.->|"ensures"| GroupOwner["All files owned by group $NB_GID"]
    ChmodFiles -.->|"ensures"| GroupWrite["Group has read/write/execute"]
    ChmodDirs -.->|"ensures"| Sticky["Directories inherit group ownership"]
```

The script performs two find operations [docker/fix-permissions:21-34]():

1. **Group and Permission Fix:**
   - Finds files not owned by `$NB_GID` or lacking group read/write/execute
   - Executes `chgrp $NB_GID` to change group ownership
   - Executes `chmod g+rwX` to add group permissions

2. **Setuid/Setgid Bit Setting:**
   - Finds directories lacking setuid and setgid bits (octal `6000`)
   - Executes `chmod +6000` to set both bits
   - Ensures new files inherit directory's group ownership

This approach avoids touching files that already have correct permissions, minimizing Docker layer size during image builds.

**Sources:** [docker/fix-permissions:1-36]()

---

## Integration with Repository Structure

The environment setup integrates with the broader repository architecture:

```mermaid
graph TB
    subgraph "Host Filesystem"
        RepoRoot["gdrl/ (repository root)"]
        NotebooksDir["notebooks/ directory"]
        DockerDir["docker/ directory"]
    end
    
    subgraph "Container Filesystem"
        MntNotebooks["/mnt/notebooks/<br/>(mounted from host)"]
        UsrLocal["/usr/local/bin/<br/>(startup scripts)"]
        CondaEnv["/opt/conda/<br/>(Python environment)"]
        JupyterConfig["~/.jupyter/<br/>(config files)"]
    end
    
    subgraph "Process Space"
        StartupScripts["start-notebook.sh<br/>start.sh<br/>fix-permissions"]
        JupyterServer["jupyter notebook process<br/>(PID 1 or $NB_USER)"]
        Kernels["IPython kernels<br/>(execute notebook cells)"]
    end
    
    NotebooksDir -->|"volume mount"| MntNotebooks
    DockerDir -.->|"used to build image"| UsrLocal
    
    UsrLocal --> StartupScripts
    StartupScripts --> JupyterConfig
    StartupScripts --> JupyterServer
    JupyterServer --> Kernels
    Kernels -.->|"read/write"| MntNotebooks
    
    MntNotebooks -.->|"persisted back to"| NotebooksDir
```

Key integration points:

1. **Volume Mount:** [README.md:14-16]() specifies the bidirectional mount between host `notebooks/` and container `/mnt/notebooks/`

2. **Startup Scripts:** The `docker/` directory contains scripts that are copied into `/usr/local/bin/` during image build

3. **Jupyter Config:** [docker/jupyter_notebook_config.py]() is installed in the Jupyter configuration directory within the container

4. **Results Persistence:** Training results (`.npy` files in `results/` subdirectories) are written through the mount to the host filesystem, enabling analysis without re-training (see [Results and Data Management](#5))

**Sources:** [README.md:8-18](), [docker/start-notebook.sh:1-17](), [docker/jupyter_notebook_config.py:1-41]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/fix-permissions](docker/fix-permissions)
- [docker/jupyter_notebook_config.py](docker/jupyter_notebook_config.py)
- [docker/start-notebook.sh](docker/start-notebook.sh)
- [docker/start-singleuser.sh](docker/start-singleuser.sh)
- [docker/start.sh](docker/start.sh)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)

</details>



This document details the Docker container environment that provides a reproducible, GPU-enabled development platform for all RL algorithms in the GDRL repository. The Docker image (`mimoralea/gdrl:v0.14`) encapsulates Ubuntu 16.04, CUDA 10.1, Miniconda, PyTorch, Jupyter, and all necessary RL dependencies.

For information about Jupyter server configuration and startup behavior, see [Jupyter Configuration](#2.2). For details on installed Python packages and OpenAI Gym environments, see [Dependencies and Libraries](#2.3).

---

## Base Infrastructure

The Docker environment builds on NVIDIA's CUDA base image to provide GPU acceleration for deep learning algorithms.

### Docker Image Hierarchy

```mermaid
graph TB
    Base["nvidia/cuda:10.1-cudnn7-devel-ubuntu16.04"]
    Ubuntu["Ubuntu 16.04<br/>Base OS"]
    CUDA["CUDA 10.1 + cuDNN 7<br/>GPU Runtime"]
    SystemPkgs["System Packages<br/>build-essential, cmake, swig<br/>ffmpeg, xvfb, libsdl2-dev"]
    
    Base --> Ubuntu
    Base --> CUDA
    Ubuntu --> SystemPkgs
    
    Miniconda["Miniconda 3 v4.7.10<br/>Python 3.7"]
    SystemPkgs --> Miniconda
    
    JupyterStack["Jupyter Stack<br/>notebook=6.0.0<br/>jupyterlab=1.2.1<br/>jupyterhub=1.0.0"]
    SciStack["Scientific Stack<br/>numpy, scipy, pandas<br/>matplotlib, seaborn"]
    MLStack["Deep Learning<br/>pytorch (GPU)<br/>torchvision<br/>magma-cuda100"]
    
    Miniconda --> JupyterStack
    Miniconda --> SciStack
    Miniconda --> MLStack
    
    GymBase["OpenAI Gym<br/>pip install gym"]
    CustomEnvs["Custom Environments<br/>gym-bandits<br/>gym-walk<br/>gym-aima"]
    
    MLStack --> GymBase
    GymBase --> CustomEnvs
    
    FinalImage["mimoralea/gdrl:v0.14<br/>Final Container Image"]
    
    JupyterStack --> FinalImage
    SciStack --> FinalImage
    CustomEnvs --> FinalImage
```

**Sources**: [docker/Dockerfile:1-6]()

### Base Image and CUDA Support

The container starts from `nvidia/cuda:10.1-cudnn7-devel-ubuntu16.04`, providing:

- **Ubuntu 16.04**: Base operating system
- **CUDA 10.1**: GPU compute platform for PyTorch
- **cuDNN 7**: NVIDIA's deep learning primitives library

This enables GPU acceleration for all neural network training in chapters 8-12.

**Sources**: [docker/Dockerfile:1]()

### System Package Installation

Essential system libraries are installed to support rendering, video processing, and compilation:

| Category | Packages | Purpose |
|----------|----------|---------|
| Build Tools | `build-essential`, `cmake`, `swig` | Compile Python extensions |
| Video Processing | `ffmpeg`, `libav-tools`, `gifsicle` | Record agent demonstrations |
| Display | `xvfb`, `xpra` | Headless rendering for Gym environments |
| Box2D Dependencies | `libsdl2-dev`, `libboost-all-dev` | Support Box2D physics environments |
| Multimedia | `libpng-dev`, `libjpeg-dev` | Image processing |

The `xvfb` (X Virtual Frame Buffer) is particularly important, allowing graphical environments to render without a physical display.

**Sources**: [docker/Dockerfile:10-61]()

---

## Python Environment Setup

### Miniconda Installation

Miniconda 3 version 4.7.10 is installed as the Python package manager:

```mermaid
graph LR
    Download["Download Miniconda3-4.7.10<br/>MD5: 1c945f2b3335c7b2b15130b1b2dc5cf4"]
    Install["Install to /opt/conda"]
    Config["Configure Channels<br/>prepend conda-forge"]
    Pin["Pin Versions<br/>conda 4.7.12<br/>python 3.7"]
    
    Download --> Install
    Install --> Config
    Config --> Pin
```

Environment variables set by the installation:

- `CONDA_DIR=/opt/conda`
- `PATH=$CONDA_DIR/bin:$PATH`
- `MINICONDA_VERSION=4.7.10`
- `CONDA_VERSION=4.7.12`

**Sources**: [docker/Dockerfile:6-8](), [docker/Dockerfile:66-76](), [docker/Dockerfile:98-114]()

### Scientific Computing Stack

Core scientific libraries installed via conda:

```python
# Key packages from Dockerfile:161-187
'conda-forge::blas=*=openblas'
'beautifulsoup4=4.8.*'
'bokeh=1.3*'
'cloudpickle=1.2*'
'cython=0.29*'
'dask=2.3.*'
'h5py=2.9*'
'matplotlib-base=3.1.*'
'numba=0.45*'
'pandas=0.25*'
'scikit-image=0.15*'
'scikit-learn=0.21*'
'scipy=1.3*'
'seaborn=0.9*'
'statsmodels=0.10*'
'sympy=1.4*'
```

These provide foundational numerical computing, data manipulation, and visualization capabilities used throughout the notebooks.

**Sources**: [docker/Dockerfile:161-187]()

---

## Deep Learning Stack

### PyTorch Installation

PyTorch is installed with GPU support through the PyTorch conda channel:

```mermaid
graph TB
    subgraph "PyTorch Installation"
        MKL["Intel MKL<br/>Math Kernel Library"]
        MAGMA["MAGMA CUDA 10.0<br/>Linear Algebra on GPU"]
        PyTorch["PyTorch (GPU-enabled)<br/>from pytorch channel"]
        TorchVision["torchvision<br/>Computer Vision Utilities"]
    end
    
    MKL --> PyTorch
    MAGMA --> PyTorch
    PyTorch --> TorchVision
```

Installation command from the Dockerfile:

```bash
# Lines 224-227
/opt/conda/bin/conda install -y -q python=$PYTHON_VERSION numpy pyyaml scipy ipython mkl mkl-include ninja cython typing
/opt/conda/bin/conda install -y -q -c pytorch magma-cuda100
/opt/conda/bin/conda install -y -q -c pytorch pytorch torchvision
```

The `magma-cuda100` package provides GPU-accelerated linear algebra routines specifically compiled for CUDA 10.0/10.1 compatibility.

**Sources**: [docker/Dockerfile:224-227]()

---

## Reinforcement Learning Environments

### OpenAI Gym and Extensions

The RL environment ecosystem is installed via pip:

```mermaid
graph TB
    Base["pip install gym"]
    Atari["gym[atari]<br/>Atari 2600 games"]
    Box2D["Box2D<br/>from GitHub pybox2d/pybox2d"]
    
    Custom1["gym-bandits<br/>from mimoralea/gym-bandits"]
    Custom2["gym-walk<br/>from mimoralea/gym-walk"]
    Custom3["gym-aima<br/>from mimoralea/gym-aima"]
    
    Base --> Atari
    Base --> Box2D
    Base --> Custom1
    Base --> Custom2
    Base --> Custom3
```

### Custom Environment Repositories

Three custom Gym environments are installed directly from GitHub:

| Environment | Repository | Purpose |
|-------------|------------|---------|
| `gym-bandits` | `github.com/mimoralea/gym-bandits` | Multi-armed bandit problems (Chapter 4) |
| `gym-walk` | `github.com/mimoralea/gym-walk` | Walk environments: BanditWalk, SlipperyWalk, RandomWalk (Chapters 2-7) |
| `gym-aima` | `github.com/mimoralea/gym-aima` | Russell & Norvig's Gridworld (Chapter 3) |

Installation commands:

```bash
# Lines 238-245
pip install gym asciinema pandas tabulate tornado==5.* PyBullet
pip install git+https://github.com/pybox2d/pybox2d#egg=Box2D
pip install git+https://github.com/mimoralea/gym-bandits#egg=gym-bandits
pip install git+https://github.com/mimoralea/gym-walk#egg=gym-walk
pip install git+https://github.com/mimoralea/gym-aima#egg=gym-aima
pip install gym[atari]
```

These environments are imported in notebooks as:

```python
import gym
import gym_bandits  # Chapter 4: Bandits
import gym_walk     # Chapters 2-7: Walk environments
import gym_aima     # Chapter 3: Planning
```

**Sources**: [docker/Dockerfile:238-245](), [notebooks/chapter_04/chapter-04.ipynb:18-21](), [notebooks/chapter_03/chapter-03.ipynb:20](), [notebooks/chapter_02/chapter-02.ipynb:53-54]()

---

## User and Permissions Management

### Non-Root User Configuration

The container runs as a non-root user `jovyan` (UID 1000, GID 100) for security:

```mermaid
graph TB
    Root["root user<br/>Container build phase"]
    CreateUser["Create jovyan user<br/>UID=1000, GID=100"]
    FixPerms["fix-permissions script<br/>Set group ownership"]
    SwitchUser["Switch to jovyan<br/>Runtime execution"]
    
    Root --> CreateUser
    CreateUser --> FixPerms
    FixPerms --> SwitchUser
```

Environment variables controlling user identity:

- `NB_USER=jovyan` - Username
- `NB_UID=1000` - User ID
- `NB_GID=100` - Group ID  
- `HOME=/home/$NB_USER` - Home directory

The `fix-permissions` script ensures all directories are writable by the `users` group (GID 100), allowing mounted volumes to be accessible.

**Sources**: [docker/Dockerfile:67-76](), [docker/Dockerfile:82-89](), [docker/fix-permissions:1-35]()

### Permission Fix Script

The `fix-permissions` script is called after every installation to ensure proper access:

```bash
# Key logic from fix-permissions:20-27
find "$d" \
  ! \( \
    -group $NB_GID \
    -a -perm -g+rwX  \
  \) \
  -exec chgrp $NB_GID {} \; \
  -exec chmod g+rwX {} \;
```

This recursively sets group ownership to `NB_GID` (100) and adds read-write-execute permissions for the group.

**Sources**: [docker/fix-permissions:20-34]()

---

## Container Startup Sequence

### Startup Script Chain

The container uses a chain of shell scripts to initialize the runtime environment:

```mermaid
graph LR
    Entry["/tmp/run.sh<br/>ENTRYPOINT"]
    TensorBoard["Start TensorBoard<br/>--logdir=/mnt/notebooks/logs"]
    TrustNB["Trust all .ipynb files<br/>jupyter trust"]
    XVFB["xvfb-run wrapper<br/>Virtual display"]
    StartNB["start-notebook.sh"]
    Start["start.sh<br/>User/permission handling"]
    Jupyter["jupyter notebook<br/>Final process"]
    
    Entry --> TensorBoard
    Entry --> TrustNB
    Entry --> XVFB
    XVFB --> StartNB
    StartNB --> Start
    Start --> Jupyter
```

### Runtime Initialization Script

The `run.sh` script is generated during the Docker build and serves as the container's entrypoint:

```bash
# Generated script from Dockerfile:249-253
#!/bin/bash
nohup sh -c 'tensorboard --logdir=/mnt/notebooks/logs' > /dev/null 2>&1 &
find /mnt/notebooks/ -name "*.ipynb" -exec jupyter trust {} \;
xvfb-run -s "-screen 0 1280x720x24" /usr/local/bin/start-notebook.sh
```

This script:
1. **Starts TensorBoard** in the background on port 6006
2. **Trusts all notebooks** in `/mnt/notebooks/` to enable full functionality
3. **Launches Jupyter with xvfb** providing a virtual display at 1280x720 resolution

**Sources**: [docker/Dockerfile:249-253]()

### Jupyter Server Startup

The `start-notebook.sh` script determines whether to launch Jupyter Notebook or JupyterLab:

```bash
# From start-notebook.sh:7-16
if [[ ! -z "${JUPYTERHUB_API_TOKEN}" ]]; then
  exec /usr/local/bin/start-singleuser.sh $*
else
  if [[ ! -z "${JUPYTER_ENABLE_LAB}" ]]; then
    . /usr/local/bin/start.sh jupyter lab $*
  else
    . /usr/local/bin/start.sh jupyter notebook $*
  fi
fi
```

By default (without `JUPYTER_ENABLE_LAB` set), it launches `jupyter notebook`.

**Sources**: [docker/start-notebook.sh:7-16]()

---

## Network Configuration

### Exposed Ports

The Docker container exposes two network ports:

```mermaid
graph LR
    Container["Docker Container"]
    Jupyter["Port 8888<br/>Jupyter Notebook Server"]
    TB["Port 6006<br/>TensorBoard Server"]
    
    Container --> Jupyter
    Container --> TB
    
    Browser["Web Browser<br/>localhost:8888"]
    TBView["TensorBoard View<br/>localhost:6006"]
    
    Jupyter --> Browser
    TB --> TBView
```

Port configuration in Dockerfile:

```dockerfile
# Lines 230-233
EXPOSE 8888  # jupyter notebook
EXPOSE 6006  # tensorboard
```

When running the container, these ports must be mapped to the host:

```bash
docker run -p 8888:8888 -p 6006:6006 mimoralea/gdrl:v0.14
```

**Sources**: [docker/Dockerfile:230-233](), [docker/Dockerfile:250]()

---

## Volume Mounts and Persistence

### Workspace Directory

The container designates `/mnt/notebooks` as the working directory where all Jupyter notebooks and results are stored:

```mermaid
graph TB
    Host["Host Machine<br/>./notebooks/"]
    Mount["Volume Mount<br/>-v host:container"]
    Container["/mnt/notebooks/<br/>Container workspace"]
    
    Chapters["chapter_XX/<br/>Notebook directories"]
    Results["results/<br/>Training outputs"]
    Logs["logs/<br/>TensorBoard logs"]
    
    Host -->|"docker run -v"| Mount
    Mount --> Container
    Container --> Chapters
    Container --> Results
    Container --> Logs
```

Working directory configuration:

```dockerfile
# Line 259
WORKDIR /mnt/notebooks
```

This ensures that when the Jupyter server starts, it opens to the notebooks directory by default. All files created or modified in this directory persist to the host machine via the volume mount.

### Recommended Volume Mount

The typical Docker run command mounts the host's `notebooks/` directory:

```bash
docker run -v $(pwd)/notebooks:/mnt/notebooks mimoralea/gdrl:v0.14
```

This provides:
- **Persistence**: Notebooks and results survive container restarts
- **Editability**: Files can be edited on the host or in Jupyter
- **Backup**: Easy to version control or backup the entire workspace

**Sources**: [docker/Dockerfile:259](), [docker/Dockerfile:249-253]()

---

## Environment Variables Summary

Key environment variables configured in the Docker image:

| Variable | Value | Purpose |
|----------|-------|---------|
| `CONDA_DIR` | `/opt/conda` | Conda installation directory |
| `NB_USER` | `jovyan` | Default username |
| `NB_UID` | `1000` | User ID |
| `NB_GID` | `100` | Group ID (users) |
| `HOME` | `/home/jovyan` | Home directory |
| `SHELL` | `/bin/bash` | Default shell |
| `LC_ALL` | `en_US.UTF-8` | Locale settings |
| `LANG` | `en_US.UTF-8` | Language |
| `LANGUAGE` | `en_US.UTF-8` | Language preference |
| `XDG_CACHE_HOME` | `/home/jovyan/.cache/` | Cache directory |
| `MINICONDA_VERSION` | `4.7.10` | Miniconda version |
| `CONDA_VERSION` | `4.7.12` | Conda version |

**Sources**: [docker/Dockerfile:66-74](), [docker/Dockerfile:218]()

---

## Container Execution Flow

### Complete Startup Process

```mermaid
graph TD
    Start["docker run command"]
    Tini["tini process manager<br/>PID 1"]
    Entrypoint["/tmp/run.sh<br/>Custom entrypoint"]
    
    TB["Background: TensorBoard<br/>nohup tensorboard"]
    Trust["Trust notebooks<br/>jupyter trust"]
    XVFB["xvfb-run<br/>Virtual display 1280x720"]
    
    StartNB["start-notebook.sh<br/>Check JUPYTERHUB_API_TOKEN"]
    StartSh["start.sh<br/>User/permission setup"]
    
    CheckRoot{"Running as root?"}
    UserMod["User/group modifications<br/>usermod, groupadd"]
    Hooks["Run hooks<br/>/usr/local/bin/before-notebook.d"]
    
    SudoExec["sudo -E -H -u jovyan"]
    DirectExec["Direct execution"]
    
    JupyterNB["jupyter notebook<br/>--ip=0.0.0.0 --port=8888"]
    
    Start --> Tini
    Tini --> Entrypoint
    Entrypoint --> TB
    Entrypoint --> Trust
    Entrypoint --> XVFB
    XVFB --> StartNB
    StartNB --> StartSh
    StartSh --> CheckRoot
    
    CheckRoot -->|Yes| UserMod
    CheckRoot -->|No| Hooks
    UserMod --> Hooks
    
    Hooks --> SudoExec
    Hooks --> DirectExec
    
    SudoExec --> JupyterNB
    DirectExec --> JupyterNB
```

### Tini Process Manager

The container uses `tini` as PID 1 to properly handle process signals:

```dockerfile
# Lines 144-145
ENTRYPOINT ["tini", "-g", "--"]
CMD ["start-notebook.sh"]
```

Tini ensures:
- Proper signal forwarding to child processes
- Zombie process reaping
- Clean container shutdown

**Sources**: [docker/Dockerfile:116-121](), [docker/Dockerfile:144-145]()

### User Switching Logic

The `start.sh` script handles running the Jupyter server as the non-root user when the container is started as root:

```bash
# From start.sh:42-105
if [ $(id -u) == 0 ] ; then
    # Handle user/group modifications
    # ...
    exec sudo -E -H -u $NB_USER PATH=$PATH XDG_CACHE_HOME=/home/$NB_USER/.cache PYTHONPATH=$PYTHONPATH $cmd
else
    # Execute directly as current user
    exec $cmd
fi
```

This allows flexible container execution while maintaining security by running Jupyter as an unprivileged user.

**Sources**: [docker/start.sh:42-150]()

---

## Image Build Summary

The final Docker image construction follows this dependency order:

1. **Base Layer**: `nvidia/cuda:10.1-cudnn7-devel-ubuntu16.04`
2. **System Packages**: Build tools, multimedia libraries, display servers
3. **User Setup**: Create `jovyan` user with proper permissions
4. **Miniconda**: Install Python 3.7 environment manager
5. **Tini**: Process manager for PID 1
6. **Jupyter Stack**: Notebook, JupyterLab, JupyterHub
7. **Scientific Stack**: NumPy, pandas, matplotlib, scikit-learn
8. **Deep Learning**: PyTorch with GPU support via MAGMA
9. **RL Environments**: OpenAI Gym with custom environments
10. **Startup Scripts**: Configure runtime behavior
11. **Working Directory**: Set to `/mnt/notebooks`
12. **Entrypoint**: Launch through tini → run.sh → Jupyter

The resulting image is tagged as `mimoralea/gdrl:v0.14` and provides a completely reproducible environment for all algorithms in the repository.

**Sources**: [docker/Dockerfile:1-264]()

---

# Page: Jupyter Configuration

# Jupyter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/fix-permissions](docker/fix-permissions)
- [docker/jupyter_notebook_config.py](docker/jupyter_notebook_config.py)
- [docker/start-notebook.sh](docker/start-notebook.sh)
- [docker/start-singleuser.sh](docker/start-singleuser.sh)
- [docker/start.sh](docker/start.sh)

</details>



## Purpose and Scope

This document details the Jupyter Notebook server configuration used in the GDRL Docker container, including network settings, authentication mechanisms, SSL certificate generation, and the startup script architecture. For information about the broader Docker environment and system dependencies, see [Docker Environment](#2.1). For details on Python packages and libraries available in the Jupyter environment, see [Dependencies and Libraries](#2.3).

---

## Configuration File Structure

The Jupyter server is configured through the `jupyter_notebook_config.py` file, which is loaded when the Jupyter server starts. This configuration file defines core server parameters including network binding, authentication, and optional SSL support.

**Configuration Object**: The file uses Jupyter's configuration system by obtaining a configuration object via `get_config()` [[docker/jupyter_notebook_config.py:10]()], which provides access to all NotebookApp configuration attributes.

### Core Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `c.NotebookApp.ip` | `'0.0.0.0'` | Binds to all network interfaces, allowing external access |
| `c.NotebookApp.port` | `8888` | Standard Jupyter port for HTTP connections |
| `c.NotebookApp.open_browser` | `False` | Disables automatic browser launch (required for Docker) |
| `c.NotebookApp.password` | SHA1 hash | Pre-configured password: `gdrl` |
| `c.FileContentsManager.delete_to_trash` | `False` | Disables trash to avoid issues in container environment |

**Sources**: [docker/jupyter_notebook_config.py:10-17]()

---

## Network and Security Settings

### Network Binding Configuration

The server is configured to listen on all network interfaces (`0.0.0.0`) [[docker/jupyter_notebook_config.py:11]()], which is essential for Docker container networking. This allows the host machine to forward traffic from `localhost:8888` to the container's internal port.

```mermaid
graph LR
    Host["Host Machine<br/>localhost:8888"] -->|"Port Mapping"| Docker["Docker Network Bridge"]
    Docker -->|"Forwards to"| Container["Container<br/>0.0.0.0:8888"]
    Container -->|"Binds"| Jupyter["Jupyter Server<br/>NotebookApp"]
    
    User["Web Browser"] -->|"HTTP Request"| Host
    Jupyter -->|"Response"| User
```

**Sources**: [docker/jupyter_notebook_config.py:11-12]()

### Password Authentication

The configuration includes a pre-hashed password for immediate access without requiring initial password setup:

- **Hashed Password**: `sha1:ad3f500ecc93:b573bc1c5450b57ecbc0795b90371515d4dbb281` [[docker/jupyter_notebook_config.py:14]()]
- **Plain Text Password**: `gdrl` (documented in README)
- **Hash Algorithm**: SHA1 with salt

This approach allows users to access the notebook immediately after container startup without interactive password configuration, which would be impractical in a containerized environment.

**Sources**: [docker/jupyter_notebook_config.py:14]()

---

## SSL Certificate Generation

The configuration supports optional SSL/HTTPS encryption through self-signed certificate generation, activated via the `GEN_CERT` environment variable.

### Certificate Generation Flow

```mermaid
graph TD
    Start["Container Startup"] -->|"Check"| EnvVar{"GEN_CERT<br/>environment variable<br/>set?"}
    
    EnvVar -->|"No"| Skip["Run HTTP only<br/>on port 8888"]
    EnvVar -->|"Yes"| GetDir["jupyter_data_dir()"]
    
    GetDir --> MkDir["Create directory<br/>if not exists"]
    MkDir --> CheckCert{"Certificate<br/>exists?"}
    
    CheckCert -->|"No"| GenCert["openssl req<br/>Generate RSA-2048<br/>365-day validity"]
    CheckCert -->|"Yes"| UseCert["Use existing certificate"]
    
    GenCert --> SetPerms["chmod<br/>User read/write only<br/>stat.S_IRUSR | stat.S_IWUSR"]
    SetPerms --> Configure["c.NotebookApp.certfile = pem_file"]
    UseCert --> Configure
    
    Configure --> StartHTTPS["Run HTTPS<br/>on port 8888"]
```

### Certificate Generation Details

The SSL certificate is generated using OpenSSL with the following parameters [[docker/jupyter_notebook_config.py:31-37]()]:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `-newkey` | `rsa:2048` | 2048-bit RSA key |
| `-days` | `365` | One-year validity |
| `-nodes` | N/A | No passphrase (unencrypted key) |
| `-x509` | N/A | Self-signed certificate format |
| `-subj` | `/C=XX/ST=XX/L=XX/O=generated/CN=generated` | Generic certificate subject |

**Certificate Storage**: The generated `.pem` file is stored in the Jupyter data directory [[docker/jupyter_notebook_config.py:22]()], with restrictive permissions (user read/write only) [[docker/jupyter_notebook_config.py:39]()].

**Sources**: [docker/jupyter_notebook_config.py:19-40]()

---

## Startup Script Architecture

The container uses a three-tier startup script architecture that handles environment detection, user management, and server initialization.

### Startup Script Hierarchy

```mermaid
graph TD
    Docker["Docker ENTRYPOINT<br/>or CMD"] --> StartNotebook["start-notebook.sh"]
    
    StartNotebook -->|"Check"| HubToken{"JUPYTERHUB_API_TOKEN<br/>set?"}
    
    HubToken -->|"Yes"| SingleUser["start-singleuser.sh<br/>Multi-user mode"]
    HubToken -->|"No"| CheckLab{"JUPYTER_ENABLE_LAB<br/>set?"}
    
    CheckLab -->|"Yes"| LabMode["start.sh<br/>jupyter lab"]
    CheckLab -->|"No"| NotebookMode["start.sh<br/>jupyter notebook"]
    
    SingleUser --> StartSh["start.sh<br/>jupyterhub-singleuser"]
    LabMode --> StartSh
    NotebookMode --> StartSh
    
    StartSh --> Hooks1["run-hooks<br/>/usr/local/bin/start-notebook.d"]
    Hooks1 --> RootCheck{"Running as<br/>root?"}
    
    RootCheck -->|"Yes"| UserMgmt["User Management:<br/>- Set NB_USER<br/>- Set NB_UID/NB_GID<br/>- Fix permissions<br/>- Grant sudo"]
    RootCheck -->|"No"| Validation["Validation:<br/>- Check passwd entry<br/>- Warn if overrides fail"]
    
    UserMgmt --> Hooks2["run-hooks<br/>/usr/local/bin/before-notebook.d"]
    Validation --> Hooks2
    
    Hooks2 --> Exec["exec<br/>jupyter notebook/lab"]
```

**Sources**: [docker/start-notebook.sh:1-17](), [docker/start.sh:1-151]()

### start-notebook.sh

The primary entry point that determines the appropriate Jupyter mode:

1. **JupyterHub Mode**: If `JUPYTERHUB_API_TOKEN` is present, delegates to `start-singleuser.sh` [[docker/start-notebook.sh:7-9]()]
2. **JupyterLab Mode**: If `JUPYTER_ENABLE_LAB` is set, launches `jupyter lab` [[docker/start-notebook.sh:11-12]()]
3. **Classic Notebook Mode**: Default mode, launches `jupyter notebook` [[docker/start-notebook.sh:14]()]

**Sources**: [docker/start-notebook.sh:1-17]()

### start.sh

The core startup orchestration script that handles user management, permissions, and command execution. Key responsibilities include:

#### Hook System

The script implements a hook system for extensibility:
- **start-notebook.d hooks**: Executed early, before user management [[docker/start.sh:39]()]
- **before-notebook.d hooks**: Executed immediately before server launch [[docker/start.sh:103](), [docker/start.sh:147]()]

Hooks can be shell scripts (`.sh` extension) or executable files [[docker/start.sh:14-37]()].

#### User Management (Root Mode)

When running as root (default), the script performs comprehensive user management:

| Operation | Environment Variable | Purpose |
|-----------|---------------------|---------|
| Username change | `NB_USER` | Sets container username (default: `jovyan`) |
| UID setting | `NB_UID` | Sets user ID for host filesystem compatibility |
| GID setting | `NB_GID` | Sets group ID for shared access |
| Home ownership | `CHOWN_HOME` | Fixes permissions on home directory |
| Sudo access | `GRANT_SUDO` | Grants passwordless sudo if needed |

The script modifies `/etc/passwd` [[docker/start.sh:117]()], creates groups [[docker/start.sh:88]()], and updates ownership [[docker/start.sh:53-54](), [docker/start.sh:57-59]()].

#### Command Execution

The final step uses `exec` to replace the shell process with the Jupyter server:
- **Root mode**: Uses `sudo -E -H -u $NB_USER` to drop privileges while preserving environment [[docker/start.sh:105]()]
- **Non-root mode**: Direct execution [[docker/start.sh:149]()]

**Sources**: [docker/start.sh:1-151]()

### start-singleuser.sh

Specialized script for JupyterHub integration that constructs command-line arguments from environment variables provided by JupyterHub [[docker/start-singleuser.sh:1-44]()]:

- `JPY_PORT`, `JPY_USER`, `JPY_COOKIE_NAME`, `JPY_BASE_URL`, `JPY_HUB_PREFIX`, `JPY_HUB_API_URL`
- Selects between `jupyterhub-singleuser` and `jupyter labhub` based on `JUPYTER_ENABLE_LAB`

**Sources**: [docker/start-singleuser.sh:1-44]()

---

## Permission Management

The container includes a dedicated permission management script that ensures correct file ownership and permissions for collaborative or multi-user scenarios.

### fix-permissions Script

This script recursively adjusts permissions on specified directories to enable group-based access [[docker/fix-permissions:1-36]()]:

**Target Permissions**:
- **Group**: Set to `$NB_GID` [[docker/fix-permissions:26]()]
- **Mode**: Group read/write/execute (`g+rwX`) [[docker/fix-permissions:27]()]
- **Directories**: Additional setuid/setgid bits (`+6000`) for inheritance [[docker/fix-permissions:34]()]

### Permission Fix Algorithm

```mermaid
graph TD
    Input["Directory paths<br/>as arguments"] --> Loop["For each directory"]
    
    Loop --> Find1["find: Locate files NOT matching:<br/>- group = NB_GID<br/>- permissions include g+rwX"]
    
    Find1 --> Fix1["For each file:<br/>- chgrp NB_GID<br/>- chmod g+rwX"]
    
    Fix1 --> Find2["find: Locate directories<br/>without setuid/setgid"]
    
    Find2 --> Fix2["For each directory:<br/>- chmod +6000<br/>(setuid + setgid)"]
    
    Fix2 --> Next{"More<br/>directories?"}
    Next -->|"Yes"| Loop
    Next -->|"No"| Done["Complete"]
```

**Optimization**: The script uses `find` filters to avoid touching files that already have correct permissions, preventing unnecessary filesystem modifications [[docker/fix-permissions:10-11]()].

**Use Case**: This script is called during Docker image build and can be invoked by startup hooks to fix permissions on mounted volumes that may not have correct ownership.

**Sources**: [docker/fix-permissions:1-36]()

---

## Configuration Integration

### Environment Variables Summary

The following environment variables control Jupyter configuration behavior:

| Variable | Default | Effect | Set By |
|----------|---------|--------|--------|
| `GEN_CERT` | (unset) | Generates SSL certificate if set | User/Dockerfile |
| `JUPYTER_ENABLE_LAB` | (unset) | Launches JupyterLab instead of classic notebook | User |
| `JUPYTERHUB_API_TOKEN` | (unset) | Enables JupyterHub single-user mode | JupyterHub |
| `NB_USER` | `jovyan` | Container username | User/Dockerfile |
| `NB_UID` | `1000` | User ID for filesystem mapping | User |
| `NB_GID` | `100` | Group ID for shared access | User |
| `CHOWN_HOME` | (unset) | Fixes home directory ownership if set | User |
| `GRANT_SUDO` | (unset) | Grants passwordless sudo if set | User |

### Configuration File Loading

```mermaid
graph LR
    Startup["Container Startup"] --> Scripts["Startup Scripts<br/>start-notebook.sh → start.sh"]
    Scripts --> Exec["exec jupyter notebook"]
    Exec --> Jupyter["Jupyter Process"]
    Jupyter --> LoadConfig["Load Configuration"]
    LoadConfig --> ConfigFile["jupyter_notebook_config.py"]
    ConfigFile --> Apply["Apply Settings:<br/>- IP: 0.0.0.0<br/>- Port: 8888<br/>- Password: (hash)<br/>- SSL: (if GEN_CERT)"]
    Apply --> Listen["Listen for Connections"]
```

The configuration file is automatically discovered by Jupyter's configuration system when the server starts. The file must be present in one of Jupyter's standard configuration directories, which in this Docker image is achieved by placing it in a location that Jupyter searches by default.

**Sources**: [docker/jupyter_notebook_config.py:1-41](), [docker/start-notebook.sh:1-17]()

---

## Security Considerations

### File Trash Disabled

The configuration explicitly disables the trash functionality [[docker/jupyter_notebook_config.py:17]()], which can cause issues in container environments. This is a workaround for [jupyter/notebook#3130](https://github.com/jupyter/notebook/issues/3130) where trash operations fail in certain filesystems or permission scenarios.

### Permission Restrictions

- **SSL Certificate**: Restricted to user read/write only (mode `0600`) [[docker/jupyter_notebook_config.py:39]()]
- **Setuid/Setgid on Directories**: Ensures new files inherit group ownership [[docker/fix-permissions:34]()]
- **Sudo Access**: Only granted when explicitly requested via `GRANT_SUDO` [[docker/start.sh:93-96]()]

### Network Exposure

The `0.0.0.0` binding means the server is accessible from any network interface. In production deployments, this should be combined with:
- Docker port mapping restrictions (e.g., `-p 127.0.0.1:8888:8888`)
- Firewall rules
- Reverse proxy with additional authentication

**Sources**: [docker/jupyter_notebook_config.py:11-17](), [docker/fix-permissions:28-34](), [docker/start.sh:93-96]()

---

# Page: Dependencies and Libraries

# Dependencies and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/fix-permissions](docker/fix-permissions)
- [docker/jupyter_notebook_config.py](docker/jupyter_notebook_config.py)
- [docker/start-notebook.sh](docker/start-notebook.sh)
- [docker/start-singleuser.sh](docker/start-singleuser.sh)
- [docker/start.sh](docker/start.sh)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)

</details>



This page documents the complete dependency stack of the GDRL repository, including Python packages, reinforcement learning environments, system libraries, and their installation methods. The dependencies are installed within the Docker container and provide the foundation for all tabular and deep RL experiments.

For information about the Docker environment configuration, see [Docker Environment](#2.1). For Jupyter-specific setup details, see [Jupyter Configuration](#2.2).

---

## Overview

The GDRL environment uses a layered dependency architecture built on Ubuntu 16.04 with CUDA 10.1 support. Dependencies are installed through three primary mechanisms:

| Installation Method | Package Manager | Primary Use Case |
|---------------------|----------------|------------------|
| Conda | Miniconda 4.7.10 | Core scientific libraries, PyTorch, Jupyter |
| Pip | Python Package Index | OpenAI Gym, custom RL environments |
| System | APT (Ubuntu) | Multimedia, rendering, development tools |

All dependency versions are pinned to ensure reproducibility across different environments and time periods. This is critical for educational content where students may run notebooks months or years after publication.

---

## Core Scientific Computing Stack

The scientific computing foundation consists of standard data science libraries installed via conda. These packages support all numerical operations, from tabular RL value functions to neural network tensor operations.

```mermaid
graph TB
    subgraph "Core Libraries [conda install]"
        NumPy["numpy<br/>Array operations"]
        SciPy["scipy<br/>Scientific functions"]
        Pandas["pandas=0.25.*<br/>DataFrames"]
        SKLearn["scikit-learn=0.21.*<br/>ML utilities"]
    end
    
    subgraph "Extended Scientific"
        Numba["numba=0.45.*<br/>JIT compilation"]
        NumExpr["numexpr=2.6*<br/>Fast evaluation"]
        Cython["cython=0.29*<br/>C extensions"]
        SymPy["sympy=1.4*<br/>Symbolic math"]
    end
    
    subgraph "Data Processing"
        H5PY["h5py=2.9*<br/>HDF5 interface"]
        SQLAlchemy["sqlalchemy=1.3*<br/>Database toolkit"]
        Dask["dask=2.3.*<br/>Parallel arrays"]
        CloudPickle["cloudpickle=1.2*<br/>Serialization"]
    end
    
    NumPy --> Numba
    NumPy --> NumExpr
    NumPy --> Pandas
    SciPy --> SKLearn
    Pandas --> Dask
```

**Sources:** [docker/Dockerfile:161-187]()

### Key Libraries

**numpy**: Foundation for all array-based computations. Used in tabular RL for Q-tables, value functions, policy arrays, and transition probability matrices. Imported in virtually every notebook.

**scipy**: Provides specialized functions including `scipy.special.softmax` for softmax action selection strategies in exploration methods.

**pandas**: Used for organizing experimental results, computing statistics across multiple runs, and preparing data for visualization.

**scikit-learn**: Provides machine learning utilities, though primarily used for data preprocessing rather than model training in this repository.

**numba**: Just-in-time compilation for accelerating Python loops in tabular RL algorithms where vectorization is difficult.

Import patterns from notebooks:

```python
# Standard imports across chapters
import numpy as np
from scipy.special import softmax as softmax_fn
import pandas as pd
```

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:18-23](), [notebooks/chapter_03/chapter-03.ipynb:18-23]()

---

## Deep Learning Framework

PyTorch is the deep learning framework used for all neural network implementations in chapters 8-12. The installation includes GPU support via CUDA 10.1 and MAGMA linear algebra libraries.

```mermaid
graph LR
    subgraph "PyTorch Stack"
        CUDA["CUDA 10.1<br/>+ cuDNN 7"]
        MAGMA["magma-cuda100<br/>Linear algebra"]
        PyTorch["pytorch<br/>GPU-enabled"]
        TorchVision["torchvision<br/>Image utilities"]
    end
    
    CUDA --> MAGMA
    CUDA --> PyTorch
    PyTorch --> TorchVision
    MAGMA --> PyTorch
```

**Sources:** [docker/Dockerfile:224-227]()

### Installation Details

PyTorch is installed from the official PyTorch conda channel with specific CUDA compatibility:

| Package | Version/Channel | Purpose |
|---------|----------------|---------|
| `magma-cuda100` | conda-forge::pytorch | GPU-accelerated linear algebra for CUDA 10.0 |
| `pytorch` | conda-forge::pytorch | Neural network framework with GPU support |
| `torchvision` | conda-forge::pytorch | Image transformations and utilities |

The installation command:
```bash
/opt/conda/bin/conda install -y -q -c pytorch magma-cuda100
/opt/conda/bin/conda install -y -q -c pytorch pytorch torchvision
```

PyTorch is used for:
- Neural network architectures (`FCQ`, `FCDuelingQ`, `FCDP`, `FCDAP`)
- Optimizers (Adam, RMSprop)
- Loss functions (MSE, Huber)
- GPU-accelerated tensor operations
- Automatic differentiation

**Sources:** [docker/Dockerfile:224-227]()

---

## Visualization Libraries

Multiple visualization libraries support different plotting needs throughout the notebooks, from simple learning curves to complex comparative analysis.

```mermaid
graph TB
    subgraph "Core Plotting"
        MPL["matplotlib-base=3.1.*<br/>Primary plotting"]
        Seaborn["seaborn=0.9*<br/>Statistical viz"]
        Pylab["matplotlib.pylab<br/>MATLAB-like interface"]
    end
    
    subgraph "Interactive/Advanced"
        Bokeh["bokeh=1.3*<br/>Interactive plots"]
        Plotly["plotly<br/>Web-based viz"]
        Vincent["vincent=0.4.*<br/>Vega integration"]
    end
    
    subgraph "Extensions"
        IPyWidgets["ipywidgets=7.5*<br/>Interactive widgets"]
        JupyterWidgets["@jupyter-widgets/jupyterlab-manager<br/>Lab extension"]
    end
    
    MPL --> Seaborn
    MPL --> Pylab
    IPyWidgets --> JupyterWidgets
```

**Sources:** [docker/Dockerfile:161-202]()

### Matplotlib Configuration

Matplotlib is configured for non-interactive backend rendering since the Docker container runs headless with Xvfb (X Virtual Framebuffer):

```python
# Inline plotting in notebooks
%matplotlib inline

# Plot styling
plt.style.use('fivethirtyeight')
```

Common plotting patterns:
- Learning curves showing cumulative reward over episodes
- Policy visualizations as arrow grids
- Value function heatmaps
- Comparative algorithm performance plots

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:31-56]()

---

## Reinforcement Learning Environments

The repository uses OpenAI Gym as the standard environment interface, supplemented by three custom environment packages for educational MDPs.

```mermaid
graph TB
    subgraph "OpenAI Gym Core"
        GymBase["gym<br/>Base framework"]
        GymAtari["gym[atari]<br/>Atari 2600 games"]
        GymBox2D["gym[box2d]<br/>Physics simulation"]
    end
    
    subgraph "Custom Educational Environments"
        GymBandits["gym-bandits<br/>Multi-armed bandits"]
        GymWalk["gym-walk<br/>Random walks"]
        GymAIMA["gym-aima<br/>Russell & Norvig gridworlds"]
    end
    
    subgraph "Dependencies"
        PyBox2D["Box2D<br/>2D physics engine"]
        ALE["atari-py<br/>Arcade Learning Environment"]
    end
    
    GymBase --> GymAtari
    GymBase --> GymBox2D
    PyBox2D --> GymBox2D
    ALE --> GymAtari
    GymBase --> GymBandits
    GymBase --> GymWalk
    GymBase --> GymAIMA
```

**Sources:** [docker/Dockerfile:238-245]()

### OpenAI Gym Installation

OpenAI Gym is installed via pip with specific extensions:

```bash
pip install gym
pip install gym[atari]  # Includes atari-py and ROM files
pip install git+https://github.com/pybox2d/pybox2d#egg=Box2D
```

**Gym Atari**: Provides classic Atari 2600 games used in deep RL chapters (DQN, Double DQN, Dueling DQN). Includes environments like `CartPole-v0`, `Pong-v0`, `Breakout-v0`.

**Gym Box2D**: Provides 2D physics simulation environments like `LunarLander-v2` used for continuous control experiments.

**Sources:** [docker/Dockerfile:240-241]()

### Custom Environment Packages

Three custom Gym environment packages are installed directly from GitHub repositories:

| Package | Repository | Environments | Chapter Usage |
|---------|-----------|--------------|---------------|
| `gym-bandits` | [mimoralea/gym-bandits](https://github.com/mimoralea/gym-bandits) | `BanditTwoArmedUniform-v0`, multi-armed bandits | Chapter 4 (Exploration) |
| `gym-walk` | [mimoralea/gym-walk](https://github.com/mimoralea/gym-walk) | `BanditWalk-v0`, `SlipperyWalkFive-v0`, `RandomWalk-v0` | Chapters 2, 3, 5, 6, 7 |
| `gym-aima` | [mimoralea/gym-aima](https://github.com/mimoralea/gym-aima) | `RussellNorvigGridworld-v0`, `FrozenLake-v0` variants | Chapters 2, 3 |

Installation commands:
```bash
pip install git+https://github.com/mimoralea/gym-bandits#egg=gym-bandits
pip install git+https://github.com/mimoralea/gym-walk#egg=gym-walk
pip install git+https://github.com/mimoralea/gym-aima#egg=gym-aima
```

**Sources:** [docker/Dockerfile:242-244]()

### Environment Import Patterns

Standard usage pattern in notebooks:

```python
import gym
import gym_walk
import gym_bandits
import gym_aima

# Create environment
env = gym.make('SlipperyWalkFive-v0')
P = env.env.P  # Access transition probability dictionary

# Create bandit environment
env = gym.make('BanditTwoArmedUniform-v0', seed=seed)
```

The custom packages register their environments with Gym upon import, making them available via `gym.make()`.

**Sources:** [notebooks/chapter_03/chapter-03.ipynb:18-21](), [notebooks/chapter_04/chapter-04.ipynb:18-21](), [notebooks/chapter_02/chapter-02.ipynb:16-28]()

---

## Jupyter Ecosystem

The Jupyter stack provides the interactive notebook interface and extensions for widgets, progress bars, and lab features.

```mermaid
graph TB
    subgraph "Core Jupyter"
        JupyterNotebook["notebook=6.0.0<br/>Classic interface"]
        JupyterLab["jupyterlab=1.2.1<br/>Next-gen interface"]
        JupyterHub["jupyterhub=1.0.0<br/>Multi-user server"]
    end
    
    subgraph "Notebook Extensions"
        IPyWidgets["ipywidgets=7.5*<br/>Interactive widgets"]
        WidgetsExt["widgetsnbextension<br/>Classic extension"]
        LabManager["@jupyter-widgets/jupyterlab-manager<br/>Lab extension"]
    end
    
    subgraph "Visualization Extensions"
        BokehExt["jupyterlab_bokeh@1.0.0<br/>Bokeh integration"]
        Facets["facets-dist/<br/>Google Facets"]
    end
    
    subgraph "Supporting Tools"
        TQDM["tqdm<br/>Progress bars"]
        Tornado["tornado==5.*<br/>Web server"]
    end
    
    JupyterNotebook --> WidgetsExt
    JupyterLab --> LabManager
    JupyterLab --> BokehExt
    IPyWidgets --> WidgetsExt
    IPyWidgets --> LabManager
```

**Sources:** [docker/Dockerfile:129-215]()

### Jupyter Installation

Jupyter packages are installed in multiple stages:

**Stage 1: Core Jupyter** (conda install):
```bash
conda install --quiet --yes \
    'notebook=6.0.0' \
    'jupyterhub=1.0.0' \
    'jupyterlab=1.2.1'
```

**Stage 2: Extensions** (nbextension + labextension):
```bash
# Enable classic notebook widgets
jupyter nbextension enable --py widgetsnbextension --sys-prefix

# Install JupyterLab extensions
jupyter labextension install @jupyter-widgets/jupyterlab-manager@^1.0.1 --no-build
jupyter labextension install jupyterlab_bokeh@1.0.0 --no-build
jupyter lab build
```

**Stage 3: Facets Extension** (manual install):
```bash
git clone https://github.com/PAIR-code/facets.git
jupyter nbextension install facets-dist/ --sys-prefix
```

**Sources:** [docker/Dockerfile:129-215]()

### Common Jupyter Imports

Notebooks use several Jupyter-specific utilities:

```python
from tqdm import tqdm_notebook as tqdm  # Progress bars
from IPython.display import HTML, display  # Rich display

# Progress bar usage in training loops
for episode in tqdm(range(n_episodes), desc='Training'):
    # ... training code ...
```

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:25](), [notebooks/chapter_03/chapter-03.ipynb:23]()

---

## System Libraries

System-level libraries provide multimedia processing, display capabilities, and development tools necessary for environment rendering and video recording.

```mermaid
graph TB
    subgraph "Multimedia Processing"
        FFmpeg["ffmpeg<br/>Video encoding"]
        ImageMagick["imagemagick<br/>Image manipulation"]
        Gifsicle["gifsicle<br/>GIF optimization"]
        LibAV["libav-tools<br/>Audio/video processing"]
    end
    
    subgraph "Display & Rendering"
        Xvfb["xvfb<br/>Virtual framebuffer"]
        Xpra["xpra<br/>Remote display"]
        SDL2["libsdl2-dev<br/>Graphics library"]
        Qt["qt-sdk<br/>UI framework"]
    end
    
    subgraph "Development Tools"
        GCC["build-essential<br/>C/C++ compiler"]
        CMake["cmake<br/>Build system"]
        SWIG["swig<br/>Interface generator"]
        Git["git<br/>Version control"]
    end
    
    subgraph "Dependencies for RL Envs"
        Boost["libboost-all-dev<br/>C++ libraries"]
        JPEG["libjpeg-dev<br/>Image codec"]
        PNG["libpng-dev<br/>Image codec"]
    end
    
    Xvfb --> FFmpeg
    SDL2 --> Boost
```

**Sources:** [docker/Dockerfile:10-61]()

### System Library Categories

| Category | Libraries | Purpose |
|----------|-----------|---------|
| **Multimedia** | `ffmpeg`, `libav-tools`, `imagemagick`, `gifsicle` | Video recording, frame capture, GIF generation |
| **Display** | `xvfb`, `xpra`, `libsdl2-dev`, `libxext-dev`, `libxrender1` | Headless rendering for Gym environments |
| **Build Tools** | `build-essential`, `cmake`, `swig`, `flex` | Compiling Box2D, PyBullet, and other extensions |
| **Document Processing** | `pandoc`, `texlive-*`, `fonts-liberation` | Converting notebooks to PDF/LaTeX |
| **Python Development** | `python-dev`, `libpq-dev` | Building Python C extensions |
| **Graphics** | `libboost-all-dev`, `libjpeg-dev`, `libpng-dev`, `libsm6` | OpenGL, image processing for environments |

### Xvfb Integration

Xvfb (X Virtual Framebuffer) enables headless rendering of Gym environments. The container startup script wraps Jupyter with Xvfb:

```bash
# From startup script
xvfb-run -s "-screen 0 1280x720x24" /usr/local/bin/start-notebook.sh
```

This allows environments like CartPole and Atari games to render frames without a physical display, which are then captured for video recording.

**Sources:** [docker/Dockerfile:11-61](), [docker/Dockerfile:249-253]()

---

## Utility and Supporting Libraries

Additional Python packages provide utilities for progress tracking, tabular output, and specialized functionalities.

```mermaid
graph LR
    subgraph "CLI Utilities"
        TQDM["tqdm<br/>Progress bars"]
        Tabulate["tabulate<br/>Table formatting"]
        PPrint["pprint<br/>Pretty printing"]
    end
    
    subgraph "Serialization"
        Pickle["pickle<br/>Python objects"]
        CloudPickle2["cloudpickle=1.2*<br/>Enhanced pickling"]
        Dill["dill=0.3*<br/>Extended serialization"]
    end
    
    subgraph "Miscellaneous"
        Pyglet["pyglet<br/>OpenGL interface"]
        Asciinema["asciinema<br/>Terminal recording"]
        PyBullet["pybullet<br/>Physics simulation"]
    end
```

**Sources:** [docker/Dockerfile:238-240]()

### Key Utilities

**tqdm**: Progress bar library used extensively in training loops:
```python
from tqdm import tqdm_notebook as tqdm

for e in tqdm(range(n_episodes), desc='Training Agent', leave=False):
    # Training step
```

**tabulate**: Formats action-value functions and policy tables for display:
```python
from tabulate import tabulate

# Display Q-values in formatted table
print(tabulate(Q_array, headers=['State', 'Left', 'Right'], tablefmt="fancy_grid"))
```

**pyglet**: OpenGL-based rendering backend for Gym environments, required for CartPole and other classic control tasks.

**PyBullet**: Physics simulation library, installed but primarily for advanced continuous control experiments beyond the core curriculum.

**Sources:** [docker/Dockerfile:239-240]()

---

## Dependency Installation Sequence

The following diagram shows the order and method of dependency installation in the Dockerfile:

```mermaid
graph TD
    Start["Ubuntu 16.04 Base Image"]
    Start --> CUDA["Install CUDA 10.1 + cuDNN7"]
    CUDA --> SysLibs["APT: System Libraries<br/>ffmpeg, xvfb, swig, cmake, etc."]
    SysLibs --> Miniconda["Install Miniconda 4.7.10"]
    Miniconda --> Tini["Conda: Tini 0.18.0"]
    Tini --> Jupyter["Conda: Jupyter Stack<br/>notebook, lab, hub"]
    Jupyter --> Scientific["Conda: Scientific Stack<br/>numpy, scipy, pandas, sklearn"]
    Scientific --> PyTorch["Conda: PyTorch + MAGMA<br/>GPU-enabled"]
    PyTorch --> PipBasic["Pip: Basic Utilities<br/>tqdm, tabulate, setuptools"]
    PipBasic --> GymBase["Pip: OpenAI Gym + Atari"]
    GymBase --> Box2D["Pip: Box2D from Git"]
    Box2D --> CustomEnvs["Pip: Custom Gym Envs<br/>gym-bandits, gym-walk, gym-aima"]
    CustomEnvs --> Complete["Environment Ready"]
    
    style Start fill:#f9f9f9
    style CUDA fill:#e1f5ff
    style Complete fill:#c8e6c9
```

**Sources:** [docker/Dockerfile:1-245]()

### Installation Commands Summary

| Step | Command Location | Packages Installed |
|------|------------------|-------------------|
| 1. System Libraries | [Dockerfile:11-61]() | `ffmpeg`, `xvfb`, `cmake`, `swig`, `libsdl2-dev`, etc. |
| 2. Miniconda | [Dockerfile:98-114]() | Conda package manager |
| 3. Tini | [Dockerfile:116-121]() | Container init system |
| 4. Jupyter | [Dockerfile:129-139]() | `notebook=6.0.0`, `jupyterlab=1.2.1`, `jupyterhub=1.0.0` |
| 5. Scientific Stack | [Dockerfile:161-188]() | `numpy`, `scipy`, `pandas`, `scikit-learn`, `matplotlib`, etc. |
| 6. PyTorch | [Dockerfile:224-227]() | `pytorch`, `torchvision`, `magma-cuda100` |
| 7. Basic Utilities | [Dockerfile:238-239]() | `tqdm`, `numpy`, `scikit-learn`, `pyglet`, `setuptools` |
| 8. Gym + Extras | [Dockerfile:240-245]() | `gym`, `gym[atari]`, `Box2D`, `gym-bandits`, `gym-walk`, `gym-aima` |

**Sources:** [docker/Dockerfile:1-262]()

---

## Version Pinning Strategy

All major dependencies use explicit version constraints to ensure reproducibility:

| Package | Version Constraint | Rationale |
|---------|-------------------|-----------|
| `notebook` | `=6.0.0` | Exact version for interface consistency |
| `jupyterlab` | `=1.2.1` | Exact version for extension compatibility |
| `pandas` | `=0.25*` | Minor version series, allows patch updates |
| `matplotlib-base` | `=3.1.*` | Minor version series |
| `scikit-learn` | `=0.21*` | Minor version series |
| `pytorch` | Latest from channel | Pinned via conda channel |
| `tornado` | `==5.*` | Exact major version for Jupyter compatibility |

The pinning strategy balances reproducibility with security patch availability by:
- Using exact versions for interface-critical packages (Jupyter)
- Using minor version wildcards for libraries (allowing patch updates)
- Using major version constraints for dependencies with breaking changes

**Sources:** [docker/Dockerfile:129-245]()

---

# Page: Classical Reinforcement Learning (Chapters 2-7)

# Classical Reinforcement Learning (Chapters 2-7)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)
- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)

</details>



## Purpose and Scope

This section covers the **tabular reinforcement learning** methods implemented in Chapters 2-7 of the repository. These chapters introduce fundamental RL algorithms that operate on discrete state and action spaces, where Q-values and policies can be stored in tables. The material progresses from basic MDP definitions through planning algorithms, exploration strategies, prediction methods, control algorithms, and efficiency improvements.

For deep RL methods that use neural network function approximation, see [Deep Reinforcement Learning (Chapters 8-12)](#4). For environment setup and dependencies required to run these notebooks, see [Environment Setup](#2).

**Sources:** [README.md:28-107](), [notebooks/chapter_02/chapter-02.ipynb:1-10](), [notebooks/chapter_03/chapter-03.ipynb:1-10]()

---

## Conceptual Progression

The classical RL chapters follow a pedagogical sequence that builds from foundational concepts to advanced techniques:

```mermaid
graph TD
    Ch2["Chapter 2: MDP Foundations<br/>Environments & State Spaces"]
    Ch3["Chapter 3: Planning Methods<br/>policy_evaluation, policy_improvement<br/>Policy Iteration, Value Iteration"]
    Ch4["Chapter 4: Exploration Strategies<br/>epsilon_greedy, optimistic_initialization<br/>UCB, Bayesian"]
    Ch5["Chapter 5: Prediction<br/>Monte Carlo, TD, n-step TD, TD(λ)"]
    Ch6["Chapter 6: Control<br/>MC Control, SARSA, Q-Learning<br/>Double Q-Learning"]
    Ch7["Chapter 7: Efficiency<br/>SARSA(λ), Q(λ)<br/>Dyna-Q, Trajectory Sampling"]
    
    Ch2 -->|"Define P dictionary<br/>(transition dynamics)"| Ch3
    Ch2 -->|"Bandit problems"| Ch4
    Ch3 -->|"Iterative evaluation"| Ch5
    Ch4 -->|"Action selection"| Ch5
    Ch5 -->|"Value estimation"| Ch6
    Ch6 -->|"Policy optimization"| Ch7
    
    Ch3 -.->|"Model-based<br/>(P known)"| Planning[Planning Branch]
    Ch5 -.->|"Model-free<br/>(P unknown)"| Learning[Learning Branch]
    Ch6 -.-> Learning
    Ch7 -.-> Learning
```

**Key Decision Points:**
- **Planning vs Learning**: Chapters 2-3 assume full knowledge of environment dynamics `P`, while Chapters 5-7 learn from experience
- **Prediction vs Control**: Chapter 5 focuses on policy evaluation (prediction), while Chapter 6 optimizes policies (control)
- **On-policy vs Off-policy**: SARSA (on-policy) learns about the policy being executed, Q-Learning (off-policy) learns about the optimal policy regardless of behavior

**Sources:** [README.md:48-107](), Diagram 2 and Diagram 4 from high-level architecture

---

## MDP Representation: The P Dictionary

All environments in Chapters 2-7 use a consistent **MDP representation** through the `P` dictionary structure:

```mermaid
graph LR
    P["P: Dict[state, Dict[action, List[Tuple]]]"]
    P --> State["state: int"]
    State --> Action["action: int"]
    Action --> Transitions["List of (prob, next_state, reward, done)"]
    Transitions --> T1["(0.8, 2, 1.0, True)"]
    Transitions --> T2["(0.2, 0, 0.0, True)"]
```

**Structure:**
- `P[s][a]` returns a list of possible transitions from state `s` taking action `a`
- Each tuple contains: `(probability, next_state, reward, done)`
- `done` is a boolean indicating terminal states

**Example from BanditSlipperyWalk:**
```python
P = {
    1: {
        0: [(0.8, 0, 0.0, True), (0.2, 2, 1.0, True)],
        1: [(0.8, 2, 1.0, True), (0.2, 0, 0.0, True)]
    }
}
```

This means: From state 1, action 0 moves to state 0 with 80% probability (reward=0) or state 2 with 20% probability (reward=1).

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:31-103](), [notebooks/chapter_03/chapter-03.ipynb:8-10]()

---

## Chapter 2: MDP Foundations

### Environment Suite

Chapter 2 introduces several educational environments with increasing complexity:

| Environment | States | Stochastic | Description |
|------------|--------|-----------|-------------|
| **BanditWalk** | 3 (1 non-terminal) | No | Single decision: left→lose, right→win |
| **BanditSlipperyWalk** | 3 (1 non-terminal) | Yes (80% success) | Stochastic version of BanditWalk |
| **WalkThree** | 5 (3 non-terminal) | No | Linear walk: T-1-2-3-T |
| **SlipperyWalkThree** | 5 (3 non-terminal) | Yes (50% forward, 33% stay, 17% back) | Multi-step stochastic walk |
| **SlipperyWalkFive** | 7 (5 non-terminal) | Yes | Longer version for policy evaluation |
| **RandomWalk** | 7 (5 non-terminal) | Stochastic | Classic random walk problem |
| **FrozenLake** | 16 (4x4 grid) | Yes (33% intended, 33% each perpendicular) | Gridworld navigation |
| **Gridworld-v0** | 12 (3x4 grid) | No | Russell & Norvig's AIMA gridworld |

**Common Characteristics:**
- All use the `P` dictionary format
- Terminal states are absorbing (all actions loop back to self)
- Most have sparse rewards (only at goal states)
- Action spaces are discrete: 2 actions for walks (LEFT=0, RIGHT=1), 4 for grids (LEFT=0, DOWN=1, RIGHT=2, UP=3)

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:31-297](), [README.md:48-58]()

---

## Chapter 3: Planning Methods

### Core Algorithms

When the environment dynamics `P` are **fully known**, planning algorithms can compute optimal policies without interaction:

```mermaid
graph TB
    subgraph "Policy Iteration"
        PE1["policy_evaluation(pi, P, gamma, theta)"]
        PI1["policy_improvement(V, P, gamma)"]
        PE1 -->|"Returns V"| PI1
        PI1 -->|"Returns new_pi"| PE1
        PI1 --> Converge{Policy<br/>changed?}
        Converge -->|No| Optimal1["Optimal Policy π*"]
        Converge -->|Yes| PE1
    end
    
    subgraph "Value Iteration"
        VI["Iterate: V[s] = max_a Σ P[s][a] * (r + γ*V[s'])"]
        VI --> VIConverge{"|V - prev_V|<br/>< theta?"}
        VIConverge -->|No| VI
        VIConverge -->|Yes| Extract["pi = argmax_a Q(s,a)"]
        Extract --> Optimal2["Optimal Policy π*"]
    end
    
    Init[/"Known P, gamma, theta"/] --> PE1
    Init --> VI
```

### policy_evaluation Function

Iteratively computes the state-value function `V` for a given policy `pi`:

**Implementation:** [notebooks/chapter_03/chapter-03.ipynb:175-189]()

```python
def policy_evaluation(pi, P, gamma=1.0, theta=1e-10):
    prev_V = np.zeros(len(P), dtype=np.float64)
    while True:
        V = np.zeros(len(P), dtype=np.float64)
        for s in range(len(P)):
            for prob, next_state, reward, done in P[s][pi(s)]:
                V[s] += prob * (reward + gamma * prev_V[next_state] * (not done))
        if np.max(np.abs(prev_V - V)) < theta:
            break
        prev_V = V.copy()
    return V
```

**Key Details:**
- Uses Bellman expectation equation: `V(s) = Σ P(s'|s,π(s)) [r + γV(s')]`
- Converges when maximum change across all states < `theta`
- The `(not done)` term zeros out bootstrapping from terminal states

### policy_improvement Function

Generates a greedy policy with respect to current value function:

**Implementation:** [notebooks/chapter_03/chapter-03.ipynb:220-231]()

```python
def policy_improvement(V, P, gamma=1.0):
    Q = np.zeros((len(P), len(P[0])), dtype=np.float64)
    for s in range(len(P)):
        for a in range(len(P[s])):
            for prob, next_state, reward, done in P[s][a]:
                Q[s][a] += prob * (reward + gamma * V[next_state] * (not done))
    new_pi = lambda s: {s:a for s, a in enumerate(np.argmax(Q, axis=1))}[s]
    return new_pi
```

**Process:**
1. Compute action-value function `Q(s,a)` for all state-action pairs
2. Return greedy policy: `π(s) = argmax_a Q(s,a)`

### value_iteration Function

Combines evaluation and improvement in a single sweep (used across multiple chapters):

**Implementation:** [notebooks/chapter_07/chapter-07.ipynb:65-77]()

```python
def value_iteration(P, gamma=1.0, theta=1e-10):
    V = np.zeros(len(P), dtype=np.float64)
    while True:
        Q = np.zeros((len(P), len(P[0])), dtype=np.float64)
        for s in range(len(P)):
            for a in range(len(P[s])):
                for prob, next_state, reward, done in P[s][a]:
                    Q[s][a] += prob * (reward + gamma * V[next_state] * (not done))
        if np.max(np.abs(V - np.max(Q, axis=1))) < theta:
            break
        V = np.max(Q, axis=1)
    pi = lambda s: {s:a for s, a in enumerate(np.argmax(Q, axis=1))}[s]
    return Q, V, pi
```

**Efficiency:** Value iteration typically converges faster than policy iteration because it updates values more aggressively.

**Sources:** [notebooks/chapter_03/chapter-03.ipynb:175-299](), [README.md:59-66](), [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

## Chapter 4: Exploration Strategies

### The Exploration-Exploitation Dilemma

Multi-armed bandit problems (single-state MDPs) highlight the fundamental tradeoff:

```mermaid
graph LR
    Agent[Agent] -->|"Select action"| Bandit["Bandit Environment<br/>(BanditTwoArmedUniform)"]
    Bandit -->|"Return reward"| Agent
    
    Agent --> Explore["Exploration:<br/>Try different actions<br/>to learn Q(a)"]
    Agent --> Exploit["Exploitation:<br/>Choose argmax Q(a)<br/>to maximize reward"]
    
    Explore -.->|Conflict| Exploit
```

### Strategy Implementations

| Strategy | Function | Key Parameters | Behavior |
|----------|----------|----------------|----------|
| **Pure Exploration** | `pure_exploration` | None | Random action every step |
| **Pure Exploitation** | `pure_exploitation` | None | Always `argmax Q` |
| **ε-Greedy** | `epsilon_greedy` | `epsilon` | Random with prob ε, else greedy |
| **Linear Decay ε-Greedy** | `lin_dec_epsilon_greedy` | `init_epsilon`, `min_epsilon`, `decay_ratio` | Linear ε decay over episodes |
| **Exponential Decay ε-Greedy** | `exp_dec_epsilon_greedy` | `init_epsilon`, `min_epsilon`, `decay_ratio` | Exponential ε decay |
| **Optimistic Initialization** | `optimistic_initialization` | `optimistic_estimate`, `initial_count` | Initialize Q(a) > true values to encourage exploration |

**ε-Greedy Implementation:** [notebooks/chapter_04/chapter-04.ipynb:133-161]()

```python
def epsilon_greedy(env, epsilon=0.01, n_episodes=1000):
    Q = np.zeros((env.action_space.n), dtype=np.float64)
    N = np.zeros((env.action_space.n), dtype=np.int)
    # ...
    for e in range(n_episodes):
        if np.random.uniform() > epsilon:
            action = np.argmax(Q)
        else:
            action = np.random.randint(len(Q))
        # ... update Q[action] with incremental mean
```

**Update Rule:** All strategies use incremental mean updates:
```
Q[a] = Q[a] + (reward - Q[a]) / N[a]
```
where `N[a]` counts visits to action `a`.

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:66-283](), [README.md:67-79]()

---

## Chapter 5: Prediction Methods

### Monte Carlo vs Temporal Difference

Prediction methods estimate the value function `V(s)` under a given policy without knowing `P`:

```mermaid
graph TB
    subgraph "Monte Carlo Methods"
        MCStart[Episode Start] --> MCStep["Execute policy until termination"]
        MCStep --> MCReturn["Compute total return G"]
        MCReturn --> MCUpdate["Update V(s) using G"]
        MCUpdate --> MCVariant{Variant}
        MCVariant -->|"First-visit"| MCFV["Update only first<br/>occurrence of each state"]
        MCVariant -->|"Every-visit"| MCEV["Update every<br/>occurrence"]
    end
    
    subgraph "Temporal Difference Methods"
        TDStart[Step] --> TDObserve["Observe (s, r, s')"]
        TDObserve --> TDUpdate["V(s) += α[r + γV(s') - V(s)]"]
        TDUpdate --> TDVariant{Variant}
        TDVariant -->|"TD(0)"| TD0["1-step bootstrapping"]
        TDVariant -->|"n-step TD"| TDN["n-step return:<br/>G = r₁ + γr₂ + ... + γⁿV(sₙ)"]
        TDVariant -->|"TD(λ)"| TDL["Eligibility traces:<br/>blend all n-step returns"]
    end
```

**Key Differences:**

| Aspect | Monte Carlo | Temporal Difference |
|--------|-------------|---------------------|
| **Update Timing** | End of episode | Every step |
| **Bootstrapping** | No (uses complete returns) | Yes (uses value estimates) |
| **Bias/Variance** | Unbiased, high variance | Biased (early), low variance |
| **Episodic Requirement** | Yes | No (can handle continuing tasks) |

### Prediction Algorithm Implementations

**TD(0) Learning:**

The fundamental temporal difference update uses immediate reward plus bootstrapped next-state value:

**Implementation Pattern:** [notebooks/chapter_05/chapter-05.ipynb:284-414]()

```python
# TD(0) core update (simplified)
for episode in range(n_episodes):
    state = env.reset()
    while not done:
        action = pi(state)
        next_state, reward, done, _ = env.step(action)
        
        # TD target: r + γV(s')
        td_target = reward + gamma * V[next_state] * (not done)
        td_error = td_target - V[state]
        V[state] += alpha * td_error
        
        state = next_state
```

**TD(λ) with Eligibility Traces:**

Eligibility traces enable efficient credit assignment by blending n-step returns:

**Implementation:** [notebooks/chapter_05/chapter-05.ipynb:665-767]()

```python
def td_lambda(pi, env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
              lambda_param, n_episodes):
    V = np.zeros(nS, dtype=np.float64)
    E = np.zeros(nS, dtype=np.float64)  # Eligibility traces
    
    for episode in range(n_episodes):
        E.fill(0)  # Reset traces at episode start
        state = env.reset()
        
        while not done:
            action = pi(state)
            next_state, reward, done, _ = env.step(action)
            
            td_error = reward + gamma * V[next_state] * (not done) - V[state]
            E[state] += 1  # Accumulating traces
            
            V += alpha * td_error * E  # Update all states
            E *= gamma * lambda_param  # Decay traces
            
            state = next_state
```

**Trace Parameters:**
- `lambda_param = 0`: Reduces to TD(0)
- `lambda_param = 1`: Approaches Monte Carlo
- `0 < lambda_param < 1`: Trades off bias and variance

**Sources:** [notebooks/chapter_05/chapter-05.ipynb:284-767](), [README.md:80-88]()

---

## Chapter 6: Control Methods

### From Prediction to Control

Control algorithms extend prediction to **policy optimization** by alternating between policy evaluation and improvement:

```mermaid
graph TB
    subgraph "On-Policy: SARSA"
        S1["Execute action from π"]
        S2["Observe (s, a, r, s', a')"]
        S3["Q(s,a) += α[r + γQ(s',a') - Q(s,a)]"]
        S4["Improve π from Q<br/>(ε-greedy)"]
        S1 --> S2 --> S3 --> S4 --> S1
        S4 -.->|"Updates same<br/>policy used to<br/>generate data"| S1
    end
    
    subgraph "Off-Policy: Q-Learning"
        Q1["Execute action from π<br/>(e.g., ε-greedy)"]
        Q2["Observe (s, a, r, s')"]
        Q3["Q(s,a) += α[r + γ max Q(s',a') - Q(s,a)]"]
        Q4["Improve π from Q<br/>(ε-greedy)"]
        Q1 --> Q2 --> Q3 --> Q4 --> Q1
        Q3 -.->|"Uses max Q(s',·)<br/>not actual a'"| Q3
    end
    
    Init[/"Initialize Q, π"/] --> S1
    Init --> Q1
```

### Algorithm Comparison

| Algorithm | Type | Update Rule | Key Feature |
|-----------|------|-------------|-------------|
| **MC Control** | On-policy | `Q(s,a) += α[G - Q(s,a)]` | Uses complete episode returns |
| **SARSA** | On-policy | `Q(s,a) += α[r + γQ(s',a') - Q(s,a)]` | Learns about policy being executed |
| **Q-Learning** | Off-policy | `Q(s,a) += α[r + γ max_a' Q(s',a') - Q(s,a)]` | Learns optimal Q regardless of behavior |
| **Double Q-Learning** | Off-policy | Uses two Q-tables to reduce overestimation | Addresses maximization bias |

### SARSA Implementation

**State-Action-Reward-State-Action** learning:

**Implementation:** [notebooks/chapter_06/chapter-06.ipynb:478-601]()

```python
def sarsa(env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
          init_epsilon, min_epsilon, epsilon_decay_ratio, n_episodes):
    Q = np.zeros((nS, nA), dtype=np.float64)
    
    for e in range(n_episodes):
        state = env.reset()
        action = e_greedy_action(state, Q, epsilon)
        
        while not done:
            next_state, reward, done, _ = env.step(action)
            next_action = e_greedy_action(next_state, Q, epsilon)
            
            # SARSA update: uses actual next action
            td_target = reward + gamma * Q[next_state, next_action] * (not done)
            td_error = td_target - Q[state, action]
            Q[state, action] += alpha * td_error
            
            state = next_state
            action = next_action
```

### Q-Learning Implementation

Off-policy TD control using greedy action selection in the update:

**Implementation:** [notebooks/chapter_06/chapter-06.ipynb:684-794]()

```python
def q_learning(env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
               init_epsilon, min_epsilon, epsilon_decay_ratio, n_episodes):
    Q = np.zeros((nS, nA), dtype=np.float64)
    
    for e in range(n_episodes):
        state = env.reset()
        
        while not done:
            action = e_greedy_action(state, Q, epsilon)
            next_state, reward, done, _ = env.step(action)
            
            # Q-Learning update: uses max over next actions
            td_target = reward + gamma * np.max(Q[next_state]) * (not done)
            td_error = td_target - Q[state, action]
            Q[state, action] += alpha * td_error
            
            state = next_state
```

**Critical Difference:** SARSA uses `Q[next_state, next_action]` while Q-Learning uses `max Q[next_state]`, making Q-Learning learn about the optimal policy independent of the behavior policy.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:478-963](), [README.md:89-97]()

---

## Chapter 7: Efficiency Improvements

### Advanced Techniques

Chapter 7 combines concepts from previous chapters to accelerate learning:

```mermaid
graph TB
    subgraph "Eligibility Traces"
        ET["Eligibility Traces<br/>(from Ch5)"]
        SARSAL["SARSA(λ)<br/>sarsa_lambda()"]
        QL["Q(λ)<br/>q_lambda()"]
        ET --> SARSAL
        ET --> QL
        
        SARSAL --> Replace["Replacing traces:<br/>E(s,a) = 1"]
        SARSAL --> Accum["Accumulating traces:<br/>E(s,a) += 1"]
        QL --> Replace
        QL --> Accum
    end
    
    subgraph "Model-Based Methods"
        Model["Learn model T(s,a,s')<br/>from experience"]
        Planning["Planning:<br/>Sample from model"]
        Model --> Planning
        
        Planning --> DynaQ["Dyna-Q:<br/>Uniform sampling"]
        Planning --> TrajSamp["Trajectory Sampling:<br/>On-policy sampling"]
    end
    
    Learning["Direct RL<br/>(Q-Learning)"] --> DynaQ
    DynaQ -->|"Alternate:<br/>1. Real step<br/>2. n planning steps"| Hybrid["Hybrid Learning"]
```

### SARSA(λ) Implementation

Extends SARSA with eligibility traces for multi-step credit assignment:

**Implementation:** [notebooks/chapter_07/chapter-07.ipynb:597-763]()

```python
def sarsa_lambda(env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
                 init_epsilon, min_epsilon, epsilon_decay_ratio, 
                 lambda_param, replacing_traces, n_episodes):
    Q = np.zeros((nS, nA), dtype=np.float64)
    E = np.zeros((nS, nA), dtype=np.float64)
    
    for e in range(n_episodes):
        E.fill(0)  # Reset traces
        state, action = env.reset(), e_greedy_action(...)
        
        while not done:
            next_state, reward, done, _ = env.step(action)
            next_action = e_greedy_action(next_state, Q, epsilon)
            
            td_error = reward + gamma * Q[next_state, next_action] * (not done) - Q[state, action]
            
            if replacing_traces:
                E[state, action] = 1  # Reset trace
            else:
                E[state, action] += 1  # Accumulate trace
            
            Q += alpha * td_error * E  # Update all Q-values
            E *= gamma * lambda_param  # Decay all traces
            
            state, action = next_state, next_action
```

**Trace Types:**
- **Replacing:** `E(s,a) = 1` when (s,a) visited, prevents overweighting loops
- **Accumulating:** `E(s,a) += 1` when (s,a) visited, counts visit frequency

### Dyna-Q: Integrated Planning and Learning

Combines direct RL with model-based planning:

**Implementation:** [notebooks/chapter_07/chapter-07.ipynb:1068-1250]()

```python
def dyna_q(env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
           init_epsilon, min_epsilon, epsilon_decay_ratio, 
           n_planning_updates, n_episodes):
    Q = np.zeros((nS, nA), dtype=np.float64)
    model = {}  # Dictionary storing (s,a) -> (r, s')
    
    for e in range(n_episodes):
        state = env.reset()
        
        while not done:
            # Direct RL step
            action = e_greedy_action(state, Q, epsilon)
            next_state, reward, done, _ = env.step(action)
            
            # Update Q from real experience
            td_target = reward + gamma * np.max(Q[next_state]) * (not done)
            Q[state, action] += alpha * (td_target - Q[state, action])
            
            # Update model
            if state not in model:
                model[state] = {}
            model[state][action] = (reward, next_state)
            
            # Planning: n updates from model
            for _ in range(n_planning_updates):
                s = random.choice(list(model.keys()))
                a = random.choice(list(model[s].keys()))
                r, sp = model[s][a]
                Q[s, a] += alpha * (r + gamma * np.max(Q[sp]) - Q[s, a])
            
            state = next_state
```

**Key Idea:** For each real environment step, perform `n_planning_updates` simulated steps using the learned model, dramatically improving sample efficiency.

**Trajectory Sampling:** An alternative planning strategy that samples state-action pairs on-policy from the current policy, rather than uniformly (Dyna-Q).

**Sources:** [notebooks/chapter_07/chapter-07.ipynb:597-1353](), [README.md:98-107]()

---

## Shared Utility Functions

All chapters 3-7 share common utility functions for evaluation and visualization:

### Core Utilities

**Function** | **Purpose** | **File** | **Lines**
---|---|---|---
`value_iteration` | Compute optimal policy from `P` | chapter_07/chapter-07.ipynb | 65-77
`policy_evaluation` | Iteratively evaluate policy | chapter_05/chapter-05.ipynb | 62-72
`print_policy` | Display policy with action symbols | chapter_03/chapter-03.ipynb | 39-50
`print_state_value_function` | Display V(s) grid | chapter_03/chapter-03.ipynb | 58-68
`print_action_value_function` | Display Q(s,a) table | chapter_03/chapter-03.ipynb | 76-88
`probability_success` | Measure goal-reaching rate | chapter_03/chapter-03.ipynb | 97-107
`mean_return` | Measure average episode return | chapter_03/chapter-03.ipynb | 115-126
`rmse` | Compute root mean squared error | chapter_05/chapter-05.ipynb | 176-177
`moving_average` | Smooth metric curves | chapter_06/chapter-06.ipynb | 210-213
`decay_schedule` | Generate hyperparameter schedules | chapter_05/chapter-05.ipynb | 268-276
`plot_value_function` | Visualize V convergence | chapter_05/chapter-05.ipynb | 186-233

### Decay Schedule Function

Used extensively for learning rate (`alpha`) and exploration (`epsilon`) annealing:

**Implementation:** [notebooks/chapter_05/chapter-05.ipynb:268-276]()

```python
def decay_schedule(init_value, min_value, decay_ratio, max_steps, 
                   log_start=-2, log_base=10):
    decay_steps = int(max_steps * decay_ratio)
    rem_steps = max_steps - decay_steps
    values = np.logspace(log_start, 0, decay_steps, base=log_base, endpoint=True)[::-1]
    values = (values - values.min()) / (values.max() - values.min())
    values = (init_value - min_value) * values + min_value
    values = np.pad(values, (0, rem_steps), 'edge')
    return values
```

**Parameters:**
- `init_value`: Starting value (e.g., α=0.5, ε=1.0)
- `min_value`: Minimum value (e.g., α=0.01, ε=0.01)
- `decay_ratio`: Fraction of episodes for decay (e.g., 0.5 means decay over first half)
- Returns array of length `max_steps` with logarithmic decay followed by constant `min_value`

**Sources:** [notebooks/chapter_03/chapter-03.ipynb:39-126](), [notebooks/chapter_05/chapter-05.ipynb:62-276](), [notebooks/chapter_06/chapter-06.ipynb:210-213](), [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

## Algorithm Taxonomy

### Classification by Learning Type

```mermaid
graph TB
    Classical["Classical RL<br/>(Tabular Methods)"]
    
    Classical --> ModelKnown{Model<br/>Known?}
    
    ModelKnown -->|Yes| Planning["Planning<br/>(Ch 3)"]
    ModelKnown -->|No| Learning["Learning from Experience<br/>(Ch 5-7)"]
    
    Planning --> PI["Policy Iteration<br/>policy_evaluation + policy_improvement"]
    Planning --> VI["Value Iteration<br/>value_iteration()"]
    
    Learning --> Task{Task Type}
    
    Task -->|Prediction| Pred["Chapter 5"]
    Task -->|Control| Ctrl["Chapter 6-7"]
    
    Pred --> MC["Monte Carlo<br/>first-visit, every-visit"]
    Pred --> TD["TD Methods<br/>TD(0), n-step TD, TD(λ)"]
    
    Ctrl --> Policy{Policy<br/>Type}
    
    Policy -->|On-Policy| OnPol["SARSA<br/>SARSA(λ)"]
    Policy -->|Off-Policy| OffPol["Q-Learning<br/>Q(λ)<br/>Double Q-Learning"]
    
    Ctrl --> ModelLearned["Model-Based<br/>(Ch 7)"]
    ModelLearned --> DynaQ["Dyna-Q<br/>Trajectory Sampling"]
```

### Hyperparameters Across Algorithms

**Common Parameters:**

| Parameter | Symbol | Typical Range | Purpose |
|-----------|--------|---------------|---------|
| **Discount Factor** | `gamma` | 0.9-0.99 | Weight future rewards |
| **Learning Rate** | `alpha` | 0.01-0.5 (decaying) | Step size for updates |
| **Exploration Rate** | `epsilon` | 0.01-1.0 (decaying) | Probability of random action |
| **Trace Decay** | `lambda_param` | 0.0-1.0 | Eligibility trace decay rate |
| **Convergence Threshold** | `theta` | 1e-10 | Planning convergence criteria |
| **Planning Steps** | `n_planning_updates` | 5-50 | Dyna-Q planning iterations per real step |

**Typical Decay Schedules:**
- `alpha`: `init_alpha=0.5`, `min_alpha=0.01`, `decay_ratio=0.5`
- `epsilon`: `init_epsilon=1.0`, `min_epsilon=0.01`, `decay_ratio=0.5`

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:302-312](), [notebooks/chapter_07/chapter-07.ipynb:450-460]()

---

## Evaluation Workflow

### Standard Evaluation Pattern

All control algorithms follow this training and evaluation pattern:

```mermaid
graph LR
    Train["Training Loop<br/>(n_episodes)"]
    TrackPI["Track Policy<br/>pi_track[]"]
    TrackV["Track Values<br/>V_track[]"]
    
    Train --> TrackPI
    Train --> TrackV
    
    TrackPI --> Metrics["get_metrics_from_tracks()"]
    TrackV --> RMSE["rmse(V_track[-1], V_true)"]
    
    Metrics --> Success["success_rate_ma"]
    Metrics --> Return["mean_return_ma"]
    Metrics --> Regret["mean_regret_ma"]
    
    Success --> Plot["Plot Learning Curves"]
    Return --> Plot
    Regret --> Plot
    RMSE --> Plot
```

**Key Evaluation Functions:**

1. **`get_policy_metrics(env, gamma, pi, goal_state, optimal_Q, n_episodes, max_steps)`**
   - Rolls out policy for `n_episodes`
   - Returns: success rate, mean return, mean regret
   - Implementation: [notebooks/chapter_06/chapter-06.ipynb:143-166]()

2. **`get_metrics_from_tracks(env, gamma, goal_state, optimal_Q, pi_track, coverage)`**
   - Evaluates subset of policies from `pi_track` (for efficiency)
   - Applies moving average smoothing
   - Returns time series of metrics
   - Implementation: [notebooks/chapter_06/chapter-06.ipynb:174-192]()

3. **`rmse(x, y, dp)`**
   - Compares estimated values to true values
   - Lower RMSE = better approximation
   - Implementation: [notebooks/chapter_06/chapter-06.ipynb:200-201]()

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:143-213](), [notebooks/chapter_07/chapter-07.ipynb:175-193]()

---

## Key Insights from Classical RL

### Fundamental Tradeoffs

1. **Planning vs Learning**
   - Planning requires model knowledge but is sample-efficient
   - Learning is model-free but requires many environment interactions
   - Dyna-Q bridges these by learning a model and using it for planning

2. **Bias-Variance in Prediction**
   - Monte Carlo: unbiased but high variance (complete returns)
   - TD(0): biased initially but low variance (bootstrapping)
   - TD(λ): interpolates between MC (λ=1) and TD(0) (λ=0)

3. **On-Policy vs Off-Policy**
   - On-policy (SARSA): safer, learns about policy being executed
   - Off-policy (Q-Learning): more aggressive, learns optimal policy directly
   - Off-policy enables experience replay and learning from demonstrations

4. **Exploration Strategies**
   - ε-greedy: simple but suboptimal
   - Decay schedules: balance exploration early, exploitation late
   - Optimistic initialization: natural exploration through optimism

### Limitations of Tabular Methods

These chapters assume:
- **Discrete state/action spaces**: Can enumerate all states
- **Moderate size**: Tables fit in memory (e.g., FrozenLake has only 16 states)
- **Full observability**: Agent knows exact state

For large/continuous spaces, see [Deep Reinforcement Learning](#4) which uses neural networks for function approximation.

**Sources:** README.md, All chapter notebooks (conceptual analysis)

---

## Summary Table: Algorithm Coverage by Chapter

| Chapter | Algorithms | Key Concepts | Environment Interaction |
|---------|-----------|--------------|------------------------|
| **2** | None (definitions only) | MDPs, `P` dictionary, states, actions, rewards, transitions | N/A |
| **3** | `policy_evaluation`, `policy_improvement`, Policy Iteration, `value_iteration` | Planning, Bellman equations, convergence | No interaction (uses `P`) |
| **4** | `epsilon_greedy`, `optimistic_initialization`, UCB, Bayesian | Exploration-exploitation, regret, bandit problems | Bandits (single state) |
| **5** | Monte Carlo, `td_0`, `n_step_td`, `td_lambda` | Prediction, bootstrapping, eligibility traces | Multi-state MDPs |
| **6** | `mc_control`, `sarsa`, `q_learning`, `double_q_learning` | Control, on/off-policy, greedy policy improvement | Multi-state MDPs |
| **7** | `sarsa_lambda`, `q_lambda`, `dyna_q`, Trajectory Sampling | Eligibility traces in control, model-based RL, planning | Multi-state MDPs with model learning |

**Sources:** [README.md:48-107]()

---

# Page: MDP Foundations (Chapter 2)

# MDP Foundations (Chapter 2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)

</details>



## Purpose and Scope

This page documents the Markov Decision Process (MDP) implementations provided in Chapter 2, which establish the mathematical foundations for reinforcement learning. The chapter introduces a series of progressively complex environments that illustrate core MDP concepts including state transitions, stochastic dynamics, rewards, and terminal states.

These environments serve as educational testbeds for understanding RL fundamentals before applying learning algorithms. For implementations of planning algorithms that operate on these MDPs with full knowledge of dynamics, see [Planning Methods (Chapter 3)](#3.2). For exploration strategies on bandit problems, see [Exploration Strategies (Chapter 4)](#3.3).

**Sources:** [README.md:48-58](), [notebooks/chapter_02/chapter-02.ipynb:1-11]()

---

## MDP Representation Format

All MDPs in this chapter use a standardized Python dictionary representation denoted as `P`, which encodes the complete transition dynamics. The structure follows the OpenAI Gym convention:

```
P[state][action] = [(probability, next_state, reward, done), ...]
```

Where:
- **state**: Integer identifier for the current state
- **action**: Integer identifier for the action taken
- **probability**: Float representing the transition probability (0.0 to 1.0)
- **next_state**: Integer identifier for the resulting state
- **reward**: Float representing the immediate reward
- **done**: Boolean indicating if the state is terminal

Each state-action pair maps to a list of possible outcomes, enabling stochastic environment dynamics where multiple next states are possible with different probabilities.

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:31-56](), [notebooks/chapter_02/chapter-02.ipynb:78-103]()

---

## Environment Taxonomy

```mermaid
graph TD
    Envs["Chapter 2 MDPs"]
    
    Envs --> Bandits["Bandit Problems<br/>1 non-terminal state"]
    Envs --> Walks["Walk Environments<br/>Multiple states"]
    Envs --> Grids["Gridworld Environments<br/>Spatial layout"]
    
    Bandits --> BW["BanditWalk<br/>Deterministic"]
    Bandits --> BSW["BanditSlipperyWalk<br/>80% success rate"]
    
    Walks --> WT["WalkThree<br/>Deterministic<br/>3 non-terminal states"]
    Walks --> SWT["SlipperyWalkThree<br/>50% intended direction"]
    Walks --> RW["RandomWalk<br/>50/50 movement<br/>5 non-terminal states"]
    
    Grids --> RNG["RussellNorvigGridworld<br/>3x4 grid<br/>80% success<br/>Step penalty"]
    Grids --> FL["FrozenLake<br/>4x4 grid<br/>33% success<br/>Holes"]
    Grids --> FL8["FrozenLake8x8<br/>8x8 grid<br/>33% success"]
    
    style BW fill:#f9f9f9
    style BSW fill:#f9f9f9
    style WT fill:#f9f9f9
    style SWT fill:#f9f9f9
    style RW fill:#f9f9f9
    style RNG fill:#f9f9f9
    style FL fill:#f9f9f9
    style FL8 fill:#f9f9f9
```

**Sources:** [README.md:51-58](), [notebooks/chapter_02/chapter-02.ipynb:31-700]()

---

## Bandit Environments

### BanditWalk (Deterministic)

The simplest MDP with one non-terminal state and two terminal states arranged as `T-1-T`. The agent starts in state 1 and selects between two actions: left (0) or right (1). Moving right yields a reward of 1.0, while moving left yields 0.0. Both actions immediately terminate the episode.

**State Space:** 3 states (0: left terminal, 1: start, 2: right terminal)  
**Action Space:** 2 actions (0: left, 1: right)  
**Dynamics:** 100% deterministic  
**Reward Structure:** 1.0 for reaching state 2, 0.0 otherwise

```mermaid
stateDiagram-v2
    direction LR
    [*] --> State1
    State1 --> Terminal0: "action 0<br/>p=1.0, r=0.0"
    State1 --> Terminal2: "action 1<br/>p=1.0, r=1.0"
    Terminal0 --> [*]
    Terminal2 --> [*]
```

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:31-56]()

---

### BanditSlipperyWalk (Stochastic)

Extends BanditWalk by introducing stochasticity. Actions succeed 80% of the time but have a 20% chance of moving in the opposite direction, introducing uncertainty into decision-making.

**State Space:** 3 states (0: left terminal, 1: start, 2: right terminal)  
**Action Space:** 2 actions (0: left, 1: right)  
**Dynamics:** 80% intended direction, 20% opposite  
**Reward Structure:** 1.0 for reaching state 2, 0.0 otherwise

The `P` dictionary structure for state 1:
```
1: {
    0: [(0.8, 0, 0.0, True), (0.2, 2, 1.0, True)],  # Left action
    1: [(0.8, 2, 1.0, True), (0.2, 0, 0.0, True)]   # Right action
}
```

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:78-103]()

---

## Walk Environments

### WalkThree (Deterministic)

A deterministic 5-state walk: `T-1-2-3-T`. The agent starts in state 2 (middle) and must navigate to the rightmost state (4) to receive a reward. This environment introduces sequential decision-making where multiple actions are required to reach the goal.

**State Space:** 5 states (0, 4: terminals; 1, 2, 3: non-terminals)  
**Action Space:** 2 actions (0: left, 1: right)  
**Dynamics:** 100% deterministic  
**Reward Structure:** 1.0 for reaching state 4, 0.0 otherwise

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:128-161]()

---

### SlipperyWalkThree (Highly Stochastic)

The stochastic variant of WalkThree with three-way transition probabilities: 50% chance of moving in the intended direction, 33.33% chance of staying in place, and 16.67% chance of moving backward.

**State Space:** 5 states (0, 4: terminals; 1, 2, 3: non-terminals)  
**Action Space:** 2 actions (0: left, 1: right)  
**Dynamics:** 50% intended, 33.33% stay, 16.67% backward  
**Reward Structure:** 1.0 for reaching state 4, 0.0 otherwise

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:199-250]()

---

### RandomWalk

A 7-state walk (`T-1-2-3-4-5-T`) where each action has exactly 50% chance of moving left or right, regardless of the chosen action. This creates a pure random walk where the agent has no control over direction, useful for studying prediction without control.

**State Space:** 7 states (0, 6: terminals; 1, 2, 3, 4, 5: non-terminals)  
**Action Space:** 2 actions (functionally equivalent due to 50/50 dynamics)  
**Dynamics:** 50% left, 50% right (action-independent)  
**Reward Structure:** 1.0 for reaching state 6, 0.0 otherwise  
**Initial State:** State 3 (center)

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:280-321]()

---

## Gridworld Environments

### RussellNorvigGridworld

Implements the classic gridworld from Russell and Norvig's "Artificial Intelligence: A Modern Approach" (AIMA). This 3×4 grid environment introduces spatial navigation, a step penalty to encourage efficiency, and both positive and negative terminal states.

**Grid Layout:**
```
 0   1   2   3 (+1 terminal)
 4  [5]  6   7 (-1 terminal)
 8   9  10  11
```

**State Space:** 12 states (states 3, 7: terminals; state 5: wall)  
**Action Space:** 4 actions (0: left, 1: down, 2: right, 3: up)  
**Dynamics:** 80% intended direction, 10% each perpendicular direction  
**Reward Structure:**  
- +0.96 (net +1 after -0.04 step) for state 3  
- -1.04 (net -1 after -0.04 step) for state 7  
- -0.04 per time step (living penalty)  
**Initial State:** State 0 (top-left corner)

The stochastic dynamics model that when attempting to move right:
```
2: [(0.1, 4, -0.04, False),  # Slip left
    (0.8, 3, 0.96, True),    # Intended right (terminal)
    (0.1, 2, -0.04, False)]  # Slip up (into wall, stay)
```

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:407-535]()

---

### FrozenLake

A 4×4 gridworld where the agent navigates across frozen lake tiles while avoiding holes. Success requires reaching the goal in the bottom-right corner. The highly stochastic dynamics (33.33% intended direction, 66.67% split between perpendiculars) make this environment particularly challenging.

**Grid Layout:**
```
S  F  F  F
F  H  F  H
F  F  F  H
H  F  F  G
```
(S: start, F: frozen, H: hole, G: goal)

**State Space:** 16 states  
- States 5, 7, 11, 12: hole terminals (no penalty, episode ends)  
- State 15: goal terminal (reward of 1.0)  
**Action Space:** 4 actions (0: left, 1: down, 2: right, 3: up)  
**Dynamics:** 33.33% intended direction, 33.33% each perpendicular  
**Reward Structure:** 1.0 for state 15, 0.0 otherwise  
**Initial State:** State 0 (top-left)

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:702-825]()

---

### FrozenLake8x8

An 8×8 extended version of FrozenLake with increased complexity. The larger state space and additional holes make navigation more challenging and episodes longer.

**State Space:** 64 states  
**Action Space:** 4 actions (0: left, 1: down, 2: right, 3: up)  
**Dynamics:** 33.33% intended direction, 33.33% each perpendicular  
**Reward Structure:** 1.0 for goal state (bottom-right), 0.0 otherwise  
**Initial State:** State 0 (top-left)

**Sources:** [README.md:58]()

---

## MDP Component Relationships

```mermaid
graph TB
    subgraph "MDP Definition"
        P["P Dictionary<br/>State-Action-Transition Map"]
        States["State Space<br/>Integer IDs"]
        Actions["Action Space<br/>Integer IDs"]
        Dynamics["Transition Dynamics<br/>(probability, next_state, reward, done)"]
    end
    
    subgraph "Environment Categories"
        Bandit["Bandit Environments<br/>BanditWalk<br/>BanditSlipperyWalk"]
        Walk["Walk Environments<br/>WalkThree<br/>SlipperyWalkThree<br/>RandomWalk"]
        Grid["Gridworld Environments<br/>RussellNorvigGridworld<br/>FrozenLake<br/>FrozenLake8x8"]
    end
    
    subgraph "Gym Integration"
        GymEnv["gym.make('env-name')"]
        EnvP["env.env.P"]
        Reset["env.reset()"]
        Step["env.step(action)"]
    end
    
    P --> States
    P --> Actions
    P --> Dynamics
    
    Bandit --> P
    Walk --> P
    Grid --> P
    
    GymEnv --> EnvP
    EnvP --> P
    Reset --> States
    Step --> Dynamics
    
    style P fill:#f9f9f9
    style GymEnv fill:#f9f9f9
```

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:31-825](), [notebooks/chapter_03/chapter-03.ipynb:151-164]()

---

## Environment Complexity Progression

The environments in Chapter 2 are pedagogically ordered to introduce concepts incrementally:

| Environment | States | Actions | Stochasticity | Spatial | Step Penalty | Key Concept |
|-------------|--------|---------|---------------|---------|--------------|-------------|
| BanditWalk | 3 | 2 | None | No | No | Basic MDP structure |
| BanditSlipperyWalk | 3 | 2 | 80/20 | No | No | Stochastic transitions |
| WalkThree | 5 | 2 | None | Linear | No | Sequential decisions |
| SlipperyWalkThree | 5 | 2 | 50/33/17 | Linear | No | Multi-outcome actions |
| RandomWalk | 7 | 2 | 50/50 | Linear | No | Action-independent dynamics |
| RussellNorvigGridworld | 12 | 4 | 80/10/10 | 2D Grid | -0.04 | Living penalty, mixed terminals |
| FrozenLake | 16 | 4 | 33/33/33 | 2D Grid | No | High stochasticity, holes |
| FrozenLake8x8 | 64 | 4 | 33/33/33 | 2D Grid | No | Scaled complexity |

**Sources:** [README.md:51-58](), [notebooks/chapter_02/chapter-02.ipynb:31-825]()

---

## Gym Environment Integration

While the notebook demonstrates manual MDP definitions, these environments are also available as OpenAI Gym environments through custom packages installed in the Docker container:

- **gym-walk**: Provides BanditWalk, BanditSlipperyWalk, WalkThree, SlipperyWalkThree, RandomWalk, SlipperyWalkFive
- **gym-aima**: Provides RussellNorvigGridworld
- **gym** (core): Provides FrozenLake-v0 and FrozenLake8x8-v0

**Example Usage:**
```python
import gym
import gym_walk

env = gym.make('SlipperyWalkFive-v0')
P = env.env.P  # Access the transition dynamics
state = env.reset()
next_state, reward, done, info = env.step(action)
```

**Sources:** [docker/Dockerfile:238-245](), [notebooks/chapter_02/chapter-02.ipynb:53-55](), [notebooks/chapter_03/chapter-03.ipynb:18-20]()

---

## Connection to Planning Algorithms

The MDP representations defined in this chapter are consumed by planning algorithms in Chapter 3. The `P` dictionary provides complete knowledge of environment dynamics, enabling:

- **Policy Evaluation:** Computing state-value functions under a fixed policy using `policy_evaluation(pi, P, gamma, theta)`
- **Policy Improvement:** Deriving improved policies from value functions using `policy_improvement(V, P, gamma)`
- **Policy Iteration:** Alternating evaluation and improvement until convergence
- **Value Iteration:** Direct computation of optimal value functions

These algorithms assume full access to the `P` dictionary, distinguishing model-based planning from model-free learning methods introduced in later chapters.

**Sources:** [notebooks/chapter_03/chapter-03.ipynb:170-396]()

---

## Key Design Patterns

### Deterministic vs Stochastic Encoding

**Deterministic environments** use single-element transition lists:
```python
1: {
    0: [(1.0, 0, 0.0, True)],  # 100% probability
    1: [(1.0, 2, 0.0, False)]
}
```

**Stochastic environments** use multi-element lists with probabilities summing to 1.0:
```python
1: {
    0: [(0.8, 0, 0.0, True), (0.2, 2, 1.0, True)],  # 80% + 20% = 100%
    1: [(0.8, 2, 1.0, True), (0.2, 0, 0.0, True)]
}
```

### Terminal State Handling

Terminal states have all actions leading to themselves with zero reward and `done=True`:
```python
3: {
    0: [(1.0, 3, 0, True)],
    1: [(1.0, 3, 0, True)],
    2: [(1.0, 3, 0, True)],
    3: [(1.0, 3, 0, True)]
}
```

This ensures consistent handling regardless of actions taken after reaching a terminal state.

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:38-535]()

---

## Utility Functions for MDP Analysis

Chapter 3 introduces utility functions that operate on the MDP representation for evaluation and visualization:

- `print_policy(pi, P, action_symbols, n_cols)`: Displays policy as grid with action symbols
- `print_state_value_function(V, P, n_cols, prec)`: Displays state values as grid
- `probability_success(env, pi, goal_state, n_episodes)`: Empirically evaluates policy success rate
- `mean_return(env, pi, n_episodes)`: Computes average undiscounted return

These functions bridge the abstract MDP representation with human-readable output for educational purposes.

**Sources:** [notebooks/chapter_03/chapter-03.ipynb:39-126]()

---

# Page: Planning Methods (Chapter 3)

# Planning Methods (Chapter 3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)
- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)

</details>



## Purpose and Scope

This document covers **planning methods** for solving Markov Decision Processes (MDPs) when the environment dynamics are fully known. Planning methods leverage complete knowledge of the transition function `P` and reward structure to compute optimal policies without requiring interaction with the environment. The primary algorithms covered are **Policy Evaluation**, **Policy Improvement**, **Policy Iteration**, and **Value Iteration**.

For foundational MDP concepts and environment implementations, see [MDP Foundations (Chapter 2)](#3.1). For learning-based methods that discover policies through experience rather than planning, see [Prediction Methods (Chapter 5)](#3.4) and [Control Methods (Chapter 6)](#3.5).

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:1-31]()

---

## Algorithm Overview

Planning methods operate on the Bellman equations to find optimal value functions and policies. These methods assume access to the complete MDP specification: `P[s][a] = [(prob, next_state, reward, done), ...]`.

```mermaid
graph TB
    subgraph "Planning Framework"
        MDP["Known MDP<br/>(P, R, γ)"]
        
        MDP -->|input| PE["Policy Evaluation<br/>policy_evaluation()"]
        PE -->|V(s)| PI_func["Policy Improvement<br/>policy_improvement()"]
        PI_func -->|π'(s)| Decision{Policy<br/>Stable?}
        
        Decision -->|No| PE
        Decision -->|Yes| OptimalPi["π*(s)"]
        
        MDP -->|alternative| VI["Value Iteration<br/>value_iteration()"]
        VI -->|direct| OptimalPi
    end
    
    subgraph "Outputs"
        OptimalPi --> VFunc["V*(s)<br/>State-Value Function"]
        OptimalPi --> Policy["π*(s)<br/>Optimal Policy"]
    end
```

**Key Distinction**:
- **Policy Iteration**: Alternates between complete policy evaluation and policy improvement
- **Value Iteration**: Performs a single sweep combining both steps

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:337-395](), [notebooks/chapter_06/chapter-06.ipynb:64-76]()

---

## Policy Evaluation

Policy Evaluation computes the state-value function `V^π(s)` for a given policy `π` using iterative application of the Bellman expectation equation:

```
V(s) = Σ_a π(a|s) Σ_{s',r} p(s',r|s,a) [r + γ V(s')]
```

### Implementation

The `policy_evaluation` function implements iterative policy evaluation with convergence threshold `theta`:

[notebooks/chapter_03/chapter-03.ipynb:179-189]()

```mermaid
graph LR
    subgraph "policy_evaluation Algorithm"
        Init["Initialize:<br/>prev_V = zeros(|S|)"]
        Loop["For each state s:<br/>V[s] = Σ prob*(r + γ*prev_V[s'])"]
        Check{"|prev_V - V|<br/>< theta?"}
        Update["prev_V = V.copy()"]
        Return["Return V"]
        
        Init --> Loop
        Loop --> Check
        Check -->|No| Update
        Update --> Loop
        Check -->|Yes| Return
    end
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pi` | function | required | Policy function mapping states to actions |
| `P` | dict | required | Transition dynamics `P[s][a] = [(prob, s', r, done)]` |
| `gamma` | float | 1.0 | Discount factor γ ∈ [0,1] |
| `theta` | float | 1e-10 | Convergence threshold for maximum value change |

### Usage Example

From the SlipperyWalkFive environment demonstration:

```python
# Define a policy (all actions go LEFT)
LEFT = 0
pi = lambda s: LEFT

# Evaluate the policy
V = policy_evaluation(pi, P)
# Result: V = [0.0, 0.00275, 0.01099, 0.03571, 0.10989, 0.33242, 0.0]
```

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:179-209]()

---

## Policy Improvement

Policy Improvement constructs a greedy policy with respect to a value function by computing action-values `Q(s,a)` and selecting the best action for each state:

```
π'(s) = argmax_a Q(s,a) = argmax_a Σ_{s',r} p(s',r|s,a) [r + γ V(s')]
```

### Implementation

The `policy_improvement` function computes the Q-table and extracts the greedy policy:

[notebooks/chapter_03/chapter-03.ipynb:224-231]()

```mermaid
graph TB
    subgraph "policy_improvement Algorithm"
        Input["Input: V(s), P"]
        ComputeQ["Compute Q-values:<br/>Q[s][a] = Σ prob*(r + γ*V[s'])"]
        Extract["Extract policy:<br/>π'(s) = argmax_a Q[s][a]"]
        Output["Output: π'(s)"]
        
        Input --> ComputeQ
        ComputeQ --> Extract
        Extract --> Output
    end
```

### Policy Improvement Theorem

The Policy Improvement Theorem guarantees that the greedy policy `π'` with respect to `V^π` is at least as good as `π`:

- If `π' = π`, then `π` is optimal
- Otherwise, `V^π' >= V^π` for all states

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:215-275]()

---

## Policy Iteration

Policy Iteration combines Policy Evaluation and Policy Improvement in an iterative loop until the policy stabilizes. This is guaranteed to converge to the optimal policy `π*` for finite MDPs.

### Algorithm Flow

```mermaid
graph TB
    Start["Initialize:<br/>π = random policy"]
    Eval["Policy Evaluation:<br/>V^π = policy_evaluation(π, P)"]
    Improve["Policy Improvement:<br/>π' = policy_improvement(V^π, P)"]
    Check{π' == π?}
    Return["Return V*, π*"]
    
    Start --> Eval
    Eval --> Improve
    Improve --> Check
    Check -->|No| Eval
    Check -->|Yes| Return
```

### Implementation

The `policy_iteration` function orchestrates the complete algorithm:

[notebooks/chapter_03/chapter-03.ipynb:346-355]()

```python
def policy_iteration(P, gamma=1.0, theta=1e-10):
    # Initialize with random policy
    random_actions = np.random.choice(tuple(P[0].keys()), len(P))
    pi = lambda s: {s:a for s, a in enumerate(random_actions)}[s]
    
    while True:
        old_pi = {s:pi(s) for s in range(len(P))}
        V = policy_evaluation(pi, P, gamma, theta)
        pi = policy_improvement(V, P, gamma)
        if old_pi == {s:pi(s) for s in range(len(P))}:
            break
    return V, pi
```

### Convergence Properties

| Property | Value |
|----------|-------|
| Convergence guarantee | Yes (finite MDPs) |
| Number of iterations | Typically small (polynomial in \|S\|) |
| Cost per iteration | O(\|S\|² \|A\|) |
| Total complexity | O(k \|S\|² \|A\|) where k = number of iterations |

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:337-395]()

---

## Value Iteration

Value Iteration combines policy evaluation and improvement into a single update step, avoiding the need for explicit policy representation during iteration. It directly computes the optimal value function by iteratively applying the Bellman optimality equation:

```
V(s) = max_a Σ_{s',r} p(s',r|s,a) [r + γ V(s')]
```

### Implementation

The `value_iteration` function is defined in later chapters as a utility:

[notebooks/chapter_06/chapter-06.ipynb:64-76]()

```python
def value_iteration(P, gamma=1.0, theta=1e-10):
    V = np.zeros(len(P), dtype=np.float64)
    while True:
        Q = np.zeros((len(P), len(P[0])), dtype=np.float64)
        for s in range(len(P)):
            for a in range(len(P[s])):
                for prob, next_state, reward, done in P[s][a]:
                    Q[s][a] += prob * (reward + gamma * V[next_state] * (not done))
        if np.max(np.abs(V - np.max(Q, axis=1))) < theta:
            break
        V = np.max(Q, axis=1)  # Bellman optimality backup
    pi = lambda s: {s:a for s, a in enumerate(np.argmax(Q, axis=1))}[s]
    return Q, V, pi
```

### Algorithm Flow

```mermaid
graph TB
    subgraph "value_iteration vs policy_iteration"
        VI_Init["Value Iteration:<br/>V = zeros(|S|)"]
        VI_Update["For each s:<br/>V[s] = max_a Σ prob*(r + γ*V[s'])"]
        VI_Check{"|ΔV| < θ?"}
        VI_Policy["Extract π*:<br/>π(s) = argmax_a Q[s][a]"]
        VI_Return["Return V*, π*"]
        
        VI_Init --> VI_Update
        VI_Update --> VI_Check
        VI_Check -->|No| VI_Update
        VI_Check -->|Yes| VI_Policy
        VI_Policy --> VI_Return
    end
```

### Policy Iteration vs Value Iteration

| Aspect | Policy Iteration | Value Iteration |
|--------|------------------|-----------------|
| Updates | Separate eval + improvement | Combined single sweep |
| Policy representation | Explicit throughout | Only at end |
| Convergence speed | Fewer iterations | More iterations |
| Per-iteration cost | Higher (full evaluation) | Lower (single sweep) |
| Best for | Small action spaces | Large action spaces |

**Sources**: [notebooks/chapter_06/chapter-06.ipynb:64-76](), [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

## Utility Functions

Chapter 3 defines several utility functions for visualization and evaluation of policies:

### Visualization Functions

```mermaid
graph LR
    subgraph "Output Functions"
        Policy["Policy π(s)"]
        StateValue["State-Value V(s)"]
        ActionValue["Action-Value Q(s,a)"]
        
        Policy --> PrintPolicy["print_policy()<br/>[39-50]"]
        StateValue --> PrintSVF["print_state_value_function()<br/>[58-68]"]
        ActionValue --> PrintAVF["print_action_value_function()<br/>[76-88]"]
    end
```

| Function | Purpose | Parameters |
|----------|---------|------------|
| `print_policy` | Display policy as grid with action symbols | `pi, P, action_symbols, n_cols` |
| `print_state_value_function` | Display state values in grid format | `V, P, n_cols, prec` |
| `print_action_value_function` | Display Q-values in table format | `Q, optimal_Q, action_symbols, prec` |

### Evaluation Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `probability_success` | Estimate success rate via rollouts | Float ∈ [0,1] |
| `mean_return` | Estimate average undiscounted return | Float |

[notebooks/chapter_03/chapter-03.ipynb:39-126]()

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:34-126]()

---

## Example Environments

Chapter 3 demonstrates planning methods on two primary environments:

### SlipperyWalkFive-v0

A simple 1D gridworld with 7 states (including terminal states):

```
States: [Terminal] [1] [2] [3] [4] [5] [Terminal]
Actions: LEFT, RIGHT
Goal: Reach rightmost terminal state
```

Example policy iteration results:
- Initial (all LEFT): 7% success rate, 0.07 average return
- Optimal (all RIGHT): 93% success rate, 0.93 average return

[notebooks/chapter_03/chapter-03.ipynb:151-164]()

### FrozenLake-v0

A 4×4 gridworld with holes (terminal failure states):

```
S F F F    S = Start
F H F H    F = Frozen (safe)
F F F H    H = Hole (terminal)
H F F G    G = Goal (terminal)
```

Actions: LEFT, DOWN, RIGHT, UP

The stochastic transition dynamics (33% slip probability) make this environment challenging for planning algorithms.

[notebooks/chapter_03/chapter-03.ipynb:420-438]()

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:134-438]()

---

## Implementation Details

### MDP Representation

All planning algorithms operate on the MDP transition dynamics represented as nested dictionaries:

```python
P[state][action] = [
    (probability, next_state, reward, done),
    ...
]
```

This structure encodes:
- State space: `len(P)` states
- Action space: `len(P[s])` actions per state
- Dynamics: probability distributions over transitions

### Lambda Functions for Policies

Policies are represented as lambda functions mapping states to actions:

```python
pi = lambda s: {s:a for s, a in enumerate(action_array)}[s]
```

This functional representation allows policies to be passed as arguments and easily evaluated.

### Convergence Criteria

All iterative algorithms use the infinity norm (maximum absolute difference) for convergence:

```python
if np.max(np.abs(prev_V - V)) < theta:
    break
```

Default threshold: `theta = 1e-10`

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:179-355]()

---

## Algorithm Comparison Table

| Algorithm | Input | Output | Iterations | Per-Iteration Cost | Use Case |
|-----------|-------|--------|------------|-------------------|----------|
| `policy_evaluation` | π, P | V^π | O(\|S\|) | O(\|S\|² \|A\|) | Evaluate fixed policy |
| `policy_improvement` | V, P | π' | 1 | O(\|S\|² \|A\|) | Improve given value function |
| `policy_iteration` | P | V*, π* | O(k) small | O(k \|S\|² \|A\|) | Optimal when actions few |
| `value_iteration` | P | V*, π* | O(k) larger | O(k \|S\| \|A\|) | Optimal when actions many |

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:1-438](), [notebooks/chapter_06/chapter-06.ipynb:64-76]()

---

## Code Organization

```mermaid
graph TB
    subgraph "Chapter 3 Notebook Structure"
        Imports["Imports & Setup<br/>[1-31]"]
        Utils["Utility Functions<br/>[34-126]"]
        SW5["SlipperyWalkFive Demo<br/>[134-209]"]
        PolEval["Policy Evaluation<br/>[171-209]"]
        PolImp["Policy Improvement<br/>[215-275]"]
        PolIter["Policy Iteration<br/>[337-395]"]
        FL["FrozenLake Demo<br/>[400-438]"]
        
        Imports --> Utils
        Utils --> SW5
        SW5 --> PolEval
        PolEval --> PolImp
        PolImp --> PolIter
        PolIter --> FL
    end
    
    subgraph "Related Utilities (Other Chapters)"
        Ch6["value_iteration<br/>chapter-06.ipynb:64-76"]
        Ch7["value_iteration<br/>chapter-07.ipynb:65-77"]
    end
    
    PolIter -.->|used in| Ch6
    PolIter -.->|used in| Ch7
```

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:1-438](), [notebooks/chapter_06/chapter-06.ipynb:64-76](), [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

# Page: Exploration Strategies (Chapter 4)

# Exploration Strategies (Chapter 4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)

</details>



## Purpose and Scope

This page documents the exploration strategies implemented in Chapter 4, which addresses the fundamental exploration-exploitation trade-off in reinforcement learning. The chapter uses multi-armed bandit problems as a simplified setting to study how agents can balance gathering new information (exploration) with using known information (exploitation). 

These strategies form the foundation for exploration in more complex RL algorithms. For policy evaluation and control methods that use these strategies, see [3.4](#3.4) and [3.5](#3.5). For exploration strategies adapted to deep RL, see [4.1.4](#4.1.4).

**Sources:** [README.md:67-79](), [notebooks/chapter_04/chapter-04.ipynb:1-11]()

---

## The Multi-Armed Bandit Problem

The multi-armed bandit problem provides a simplified reinforcement learning environment where:

- **Single State:** The agent always remains in the same state
- **Multiple Actions:** Each action represents pulling an arm of a bandit machine
- **Stochastic Rewards:** Each action has an unknown probability distribution over rewards
- **Goal:** Maximize cumulative reward over a sequence of action selections
- **No Dynamics:** Actions don't change the state, simplifying the problem to pure action-value estimation

This simplified setting isolates the exploration-exploitation dilemma from other RL complexities like credit assignment and state transitions.

```mermaid
graph TB
    Agent["Agent"]
    Bandit["Multi-Armed Bandit<br/>BanditTwoArmedUniform-v0"]
    
    Agent -->|"select action a"| Bandit
    Bandit -->|"reward r ~ p(r|a)"| Agent
    
    subgraph "Action Space"
        A0["Action 0<br/>p=0.416, r=1"]
        A1["Action 1<br/>p=0.554, r=1"]
    end
    
    subgraph "Agent State"
        Q["Q values: [q0, q1]"]
        N["Visit counts: [n0, n1]"]
    end
    
    Bandit -.->|"determines"| A0
    Bandit -.->|"determines"| A1
    Agent -.->|"maintains"| Q
    Agent -.->|"maintains"| N
```

The notebook uses environments from the `gym-bandits` package, particularly `BanditTwoArmedUniform-v0`, which creates bandit problems with specific reward probability distributions seeded for reproducibility.

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:289-348](), [README.md:70-79]()

---

## Action-Value Estimation

All strategies in this chapter maintain estimates of action values using an incremental update rule. Each strategy tracks:

| Variable | Type | Purpose |
|----------|------|---------|
| `Q` | `np.array(n_actions)` | Current estimate of action values |
| `N` | `np.array(n_actions)` | Number of times each action has been selected |
| `Qe` | `np.array(n_episodes, n_actions)` | History of Q estimates over episodes |
| `returns` | `np.array(n_episodes)` | Reward obtained in each episode |
| `actions` | `np.array(n_episodes)` | Action selected in each episode |

The incremental update formula used across all strategies is:

```
Q[action] = Q[action] + (reward - Q[action]) / N[action]
```

This is equivalent to computing the sample mean of observed rewards but is computationally efficient and requires constant memory. The formula can be understood as:
- **Current estimate** + **learning rate** × **prediction error**
- Where learning rate = 1/N[action] decreases as more samples are collected

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:72-92](), [notebooks/chapter_04/chapter-04.ipynb:137-160]()

---

## Baseline Strategies

### Pure Exploitation (Greedy)

The `pure_exploitation` function implements a greedy strategy that always selects the action with the highest current value estimate.

```mermaid
graph LR
    Start["Episode Start"]
    SelectAction["action = argmax(Q)"]
    TakeAction["env.step(action)"]
    UpdateQ["Q[action] += (reward - Q[action])/N[action]"]
    IncrementN["N[action] += 1"]
    
    Start --> SelectAction
    SelectAction --> TakeAction
    TakeAction --> UpdateQ
    UpdateQ --> IncrementN
```

**Implementation:** [notebooks/chapter_04/chapter-04.ipynb:72-92]()

**Characteristics:**
- Always exploits current knowledge
- Never explores suboptimal-looking actions
- Can get stuck on locally optimal actions
- Fast initial learning if first action tried is good
- Poor long-term performance when initial estimates are inaccurate

### Pure Exploration (Random)

The `pure_exploration` function implements a random strategy that uniformly samples actions regardless of their estimated values.

**Implementation:** [notebooks/chapter_04/chapter-04.ipynb:101-121]()

**Action Selection:**
```python
action = np.random.randint(len(Q))
```

**Characteristics:**
- Always explores all actions equally
- Never exploits learned knowledge
- Guarantees all actions are tried infinitely often
- Slow convergence to optimal behavior
- Provides baseline for comparison with balanced strategies

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:64-122]()

---

## Simple Strategies

### Epsilon-Greedy

The `epsilon_greedy` function balances exploration and exploitation using a probability threshold `epsilon`.

```mermaid
graph TB
    Start["Start"]
    Random["Generate random number ~ Uniform(0,1)"]
    Check{"random > epsilon?"}
    Exploit["action = argmax(Q)<br/>(Exploit)"]
    Explore["action = random<br/>(Explore)"]
    Execute["env.step(action)"]
    
    Start --> Random
    Random --> Check
    Check -->|"Yes<br/>(1-ε probability)"| Exploit
    Check -->|"No<br/>(ε probability)"| Explore
    Exploit --> Execute
    Explore --> Execute
```

**Implementation:** [notebooks/chapter_04/chapter-04.ipynb:137-160]()

**Key Parameters:**
- `epsilon`: Probability of random exploration (typical values: 0.01, 0.07, 0.1)

**Decision Logic:**
```python
if np.random.uniform() > epsilon:
    action = np.argmax(Q)  # Exploit
else:
    action = np.random.randint(len(Q))  # Explore
```

**Trade-offs:**
- Small ε: More exploitation, faster convergence, risk of suboptimal convergence
- Large ε: More exploration, slower convergence, better discovery of optimal actions
- Fixed ε: Continues exploring even after optimal action is known

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:137-160]()

### Epsilon-Greedy with Linear Decay

The `lin_dec_epsilon_greedy` function reduces exploration over time using a linear schedule.

**Implementation:** [notebooks/chapter_04/chapter-04.ipynb:169-203]()

**Decay Schedule:**
```python
decay_episodes = n_episodes * decay_ratio
epsilon = 1 - e / decay_episodes
epsilon *= init_epsilon - min_epsilon
epsilon += min_epsilon
epsilon = np.clip(epsilon, min_epsilon, init_epsilon)
```

**Parameters:**

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `init_epsilon` | Starting exploration rate | 1.0 or 0.3 |
| `min_epsilon` | Final exploration rate | 0.01 or 0.001 |
| `decay_ratio` | Fraction of episodes for decay | 0.05 or 0.1 |

**Decay Characteristics:**
- Linear decrease from `init_epsilon` to `min_epsilon`
- Decay occurs over `decay_ratio * n_episodes` episodes
- Remains at `min_epsilon` after decay period
- Allows initial exploration then gradual shift to exploitation

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:169-203]()

### Epsilon-Greedy with Exponential Decay

The `exp_dec_epsilon_greedy` function uses an exponential decay schedule for more aggressive early exploration reduction.

**Implementation:** [notebooks/chapter_04/chapter-04.ipynb:212-249]()

**Decay Schedule:**
```python
decay_episodes = int(n_episodes * decay_ratio)
rem_episodes = n_episodes - decay_episodes
epsilons = 0.01 / np.logspace(-2, 0, decay_episodes)
epsilons *= init_epsilon - min_epsilon
epsilons += min_epsilon
epsilons = np.pad(epsilons, (0, rem_episodes), 'edge')
```

**Characteristics:**
- Fast initial decay using logarithmic spacing
- Rapid transition from exploration to exploitation
- Better for environments where optimal action can be identified quickly
- More aggressive than linear decay in early episodes

```mermaid
graph LR
    subgraph "Decay Comparison"
        E["Episode"]
        L["Linear Decay:<br/>uniform reduction"]
        X["Exponential Decay:<br/>fast early reduction"]
    end
    
    E --> L
    E --> X
```

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:212-249]()

### Optimistic Initialization

The `optimistic_initialization` function encourages exploration by initializing action values higher than their true values.

**Implementation:** [notebooks/chapter_04/chapter-04.ipynb:258-282]()

**Initialization:**
```python
Q = np.full((env.action_space.n), optimistic_estimate, dtype=np.float64)
N = np.full((env.action_space.n), initial_count, dtype=np.int)
```

**Parameters:**

| Parameter | Purpose | Effect |
|-----------|---------|--------|
| `optimistic_estimate` | Initial Q value | Drives exploration (e.g., 1.0) |
| `initial_count` | Initial visit count | Controls exploration rate |

**Mechanism:**
- All actions initialized with high value estimates
- Greedy action selection used (no explicit exploration parameter)
- When an action is selected, its estimate typically decreases
- Other actions remain optimistically high, encouraging their selection
- Eventually all actions are explored and true values emerge

**Advantages:**
- Simple: No exploration parameter to tune
- Automatic: Exploration driven by optimism, not randomness
- Efficient: Uses pure greedy selection

**Limitations:**
- Requires domain knowledge to set initial optimistic value
- Exploration diminishes over time regardless of environment changes
- Cannot adapt exploration after initialization

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:258-282]()

---

## Advanced Strategies (Overview)

The README indicates that Chapter 4 also covers additional strategies, though detailed implementations may be in other sections of the notebook:

### SoftMax (Boltzmann Exploration)

Uses temperature-based probability distribution over actions:
```python
from scipy.special import softmax as softmax_fn
```

Actions with higher Q values receive higher selection probability, but all actions maintain non-zero probability.

### Upper Confidence Bound (UCB)

Selects actions based on both estimated value and uncertainty (exploration bonus based on visit counts). Provides theoretical guarantees on regret.

### Bayesian Approaches

Maintain probability distributions over action values rather than point estimates. Select actions based on posterior distributions.

**Sources:** [README.md:77-79](), [notebooks/chapter_04/chapter-04.ipynb:23]()

---

## Experimental Setup

### Environment Configuration

Chapter 4 experiments use multiple seeded environments to ensure reproducible comparisons:

```mermaid
graph TB
    subgraph "Experimental Framework"
        Seeds["SEEDS = (12, 34, 56, 78, 90)"]
        
        Seeds --> Env1["Seed 12<br/>p=[0.416, 0.554]<br/>V*=0.554"]
        Seeds --> Env2["Seed 34<br/>p=[0.880, 0.569]<br/>V*=0.880"]
        Seeds --> Env3["Seed 56<br/>p=[0.449, 0.950]<br/>V*=0.950"]
        Seeds --> Env4["Seed 78<br/>p=[0.532, 0.845]<br/>V*=0.845"]
        Seeds --> Env5["Seed 90<br/>p=[0.565, 0.917]<br/>V*=0.917"]
        
        Env1 --> Mean["Mean V* = 0.829"]
        Env2 --> Mean
        Env3 --> Mean
        Env4 --> Mean
        Env5 --> Mean
    end
```

**Seeds:** [notebooks/chapter_04/chapter-04.ipynb:34]()

**Environment Creation:**
```python
env_name = 'BanditTwoArmedUniform-v0'
env = gym.make(env_name, seed=seed)
env.reset()
```

Each seed creates a different bandit problem with unique reward probabilities, allowing strategies to be evaluated across diverse scenarios.

### Data Collection

Each strategy function returns a tuple of results for analysis:

```python
return name, returns, Qe, actions
```

Where:
- `name`: String identifier for the strategy
- `returns`: Episode-by-episode rewards
- `Qe`: Evolution of Q estimates over time
- `actions`: Action selection history

This enables comparative analysis of:
- Cumulative reward (exploitation performance)
- Value estimate convergence (learning speed)
- Action selection patterns (exploration behavior)

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:336-348]()

---

## Implementation Patterns

### Common Structure

All strategy implementations follow a consistent pattern:

```mermaid
graph TD
    Init["Initialize Q, N, storage arrays"]
    Loop{"For each<br/>episode"}
    Select["Select action<br/>(strategy-specific)"]
    Step["env.step(action)"]
    Update["Update Q[action]<br/>Increment N[action]"]
    Store["Store Qe[e], returns[e], actions[e]"]
    Return["Return name, returns, Qe, actions"]
    
    Init --> Loop
    Loop -->|"Yes"| Select
    Select --> Step
    Step --> Update
    Update --> Store
    Store --> Loop
    Loop -->|"No"| Return
```

### Code Structure Pattern

Each strategy function implements this template:

1. **Initialization** (lines vary by function):
   ```python
   Q = np.zeros((env.action_space.n), dtype=np.float64)
   N = np.zeros((env.action_space.n), dtype=np.int)
   Qe = np.empty((n_episodes, env.action_space.n), dtype=np.float64)
   returns = np.empty(n_episodes, dtype=np.float64)
   actions = np.empty(n_episodes, dtype=np.int)
   name = '<Strategy Name>'
   ```

2. **Episode Loop**:
   ```python
   for e in tqdm(range(n_episodes), desc='Episodes for: ' + name, leave=False):
   ```

3. **Action Selection** (strategy-specific logic)

4. **Environment Interaction**:
   ```python
   _, reward, _, _ = env.step(action)
   ```

5. **Value Update** (consistent across strategies):
   ```python
   N[action] += 1
   Q[action] = Q[action] + (reward - Q[action])/N[action]
   ```

6. **Data Storage**:
   ```python
   Qe[e] = Q
   returns[e] = reward
   actions[e] = action
   ```

7. **Return Results**:
   ```python
   return name, returns, Qe, actions
   ```

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:72-282]()

### Visualization Setup

The notebook configures matplotlib for consistent figure styling:

```python
plt.style.use('fivethirtyeight')
params = {
    'figure.figsize': (15, 8),
    'font.size': 24,
    'legend.fontsize': 20,
    'axes.titlesize': 28,
    'axes.labelsize': 24,
    'xtick.labelsize': 20,
    'ytick.labelsize': 20
}
pylab.rcParams.update(params)
```

This ensures all comparative plots have consistent, readable formatting for analyzing strategy performance.

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:44-56]()

---

## Integration with Broader System

The exploration strategies developed in Chapter 4 serve as foundational building blocks for subsequent chapters:

```mermaid
graph TB
    Ch4["Chapter 4:<br/>Exploration Strategies"]
    
    Ch4 --> Ch5["Chapter 5:<br/>Prediction Methods<br/>(use ε-greedy for<br/>policy evaluation)"]
    
    Ch4 --> Ch6["Chapter 6:<br/>Control Methods<br/>(use ε-greedy for<br/>SARSA, Q-Learning)"]
    
    Ch4 --> Ch7["Chapter 7:<br/>Efficiency Methods<br/>(use decay schedules)"]
    
    Ch5 --> Ch8["Chapters 8-10:<br/>Deep Value-Based RL"]
    Ch6 --> Ch8
    Ch7 --> Ch8
    
    Ch8 --> Ch9["EGreedyStrategy,<br/>EGreedyLinearStrategy,<br/>EGreedyExpStrategy classes"]
```

The bandit-specific implementations are later generalized to:
- **Discrete action spaces:** For tabular RL methods (Chapters 5-7)
- **Strategy classes:** Object-oriented implementations for deep RL (Chapters 8-12)
- **Continuous actions:** Noise-based exploration for policy gradients (Chapters 11-12)

**Sources:** [README.md:67-144]()

---

# Page: Prediction Methods (Chapter 5)

# Prediction Methods (Chapter 5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)

</details>



## Purpose and Scope

This page documents the **prediction methods** (also called policy evaluation) implemented in Chapter 5 of the Grokking Deep Reinforcement Learning educational materials. Prediction methods solve the problem of estimating the value function for a given fixed policy through experience sampling, without requiring full knowledge of the environment's transition dynamics.

The chapter covers model-free learning approaches that use episodes of experience to estimate state values. This is distinct from:
- **Planning methods** ([3.2](#3.2)) which assume full knowledge of the MDP transition probabilities
- **Control methods** ([3.5](#3.5)) which focus on finding optimal policies rather than evaluating a given policy

The prediction algorithms in this chapter form the foundation for the control algorithms implemented in Chapter 6, which build upon these value estimation techniques to improve policies iteratively.

**Key algorithms covered:**
- On-policy first-visit Monte-Carlo prediction
- On-policy every-visit Monte-Carlo prediction  
- Temporal-Difference (TD) prediction: TD(0)
- n-step Temporal-Difference prediction
- TD(λ) with eligibility traces

**Sources:** [README.md:80-88](), [notebooks/chapter_05/chapter-05.ipynb:1-10]()

---

## Algorithm Taxonomy and Learning Progression

The prediction methods in Chapter 5 represent a critical transition from model-based planning to model-free learning. Unlike planning methods that require full knowledge of environment dynamics `P`, these algorithms learn value functions directly from experience.

```mermaid
graph TB
    subgraph "Chapter 3: Planning"
        PE["Policy Evaluation<br/>(Requires P matrix)"]
    end
    
    subgraph "Chapter 5: Prediction"
        MC["Monte Carlo Prediction<br/>notebooks/chapter_05"]
        TD0["TD(0) Prediction"]
        NStep["n-step TD Prediction"]
        TDLambda["TD(λ) Prediction"]
        
        MC -->|"Reduce variance"| TD0
        TD0 -->|"Generalize"| NStep
        NStep -->|"Unified view"| TDLambda
    end
    
    subgraph "Chapter 6: Control"
        MCControl["MC Control<br/>notebooks/chapter_06"]
        SARSA["SARSA (On-policy TD)"]
        QLearning["Q-Learning (Off-policy TD)"]
    end
    
    PE -.->|"Model-free version"| MC
    MC --> MCControl
    TD0 --> SARSA
    TD0 --> QLearning
    
    style MC fill:#c8e6c9
    style TD0 fill:#c8e6c9
    style NStep fill:#c8e6c9
    style TDLambda fill:#c8e6c9
```

**Key distinctions:**

| Aspect | Planning (Ch 3) | Prediction (Ch 5) | Control (Ch 6) |
|--------|----------------|-------------------|----------------|
| **Goal** | Evaluate policy with known dynamics | Evaluate policy from experience | Find optimal policy from experience |
| **Input** | Full MDP model `P` | Episodes from policy π | Episodes from exploratory policies |
| **Output** | Value function V(s) | Estimated V(s) or Q(s,a) | Optimal policy π* and Q*(s,a) |
| **Update timing** | Synchronous sweeps | After episodes (MC) or steps (TD) | After episodes/steps with policy improvement |

**Sources:** [README.md:59-97](), [notebooks/chapter_05/chapter-05.ipynb:1-10](), [notebooks/chapter_06/chapter-06.ipynb:1-10]()

---

## Monte Carlo Prediction Methods

Monte Carlo (MC) methods estimate value functions by averaging complete episode returns. They require no model of environment dynamics and learn directly from experience, making them the simplest model-free approach.

### Core Concept

MC prediction estimates the state-value function V^π(s) by averaging the actual returns (cumulative discounted rewards) observed after visiting state s:

**V(s) ← average(G_t | s_t = s)**

where G_t is the discounted return from time t onward.

### First-Visit vs Every-Visit

The implementation provides two variants:

| Variant | Description | Implementation Location |
|---------|-------------|------------------------|
| **First-visit MC** | Only the first occurrence of state s in each episode contributes to the average | [notebooks/chapter_05/chapter-05.ipynb]() |
| **Every-visit MC** | All occurrences of state s in an episode contribute to the average | [notebooks/chapter_05/chapter-05.ipynb]() |

Both methods converge to V^π(s) as the number of visits approaches infinity, but they differ in their update frequencies and variance properties.

### Monte Carlo Algorithm Data Flow

```mermaid
graph TD
    Env["gym.make('SlipperyWalkSeven-v0')<br/>Environment"]
    Policy["Policy pi(s)<br/>Fixed behavior policy"]
    Episode["Episode Generation<br/>state, reward sequences"]
    Returns["Return Calculation<br/>G_t = sum(gamma^k * r_{t+k})"]
    Values["Value Update<br/>V[s] += alpha * (G_t - V[s])"]
    Track["V_track array<br/>Value function history"]
    
    Env -->|"reset(), step()"| Episode
    Policy -->|"pi(s)"| Episode
    Episode -->|"trajectory"| Returns
    Returns -->|"G_t for each state"| Values
    Values -->|"Updated V[s]"| Track
    
    Track -.->|"Compare to"| TrueV["V_true from<br/>policy_evaluation(pi, P, gamma)"]
```

### Key Characteristics

**Advantages:**
- Unbiased estimates (converge to true values)
- No bootstrapping - each update is independent
- Can learn from incomplete knowledge or simulation
- Simple to understand and implement

**Disadvantages:**
- High variance - full episode returns can vary significantly
- Requires complete episodes (episodic tasks only)
- Slow learning - must wait until episode ends
- Inefficient - ignores step-by-step structure

**Sources:** [README.md:83-85](), [notebooks/chapter_05/chapter-05.ipynb:9]()

---

## Temporal-Difference (TD) Prediction

Temporal-Difference learning combines ideas from Monte Carlo and Dynamic Programming. Unlike MC, TD methods can learn before episode completion by bootstrapping from current value estimates.

### TD(0) Algorithm

TD(0) is the simplest TD method, updating value estimates using a single-step lookahead:

**V(s_t) ← V(s_t) + α[r_{t+1} + γV(s_{t+1}) - V(s_t)]**

The term `[r_{t+1} + γV(s_{t+1}) - V(s_t)]` is the **TD error** or **TD target**.

```mermaid
graph LR
    subgraph "TD(0) Update Process"
        St["State s_t<br/>Current state"]
        Vt["V(s_t)<br/>Current estimate"]
        Action["a_t ~ pi(s_t)<br/>Take action"]
        Step["env.step(a_t)<br/>Observe transition"]
        Reward["r_{t+1}<br/>Immediate reward"]
        St1["s_{t+1}<br/>Next state"]
        Vt1["V(s_{t+1})<br/>Next estimate"]
        Target["TD Target<br/>r + gamma*V(s_{t+1})"]
        Update["V(s_t) += alpha*(target - V(s_t))<br/>Value update"]
        
        St --> Vt
        St --> Action
        Action --> Step
        Step --> Reward
        Step --> St1
        St1 --> Vt1
        Reward --> Target
        Vt1 --> Target
        Target --> Update
        Vt --> Update
    end
```

### TD vs MC Comparison

| Property | Monte Carlo | TD(0) |
|----------|-------------|-------|
| **Update timing** | End of episode | Every time step |
| **Bootstrap** | No (uses actual returns) | Yes (uses value estimates) |
| **Bias** | Unbiased | Biased (initially) |
| **Variance** | High | Lower |
| **Convergence** | To true V^π | To true V^π (with appropriate α) |
| **Episode requirement** | Must complete episodes | Can learn from incomplete episodes |
| **Learning speed** | Slower (episode-level) | Faster (step-level) |

### Implementation Utilities

The prediction methods share common utility functions defined in the notebook:

**Core Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `policy_evaluation(pi, P, gamma, theta)` | Computes true V^π given full model P | [notebooks/chapter_05/chapter-05.ipynb:62-72]() |
| `decay_schedule(init, min, decay_ratio, max_steps)` | Generates learning rate schedules | [notebooks/chapter_05/chapter-05.ipynb:268-276]() |
| `plot_value_function(title, V_track, V_true)` | Visualizes value function convergence | [notebooks/chapter_05/chapter-05.ipynb:186-232]() |
| `rmse(x, y, dp)` | Computes root mean squared error | [notebooks/chapter_05/chapter-05.ipynb:176-177]() |

**Evaluation Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `probability_success(env, pi, goal_state, n_episodes)` | Measures policy success rate | [notebooks/chapter_05/chapter-05.ipynb:139-148]() |
| `mean_return(env, gamma, pi, n_episodes)` | Computes average discounted return | [notebooks/chapter_05/chapter-05.ipynb:157-167]() |

**Sources:** [notebooks/chapter_05/chapter-05.ipynb:57-276]()

---

## Multi-Step Prediction Methods

Multi-step methods unify the Monte Carlo and TD approaches by considering returns over n steps rather than just one step or full episodes.

### n-step TD Prediction

n-step TD bridges MC (n=∞) and TD(0) (n=1) by looking ahead n steps:

**G_t^{(n)} = r_{t+1} + γr_{t+2} + ... + γ^{n-1}r_{t+n} + γ^n V(s_{t+n})**

The update becomes: **V(s_t) ← V(s_t) + α[G_t^{(n)} - V(s_t)]**

### TD(λ) with Eligibility Traces

TD(λ) provides a unified view by combining n-step returns for all n through eligibility traces. The λ parameter (0 ≤ λ ≤ 1) controls the decay rate:

**G_t^λ = (1-λ) Σ_{n=1}^{∞} λ^{n-1} G_t^{(n)}**

```mermaid
graph TD
    subgraph "Prediction Method Spectrum"
        TD0["TD(0)<br/>n=1, lambda=0<br/>Bootstrap from V(s_{t+1})"]
        NStep["n-step TD<br/>n=k (e.g., 3,5,10)<br/>Bootstrap from V(s_{t+n})"]
        TDLambda["TD(lambda)<br/>Weighted combination<br/>of all n-step returns"]
        MC["Monte Carlo<br/>n=infinity, lambda=1<br/>Use complete returns"]
        
        TD0 -->|"Increase n"| NStep
        NStep -->|"Vary n"| TDLambda
        TDLambda -->|"lambda -> 1"| MC
        
        TD0 -.->|"Lower variance<br/>Higher bias"| Char1[" "]
        MC -.->|"Higher variance<br/>Lower bias"| Char2[" "]
    end
    
    style TD0 fill:#b3e5fc
    style MC fill:#c8e6c9
    style NStep fill:#e1bee7
    style TDLambda fill:#fff9c4
```

### Trade-offs

| Method | Variance | Bias | Update Speed | Episode Requirement |
|--------|----------|------|--------------|---------------------|
| **TD(0)** | Lowest | Highest | Fastest | No |
| **n-step TD** | Medium | Medium | Medium | Partial |
| **TD(λ)** | Tunable | Tunable | Fast | Partial |
| **MC** | Highest | None | Slowest | Yes |

**Sources:** [README.md:86-88](), [notebooks/chapter_05/chapter-05.ipynb:9]()

---

## Experimental Setup and Environments

Chapter 5 prediction algorithms are demonstrated on tabular environments from custom Gym packages, particularly focused on navigation tasks with stochastic transitions.

### Primary Test Environment

**SlipperyWalkSeven-v0** (from `gym-walk`):
- 9-state linear gridworld (states 0-8)
- Goal state: 8
- Actions: left ("<") and right (">")
- Stochastic transitions (slippery dynamics)
- Used to evaluate prediction accuracy

```mermaid
graph LR
    subgraph "SlipperyWalkSeven Environment"
        S0["State 0<br/>(Start)"]
        S1["State 1"]
        S2["State 2"]
        S3["State 3"]
        S4["State 4<br/>(init_state)"]
        S5["State 5"]
        S6["State 6"]
        S7["State 7"]
        S8["State 8<br/>(Goal)"]
        
        S0 -.->|"left/right"| S1
        S1 -.->|"stochastic"| S2
        S2 -.->|"stochastic"| S3
        S3 -.->|"stochastic"| S4
        S4 -.->|"stochastic"| S5
        S5 -.->|"stochastic"| S6
        S6 -.->|"stochastic"| S7
        S7 -.->|"stochastic"| S8
    end
```

### Configuration Parameters

Common experimental parameters used across prediction methods:

```python
# Environment setup
env = gym.make('SlipperyWalkSeven-v0')
P = env.env.P  # MDP transition model (for computing true V)
init_state = env.reset()
goal_state = 8

# Learning parameters
gamma = 0.99          # Discount factor
n_episodes = 3000     # Training episodes

# Display parameters
n_cols = 9            # Grid display columns
svf_prec = 4          # State value function precision
action_symbols = ('<', '>')  # Left and right actions
```

**Sources:** [notebooks/chapter_05/chapter-05.ipynb:20-34](), [notebooks/chapter_06/chapter-06.ipynb:302-312](), [notebooks/chapter_07/chapter-07.ipynb:450-460]()

### Visualization and Analysis

The notebook provides comprehensive visualization tools for analyzing prediction accuracy:

**Key Visualizations:**

1. **Value Function Convergence**: Plots showing how V(s) estimates approach true values over episodes
2. **Target Value Scatter**: Distribution of TD targets or MC returns over time
3. **RMSE Tracking**: Root mean squared error between estimated and true V(s)

**Utility Visualization Functions:**

| Function | Purpose | Output |
|----------|---------|--------|
| `plot_value_function(title, V_track, V_true, log)` | Shows V(s) convergence for selected states | Line plot with true values as horizontal lines |
| `plot_targets(targets, init_state, title)` | Visualizes target value distribution | Scatter plot colored by target magnitude |
| `print_state_value_function(V, P, n_cols, prec)` | Displays V(s) in grid format | Console output with state labels |

The visualization utilities compare learned value functions against ground truth computed via `policy_evaluation(pi, P, gamma)`, enabling quantitative assessment of prediction accuracy.

**Sources:** [notebooks/chapter_05/chapter-05.ipynb:100-257](), [notebooks/chapter_06/chapter-06.ipynb:100-268]()

---

## Relationship to Control Methods

Prediction methods in Chapter 5 serve as building blocks for control algorithms in Chapter 6. The key distinction is:

- **Prediction**: Evaluate V^π(s) for a **given** policy π
- **Control**: Find optimal policy π* and Q*(s,a)

### From Prediction to Control

Control algorithms extend prediction by alternating between:
1. **Policy Evaluation** (prediction): Estimate Q^π(s,a) for current policy
2. **Policy Improvement**: Update policy to be greedy w.r.t. current Q values

```mermaid
graph TB
    subgraph "Prediction (Chapter 5)"
        MCPred["MC Prediction<br/>Estimate V(s) for fixed pi"]
        TDPred["TD(0) Prediction<br/>Estimate V(s) for fixed pi"]
    end
    
    subgraph "Control (Chapter 6)"
        MCCtrl["MC Control<br/>Alternate: evaluate Q(s,a)<br/>and improve policy"]
        SARSA["SARSA<br/>On-policy TD control"]
        QLearning["Q-Learning<br/>Off-policy TD control"]
    end
    
    MCPred -->|"Add policy<br/>improvement"| MCCtrl
    TDPred -->|"Add policy<br/>improvement"| SARSA
    TDPred -->|"Off-policy<br/>version"| QLearning
    
    MCCtrl -.->|"First-visit or<br/>every-visit"| MCPred
    SARSA -.->|"Uses TD(0)<br/>updates"| TDPred
```

**Key Control Algorithms** (see [3.5](#3.5) for details):
- **MC Control**: Uses Monte Carlo prediction in policy evaluation step
- **SARSA**: On-policy TD control using TD(0)-style updates
- **Q-Learning**: Off-policy TD control learning optimal Q* directly

The prediction algorithms provide the value estimation engine, while control algorithms add the policy improvement mechanism to find optimal behavior.

**Sources:** [README.md:89-97](), [notebooks/chapter_06/chapter-06.ipynb:1-10]()

---

## Shared Utility Functions

Prediction methods leverage utility functions that are shared across Chapters 5-7. These utilities provide foundational operations for policy evaluation, visualization, and environment interaction.

### Policy and Value Function Display

```mermaid
graph LR
    subgraph "Display Utilities"
        Policy["Policy pi(s)<br/>or numpy array"]
        Values["Value array V or Q"]
        
        PrintPol["print_policy(pi, P, action_symbols, n_cols)"]
        PrintSVF["print_state_value_function(V, P, n_cols, prec)"]
        PrintAVF["print_action_value_function(Q, optimal_Q, action_symbols, prec)"]
        
        Policy --> PrintPol
        Values --> PrintSVF
        Values --> PrintAVF
        
        PrintPol -->|"Console output"| GridDisplay["Grid layout with<br/>action arrows"]
        PrintSVF -->|"Console output"| ValueGrid["Grid layout with<br/>state values"]
        PrintAVF -->|"Console output"| Table["Tabulated Q(s,a)<br/>with errors"]
    end
```

**Implementation References:**

| Function | Location | Parameters |
|----------|----------|------------|
| `print_policy` | [notebooks/chapter_05/chapter-05.ipynb:81-91]() | `pi`, `P`, `action_symbols`, `n_cols`, `title` |
| `print_state_value_function` | [notebooks/chapter_05/chapter-05.ipynb:100-109]() | `V`, `P`, `n_cols`, `prec`, `title` |
| `print_action_value_function` | [notebooks/chapter_05/chapter-05.ipynb:118-130]() | `Q`, `optimal_Q`, `action_symbols`, `prec`, `title` |

These functions format outputs as grid layouts matching the environment structure, making it easy to visualize policies and value functions spatially.

### Learning Rate Scheduling

The `decay_schedule` function generates learning rate (alpha) or exploration (epsilon) schedules for training:

**Signature**: `decay_schedule(init_value, min_value, decay_ratio, max_steps, log_start=-2, log_base=10)`

**Parameters:**
- `init_value`: Starting value (e.g., α=0.5 or ε=1.0)
- `min_value`: Final minimum value
- `decay_ratio`: Fraction of steps over which to decay (e.g., 0.5 means decay for first 50%)
- `max_steps`: Total number of steps/episodes
- Returns: numpy array of decayed values

**Usage pattern:**
```python
alphas = decay_schedule(init_value=0.5, min_value=0.01, 
                       decay_ratio=0.5, max_steps=n_episodes)
```

This generates a logarithmically decaying schedule that starts at `init_value`, decays over `decay_ratio * max_steps` steps, then holds constant at `min_value`.

**Sources:** [notebooks/chapter_05/chapter-05.ipynb:268-276](), [notebooks/chapter_06/chapter-06.ipynb:279-286](), [notebooks/chapter_07/chapter-07.ipynb:427-435]()

### Ground Truth Computation

The `policy_evaluation` function computes the true value function V^π(s) using iterative policy evaluation with full knowledge of the MDP model:

**Function**: [notebooks/chapter_05/chapter-05.ipynb:62-72]()

```python
def policy_evaluation(pi, P, gamma=1.0, theta=1e-10):
    """Iterative policy evaluation with known dynamics P"""
    prev_V = np.zeros(len(P), dtype=np.float64)
    while True:
        V = np.zeros(len(P), dtype=np.float64)
        for s in range(len(P)):
            for prob, next_state, reward, done in P[s][pi(s)]:
                V[s] += prob * (reward + gamma * prev_V[next_state] * (not done))
        if np.max(np.abs(prev_V - V)) < theta:
            break
        prev_V = V.copy()
    return V
```

This provides the baseline for evaluating prediction algorithm accuracy by computing exact V^π values given the transition model `P`.

**Sources:** [notebooks/chapter_05/chapter-05.ipynb:62-72](), [notebooks/chapter_06/chapter-06.ipynb:64-76](), [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

## Summary

Chapter 5 establishes the foundation for model-free reinforcement learning through prediction methods that estimate value functions from experience:

**Key Contributions:**
1. **Monte Carlo methods**: Unbiased but high-variance estimates from complete episode returns
2. **TD(0)**: Biased but lower-variance estimates using single-step bootstrapping  
3. **n-step TD**: Interpolates between MC and TD(0) by bootstrapping after n steps
4. **TD(λ)**: Unifies all n-step methods through eligibility traces with decay parameter λ

**Progression**: These prediction techniques provide the value estimation engine that control algorithms (Chapter 6) extend with policy improvement, enabling agents to learn optimal behavior from experience without requiring a model of environment dynamics.

**Sources:** [README.md:80-88](), [notebooks/chapter_05/chapter-05.ipynb:1-276]()

---

# Page: Control Methods (Chapter 6)

# Control Methods (Chapter 6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)

</details>



This page documents the **control algorithms** implemented in Chapter 6, which solve the reinforcement learning control problem: finding optimal policies that maximize expected return. Control methods differ from prediction methods ([3.4](#3.4)) in that they simultaneously learn action-value functions (Q-values) and improve policies, rather than just evaluating fixed policies.

For planning methods that assume full knowledge of the MDP, see [3.2](#3.2). For efficiency improvements using eligibility traces and model-based methods, see [3.6](#3.6).

## Purpose and Scope

Chapter 6 introduces **temporal difference (TD) control** and **Monte Carlo (MC) control** algorithms, which learn optimal policies through experience without requiring a model of the environment. The chapter implements four core algorithms in [notebooks/chapter_06/chapter-06.ipynb:1-10]():

- **Monte Carlo Control** (first-visit and every-visit variants)
- **SARSA** (State-Action-Reward-State-Action): on-policy TD control
- **Q-Learning**: off-policy TD control
- **Double Q-Learning**: addresses overestimation bias in Q-Learning

These algorithms operate on the `SlipperyWalkSeven-v0` environment and demonstrate the fundamental trade-offs between exploration and exploitation, as well as the distinction between on-policy and off-policy learning.

**Sources:** [README.md:89-97](), [notebooks/chapter_06/chapter-06.ipynb:1-10]()

## Algorithm Taxonomy

```mermaid
graph TB
    Control["Control Methods<br/>(Find Optimal Policies)"]
    
    Control --> PolicyType{Policy Learning}
    
    PolicyType -->|On-Policy| OnPolicy["On-Policy Control<br/>Learn about policy being executed"]
    PolicyType -->|Off-Policy| OffPolicy["Off-Policy Control<br/>Learn about different policy"]
    
    OnPolicy --> MCOnPolicy["Monte Carlo Control<br/>first-visit/every-visit"]
    OnPolicy --> SARSA["SARSA<br/>TD Control"]
    
    OffPolicy --> QLearning["Q-Learning<br/>Off-Policy TD"]
    OffPolicy --> DoubleQ["Double Q-Learning<br/>Reduces overestimation"]
    
    MCOnPolicy --> UpdateRule1["Update: Q(s,a) ← Q(s,a) + α[G - Q(s,a)]<br/>G = cumulative return"]
    SARSA --> UpdateRule2["Update: Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]<br/>Uses next action a' from policy"]
    QLearning --> UpdateRule3["Update: Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a) - Q(s,a)]<br/>Uses max over actions"]
    DoubleQ --> UpdateRule4["Update: Q1(s,a) ← Q1(s,a) + α[r + γQ2(s',argmax Q1(s',a)) - Q1(s,a)]<br/>Uses two Q-tables"]
    
    style MCOnPolicy fill:#c8e6c9
    style SARSA fill:#c8e6c9
    style QLearning fill:#b3e5fc
    style DoubleQ fill:#b3e5fc
```

**Analysis:** Control methods are categorized by whether they learn about the policy they're currently executing (on-policy) or can learn about an optimal policy while executing a different exploratory policy (off-policy). Monte Carlo methods wait until episode completion to update values using full returns, while TD methods update after each step using bootstrapped estimates. SARSA and Q-Learning differ only in their target calculation: SARSA uses the next action selected by the current policy, making it on-policy, while Q-Learning uses the maximum Q-value over all actions, making it off-policy. Double Q-Learning maintains two separate Q-tables to mitigate the positive bias introduced by the max operator in standard Q-Learning.

**Sources:** [README.md:89-97](), [notebooks/chapter_06/chapter-06.ipynb:1-10]()

## On-Policy vs Off-Policy Learning

```mermaid
graph LR
    subgraph "On-Policy (SARSA)"
        S1["State s"] --> A1["Action a<br/>(from ε-greedy)"]
        A1 --> R1["Reward r<br/>Next state s'"]
        R1 --> A2["Next action a'<br/>(from ε-greedy)"]
        A2 --> Update1["Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    end
    
    subgraph "Off-Policy (Q-Learning)"
        S2["State s"] --> A3["Action a<br/>(from ε-greedy)"]
        A3 --> R2["Reward r<br/>Next state s'"]
        R2 --> MaxA["max_a' Q(s',a')<br/>(greedy target)"]
        MaxA --> Update2["Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)]"]
    end
    
    Update1 -.->|"Learns about<br/>behavior policy"| Policy1["ε-greedy policy<br/>(exploration)"]
    Update2 -.->|"Learns about<br/>greedy policy"| Policy2["Optimal policy<br/>(exploitation)"]
```

**Analysis:** The fundamental distinction between on-policy and off-policy control lies in the target used for Q-value updates. SARSA (State-Action-Reward-State-Action) uses the actual next action `a'` selected by the current ε-greedy policy, meaning it evaluates and improves the same policy it executes. This makes SARSA more conservative, as it accounts for exploratory actions. Q-Learning uses `max_a' Q(s',a')`, the maximum Q-value over all possible next actions, regardless of which action would actually be selected. This allows Q-Learning to learn the optimal greedy policy while still executing an exploratory policy, making it more aggressive but potentially faster to converge to optimality. The trade-off: SARSA is safer during learning (important in real-world applications), while Q-Learning converges to the optimal policy more directly.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:1-10]()

## Code Structure and Key Components

```mermaid
graph TB
    Notebook["chapter-06.ipynb"]
    
    Notebook --> Utils["Utility Functions"]
    Notebook --> Algos["Algorithm Implementations"]
    Notebook --> Eval["Evaluation Functions"]
    Notebook --> Viz["Visualization Functions"]
    
    Utils --> value_iteration["value_iteration()<br/>line 64-77"]
    Utils --> decay_schedule["decay_schedule()<br/>line 279-287"]
    
    Eval --> get_policy_metrics["get_policy_metrics()<br/>line 143-166"]
    Eval --> get_metrics_from_tracks["get_metrics_from_tracks()<br/>line 174-192"]
    Eval --> rmse["rmse()<br/>line 200-202"]
    
    Viz --> print_policy["print_policy()<br/>line 85-96"]
    Viz --> print_state_value_function["print_state_value_function()<br/>line 104-114"]
    Viz --> print_action_value_function["print_action_value_function()<br/>line 122-135"]
    Viz --> plot_value_function["plot_value_function()<br/>line 222-269"]
    
    Algos --> MCControl["Monte Carlo Control<br/>(implemented in notebook)"]
    Algos --> SARSA["SARSA<br/>(implemented in notebook)"]
    Algos --> QLearning["Q-Learning<br/>(implemented in notebook)"]
    Algos --> DoubleQ["Double Q-Learning<br/>(implemented in notebook)"]
    
    Env["SlipperyWalkSeven-v0"] --> Notebook
    Params["gamma = 0.99<br/>n_episodes = 3000<br/>goal_state = 8"] --> Notebook
```

**Analysis:** The notebook follows a consistent structure with shared utility functions and environment setup, followed by individual algorithm implementations. Unlike prediction methods that use `policy_evaluation()`, control methods maintain and update Q-tables directly. The `value_iteration()` function [notebooks/chapter_06/chapter-06.ipynb:64-77]() computes the optimal Q-values and policy, serving as the ground truth for comparison. Each algorithm implementation follows a similar pattern: initialize Q-table, execute episodes with exploration, update Q-values according to the algorithm's rule, and track learning progress.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:64-287]()

## Utility Functions

### Policy Evaluation and Comparison

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `value_iteration()` | Computes optimal Q-values and policy using dynamic programming | `P` (transition dynamics), `gamma`, `theta` (convergence threshold) |
| `get_policy_metrics()` | Evaluates policy performance over multiple episodes | `env`, `pi`, `goal_state`, `n_episodes`, `max_steps` |
| `get_metrics_from_tracks()` | Computes moving average metrics from policy track | `pi_track`, `coverage` (sampling ratio) |
| `rmse()` | Calculates root mean squared error between estimates and true values | `x` (estimate), `y` (true), `dp` (decimal places) |

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:64-214]()

### Hyperparameter Scheduling

The `decay_schedule()` function [notebooks/chapter_06/chapter-06.ipynb:279-287]() generates decay schedules for learning rates (α) and exploration rates (ε):

```python
def decay_schedule(init_value, min_value, decay_ratio, max_steps, log_start=-2, log_base=10):
    """
    Creates logarithmic decay from init_value to min_value over decay_ratio * max_steps,
    then holds at min_value for remaining steps.
    
    Returns: numpy array of length max_steps
    """
```

**Purpose:** Both α (learning rate) and ε (exploration rate) should decrease over time:
- **Alpha (α)**: High initial values enable rapid learning; decay ensures convergence
- **Epsilon (ε)**: High initial values ensure exploration; decay shifts toward exploitation

The logarithmic decay provides aggressive early decay followed by gradual tapering, allowing both extensive exploration early on and refined exploitation later.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:279-287](), [notebooks/chapter_06/chapter-06.ipynb:318-325]()

## Environment Configuration

```mermaid
graph LR
    Config["Environment Setup<br/>line 302-312"]
    
    Config --> Env["gym.make('SlipperyWalkSeven-v0')"]
    Config --> Init["init_state = env.reset()"]
    Config --> Goal["goal_state = 8"]
    Config --> Gamma["gamma = 0.99"]
    Config --> Episodes["n_episodes = 3000"]
    
    Env --> States["States: 0-8<br/>(9 states total)"]
    Env --> Actions["Actions: 0 (left), 1 (right)"]
    Env --> Stochastic["Stochastic transitions<br/>(slippery environment)"]
    
    Goal --> Terminal["Terminal state at 8<br/>(right end)"]
    Gamma --> Discounting["99% discount factor<br/>(values future rewards)"]
    Episodes --> Training["3000 episodes<br/>for convergence"]
```

**Analysis:** The `SlipperyWalkSeven` environment provides a challenging testbed for control algorithms due to its stochastic transitions. The environment has 9 states (0-8) arranged linearly, with actions to move left or right. The "slippery" nature means actions don't always result in the intended state transition, requiring algorithms to learn robust policies. The goal state at position 8 provides a clear optimization objective. Parameters are defined at [notebooks/chapter_06/chapter-06.ipynb:302-312](): `gamma=0.99` emphasizes long-term rewards, and `n_episodes=3000` provides sufficient experience for convergence.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:302-312]()

## Visualization and Analysis Functions

The notebook includes comprehensive visualization utilities for analyzing learned policies and value functions:

### Print Functions

```mermaid
graph TB
    Print["Print Functions"]
    
    Print --> PrintPolicy["print_policy()<br/>line 85-96"]
    Print --> PrintSVF["print_state_value_function()<br/>line 104-114"]
    Print --> PrintAVF["print_action_value_function()<br/>line 122-135"]
    
    PrintPolicy --> GridPolicy["Displays policy as grid<br/>with action symbols"]
    PrintSVF --> GridValue["Displays state values as grid<br/>with numeric values"]
    PrintAVF --> TableValue["Displays Q-values as table<br/>with optional comparison"]
    
    TableValue --> Optimal["Can show optimal Q*"]
    TableValue --> Error["Can show errors<br/>(Q* - Q)"]
```

**Details:**

- **`print_policy()`** [notebooks/chapter_06/chapter-06.ipynb:85-96](): Displays the policy in grid format using action symbols (default: `'<'`, `'v'`, `'>'`, `'^'`). Useful for quickly visualizing the learned policy's behavior.

- **`print_state_value_function()`** [notebooks/chapter_06/chapter-06.ipynb:104-114](): Shows state values `V(s)` derived from Q-values in grid format with configurable precision.

- **`print_action_value_function()`** [notebooks/chapter_06/chapter-06.ipynb:122-135](): Presents Q-values in tabular format. Can display optimal Q* values alongside learned Q values and their errors, enabling detailed comparison.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:85-135]()

### Plot Functions

The `plot_value_function()` function [notebooks/chapter_06/chapter-06.ipynb:222-269]() creates learning curve visualizations:

**Features:**
- Tracks value function estimates `V(s)` over episodes
- Overlays true values `v*(s)` from `value_iteration()` as horizontal reference lines
- Supports logarithmic x-axis scaling for better visualization of early learning
- Randomly samples states to avoid overcrowding (configurable via `limit_items`)
- Filters out states with low final values (configurable via `limit_value`)

The `moving_average()` helper [notebooks/chapter_06/chapter-06.ipynb:210-214]() smooths metrics for cleaner plots.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:210-269]()

## Policy Evaluation Metrics

```mermaid
graph TB
    Metrics["Policy Evaluation Metrics"]
    
    Metrics --> Success["Success Rate<br/>(% reaching goal)"]
    Metrics --> Return["Mean Return<br/>(average discounted reward)"]
    Metrics --> Regret["Mean Regret<br/>(suboptimality measure)"]
    
    Eval["get_policy_metrics()<br/>line 143-166"]
    
    Eval --> RunEpisodes["Run n_episodes<br/>(default: 100)"]
    RunEpisodes --> CheckGoal["Check if state == goal_state"]
    RunEpisodes --> CalcReturn["Calculate γ^t * reward"]
    RunEpisodes --> CalcRegret["Calculate max Q(s,a) - Q(s,π(s))"]
    
    CheckGoal --> Success
    CalcReturn --> Return
    CalcRegret --> Regret
    
    OptimalQ["optimal_Q from<br/>value_iteration()"] --> CalcRegret
```

**Analysis:** The `get_policy_metrics()` function [notebooks/chapter_06/chapter-06.ipynb:143-166]() provides three complementary metrics to evaluate learned policies:

1. **Success Rate**: Percentage of episodes reaching `goal_state`, measuring policy reliability
2. **Mean Return**: Average discounted cumulative reward `Σ γ^t * r_t`, measuring policy value
3. **Mean Regret**: Average per-episode regret relative to optimal policy, measuring suboptimality

Regret is calculated as `Σ_t [max_a Q*(s_t, a) - Q*(s_t, π(s_t))]`, quantifying how much reward is lost by following the learned policy instead of the optimal policy. Lower regret indicates better policy quality.

The `get_metrics_from_tracks()` function [notebooks/chapter_06/chapter-06.ipynb:174-192]() efficiently computes these metrics across learning by sampling policies at intervals (controlled by `coverage` parameter) and applying moving averages for smooth learning curves.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:143-192]()

## Algorithm Comparison

| Algorithm | Type | Update Rule | Key Characteristic |
|-----------|------|-------------|-------------------|
| **Monte Carlo Control** | On-policy | `Q(s,a) ← Q(s,a) + α[G - Q(s,a)]` | Uses complete episode returns; unbiased but high variance |
| **SARSA** | On-policy | `Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]` | Uses actual next action; conservative, safer during learning |
| **Q-Learning** | Off-policy | `Q(s,a) ← Q(s,a) + α[r + γ max_a Q(s',a) - Q(s,a)]` | Uses best next action; aggressive, converges to optimal policy |
| **Double Q-Learning** | Off-policy | Uses two Q-tables alternately | Reduces overestimation bias from max operator |

**Trade-offs:**

- **Monte Carlo** vs **TD Methods**: MC requires complete episodes and has high variance but no bias. TD methods (SARSA, Q-Learning) update every step using bootstrapped estimates, offering lower variance and faster learning but introducing bias.

- **SARSA** vs **Q-Learning**: SARSA learns the value of the policy it's executing (including exploration), making it safer but potentially slower. Q-Learning learns the optimal policy regardless of exploration, converging faster but potentially taking dangerous actions during learning.

- **Q-Learning** vs **Double Q-Learning**: Standard Q-Learning overestimates action values due to the max operator always selecting the highest (potentially noisy) estimate. Double Q-Learning maintains two independent Q-tables and uses one to select actions and the other to evaluate them, reducing overestimation.

**Sources:** [README.md:89-97](), [notebooks/chapter_06/chapter-06.ipynb:1-10]()

## Relationship to Other Chapters

```mermaid
graph TB
    Planning["Planning Methods<br/>Chapter 3<br/>Model-based"]
    Exploration["Exploration Strategies<br/>Chapter 4<br/>ε-greedy, UCB"]
    Prediction["Prediction Methods<br/>Chapter 5<br/>MC, TD(0), TD(λ)"]
    Control["Control Methods<br/>Chapter 6<br/>SARSA, Q-Learning"]
    Efficiency["Efficiency Improvements<br/>Chapter 7<br/>Eligibility Traces, Dyna-Q"]
    DeepRL["Deep RL<br/>Chapters 8-10<br/>DQN, DDQN"]
    
    Planning -.->|"Provides optimal<br/>Q* for comparison"| Control
    Exploration -->|"Used in control<br/>algorithms"| Control
    Prediction -->|"TD updates extended<br/>to Q-values"| Control
    Control -->|"Foundation for"| Efficiency
    Control -->|"Tabular basis for"| DeepRL
    
    Planning --> PI["Policy Iteration<br/>Value Iteration"]
    Exploration --> Schedules["ε decay schedules"]
    Prediction --> Updates["V(s) updates"]
    Control --> QUpdates["Q(s,a) updates"]
    Efficiency --> Traces["SARSA(λ), Q(λ)"]
    DeepRL --> Neural["Neural Q-networks"]
```

**Analysis:** Chapter 6 builds directly on prediction methods from Chapter 5 by extending TD updates from state values `V(s)` to action values `Q(s,a)`, enabling policy improvement. The exploration strategies from Chapter 4 (particularly ε-greedy) are essential for balancing exploration and exploitation during control. Planning methods from Chapter 3 provide ground truth optimal policies and values via `value_iteration()` for benchmarking. The control algorithms serve as the tabular foundation for deep reinforcement learning (Chapters 8-10), where Q-tables are replaced with neural networks. Chapter 7 extends these control methods with eligibility traces (SARSA(λ), Q(λ)) and model-based approaches (Dyna-Q).

**Sources:** [README.md:30-107](), [notebooks/chapter_06/chapter-06.ipynb:64-77]()

## Implementation Notes

### Shared Dependencies

All algorithms use common imports [notebooks/chapter_06/chapter-06.ipynb:17-36]():
- `gym`, `gym_walk`, `gym_aima`: Environment interfaces
- `numpy`: Array operations and Q-table storage
- `matplotlib`, `seaborn`: Visualization
- `tqdm_notebook`: Progress tracking
- `tabulate`: Formatted table printing

### Plotting Configuration

Visualization styling is configured at [notebooks/chapter_06/chapter-06.ipynb:43-56]():
- Style: `'fivethirtyeight'` for clean, publication-ready plots
- Figure size: `(15, 8)` for readability
- Font sizes: Title (28), axis labels (24), ticks (20), legend (20)
- NumPy print options: `suppress=True` to avoid scientific notation

### Episode Structure

Control algorithms follow a standard episode loop pattern:
1. Reset environment: `state = env.reset()`
2. While not done and steps < max_steps:
   - Select action using ε-greedy policy
   - Execute action: `next_state, reward, done, _ = env.step(action)`
   - Update Q-value according to algorithm rule
   - Transition to next state
3. Track metrics and policy improvement

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:17-56](), [notebooks/chapter_06/chapter-06.ipynb:143-166]()

---

# Page: Efficiency Improvements (Chapter 7)

# Efficiency Improvements (Chapter 7)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)

</details>



## Purpose and Scope

This page documents the efficiency improvement techniques implemented in Chapter 7 of the Grokking Deep Reinforcement Learning educational material. These methods enhance the sample efficiency and convergence speed of tabular reinforcement learning algorithms through two main approaches: **eligibility traces** (which bridge temporal-difference and Monte Carlo methods) and **model-based planning** (which leverages learned environment models for additional planning updates).

The chapter builds upon the control methods from Chapter 6 (see [3.5](#3.5)) and represents the culmination of the tabular RL curriculum before transitioning to deep RL in Chapter 8. For foundational concepts on policy evaluation and prediction, see [3.4](#3.4). For the base control algorithms (SARSA, Q-Learning) that eligibility traces extend, see [3.5](#3.5).

**Sources**: [README.md:98-107](), [notebooks/chapter_07/chapter-07.ipynb:1-10]()

---

## Overview of Efficiency Improvements

Chapter 7 implements six algorithms that improve learning efficiency through different mechanisms:

| Algorithm | Type | Policy | Trace Type | Description |
|-----------|------|--------|------------|-------------|
| SARSA(λ) replacing | Eligibility Trace | On-policy | Replacing | Updates states proportional to their eligibility, replacing traces |
| SARSA(λ) accumulating | Eligibility Trace | On-policy | Accumulating | Updates states proportional to their eligibility, accumulating traces |
| Q(λ) replacing | Eligibility Trace | Off-policy | Replacing | Off-policy eligibility traces with replacing mechanism |
| Q(λ) accumulating | Eligibility Trace | Off-policy | Accumulating | Off-policy eligibility traces with accumulating mechanism |
| Dyna-Q | Model-Based | Off-policy | N/A | Combines real experience with simulated planning steps |
| Trajectory Sampling | Model-Based | Off-policy | N/A | Plans along likely trajectories in learned model |

**Sources**: [README.md:101-107](), [notebooks/chapter_07/chapter-07.ipynb:9]()

---

## Algorithm Relationships and Conceptual Flow

```mermaid
graph TB
    subgraph "Chapter 5: Prediction"
        MC["Monte Carlo<br/>Complete episodes<br/>Low bias, high variance"]
        TD0["TD(0)<br/>Single step<br/>High bias, low variance"]
        TDLambda["TD(λ)<br/>n-step returns<br/>Balanced trade-off"]
    end
    
    subgraph "Chapter 6: Control"
        SARSA["SARSA<br/>On-policy TD control"]
        QLearning["Q-Learning<br/>Off-policy TD control"]
    end
    
    subgraph "Chapter 7: Eligibility Traces"
        SARSALambda["SARSA(λ)<br/>On-policy with traces<br/>replacing/accumulating"]
        QLambda["Q(λ)<br/>Off-policy with traces<br/>replacing/accumulating"]
    end
    
    subgraph "Chapter 7: Model-Based"
        DynaQ["Dyna-Q<br/>Real + simulated experience<br/>Learned model T, R"]
        TrajSample["Trajectory Sampling<br/>On-policy model sampling<br/>Focused planning"]
    end
    
    MC --> TDLambda
    TD0 --> TDLambda
    TDLambda --> SARSALambda
    SARSA --> SARSALambda
    QLearning --> QLambda
    QLearning --> DynaQ
    DynaQ --> TrajSample
    
    style MC fill:#c8e6c9
    style SARSA fill:#c8e6c9
    style SARSALambda fill:#b3e5fc
    style DynaQ fill:#b3e5fc
```

**Algorithm Progression**: Eligibility traces extend TD methods to leverage multi-step returns efficiently, while model-based methods learn environment dynamics to enable planning without additional real experience.

**Sources**: [README.md:80-107](), [notebooks/chapter_07/chapter-07.ipynb:1-10]()

---

## Eligibility Traces

Eligibility traces provide a mechanism for efficient credit assignment by maintaining a memory of recently visited state-action pairs. When a TD error is computed, the update is applied not just to the current state-action pair but to all pairs proportional to their "eligibility" (how recently and frequently they were visited).

### SARSA(λ) and Q(λ) Core Concepts

**Eligibility traces** decay exponentially with time parameter **λ** (lambda), controlling the trade-off between TD and Monte Carlo methods:
- λ = 0: Reduces to standard TD (SARSA or Q-Learning)
- λ = 1: Approaches Monte Carlo returns
- 0 < λ < 1: Balances bias and variance

**Two trace mechanisms**:
1. **Replacing traces**: Set eligibility to 1 when state-action pair is visited
2. **Accumulating traces**: Increment eligibility by 1 when state-action pair is visited

Both types decay by factor γλ at each time step, where γ is the discount factor.

```mermaid
graph LR
    subgraph "Eligibility Trace Update Flow"
        Visit["State-action<br/>(s, a) visited"] --> UpdateE["Update eligibility<br/>e(s,a)"]
        UpdateE --> Replace["Replacing:<br/>e(s,a) = 1"]
        UpdateE --> Accum["Accumulating:<br/>e(s,a) += 1"]
        Replace --> TDError["Compute TD error<br/>δ = r + γQ(s',a') - Q(s,a)"]
        Accum --> TDError
        TDError --> UpdateQ["Update all Q(s,a)<br/>Q(s,a) += α * δ * e(s,a)"]
        UpdateQ --> Decay["Decay all traces<br/>e(s,a) *= γλ"]
    end
```

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:9]()

### SARSA(λ) Implementation

SARSA(λ) is the on-policy extension of SARSA using eligibility traces. It updates the action-value function based on the action actually taken by the policy.

**Key characteristics**:
- On-policy: learns about the policy it's following
- Uses eligibility traces to propagate TD errors backward through recently visited states
- Supports both replacing and accumulating trace mechanisms
- More sample-efficient than standard SARSA

The algorithm maintains an eligibility trace `e(s,a)` for each state-action pair, which tracks how "eligible" that pair is for credit assignment when future rewards are received.

**Sources**: [README.md:102-103](), [notebooks/chapter_07/chapter-07.ipynb:9]()

### Q(λ) Implementation

Q(λ) is the off-policy extension of Q-Learning using eligibility traces. It updates based on the greedy action regardless of the action actually taken.

**Key characteristics**:
- Off-policy: can learn optimal policy while following exploratory policy
- Must handle trace cutting when exploratory action differs from greedy action
- More complex than SARSA(λ) due to off-policy nature
- Supports replacing and accumulating traces

**Off-policy trace management**: When an exploratory (non-greedy) action is taken, eligibility traces are typically zeroed to maintain theoretical correctness, though practical implementations may use different strategies.

**Sources**: [README.md:104-105](), [notebooks/chapter_07/chapter-07.ipynb:9]()

---

## Model-Based Planning Methods

Model-based methods learn an explicit model of the environment's dynamics (transition function T and reward function R) from experience, then use this model to generate simulated experience for additional planning updates. This allows the agent to learn more efficiently from limited real experience.

### Dyna-Q Architecture

Dyna-Q combines **direct reinforcement learning** (learning from real experience) with **planning** (learning from simulated experience using a learned model). This architecture significantly improves sample efficiency.

```mermaid
graph TB
    subgraph "Dyna-Q Architecture"
        RealEnv["Real Environment<br/>SlipperyWalkSeven-v0"]
        Agent["Agent Q-values<br/>Q(s,a)"]
        Model["Learned Model<br/>T[s,a] -> s'<br/>R[s,a] -> r"]
        
        RealEnv -->|"(s, a, r, s')"| DirectRL["Direct RL Update<br/>Q(s,a) += α[r + γmax Q(s',a') - Q(s,a)]"]
        DirectRL --> Agent
        
        RealEnv -->|"(s, a, r, s')"| ModelLearning["Model Learning<br/>Store transition<br/>T[s,a,s'] += 1<br/>R[s,a] = r"]
        ModelLearning --> Model
        
        Model -->|"Sample (s, a)"| Planning["Planning Updates<br/>n planning steps"]
        Planning -->|"Simulated r, s'"| PlanningUpdate["Q(s,a) += α[r + γmax Q(s',a') - Q(s,a)]"]
        PlanningUpdate --> Agent
    end
    
    style RealEnv fill:#c8e6c9
    style Model fill:#b3e5fc
    style Agent fill:#ffe1e1
```

**Dyna-Q algorithm steps per real experience**:
1. Take action in real environment, observe `(s, a, r, s')`
2. Update Q-values using real experience (standard Q-Learning update)
3. Update model: store transition in T and reward in R
4. Perform n planning steps:
   - Sample previously visited state-action pair `(s, a)` from model
   - Query model for simulated reward and next state
   - Update Q-values using simulated experience

**Planning efficiency**: The number of planning steps `n` determines the computational cost vs. sample efficiency trade-off. More planning steps mean better data utilization but slower real-time performance.

**Sources**: [README.md:106](), [notebooks/chapter_07/chapter-07.ipynb:9]()

### Trajectory Sampling

Trajectory Sampling is a refinement of Dyna-Q that focuses planning on state-action pairs likely to be visited under the current policy, rather than sampling uniformly from the model.

**Key differences from Dyna-Q**:
- Samples starting states from a distribution (e.g., initial state distribution or recently visited states)
- Generates complete or partial trajectories following the current policy
- Concentrates planning where it matters most for current policy
- Can be more efficient in large state spaces

```mermaid
graph TB
    subgraph "Trajectory Sampling vs Uniform Sampling"
        DynaQSample["Dyna-Q Sampling<br/>Uniform over all<br/>visited (s,a) pairs"]
        TrajSample["Trajectory Sampling<br/>Follow policy from<br/>likely start states"]
        
        Model["Learned Model<br/>T, R"]
        
        DynaQSample --> Model
        TrajSample --> Model
        
        Model --> DynaQUpdates["Dyna-Q Updates<br/>Scattered throughout<br/>state space"]
        Model --> TrajUpdates["Trajectory Updates<br/>Focused on policy-<br/>relevant states"]
    end
```

**Trajectory sampling procedure**:
1. Sample initial state `s₀` from start state distribution
2. For each step in trajectory:
   - Select action `a` according to current policy (e.g., ε-greedy)
   - Query model for `s' ~ T(s,a)` and `r = R(s,a)`
   - Update Q-values: `Q(s,a) += α[r + γmax Q(s',a') - Q(s,a)]`
   - Set `s = s'` and continue

**Sources**: [README.md:107](), [notebooks/chapter_07/chapter-07.ipynb:9]()

---

## Implementation Details

### Environment Configuration

Chapter 7 algorithms are demonstrated on the **SlipperyWalkSeven** environment from the `gym-walk` package. This environment provides a challenging testbed for efficiency improvements.

```python
# Environment setup
env = gym.make('SlipperyWalkSeven-v0')
init_state = env.reset()
goal_state = 8
gamma = 0.99
n_episodes = 3000
P = env.env.P
```

**Configuration parameters**:
- `gamma = 0.99`: Discount factor for future rewards
- `n_episodes = 3000`: Number of training episodes
- `goal_state = 8`: Terminal success state
- Action space: Binary (left `<` or right `>`)

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:450-459]()

### Hyperparameter Schedules

The notebook uses the `decay_schedule` utility function to create decaying schedules for learning rate (α) and exploration rate (ε). This is crucial for balancing exploration and exploitation over time.

```python
def decay_schedule(init_value, min_value, decay_ratio, max_steps, 
                   log_start=-2, log_base=10):
    """
    Creates logarithmic decay schedule from init_value to min_value
    
    Args:
        init_value: Starting value
        min_value: Minimum value after decay
        decay_ratio: Fraction of max_steps to apply decay
        max_steps: Total number of steps
        log_start: Logarithm start exponent
        log_base: Base for logarithm
    
    Returns:
        Array of decayed values
    """
```

**Typical schedule usage**:
- Alpha (learning rate): Decays from ~0.5 to 0.01 over training
- Epsilon (exploration rate): Decays from 1.0 to 0.01 over training
- Decay ratio: 0.5 (decay occurs over first half of training)

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:427-435](), [notebooks/chapter_06/chapter-06.ipynb:279-286]()

### Model Learning for Dyna-Q

Model-based methods maintain learned models of the transition dynamics and reward function:

**Transition model T**: 
- 3D array `T[s, a, s']` counting how many times transition `(s, a) -> s'` occurred
- Converted to probabilities by normalizing over `s'`

**Reward model R**:
- 2D array `R[s, a]` storing expected reward for state-action pair
- Updated as running average or last-seen reward

**Model update**: After each real environment step `(s, a, r, s')`:
```python
T[s, a, s'] += 1  # Increment transition count
R[s, a] = r        # Update reward (or running average)
```

The learned model enables generating simulated experience without querying the real environment.

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:9]()

---

## Visualization and Analysis Tools

Chapter 7 provides specialized visualization functions to understand model-based learning and eligibility trace behavior.

### Transition Model Visualization

The `plot_transition_model` function creates 3D bar charts showing the learned transition probabilities for each action from each state.

```mermaid
graph LR
    TTrack["T_track<br/>History of learned<br/>transition models"] --> PlotFunc["plot_transition_model"]
    PlotFunc --> Vis3D["3D Bar Chart<br/>States x States x Actions<br/>Shows P(s'|s,a)"]
    
    style TTrack fill:#fff9c4
    style Vis3D fill:#e1f5ff
```

**Function signature**:
```python
plot_transition_model(T_track, episode=0)
```

Visualizes how the agent's model of environment dynamics evolves during training. Useful for debugging model learning and understanding whether the agent has accurately captured the environment's stochastic transitions.

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:278-337]()

### Planning State Sampling Visualization

Two functions visualize which states the agent samples during planning:

**`plot_model_state_sampling`**: Shows distribution of sampled initial states
```python
plot_model_state_sampling(planning, algo='Dyna-Q')
```

**`plot_model_state_7`**: Shows distribution of next states sampled from specific state
```python
plot_model_state_7(planning, algo='Dyna-Q')
```

These visualizations reveal whether planning is focused on relevant states (Trajectory Sampling) or distributed uniformly (Dyna-Q).

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:346-418]()

### Value Function Convergence

The `plot_value_function` utility (shared across chapters 5-7) tracks how state-value estimates converge toward true values during training:

```python
plot_value_function(title, V_track, V_true=None, log=False, 
                    limit_value=0.05, limit_items=5)
```

Shows convergence curves for selected states, comparing learned values `V_track` against optimal values `V_true` computed by value iteration.

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:223-269]()

---

## Performance Metrics and Evaluation

Chapter 7 uses the same evaluation framework as chapters 5-6 to assess algorithm efficiency:

### Metrics Tracking

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        PiTrack["pi_track<br/>Policy history<br/>across episodes"]
        
        GetMetrics["get_metrics_from_tracks<br/>Sample policies at intervals<br/>coverage=0.1"]
        
        PiTrack --> GetMetrics
        
        GetMetrics --> Eval["get_policy_metrics<br/>Run 100 test episodes<br/>per policy"]
        
        Eval --> Success["Success Rate<br/>% reaching goal"]
        Eval --> Return["Mean Return<br/>Avg discounted reward"]
        Eval --> Regret["Mean Regret<br/>Suboptimality vs optimal"]
    end
    
    style PiTrack fill:#fff9c4
    style Success fill:#c8e6c9
    style Return fill:#c8e6c9
    style Regret fill:#c8e6c9
```

**Key functions**:
- `get_policy_metrics(env, gamma, pi, goal_state, optimal_Q, n_episodes=100)`: Evaluates single policy
- `get_metrics_from_tracks(env, gamma, goal_state, optimal_Q, pi_track, coverage=0.1)`: Evaluates policy evolution
- `rmse(x, y)`: Computes root mean squared error between value estimates

**Evaluation process**:
1. Store policy after each training episode in `pi_track`
2. Periodically sample policies (coverage=0.1 means 10% of episodes)
3. For each sampled policy, run 100 test episodes
4. Compute success rate, mean return, and mean regret
5. Apply moving average smoothing for cleaner curves

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:144-193](), [notebooks/chapter_06/chapter-06.ipynb:143-192]()

### Optimal Value Baseline

All algorithms are compared against the optimal Q-function computed via value iteration:

```python
optimal_Q, optimal_V, optimal_pi = value_iteration(P, gamma=0.99, theta=1e-10)
```

The `value_iteration` function provides the ground truth for measuring:
- **RMSE**: How close learned Q-values are to optimal Q-values
- **Regret**: Expected loss from following learned policy vs. optimal policy
- **Value function error**: Convergence accuracy visualization

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

## Utility Functions

Chapter 7 reuses utility functions from earlier chapters for consistent evaluation and visualization:

| Function | Purpose | Source |
|----------|---------|--------|
| `value_iteration` | Compute optimal Q-function via dynamic programming | [chapter-07.ipynb:65-77]() |
| `print_policy` | Display policy as grid with action symbols | [chapter-07.ipynb:86-96]() |
| `print_state_value_function` | Display state values as grid | [chapter-07.ipynb:105-114]() |
| `print_action_value_function` | Display Q-values in table with optimal comparison | [chapter-07.ipynb:123-135]() |
| `get_policy_metrics` | Evaluate policy: success rate, return, regret | [chapter-07.ipynb:144-166]() |
| `get_metrics_from_tracks` | Track metrics across training episodes | [chapter-07.ipynb:175-192]() |
| `rmse` | Root mean squared error | [chapter-07.ipynb:201-202]() |
| `moving_average` | Smooth metric curves | [chapter-07.ipynb:211-214]() |
| `plot_value_function` | Visualize value function convergence | [chapter-07.ipynb:223-269]() |
| `decay_schedule` | Create logarithmic decay schedules | [chapter-07.ipynb:427-434]() |

These shared utilities provide consistent evaluation methodology across chapters 2-7, enabling direct algorithm comparisons.

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:59-435]()

---

## Key Implementation Patterns

### Algorithm Structure

All Chapter 7 algorithms follow a common structure for episodic learning:

```mermaid
graph TB
    Init["Initialize Q-values<br/>Initialize eligibility traces (λ methods)<br/>Initialize model (Dyna-Q)"]
    
    Init --> EpisodeLoop["Episode Loop<br/>for episode in n_episodes"]
    
    EpisodeLoop --> ResetEnv["Reset environment<br/>s = env.reset()"]
    
    ResetEnv --> StepLoop["Step Loop<br/>while not done"]
    
    StepLoop --> SelectAction["Select action<br/>ε-greedy(Q, s)"]
    SelectAction --> TakeAction["Take action<br/>s', r, done = env.step(a)"]
    
    TakeAction --> UpdateQ["Update Q-values<br/>(algorithm-specific)"]
    
    UpdateQ --> EligTrace["Update eligibility traces<br/>(SARSA/Q λ only)"]
    EligTrace --> ModelUpdate["Update model<br/>(Dyna-Q/TrajSamp only)"]
    ModelUpdate --> Planning["Planning steps<br/>(Dyna-Q/TrajSamp only)"]
    
    Planning --> NextStep["s = s'<br/>Continue or terminate"]
    NextStep --> StepLoop
    
    StepLoop --> TrackPolicy["Track policy<br/>pi_track.append(policy)"]
    TrackPolicy --> EpisodeLoop
    
    EpisodeLoop --> Evaluate["Evaluate final policy<br/>compute metrics"]
```

**Common elements**:
- Epsilon-greedy exploration with decay schedule
- Alpha (learning rate) decay schedule
- Policy tracking for evaluation
- Vectorized Q-table updates for efficiency

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:9]()

### Alpha and Epsilon Schedule Visualization

The notebook typically includes visualization of the decay schedules to show how exploration and learning rates change over training:

```python
alphas = decay_schedule(init_value=0.5, min_value=0.01, 
                        decay_ratio=0.5, max_steps=n_episodes)
epsilons = decay_schedule(init_value=1.0, min_value=0.01,
                          decay_ratio=0.5, max_steps=n_episodes)
```

This creates logarithmic decay curves that rapidly decrease initially then plateau, balancing early exploration with later exploitation.

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:466-522]()

---

## Comparison with Other Methods

Eligibility traces and model-based methods address different efficiency bottlenecks:

| Method Category | Sample Efficiency | Computational Cost | Memory Requirement | Use Case |
|----------------|------------------|-------------------|-------------------|----------|
| TD (Chapter 5-6) | Baseline | Low | Low | Standard online learning |
| Eligibility Traces | Higher (multi-step credit) | Low | Moderate (trace storage) | Sparse rewards, credit assignment |
| Model-Based | Highest (reuse experience) | High (planning) | High (model storage) | Expensive experience, simulatable domains |

**Trade-offs**:
- **Eligibility traces** improve credit assignment with minimal computational overhead but require tuning λ parameter
- **Model-based methods** maximize data efficiency but require accurate model learning and computational budget for planning
- **Accumulating vs. replacing traces**: Accumulating provides stronger updates but may lead to instability in stochastic environments

**Sources**: [README.md:98-107]()

---

## Algorithm Taxonomy Position

```mermaid
graph TB
    RL["Chapter 7<br/>Efficiency Improvements"]
    
    RL --> EligTraces["Eligibility Traces<br/>Extend TD methods"]
    RL --> ModelBased["Model-Based<br/>Learn environment model"]
    
    EligTraces --> OnPolicy["SARSA(λ)<br/>On-policy + traces<br/>replacing/accumulating"]
    EligTraces --> OffPolicy["Q(λ)<br/>Off-policy + traces<br/>replacing/accumulating"]
    
    ModelBased --> DynaQ["Dyna-Q<br/>Uniform planning<br/>Q-Learning + model"]
    ModelBased --> TrajSamp["Trajectory Sampling<br/>On-policy planning<br/>Focused updates"]
    
    OnPolicy --> Lambda["λ parameter<br/>0: pure TD<br/>1: pure MC"]
    OffPolicy --> Lambda
    
    DynaQ --> PlanSteps["n planning steps<br/>per real step"]
    TrajSamp --> PlanSteps
    
    style OnPolicy fill:#c8e6c9
    style OffPolicy fill:#b3e5fc
    style DynaQ fill:#b3e5fc
    style TrajSamp fill:#b3e5fc
```

**Position in curriculum**:
- Final chapter of tabular RL (Chapters 2-7)
- Builds on TD control (SARSA, Q-Learning from Chapter 6)
- Introduces concepts relevant to deep RL (e.g., experience replay in Dyna-Q prefigures DQN)
- Demonstrates practical efficiency techniques before function approximation

**Sources**: [README.md:80-144]()

---

# Page: Utility Functions and Helpers

# Utility Functions and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)
- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)

</details>



## Purpose and Scope

This document describes the shared utility functions and helper methods used across the classical (tabular) reinforcement learning chapters (Chapters 2-7). These functions provide core algorithmic implementations, policy evaluation metrics, visualization tools, and hyperparameter scheduling capabilities that support learning and experimentation with tabular RL methods.

For deep reinforcement learning utilities and helpers specific to neural network-based methods, see [4](#4). For environment wrappers and custom environments, see [6](#6).

---

## Core Planning and Evaluation Functions

The utility library provides fundamental dynamic programming algorithms that form the building blocks for both planning and learning methods.

### Value Iteration

```python
value_iteration(P, gamma=1.0, theta=1e-10)
```

Computes the optimal state-action value function `Q`, state-value function `V`, and policy `pi` using the value iteration algorithm. This function assumes full knowledge of the environment dynamics `P`.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:65-77](), [notebooks/chapter_06/chapter-06.ipynb:64-76]()

**Algorithm**: Iteratively updates Q-values using the Bellman optimality equation until convergence (when maximum change < `theta`). Returns the optimal Q-function, V-function, and derived greedy policy.

**Parameters**:
- `P`: Environment dynamics dictionary (state → action → [(prob, next_state, reward, done)])
- `gamma`: Discount factor (default 1.0)
- `theta`: Convergence threshold (default 1e-10)

**Returns**: Tuple of `(Q, V, pi)` where `pi` is a lambda function mapping states to actions.

### Policy Evaluation

```python
policy_evaluation(pi, P, gamma=1.0, theta=1e-10)
```

Evaluates a given policy `pi` to compute its state-value function using iterative policy evaluation.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:62-73]() (as part of policy evaluation utilities), [notebooks/chapter_05/chapter-05.ipynb:62-72]()

**Algorithm**: Iteratively applies the Bellman expectation equation for the given policy until the value function converges.

**Parameters**:
- `pi`: Policy function (state → action)
- `P`: Environment dynamics
- `gamma`: Discount factor
- `theta`: Convergence threshold

**Returns**: State-value function `V` as a numpy array.

### Policy Iteration Components

**Policy Improvement**:
```python
policy_improvement(V, P, gamma=1.0)
```

Derives an improved policy from a value function by acting greedily with respect to the one-step lookahead Q-values.

**Implementation**: [notebooks/chapter_03/chapter-03.ipynb:224-231]()

**Full Policy Iteration**:
```python
policy_iteration(P, gamma=1.0, theta=1e-10)
```

Implements the complete policy iteration algorithm, alternating between policy evaluation and policy improvement until convergence.

**Implementation**: [notebooks/chapter_03/chapter-03.ipynb:346-355]()

### Relationship Between Core Functions

```mermaid
graph TB
    subgraph "Input"
        P["P (Environment Dynamics)"]
        pi_input["π (Policy)"]
        gamma["γ (Discount Factor)"]
    end
    
    subgraph "Core Algorithms"
        VI["value_iteration()"]
        PE["policy_evaluation()"]
        PI_imp["policy_improvement()"]
        PI_full["policy_iteration()"]
    end
    
    subgraph "Outputs"
        Q["Q (Action Values)"]
        V["V (State Values)"]
        pi_output["π (Policy)"]
    end
    
    P --> VI
    gamma --> VI
    VI --> Q
    VI --> V
    VI --> pi_output
    
    pi_input --> PE
    P --> PE
    gamma --> PE
    PE --> V
    
    V --> PI_imp
    P --> PI_imp
    gamma --> PI_imp
    PI_imp --> pi_output
    
    P --> PI_full
    gamma --> PI_full
    PI_full --> V
    PI_full --> pi_output
    
    PE -.."used by".-> PI_full
    PI_imp -.."used by".-> PI_full
```

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:39-355](), [notebooks/chapter_05/chapter-05.ipynb:62-72](), [notebooks/chapter_06/chapter-06.ipynb:64-76](), [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

## Policy Evaluation Metrics

The library provides several functions to measure and compare policy performance through empirical evaluation.

### Performance Metrics Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `probability_success()` | Measures success rate of reaching goal state | Success percentage (0-100) |
| `mean_return()` | Computes average undiscounted return | Mean cumulative reward |
| `get_policy_metrics()` | Comprehensive evaluation with regret | Array: [success_rate, mean_return, mean_regret] |
| `get_metrics_from_tracks()` | Tracks metrics over policy evolution | Moving averages of metrics |

### Detailed Metric Functions

**`probability_success(env, pi, goal_state, n_episodes=100, max_steps=200)`**

Evaluates a policy by running it for multiple episodes and computing the percentage that successfully reach the goal state.

**Implementation**: [notebooks/chapter_05/chapter-05.ipynb:139-148](), [notebooks/chapter_03/chapter-03.ipynb:97-106]()

**`mean_return(env, pi, n_episodes=100, max_steps=200)`** / **`mean_return(env, gamma, pi, ...)`**

Computes the average (optionally discounted) return obtained by following the policy.

**Implementation**: [notebooks/chapter_05/chapter-05.ipynb:157-167](), [notebooks/chapter_03/chapter-03.ipynb:115-125]()

**`get_policy_metrics(env, gamma, pi, goal_state, optimal_Q, n_episodes=100, max_steps=200)`**

Comprehensive evaluation that computes success rate, mean return, and mean regret (compared to optimal policy). Regret measures the difference between the optimal action value and the chosen action value.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:144-166](), [notebooks/chapter_06/chapter-06.ipynb:143-165]()

**`get_metrics_from_tracks(env, gamma, goal_state, optimal_Q, pi_track, coverage=0.1)`**

Evaluates a sequence of policies (e.g., during learning) and returns moving averages of performance metrics. Useful for tracking learning progress.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:175-192](), [notebooks/chapter_06/chapter-06.ipynb:174-191]()

### Metric Calculation Flow

```mermaid
graph LR
    subgraph "Inputs"
        env["env"]
        pi["π (Policy)"]
        optimal_Q["Q* (Optimal)"]
    end
    
    subgraph "Execution"
        episodes["Run Episodes"]
        track_rewards["Track Rewards"]
        track_states["Track States"]
        calc_regret["Calculate Regret"]
    end
    
    subgraph "Metrics"
        success["probability_success()"]
        returns["mean_return()"]
        full["get_policy_metrics()"]
    end
    
    subgraph "Outputs"
        success_rate["Success Rate"]
        avg_return["Average Return"]
        regret["Mean Regret"]
    end
    
    env --> episodes
    pi --> episodes
    episodes --> track_rewards
    episodes --> track_states
    
    track_states --> success
    track_rewards --> returns
    
    track_states --> calc_regret
    optimal_Q --> calc_regret
    calc_regret --> full
    track_rewards --> full
    
    success --> success_rate
    returns --> avg_return
    full --> success_rate
    full --> avg_return
    full --> regret
```

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:144-192](), [notebooks/chapter_06/chapter-06.ipynb:143-191](), [notebooks/chapter_05/chapter-05.ipynb:139-167](), [notebooks/chapter_03/chapter-03.ipynb:97-125]()

---

## Visualization and Display Utilities

The library provides extensive visualization capabilities for policies, value functions, and learning dynamics.

### Policy and Value Function Display

**`print_policy(pi, P, action_symbols=('<', 'v', '>', '^'), n_cols=4, title='Policy:')`**

Prints a policy in a human-readable grid format, using arrow symbols to represent actions.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:86-96](), [notebooks/chapter_06/chapter-06.ipynb:85-95](), [notebooks/chapter_05/chapter-05.ipynb:81-91](), [notebooks/chapter_03/chapter-03.ipynb:39-49]()

**Example Output**:
```
Policy:
|           | 01      > | 02      > | 03      > | 04      > | 05      > |           |
```

**`print_state_value_function(V, P, n_cols=4, prec=3, title='State-value function:')`**

Displays the state-value function in grid format with specified precision.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:105-114](), [notebooks/chapter_06/chapter-06.ipynb:104-113](), [notebooks/chapter_05/chapter-05.ipynb:100-109](), [notebooks/chapter_03/chapter-03.ipynb:58-67]()

**`print_action_value_function(Q, optimal_Q=None, action_symbols=('<', '>'), prec=3, title='Action-value function:')`**

Prints the action-value function in tabular format using the `tabulate` library. Can optionally show optimal Q-values and errors.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:123-135](), [notebooks/chapter_06/chapter-06.ipynb:122-134](), [notebooks/chapter_05/chapter-05.ipynb:118-130](), [notebooks/chapter_03/chapter-03.ipynb:76-88]()

### Learning Curve Visualization

**`plot_value_function(title, V_track, V_true=None, log=False, limit_value=0.05, limit_items=5)`**

Plots the evolution of state-value estimates over episodes, comparing against true values if provided. Randomly selects a subset of states to avoid clutter.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:223-269](), [notebooks/chapter_06/chapter-06.ipynb:222-268](), [notebooks/chapter_05/chapter-05.ipynb:186-232]()

**Features**:
- Supports logarithmic x-axis for better visualization of convergence
- Draws horizontal lines for true values
- Color-coded state trajectories
- Configurable number of states to display

**`plot_targets(targets, init_state, title)`**

Visualizes the target values used during updates for a specific state, showing the variance and convergence of targets over time.

**Implementation**: [notebooks/chapter_05/chapter-05.ipynb:241-257]()

### Model Visualization (Chapter 7)

For model-based methods like Dyna-Q, specialized visualization functions show the learned environment model.

**`plot_transition_model(T_track, episode=0)`**

Creates a 3D bar plot showing the learned transition probabilities for each state-action pair.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:278-337]()

**`plot_model_state_sampling(planning, algo='Dyna-Q')`**

Visualizes which states were sampled during planning/model updates.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:346-376]()

**`plot_model_state_7(planning, algo='Dyna-Q')`**

Focused visualization of state 7 transitions in the Slippery Walk environment.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:385-418]()

### Visualization Architecture

```mermaid
graph TB
    subgraph "Display Functions"
        print_pi["print_policy()"]
        print_V["print_state_value_function()"]
        print_Q["print_action_value_function()"]
    end
    
    subgraph "Plotting Functions"
        plot_V["plot_value_function()"]
        plot_targets["plot_targets()"]
        plot_model["plot_transition_model()"]
        plot_sampling["plot_model_state_sampling()"]
    end
    
    subgraph "Data Structures"
        policy["Policy π"]
        V_vals["V (State Values)"]
        Q_vals["Q (Action Values)"]
        V_track["V_track (History)"]
        T_model["T (Transition Model)"]
    end
    
    subgraph "Output"
        console["Console Output"]
        matplotlib["Matplotlib Figures"]
    end
    
    policy --> print_pi
    V_vals --> print_V
    Q_vals --> print_Q
    
    print_pi --> console
    print_V --> console
    print_Q --> console
    
    V_track --> plot_V
    V_track --> plot_targets
    T_model --> plot_model
    T_model --> plot_sampling
    
    plot_V --> matplotlib
    plot_targets --> matplotlib
    plot_model --> matplotlib
    plot_sampling --> matplotlib
```

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:86-418](), [notebooks/chapter_06/chapter-06.ipynb:85-268](), [notebooks/chapter_05/chapter-05.ipynb:81-257](), [notebooks/chapter_03/chapter-03.ipynb:39-88]()

---

## Hyperparameter Scheduling

Adaptive hyperparameter schedules are crucial for balancing exploration and exploitation, as well as controlling learning rates.

### Decay Schedule Function

**`decay_schedule(init_value, min_value, decay_ratio, max_steps, log_start=-2, log_base=10)`**

Creates a logarithmic decay schedule for hyperparameters like epsilon (exploration rate) or alpha (learning rate).

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:427-434](), [notebooks/chapter_06/chapter-06.ipynb:279-286](), [notebooks/chapter_05/chapter-05.ipynb:268-275]()

**Algorithm**:
1. Computes number of decay steps as `int(max_steps * decay_ratio)`
2. Creates logarithmic space from `log_start` to 0 using `np.logspace()`
3. Reverses and normalizes to [0, 1]
4. Scales to `[min_value, init_value]` range
5. Pads remaining steps with `min_value`

**Parameters**:
- `init_value`: Starting value (e.g., ε=1.0 for full exploration)
- `min_value`: Minimum value to decay to (e.g., ε=0.01)
- `decay_ratio`: Fraction of total steps to decay over (e.g., 0.1 = decay in first 10%)
- `max_steps`: Total number of steps/episodes
- `log_start`: Starting exponent for logspace (controls decay curve)
- `log_base`: Base for logarithmic decay

**Returns**: NumPy array of length `max_steps` with scheduled values.

### Schedule Visualization

```mermaid
graph LR
    subgraph "Parameters"
        init["init_value = 1.0"]
        min["min_value = 0.01"]
        ratio["decay_ratio = 0.1"]
        steps["max_steps = 3000"]
    end
    
    subgraph "decay_schedule()"
        calc_decay["Calculate Decay Steps<br/>decay_steps = 300"]
        logspace["Create Logspace<br/>np.logspace(-2, 0, 300)"]
        normalize["Normalize & Scale<br/>[min_value, init_value]"]
        pad["Pad Remaining<br/>2700 steps with min_value"]
    end
    
    subgraph "Output"
        schedule["Decay Schedule Array<br/>shape: (3000,)"]
    end
    
    init --> calc_decay
    ratio --> calc_decay
    steps --> calc_decay
    
    calc_decay --> logspace
    logspace --> normalize
    
    init --> normalize
    min --> normalize
    
    normalize --> pad
    steps --> pad
    min --> pad
    
    pad --> schedule
```

**Usage Example**:
```python
# Epsilon decay: start at 1.0, decay to 0.01 over first 10% of episodes
epsilon_schedule = decay_schedule(
    init_value=1.0,
    min_value=0.01, 
    decay_ratio=0.1,
    max_steps=3000
)

# Alpha decay: start at 0.5, decay to 0.001 over first 50% of episodes
alpha_schedule = decay_schedule(
    init_value=0.5,
    min_value=0.001,
    decay_ratio=0.5,
    max_steps=3000
)
```

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:427-434](), [notebooks/chapter_06/chapter-06.ipynb:279-286](), [notebooks/chapter_05/chapter-05.ipynb:268-275]()

---

## Exploration Strategies (Chapter 4)

Chapter 4 implements various exploration strategies as standalone functions, primarily for multi-armed bandit problems.

### Strategy Functions

| Strategy | Function | Description |
|----------|----------|-------------|
| Pure Exploitation | `pure_exploitation()` | Always selects highest Q-value action |
| Pure Exploration | `pure_exploration()` | Randomly selects actions |
| ε-Greedy | `epsilon_greedy()` | Fixed exploration rate |
| Linear ε-Greedy | `lin_dec_epsilon_greedy()` | Linearly decaying exploration |
| Exponential ε-Greedy | `exp_dec_epsilon_greedy()` | Exponentially decaying exploration |
| Optimistic Initialization | `optimistic_initialization()` | High initial Q-values encourage exploration |

### Common Interface

All exploration strategy functions follow a similar interface:

**Inputs**:
- `env`: Gym environment
- Strategy-specific hyperparameters (epsilon, decay rates, initial values)
- `n_episodes`: Number of episodes to run (default 1000)

**Returns**: Tuple of `(name, returns, Qe, actions)` where:
- `name`: String identifier for the strategy
- `returns`: Array of rewards per episode
- `Qe`: Q-value estimates at each episode
- `actions`: Actions taken at each episode

**Shared Pattern**: Each function:
1. Initializes Q-values and action counts
2. Loops through episodes
3. Selects action according to strategy
4. Steps environment and observes reward
5. Updates Q-value using incremental mean: `Q[a] = Q[a] + (reward - Q[a])/N[a]`
6. Records metrics

### Implementation Examples

**Fixed Epsilon-Greedy**:
```python
epsilon_greedy(env, epsilon=0.01, n_episodes=1000)
```
[notebooks/chapter_04/chapter-04.ipynb:137-160]()

**Exponential Decay Epsilon-Greedy**:
```python
exp_dec_epsilon_greedy(env, init_epsilon=1.0, min_epsilon=0.01, 
                       decay_ratio=0.1, n_episodes=1000)
```
[notebooks/chapter_04/chapter-04.ipynb:212-249]()

**Optimistic Initialization**:
```python
optimistic_initialization(env, optimistic_estimate=1.0, 
                          initial_count=100, n_episodes=1000)
```
[notebooks/chapter_04/chapter-04.ipynb:258-282]()

### Exploration Strategy Flow

```mermaid
graph TB
    subgraph "Strategy Selection"
        pure_exp["pure_exploration()"]
        pure_exp_method["Random Action"]
        
        eps_greedy["epsilon_greedy()"]
        eps_method["If rand > ε:<br/>Greedy<br/>Else: Random"]
        
        opt_init["optimistic_initialization()"]
        opt_method["Greedy with<br/>Optimistic Q"]
    end
    
    subgraph "Common Update Loop"
        init["Initialize Q, N"]
        select["Select Action<br/>(per strategy)"]
        step["env.step(action)"]
        update["Q[a] += (r - Q[a])/N[a]"]
        record["Record Metrics"]
    end
    
    subgraph "Outputs"
        results["(name, returns, Qe, actions)"]
    end
    
    pure_exp --> pure_exp_method
    eps_greedy --> eps_method
    opt_init --> opt_method
    
    pure_exp_method --> init
    eps_method --> init
    opt_method --> init
    
    init --> select
    select --> step
    step --> update
    update --> record
    record --> results
```

**Sources**: [notebooks/chapter_04/chapter-04.ipynb:72-282]()

---

## Utility Calculation Functions

Small helper functions for numerical operations.

### RMSE Calculation

**`rmse(x, y, dp=4)`**

Computes root mean squared error between two arrays, useful for comparing value function estimates against ground truth.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:201-202](), [notebooks/chapter_06/chapter-06.ipynb:200-201](), [notebooks/chapter_05/chapter-05.ipynb:176-177]()

**Formula**: `sqrt(mean((x - y)^2))`

### Moving Average

**`moving_average(a, n=100)`**

Computes moving average over a window, used for smoothing learning curves and metrics.

**Implementation**: [notebooks/chapter_07/chapter-07.ipynb:211-214](), [notebooks/chapter_06/chapter-06.ipynb:210-213](), [notebooks/chapter_05/chapter-05.ipynb:186-189]()

**Algorithm**: Uses cumulative sum trick for efficient O(n) computation instead of naive O(n²) sliding window.

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:201-214](), [notebooks/chapter_06/chapter-06.ipynb:200-213](), [notebooks/chapter_05/chapter-05.ipynb:176-189]()

---

## Common Usage Patterns

### Pattern 1: Policy Evaluation and Improvement Cycle

```mermaid
graph LR
    pi_init["Initial Policy π₀"]
    eval["policy_evaluation(π, P)"]
    V["Value Function V"]
    improve["policy_improvement(V, P)"]
    pi_new["Improved Policy π'"]
    check{"π' == π?"}
    
    pi_init --> eval
    eval --> V
    V --> improve
    improve --> pi_new
    pi_new --> check
    check -->|No| eval
    check -->|Yes| optimal["Optimal π*, V*"]
```

This pattern is the core of policy iteration: repeatedly evaluate and improve until convergence.

### Pattern 2: Experiment with Visualization

```python
# 1. Set up environment
env = gym.make('SlipperyWalkSeven-v0')
P = env.env.P

# 2. Run algorithm (e.g., Q-learning)
Q, V_track, pi_track = q_learning(env, n_episodes=3000)

# 3. Compute optimal policy
optimal_Q, optimal_V, optimal_pi = value_iteration(P)

# 4. Visualize learning progress
plot_value_function("Q-Learning Convergence", V_track, optimal_V, log=True)

# 5. Display final results
print_policy(optimal_pi, P)
print_state_value_function(optimal_V, P)

# 6. Evaluate performance
success_rate = probability_success(env, optimal_pi, goal_state=8)
avg_return = mean_return(env, optimal_pi)
```

### Pattern 3: Hyperparameter Schedule Usage

```python
# Create schedules
n_episodes = 3000
epsilon_schedule = decay_schedule(1.0, 0.01, 0.1, n_episodes)
alpha_schedule = decay_schedule(0.5, 0.001, 0.5, n_episodes)

# Use in training loop
for e in range(n_episodes):
    epsilon = epsilon_schedule[e]
    alpha = alpha_schedule[e]
    # ... perform episode with current hyperparameters
```

### Pattern 4: Metric Tracking During Learning

```python
# Track policy at each episode
pi_track = []
for e in range(n_episodes):
    # ... learning updates
    pi_track.append(current_policy.copy())

# Evaluate tracked policies
optimal_Q, _, _ = value_iteration(P)
success_rate, mean_return, mean_regret = get_metrics_from_tracks(
    env, gamma=0.99, goal_state=8, optimal_Q=optimal_Q, 
    pi_track=pi_track, coverage=0.1
)
```

**Sources**: [notebooks/chapter_07/chapter-07.ipynb:1-460](), [notebooks/chapter_06/chapter-06.ipynb:1-312](), [notebooks/chapter_05/chapter-05.ipynb:1-284](), [notebooks/chapter_03/chapter-03.ipynb:1-355]()

---

## Summary Table: Function Reference

| Category | Function | Primary Purpose | Key Parameters |
|----------|----------|-----------------|----------------|
| **Planning** | `value_iteration()` | Compute optimal Q, V, π | P, gamma, theta |
| | `policy_evaluation()` | Evaluate policy to get V | pi, P, gamma, theta |
| | `policy_improvement()` | Derive greedy policy from V | V, P, gamma |
| | `policy_iteration()` | Full PI algorithm | P, gamma, theta |
| **Metrics** | `probability_success()` | Goal-reaching success rate | env, pi, goal_state |
| | `mean_return()` | Average episode return | env, pi, gamma |
| | `get_policy_metrics()` | Comprehensive evaluation | env, pi, optimal_Q |
| | `get_metrics_from_tracks()` | Track learning progress | pi_track, optimal_Q |
| **Display** | `print_policy()` | Grid policy visualization | pi, P, action_symbols |
| | `print_state_value_function()` | Grid V-function display | V, P, prec |
| | `print_action_value_function()` | Tabular Q-function display | Q, optimal_Q |
| **Plotting** | `plot_value_function()` | Learning curve visualization | V_track, V_true, log |
| | `plot_transition_model()` | 3D model visualization | T_track, episode |
| **Scheduling** | `decay_schedule()` | Hyperparameter decay | init_value, min_value, decay_ratio |
| **Exploration** | `epsilon_greedy()` | ε-greedy strategy | env, epsilon |
| | `exp_dec_epsilon_greedy()` | Exponential ε-decay | env, init_epsilon, decay_ratio |
| | `optimistic_initialization()` | Optimistic Q-values | env, optimistic_estimate |
| **Utils** | `rmse()` | Root mean squared error | x, y, dp |
| | `moving_average()` | Smooth time series | a, n |

**Sources**: [notebooks/chapter_03/chapter-03.ipynb:1-355](), [notebooks/chapter_04/chapter-04.ipynb:1-600](), [notebooks/chapter_05/chapter-05.ipynb:1-284](), [notebooks/chapter_06/chapter-06.ipynb:1-312](), [notebooks/chapter_07/chapter-07.ipynb:1-460]()

---

# Page: Deep Reinforcement Learning (Chapters 8-12)

# Deep Reinforcement Learning (Chapters 8-12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This section documents the deep reinforcement learning implementations in Chapters 8-12, which use neural networks for function approximation to solve RL problems with large or continuous state spaces. The material covers value-based methods (DQN family), policy gradient methods (REINFORCE, VPG), and advanced actor-critic algorithms (A3C, A2C, DDPG, TD3, SAC, PPO).

For tabular RL methods without function approximation, see [Classical Reinforcement Learning (Chapters 2-7)](#3). For environment setup and dependencies, see [Environment Setup](#2). For results management and analysis, see [Results and Data Management](#5).

---

## Overview: Deep RL Architecture and Workflow

Deep RL agents in this codebase follow a consistent architectural pattern that separates concerns between neural network models, exploration strategies, experience storage, and training orchestration. The following diagram illustrates the core components and their relationships.

```mermaid
graph TB
    subgraph "Agent Classes"
        NFQ["NFQ<br/>(Chapter 8)"]
        DQN["DQN<br/>(Chapter 9)"]
        DDQN["DDQN<br/>(Chapter 9)"]
        DuelingDDQN["DuelingDDQN<br/>(Chapter 10)"]
        REINFORCE["REINFORCE<br/>(Chapter 11)"]
        VPG["VPG<br/>(Chapter 11)"]
        A3C["A3C<br/>(Chapter 11)"]
        DDPG["DDPG<br/>(Chapter 12)"]
        TD3["TD3<br/>(Chapter 12)"]
        SAC["SAC<br/>(Chapter 12)"]
        PPO["PPO<br/>(Chapter 12)"]
    end
    
    subgraph "Neural Network Models"
        FCQ["FCQ<br/>Fully Connected Q-Network"]
        FCDuelingQ["FCDuelingQ<br/>Dueling Architecture"]
        FCDAP["FCDAP<br/>Discrete Action Policy"]
        FCDP["FCDP<br/>Deterministic Policy"]
        FCQV["FCQV<br/>Q-Value Critic"]
    end
    
    subgraph "Exploration Strategies"
        Greedy["GreedyStrategy"]
        EGreedy["EGreedyStrategy"]
        EGreedyLinear["EGreedyLinearStrategy"]
        EGreedyExp["EGreedyExpStrategy"]
        SoftMax["SoftMaxStrategy"]
        NormalNoise["NormalNoiseStrategy"]
    end
    
    subgraph "Experience Storage"
        ReplayBuffer["ReplayBuffer<br/>uniform sampling"]
        PER["PrioritizedReplayBuffer<br/>importance sampling"]
    end
    
    NFQ --> FCQ
    NFQ -.-> EGreedy
    
    DQN --> FCQ
    DQN --> ReplayBuffer
    DQN -.-> EGreedyLinear
    DQN -.-> EGreedyExp
    
    DDQN --> FCQ
    DDQN --> ReplayBuffer
    
    DuelingDDQN --> FCDuelingQ
    DuelingDDQN --> PER
    
    REINFORCE --> FCDAP
    VPG --> FCDAP
    A3C --> FCDAP
    
    DDPG --> FCDP
    DDPG --> FCQV
    DDPG --> ReplayBuffer
    DDPG -.-> NormalNoise
    
    TD3 --> FCDP
    TD3 --> FCQV
    
    SAC --> FCDP
    SAC --> FCQV
    
    PPO --> FCDAP
    
    style NFQ fill:#f9f9f9
    style DQN fill:#f9f9f9
    style DDQN fill:#f9f9f9
    style REINFORCE fill:#f9f9f9
    style DDPG fill:#f9f9f9
```

**Sources:** [README.md:108-141](), [notebooks/chapter_08/chapter-08.ipynb:305-609](), [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_11/chapter-11.ipynb:342-609](), [notebooks/chapter_12/chapter-12.ipynb:307-428]()

---

## Training Loop and Interaction Flow

All deep RL agents share a common training loop structure that orchestrates environment interaction, experience collection, model optimization, and periodic evaluation. The following diagram shows the standard execution flow.

```mermaid
graph LR
    subgraph "Initialization"
        InitEnv["env = make_env_fn()"]
        InitModel["online_model = value_model_fn(nS, nA)"]
        InitOptimizer["optimizer = optimizer_fn(model, lr)"]
        InitStrategy["strategy = strategy_fn()"]
        InitBuffer["buffer = ReplayBuffer() (if used)"]
    end
    
    subgraph "Episode Loop"
        Reset["state = env.reset()"]
        InteractionStep["interaction_step(state, env)"]
        StoreExp["buffer.store() or experiences.append()"]
        OptimizeModel["optimize_model(experiences)"]
        CheckTerminal{"is_terminal?"}
    end
    
    subgraph "interaction_step Details"
        SelectAction["action = strategy.select_action(model, state)"]
        EnvStep["new_state, reward, done, info = env.step(action)"]
        TrackMetrics["episode_reward += reward<br/>episode_timestep += 1"]
    end
    
    subgraph "optimize_model Details"
        LoadBatch["states, actions, rewards, next_states, dones = experiences"]
        ComputeTargets["target_q = rewards + gamma * max_q(next_states)"]
        ComputeLoss["loss = (q_values - target_q)^2"]
        Backward["loss.backward()"]
        OptimizerStep["optimizer.step()"]
    end
    
    subgraph "Evaluation & Checkpointing"
        Evaluate["evaluate(model, eval_env, n_episodes)"]
        SaveCheckpoint["save_checkpoint(episode, model)"]
        CheckGoal{"reached goal?"}
    end
    
    InitEnv --> InitModel --> InitOptimizer --> InitStrategy --> InitBuffer
    InitBuffer --> Reset
    Reset --> InteractionStep
    InteractionStep --> SelectAction
    SelectAction --> EnvStep
    EnvStep --> TrackMetrics
    TrackMetrics --> StoreExp
    StoreExp --> CheckTerminal
    CheckTerminal -->|No| InteractionStep
    CheckTerminal -->|Yes| OptimizeModel
    OptimizeModel --> Evaluate
    Evaluate --> SaveCheckpoint
    SaveCheckpoint --> CheckGoal
    CheckGoal -->|No| Reset
    CheckGoal -->|Yes| End["Training Complete"]
    
    style InteractionStep fill:#f0f0f0
    style OptimizeModel fill:#f0f0f0
    style Evaluate fill:#f0f0f0
```

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:449-502](), [notebooks/chapter_09/chapter-09.ipynb:39-116](), [notebooks/chapter_11/chapter-11.ipynb:432-538]()

---

## Value-Based Deep RL (Chapters 8-10)

Value-based deep RL methods use neural networks to approximate Q-value functions. This section covers NFQ (Chapter 8), DQN and Double DQN (Chapter 9), and improvements including Dueling DQN and Prioritized Experience Replay (Chapter 10).

### Neural Network Architectures for Value Functions

#### FCQ: Fully Connected Q-Network

The `FCQ` class implements a standard fully connected neural network for approximating action-value functions Q(s, a). It outputs Q-values for all actions given a state.

| Component | Description |
|-----------|-------------|
| **Input** | State vector of dimension `input_dim` |
| **Hidden Layers** | Configurable fully connected layers with ReLU activation |
| **Output** | Q-values for each action (dimension `output_dim`) |
| **Device Management** | Automatically uses GPU if available (`cuda:0`) |

```python
# Architecture: state -> fc1 -> relu -> fc2 -> relu -> ... -> output
# Example: (4,) -> 32 -> 32 -> 2 for CartPole
```

**Key Methods:**
- `forward(state)`: Computes Q-values for all actions
- `_format(state)`: Converts numpy arrays to PyTorch tensors on correct device
- `load(experiences)`: Batch loads replay buffer experiences to device

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:305-356](), [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:283-335]()

#### FCDuelingQ: Dueling Network Architecture

`FCDuelingQ` implements the Dueling DQN architecture, which decomposes Q-values into state value V(s) and advantage function A(s,a): Q(s,a) = V(s) + (A(s,a) - mean(A(s,·))).

```mermaid
graph LR
    Input["State<br/>input_dim"] --> SharedLayers["Shared FC Layers<br/>hidden_dims[0:split]"]
    SharedLayers --> ValueStream["Value Stream<br/>hidden_dims[split:]"]
    SharedLayers --> AdvantageStream["Advantage Stream<br/>hidden_dims[split:]"]
    ValueStream --> ValueOutput["V(s)<br/>output: 1"]
    AdvantageStream --> AdvantageOutput["A(s,a)<br/>output: nA"]
    ValueOutput --> Combine["Q(s,a) = V(s) + A(s,a) - mean(A)"]
    AdvantageOutput --> Combine
    Combine --> QValues["Q-values<br/>output_dim"]
    
    style Combine fill:#f0f0f0
```

The advantage of this architecture is that it can learn which states are valuable independent of the action, improving learning efficiency when many actions have similar values.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:1-100]() (implementation details in cells after line 335)

### DQN: Deep Q-Networks

The `DQN` class implements the foundational Deep Q-Network algorithm with experience replay and a separate target network for stable learning.

#### Core Components

```mermaid
graph TB
    subgraph "DQN Architecture"
        OnlineModel["online_model<br/>FCQ(nS, nA)"]
        TargetModel["target_model<br/>FCQ(nS, nA)"]
        Buffer["replay_buffer<br/>ReplayBuffer(max_size, batch_size)"]
        Strategy["training_strategy<br/>EGreedyExpStrategy"]
    end
    
    subgraph "Training Cycle"
        Sample["sample from buffer"]
        ComputeTarget["target_q = r + gamma * target_model.max(s')"]
        ComputeQ["q = online_model(s)[a]"]
        Loss["loss = MSE(q, target_q)"]
        Update["optimizer.step()"]
        SyncTarget["update_network(target_model, online_model, tau)"]
    end
    
    OnlineModel --> ComputeQ
    TargetModel --> ComputeTarget
    Buffer --> Sample
    Sample --> ComputeTarget
    Sample --> ComputeQ
    ComputeQ --> Loss
    ComputeTarget --> Loss
    Loss --> Update
    Update --> OnlineModel
    OnlineModel -.->|periodically| SyncTarget
    SyncTarget -.-> TargetModel
    
    style Loss fill:#f0f0f0
    style SyncTarget fill:#f0f0f0
```

#### Key Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `optimize_model()` | Samples batch, computes TD error, updates online network | Implementation in notebooks |
| `interaction_step(state, env)` | Selects action, executes in env, stores experience | Shared pattern across agents |
| `update_network(target, online, tau)` | Soft or hard update of target network | Parameter synchronization |
| `train()` | Main training loop with episode management | Standard training interface |

**Target Network Updates:**
- **Hard Update** (τ=1.0): `target_params = online_params` every N steps
- **Soft Update** (τ<1.0): `target_params = τ * online_params + (1-τ) * target_params` every step

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-50](), [README.md:113-118]()

### Double DQN: Addressing Overestimation Bias

`DDQN` improves upon DQN by decoupling action selection from action evaluation to reduce overestimation of Q-values. The key difference is in target computation:

**DQN:** `target = r + γ * max_a Q_target(s', a)`

**DDQN:** `target = r + γ * Q_target(s', argmax_a Q_online(s', a))`

The online network selects the action, but the target network evaluates it. This simple change significantly improves stability and performance.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-50](), [README.md:113-118]()

### Dueling DDQN and Prioritized Experience Replay

Chapter 10 introduces two major improvements: the Dueling architecture (covered above) and Prioritized Experience Replay (PER).

#### Prioritized Experience Replay

Instead of uniform sampling from the replay buffer, PER samples experiences based on their TD error magnitude, focusing learning on more "surprising" transitions.

**PrioritizedReplayBuffer Key Features:**
- **Priority Calculation:** `priority = |TD_error| + ε` where ε prevents zero priorities
- **Sampling:** Probability ∝ priority^α (α controls prioritization strength)
- **Importance Sampling Weights:** `weight = (N * P(i))^(-β)` corrects for bias
- **Priority Updates:** After each optimization, update priorities based on new TD errors

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| α (alpha) | 0.6 | Controls how much prioritization to use (0=uniform, 1=greedy) |
| β (beta) | 0.4→1.0 | Anneals from 0.4 to 1.0 to correct importance sampling bias |
| ε (epsilon) | 1e-5 | Small constant to ensure non-zero priorities |

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:1-100](), [README.md:119-124]()

### Action Selection Strategies

Deep RL agents use various exploration strategies during training. All strategies implement a `select_action(model, state)` method.

```mermaid
graph TB
    Strategy["Strategy Base"]
    
    Greedy["GreedyStrategy<br/>action = argmax Q(s,a)"]
    EGreedy["EGreedyStrategy<br/>epsilon-greedy with fixed ε"]
    EGreedyLinear["EGreedyLinearStrategy<br/>ε decays linearly"]
    EGreedyExp["EGreedyExpStrategy<br/>ε decays exponentially"]
    SoftMax["SoftMaxStrategy<br/>Boltzmann exploration"]
    NormalNoise["NormalNoiseStrategy<br/>Gaussian noise (continuous)"]
    
    Strategy -.-> Greedy
    Strategy -.-> EGreedy
    Strategy -.-> EGreedyLinear
    Strategy -.-> EGreedyExp
    Strategy -.-> SoftMax
    Strategy -.-> NormalNoise
    
    Greedy --> DiscreteActions["For Discrete Actions"]
    EGreedy --> DiscreteActions
    EGreedyLinear --> DiscreteActions
    EGreedyExp --> DiscreteActions
    SoftMax --> DiscreteActions
    NormalNoise --> ContinuousActions["For Continuous Actions"]
```

#### Strategy Implementations

**GreedyStrategy** [notebooks/chapter_09/chapter-09.ipynb:342-350]()
- Pure exploitation: always select best action
- Used during evaluation

**EGreedyStrategy** [notebooks/chapter_09/chapter-09.ipynb:358-375]()
- With probability ε: random action
- With probability 1-ε: best action
- Fixed epsilon throughout training

**EGreedyLinearStrategy** [notebooks/chapter_10/chapter-10.ipynb:384-413]()
- ε linearly decays: `ε = (init_ε - min_ε) * (1 - t/max_steps) + min_ε`
- Gradual shift from exploration to exploitation

**EGreedyExpStrategy** [notebooks/chapter_10/chapter-10.ipynb:421-450]()
- ε decays exponentially using pre-computed schedule
- Faster initial decay, slower later

**SoftMaxStrategy** [notebooks/chapter_10/chapter-10.ipynb:458-493]()
- Samples actions proportionally to `exp(Q(s,a) / temperature)`
- Temperature decays to anneal exploration

**NormalNoiseStrategy** [notebooks/chapter_12/chapter-12.ipynb:507-520]()
- For continuous actions: `action = μ(s) + N(0, σ²)`
- Used with deterministic policy gradients (DDPG, TD3)

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-375](), [notebooks/chapter_10/chapter-10.ipynb:384-493](), [notebooks/chapter_12/chapter-12.ipynb:507-520]()

### Replay Buffer Implementation

The `ReplayBuffer` class stores and samples experience tuples `(s, a, r, s', done)` for off-policy learning.

#### Structure and Usage

```mermaid
graph TB
    subgraph "ReplayBuffer Storage"
        SSMem["ss_mem: np.ndarray[max_size]<br/>stores states"]
        ASMem["as_mem: np.ndarray[max_size]<br/>stores actions"]
        RSMem["rs_mem: np.ndarray[max_size]<br/>stores rewards"]
        PSMem["ps_mem: np.ndarray[max_size]<br/>stores next_states"]
        DSMem["ds_mem: np.ndarray[max_size]<br/>stores dones"]
    end
    
    subgraph "Operations"
        Store["store(s, a, r, s', done)<br/>circular buffer overwrites"]
        Sample["sample(batch_size)<br/>uniform random sampling"]
        Len["__len__()<br/>returns current size"]
    end
    
    Store --> SSMem
    Store --> ASMem
    Store --> RSMem
    Store --> PSMem
    Store --> DSMem
    
    SSMem --> Sample
    ASMem --> Sample
    RSMem --> Sample
    PSMem --> Sample
    DSMem --> Sample
    
    Sample --> BatchExperiences["batch experiences<br/>returned as numpy arrays"]
```

**Key Features:**
- **Circular Buffer:** Oldest experiences overwritten when full
- **Random Sampling:** Breaks temporal correlations
- **Vectorized Returns:** Returns stacked numpy arrays for efficiency

**Initialization:**
```python
buffer = ReplayBuffer(max_size=100000, batch_size=64)
buffer.store((state, action, reward, next_state, done))
experiences = buffer.sample()  # Returns tuple of 5 numpy arrays
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-100]() (cells implementing ReplayBuffer), [notebooks/chapter_12/chapter-12.ipynb:436-480]()

---

## Policy-Based Deep RL (Chapters 11-12)

Policy-based methods directly parameterize and optimize the policy π(a|s) using neural networks, rather than learning Q-values. This section covers policy gradient methods (REINFORCE, VPG) and actor-critic algorithms (A3C, A2C, DDPG, TD3, SAC, PPO).

### Policy Network Architectures

#### FCDAP: Fully Connected Discrete Action Policy

`FCDAP` implements a stochastic policy for discrete action spaces, outputting logits that parameterize a categorical distribution.

```mermaid
graph LR
    State["State<br/>input_dim"] --> InputLayer["Linear(input_dim, hidden[0])"]
    InputLayer --> Activation1["ReLU"]
    Activation1 --> HiddenLayers["Hidden Layers<br/>with ReLU"]
    HiddenLayers --> OutputLayer["Linear(hidden[-1], nA)"]
    OutputLayer --> Logits["Logits<br/>unbounded real values"]
    Logits --> CategoricalDist["Categorical Distribution<br/>softmax(logits)"]
    CategoricalDist --> SampleAction["action ~ π(·|s)"]
    CategoricalDist --> LogProb["log π(a|s)"]
    CategoricalDist --> Entropy["H(π(·|s))"]
    
    style CategoricalDist fill:#f0f0f0
```

**Key Methods:**
- `forward(state)`: Returns logits for all actions
- `full_pass(state)`: Samples action and returns `(action, is_exploratory, log_prob, entropy)`
- `select_action(state)`: Samples action from policy
- `select_greedy_action(state)`: Returns argmax of policy

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391]()

#### FCDP: Fully Connected Deterministic Policy

`FCDP` implements a deterministic policy μ(s) for continuous action spaces, used in DDPG and TD3. It outputs continuous actions directly.

**Architecture Details:**
- Output layer uses `tanh` activation
- Actions rescaled from [-1, 1] to environment bounds [env_min, env_max]
- Rescaling: `action = (tanh_output - nn_min) * (env_max - env_min) / (nn_max - nn_min) + env_min`

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:371-428]()

#### FCQV: Fully Connected Q-Value Critic

`FCQV` is a critic network for actor-critic methods, taking both state and action as input to output Q(s, a).

```mermaid
graph LR
    State["State<br/>input_dim"] --> InputLayer["Linear(input_dim, hidden[0])"]
    InputLayer --> Activation1["ReLU"]
    Action["Action<br/>output_dim"] --> Concatenate["Concatenate"]
    Activation1 --> Concatenate
    Concatenate --> Hidden["Hidden Layers"]
    Hidden --> Output["Linear(hidden[-1], 1)"]
    Output --> QValue["Q(s, a)"]
    
    style Concatenate fill:#f0f0f0
```

Action is concatenated after the first hidden layer, allowing the network to learn action-dependent features.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:307-363]()

### REINFORCE: Monte Carlo Policy Gradient

`REINFORCE` is the fundamental policy gradient algorithm that uses complete episode returns to update the policy.

#### Algorithm Structure

```mermaid
graph TB
    subgraph "Episode Rollout"
        Init["Initialize episode"]
        SelectAction["action, log_prob ~ π(·|s)"]
        EnvStep["s', r, done = env.step(a)"]
        Store["store (s, a, r, log_prob)"]
        CheckDone{"done?"}
    end
    
    subgraph "Optimization"
        ComputeReturns["G_t = Σ γ^k * r_{t+k}<br/>for all t"]
        ComputeLoss["loss = -Σ G_t * log π(a_t|s_t)"]
        Backward["loss.backward()"]
        Update["optimizer.step()"]
    end
    
    Init --> SelectAction
    SelectAction --> EnvStep
    EnvStep --> Store
    Store --> CheckDone
    CheckDone -->|No| SelectAction
    CheckDone -->|Yes| ComputeReturns
    ComputeReturns --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> Update
    
    style ComputeReturns fill:#f0f0f0
    style ComputeLoss fill:#f0f0f0
```

**Key Characteristics:**
- **Monte Carlo:** Uses complete episode returns (high variance, unbiased)
- **On-Policy:** Learns from actions sampled from current policy
- **No Critic:** Directly uses returns as "rewards-to-go"

**Implementation:** The `optimize_model()` method computes discounted returns and performs gradient ascent:

```python
# Compute discounted returns
discounts = np.logspace(0, T, num=T, base=gamma, endpoint=False)
returns = [np.sum(discounts[:T-t] * rewards[t:]) for t in range(T)]

# Policy gradient: -E[G_t * log π(a_t|s_t)]
policy_loss = -(discounts * returns * log_probs).mean()
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:399-609](), [README.md:125-134]()

### VPG: Vanilla Policy Gradient with Baseline

VPG improves REINFORCE by using a value function baseline to reduce variance while maintaining unbiasedness:

**REINFORCE gradient:** ∇J = E[G_t * ∇ log π(a_t|s_t)]

**VPG gradient:** ∇J = E[(G_t - V(s_t)) * ∇ log π(a_t|s_t)]

The baseline V(s_t) reduces variance without introducing bias because E[V(s_t) * ∇ log π(a_t|s_t)] = 0.

**Sources:** [README.md:125-134]()

### Actor-Critic Methods

Actor-critic methods combine policy gradients (actor) with value function approximation (critic). The critic evaluates actions, and the actor improves the policy based on critic feedback.

#### A3C: Asynchronous Advantage Actor-Critic

A3C uses multiple parallel workers to collect experience asynchronously, with each worker updating shared global networks.

**Key Features:**
- **Advantage Function:** A(s, a) = Q(s, a) - V(s) ≈ r + γV(s') - V(s)
- **Asynchronous Updates:** Multiple environments in parallel
- **Entropy Regularization:** Encourages exploration

#### A2C: Advantage Actor-Critic (Synchronous)

A2C is a synchronous variant of A3C where all workers finish their rollouts before updating, providing more stable gradients.

#### GAE: Generalized Advantage Estimation

GAE provides a way to trade off bias and variance in advantage estimation:

A^GAE(γ, λ) = Σ (γλ)^k δ_{t+k} where δ_t = r_t + γV(s_{t+1}) - V(s_t)

**Sources:** [README.md:125-134]()

### DDPG: Deep Deterministic Policy Gradient

DDPG extends DQN to continuous action spaces by learning a deterministic policy μ(s) and using a critic Q(s, a) to guide policy improvement.

#### Architecture

```mermaid
graph TB
    subgraph "Actor Networks"
        OnlineActor["online_policy_model<br/>FCDP(nS, action_bounds)"]
        TargetActor["target_policy_model<br/>FCDP(nS, action_bounds)"]
    end
    
    subgraph "Critic Networks"
        OnlineCritic["online_value_model<br/>FCQV(nS + nA, 1)"]
        TargetCritic["target_value_model<br/>FCQV(nS + nA, 1)"]
    end
    
    subgraph "Training"
        State["state s"]
        Action["a = μ(s) + noise"]
        QValue["Q(s, a)"]
        
        State --> OnlineActor
        OnlineActor --> Action
        State --> OnlineCritic
        Action --> OnlineCritic
        OnlineCritic --> QValue
        
        CriticLoss["critic_loss = MSE(Q(s,a), r + γQ'(s', μ'(s')))"]
        ActorLoss["actor_loss = -mean(Q(s, μ(s)))"]
    end
    
    OnlineActor -.->|soft update| TargetActor
    OnlineCritic -.->|soft update| TargetCritic
    
    QValue --> CriticLoss
    QValue --> ActorLoss
    
    style CriticLoss fill:#f0f0f0
    style ActorLoss fill:#f0f0f0
```

**Key Concepts:**
- **Deterministic Policy Gradient:** ∇J ≈ E[∇_a Q(s,a)|_{a=μ(s)} * ∇_θ μ(s)]
- **Exploration:** Add Gaussian noise to actions during training
- **Target Networks:** Both actor and critic have target networks for stability
- **Soft Updates:** τ = 0.001 typically, smoothly tracking online networks

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:1-100](), [README.md:135-141]()

### TD3: Twin Delayed DDPG

TD3 improves DDPG with three key modifications:

| Modification | Purpose | Implementation |
|--------------|---------|----------------|
| **Twin Critics** | Use two critics, take minimum to reduce overestimation | `Q = min(Q1(s,a), Q2(s,a))` |
| **Delayed Policy Updates** | Update actor less frequently than critic | Update policy every `d` critic updates |
| **Target Policy Smoothing** | Add noise to target actions for regularization | `a' = clip(μ'(s') + noise, bounds)` |

These changes significantly improve stability and performance over DDPG, especially in challenging continuous control tasks.

**Sources:** [README.md:135-141]()

### SAC: Soft Actor-Critic

SAC maximizes both expected return and entropy, encouraging exploration:

J(π) = E[Σ r_t + α H(π(·|s_t))]

where H is entropy and α controls the exploration-exploitation trade-off.

**Key Features:**
- **Entropy Maximization:** Built into objective, automatic exploration
- **Off-Policy:** Uses replay buffer for sample efficiency
- **Stochastic Policy:** Outputs distribution even for continuous actions
- **Auto-Tuning α:** Can learn temperature parameter automatically

**Sources:** [README.md:135-141]()

### PPO: Proximal Policy Optimization

PPO constrains policy updates to a "trust region" to prevent destructive large updates:

L^CLIP(θ) = E[min(r_t(θ) Â_t, clip(r_t(θ), 1-ε, 1+ε) Â_t)]

where r_t(θ) = π_θ(a|s) / π_{θ_old}(a|s) is the probability ratio.

**Key Advantages:**
- **Simple Implementation:** No complex trust region calculations
- **Stable:** Prevents large policy changes
- **Sample Efficient:** Can reuse same data for multiple optimization epochs
- **Robust:** Works well across many environments

**Sources:** [README.md:135-141]()

---

## Environment Wrappers for Deep RL

Deep RL experiments use custom environment wrappers to modify reward structures for better learning dynamics.

### Custom CartPole Wrappers

```mermaid
graph LR
    BaseEnv["gym.make('CartPole-v1')"]
    
    BaseEnv --> Standard["Standard Wrapper<br/>reward = 1 per timestep"]
    BaseEnv --> Discounted["DiscountedCartPole<br/>reward = 0 normally, -1 on failure"]
    BaseEnv --> MC["MCCartPole<br/>reward = 0 normally, 500 on success"]
    
    Standard --> UseCase1["DQN, DDQN<br/>maximize timesteps"]
    Discounted --> UseCase2["NFQ<br/>minimize failures"]
    MC --> UseCase3["REINFORCE, VPG<br/>reach max steps"]
    
    style Discounted fill:#f9f9f9
    style MC fill:#f9f9f9
```

**DiscountedCartPole** [notebooks/chapter_11/chapter-11.ipynb:287-301]()
- Assigns reward of -1 when pole falls, 0 otherwise
- Encourages minimizing failures rather than maximizing time
- Used with value-based methods like NFQ

**MCCartPole** [notebooks/chapter_11/chapter-11.ipynb:309-327]()
- Assigns reward of 500 if episode ends successfully, 0 on failure
- Matches Monte Carlo return structure
- Used with REINFORCE and policy gradient methods

**RenderUint8** [notebooks/chapter_12/chapter-12.ipynb:284-292]()
- Converts rendered frames to uint8 format
- Required for video recording in PyBullet environments
- Simple wrapper for visualization compatibility

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:287-327](), [notebooks/chapter_12/chapter-12.ipynb:284-292]()

---

## Training Infrastructure and Utilities

All deep RL agents share common infrastructure for training management, evaluation, and result persistence.

### Common Training Interface

Every agent class implements a standard `train()` method signature:

```python
def train(self, make_env_fn, make_env_kargs, seed, gamma, 
          max_minutes, max_episodes, goal_mean_100_reward):
    # Returns: (result_array, final_eval_score, training_time, wallclock_time)
```

**Parameters:**
| Parameter | Purpose |
|-----------|---------|
| `make_env_fn` | Factory function for creating environments |
| `make_env_kargs` | Keyword arguments for environment creation |
| `seed` | Random seed for reproducibility |
| `gamma` | Discount factor |
| `max_minutes` | Maximum training wall-clock time |
| `max_episodes` | Maximum episodes before stopping |
| `goal_mean_100_reward` | Target performance (stops when achieved) |

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:432-538]()

### Evaluation and Checkpointing

#### evaluate() Method

```python
def evaluate(self, eval_policy_model, eval_env, n_episodes=1, greedy=True):
    # Returns: (mean_reward, std_reward)
```

Runs the trained policy without exploration for `n_episodes` to assess true performance.

#### Checkpointing Strategy

```mermaid
graph TB
    SaveAll["Save checkpoint every episode<br/>model.{episode}.tar"]
    Accumulate["Accumulate all checkpoints"]
    CleanUp["get_cleaned_checkpoints(n=5)"]
    Select["Select n evenly-spaced checkpoints"]
    Delete["Delete intermediate checkpoints"]
    Keep["Keep final checkpoint set"]
    
    SaveAll --> Accumulate
    Accumulate --> CleanUp
    CleanUp --> Select
    Select --> Delete
    Delete --> Keep
    
    style CleanUp fill:#f0f0f0
```

**Methods:**
- `save_checkpoint(episode, model)`: Saves model state dict to temporary directory
- `get_cleaned_checkpoints(n=5)`: Keeps only n evenly-spaced checkpoints, deletes rest
- `demo_last(n_episodes=3)`: Visualizes final trained policy
- `demo_progression(max_n_videos=5)`: Shows policy improvement over training

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:555-609]()

### Environment Factory Pattern

The `get_make_env_fn()` factory enables flexible environment configuration with wrappers and monitoring:

```python
make_env_fn, make_env_kargs = get_make_env_fn(env_name='CartPole-v1')
env = make_env_fn(
    **make_env_kargs, 
    seed=42, 
    render=True, 
    record=True,
    monitor_mode='evaluation',
    inner_wrappers=[DiscountedCartPole],
    outer_wrappers=[Monitor]
)
```

**Wrapper Application Order:**
1. Base environment created
2. Inner wrappers applied (modify environment dynamics)
3. Monitor wrapper applied (for video recording)
4. Outer wrappers applied (final transformations)

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:149-176](), [notebooks/chapter_11/chapter-11.ipynb:154-181]()

### Video Recording and Visualization

#### get_gif_html() Function

Converts recorded MP4 videos to GIFs and generates HTML for Jupyter display:

```python
html = get_gif_html(
    env_videos=env.videos,  # List of (video_path, meta_path) tuples
    title='Agent Progression',
    subtitle_eps=[0, 250, 500, 750],  # Episode labels
    max_n_videos=4
)
display(HTML(data=html))
```

**Processing Pipeline:**
1. MP4 → ffmpeg → PPM frames
2. PPM frames → ImageMagick convert → optimized GIF
3. GIF → base64 encoding → HTML img tag

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:216-267](), [notebooks/chapter_11/chapter-11.ipynb:221-272]()

---

## Hyperparameters and Configuration Patterns

Deep RL algorithms have many hyperparameters. The notebooks demonstrate common configuration patterns for each algorithm family.

### Value-Based Method Configurations

| Algorithm | Learning Rate | Batch Size | Buffer Size | Target Update | Exploration |
|-----------|--------------|------------|-------------|---------------|-------------|
| **NFQ** | 0.001 | 64 | Episode-based | N/A | ε=0.1 |
| **DQN** | 0.001 | 64 | 100,000 | Every 10 episodes | ε: 1.0→0.01 (exp) |
| **DDQN** | 0.001 | 64 | 100,000 | Every 10 episodes | ε: 1.0→0.01 (exp) |
| **Dueling DDQN** | 0.0001 | 64 | 100,000 | τ=0.001 (soft) | ε: 1.0→0.01 (exp) |
| **PER** | 0.0001 | 64 | 100,000 | τ=0.001 (soft) | ε: 1.0→0.01 (exp) |

### Policy-Based Method Configurations

| Algorithm | Actor LR | Critic LR | Hidden Dims | γ | Special Parameters |
|-----------|----------|-----------|-------------|---|--------------------|
| **REINFORCE** | 0.0005 | N/A | (128, 64) | 1.0 | N/A |
| **VPG** | 0.0005 | 0.001 | (128, 64) | 0.99 | N/A |
| **A3C** | 0.0005 | 0.001 | (128, 64) | 0.99 | n_workers=8 |
| **DDPG** | 0.0001 | 0.001 | (400, 300) | 0.99 | τ=0.001, noise_σ=0.1 |
| **TD3** | 0.0001 | 0.001 | (400, 300) | 0.99 | τ=0.005, policy_delay=2 |
| **SAC** | 0.0003 | 0.0003 | (256, 256) | 0.99 | α=0.2 (auto-tune) |
| **PPO** | 0.0003 | 0.0003 | (64, 64) | 0.99 | ε_clip=0.2, epochs=10 |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-100](), [notebooks/chapter_11/chapter-11.ipynb:669-698](), [notebooks/chapter_12/chapter-12.ipynb:1-200]()

---

## Results Organization

Deep RL experiments save results to the `notebooks/results/` directory, organized by algorithm:

```
notebooks/results/
├── dqn/
│   ├── max_rt.npy
│   ├── mean_rt.npy
│   └── min_rt.npy
├── ddqn/
│   ├── max_rt.npy
│   └── ...
├── per/
├── ddpg/
└── dueling_ddqn/
```

**Metric Files:**
- `max_rt.npy`: Maximum return across seeds
- `mean_rt.npy`: Mean return across seeds
- `min_rt.npy`: Minimum return across seeds
- Similar files for other metrics (timesteps, evaluation scores)

For detailed information on results analysis and visualization, see [Results and Data Management](#5).

**Sources:** [notebooks/results/ddqn/](), [notebooks/results/per/](), [README.md:97-98]()

---

# Page: Value-Based Deep RL (Chapters 8-10)

# Value-Based Deep RL (Chapters 8-10)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This section documents the value-based deep reinforcement learning implementations covering Chapters 8, 9, and 10 of the book. These chapters introduce neural network function approximation for Q-learning, progressing from a baseline Neural Fitted Q-iteration (NFQ) algorithm through modern improvements including experience replay, target networks, double Q-learning, dueling architectures, and prioritized experience replay.

For classical tabular RL methods, see [Classical Reinforcement Learning (Chapters 2-7)](#3). For policy-based deep RL methods, see [Policy-Based Deep RL (Chapters 11-12)](#4.2). For details on specific components like network architectures, see [Neural Network Architectures](#4.1.1), action strategies see [Action Selection Strategies](#4.1.4), and replay buffers see [Replay Buffer Implementation](#4.1.5).

**Sources:** [README.md:108-124](), [notebooks/chapter_08/chapter-08.ipynb:1-10](), [notebooks/chapter_09/chapter-09.ipynb:1-10](), [notebooks/chapter_10/chapter-10.ipynb:1-10]()

---

## Overview

Value-based deep RL extends classical Q-learning to continuous state spaces by replacing tabular Q-value representations with neural network function approximators. This enables solving problems with high-dimensional state spaces (e.g., images, continuous observations) that would be intractable with tabular methods.

### Progression of Algorithms

The three chapters follow a pedagogical progression:

| Chapter | Algorithm | Key Innovation | Primary Purpose |
|---------|-----------|----------------|-----------------|
| 8 | NFQ | Neural network Q-function | Baseline deep Q-learning |
| 9 | DQN | Experience replay + target network | Stabilize training |
| 9 | DDQN | Double Q-learning | Reduce overestimation bias |
| 10 | Dueling DQN | Value/advantage decomposition | Better value estimation |
| 10 | PER | Prioritized sampling | Sample efficiency |

```mermaid
graph TB
    TabularQ["Tabular Q-Learning<br/>(Chapters 6-7)"]
    NFQ["NFQ<br/>notebooks/chapter_08/<br/>chapter-08.ipynb"]
    DQN["DQN<br/>notebooks/chapter_09/<br/>chapter-09.ipynb"]
    DDQN["DDQN<br/>notebooks/chapter_09/<br/>chapter-09.ipynb"]
    DuelingDQN["Dueling DQN<br/>notebooks/chapter_10/<br/>chapter-10.ipynb"]
    PER["PER<br/>notebooks/chapter_10/<br/>chapter-10.ipynb"]
    
    TabularQ -->|"Add neural network<br/>function approximation"| NFQ
    NFQ -->|"Add experience replay<br/>+ target network"| DQN
    DQN -->|"Add double Q-learning"| DDQN
    DDQN -->|"Decompose Q into<br/>V + A"| DuelingDQN
    DDQN -->|"Prioritize important<br/>transitions"| PER
    
    NFQ -.->|"FCQ network"| FCQNet["FCQ class"]
    DQN -.->|"FCQ network"| FCQNet
    DDQN -.->|"FCQ network"| FCQNet
    DuelingDQN -.->|"FCDuelingQ network"| FCDuelingQNet["FCDuelingQ class"]
    PER -.->|"FCDuelingQ network"| FCDuelingQNet
```

**Sources:** [README.md:108-124](), [notebooks/chapter_08/chapter-08.ipynb:296-632](), [notebooks/chapter_09/chapter-09.ipynb:273-2096](), [notebooks/chapter_10/chapter-10.ipynb:273-2120]()

---

## Architecture Overview

### System Components

All value-based deep RL implementations share a common architecture consisting of neural networks, action selection strategies, replay buffers, and training algorithms. The following diagram maps these conceptual components to their concrete implementations:

```mermaid
graph TB
    subgraph "Neural Networks"
        FCQ["FCQ<br/>notebooks/chapter_09/<br/>chapter-09.ipynb:282-334"]
        FCDuelingQ["FCDuelingQ<br/>notebooks/chapter_10/<br/>chapter-10.ipynb:553-606"]
    end
    
    subgraph "Action Selection Strategies"
        Greedy["GreedyStrategy<br/>notebooks/chapter_09/<br/>chapter-09.ipynb:342-350"]
        EGreedy["EGreedyStrategy<br/>notebooks/chapter_09/<br/>chapter-09.ipynb:358-375"]
        EGreedyLinear["EGreedyLinearStrategy<br/>notebooks/chapter_10/<br/>chapter-10.ipynb:384-412"]
        EGreedyExp["EGreedyExpStrategy<br/>notebooks/chapter_10/<br/>chapter-10.ipynb:421-449"]
        SoftMax["SoftMaxStrategy<br/>notebooks/chapter_10/<br/>chapter-10.ipynb:458-492"]
    end
    
    subgraph "Replay Mechanisms"
        ReplayBuffer["ReplayBuffer<br/>notebooks/chapter_10/<br/>chapter-10.ipynb:501-544"]
    end
    
    subgraph "Algorithms"
        NFQAlg["NFQ class<br/>notebooks/chapter_08/<br/>chapter-08.ipynb:405-632"]
        DQNAlg["DQN class<br/>(implied in chapter-09)"]
        DDQNAlg["DDQN class<br/>(implied in chapter-09)"]
        DuelingDDQN["DuelingDDQN class<br/>notebooks/chapter_10/<br/>chapter-10.ipynb:615-1037"]
    end
    
    NFQAlg -->|"uses"| FCQ
    NFQAlg -->|"uses"| EGreedy
    
    DQNAlg -->|"uses"| FCQ
    DQNAlg -->|"uses"| ReplayBuffer
    DQNAlg -->|"uses"| EGreedy
    
    DDQNAlg -->|"uses"| FCQ
    DDQNAlg -->|"uses"| ReplayBuffer
    DDQNAlg -->|"uses"| EGreedy
    
    DuelingDDQN -->|"uses"| FCDuelingQ
    DuelingDDQN -->|"uses"| ReplayBuffer
    DuelingDDQN -->|"uses"| EGreedyExp
```

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:305-632](), [notebooks/chapter_09/chapter-09.ipynb:282-2096](), [notebooks/chapter_10/chapter-10.ipynb:283-1037]()

---

## Neural Network Architectures

### FCQ - Fully Connected Q-Network

The `FCQ` class implements a standard fully connected neural network for Q-value approximation. It takes a state as input and outputs Q-values for all actions.

**Key Features:**
- Configurable hidden layer dimensions (default: `(32, 32)`)
- Automatic GPU detection and device placement
- Built-in state formatting and experience loading utilities
- ReLU activation by default (configurable)

**Architecture:**
```
Input Layer → Hidden Layers (with activation) → Output Layer
   (nS)           (32 → 32)                         (nA)
```

**Implementation Details:**

The network is defined in [notebooks/chapter_09/chapter-09.ipynb:282-334](). Key methods include:

- `__init__(input_dim, output_dim, hidden_dims, activation_fc)`: Constructs network layers
- `_format(state)`: Converts numpy arrays to PyTorch tensors on the correct device
- `forward(state)`: Standard forward pass returning Q-values
- `load(experiences)`: Loads batch of experiences from replay buffer to device
- `numpy_float_to_device(variable)`: Utility for moving numpy arrays to GPU

```mermaid
graph LR
    State["State s<br/>(numpy array)"]
    Format["_format()<br/>Convert to tensor"]
    Input["Input Layer<br/>nn.Linear(nS, 32)"]
    Hidden1["Hidden Layer 1<br/>nn.Linear(32, 32)"]
    Output["Output Layer<br/>nn.Linear(32, nA)"]
    QValues["Q-values<br/>tensor[nA]"]
    
    State --> Format
    Format --> Input
    Input -->|"F.relu()"| Hidden1
    Hidden1 -->|"F.relu()"| Output
    Output --> QValues
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:283-335]()

### FCDuelingQ - Dueling Architecture

The `FCDuelingQ` class implements the dueling network architecture that decomposes Q-values into state value function V(s) and advantage function A(s,a):

**Q(s,a) = V(s) + (A(s,a) - mean(A(s,:)))**

This decomposition allows the network to learn which states are valuable independently of which actions are best, improving learning efficiency.

**Architecture:**
```
                    ┌─→ Value Head (1 output)
Input → Hidden Layers ┤
                    └─→ Advantage Head (nA outputs)
                              ↓
                        Q = V + (A - mean(A))
```

**Implementation:** [notebooks/chapter_10/chapter-10.ipynb:553-606]()

Key differences from `FCQ`:
- `self.output_value = nn.Linear(hidden_dims[-1], 1)`: Value stream
- `self.output_layer = nn.Linear(hidden_dims[-1], output_dim)`: Advantage stream
- In `forward()`: Combines streams using `q = v + a - a.mean(1, keepdim=True).expand_as(a)`

```mermaid
graph TB
    State["State Input"]
    SharedLayers["Shared Hidden Layers<br/>input_layer + hidden_layers"]
    ValueStream["Value Stream<br/>output_value<br/>→ V(s) [1]"]
    AdvStream["Advantage Stream<br/>output_layer<br/>→ A(s,a) [nA]"]
    Combine["Combine:<br/>Q = V + A - mean(A)"]
    QOut["Q-values [nA]"]
    
    State --> SharedLayers
    SharedLayers --> ValueStream
    SharedLayers --> AdvStream
    ValueStream --> Combine
    AdvStream --> Combine
    Combine --> QOut
```

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:553-606]()

---

## Action Selection Strategies

All strategies implement a `select_action(model, state)` method and track whether an exploratory action was taken via the `exploratory_action_taken` attribute.

### Strategy Comparison Table

| Strategy | Epsilon Decay | Exploration Type | Use Case | Implementation |
|----------|---------------|------------------|----------|----------------|
| `GreedyStrategy` | None | Pure exploitation | Evaluation only | [chapter-09.ipynb:342-350]() |
| `EGreedyStrategy` | Fixed | ε-greedy | Simple baseline | [chapter-09.ipynb:358-375]() |
| `EGreedyLinearStrategy` | Linear | ε-greedy | Controlled decay | [chapter-10.ipynb:384-412]() |
| `EGreedyExpStrategy` | Exponential | ε-greedy | Faster initial exploration | [chapter-10.ipynb:421-449]() |
| `SoftMaxStrategy` | Temperature decay | Boltzmann | Probabilistic action selection | [chapter-10.ipynb:458-492]() |

### GreedyStrategy

Pure greedy action selection, always choosing the action with highest Q-value. Used for evaluation, not training.

**Implementation:** [notebooks/chapter_09/chapter-09.ipynb:342-350]()

```python
def select_action(self, model, state):
    q_values = model(state).cpu().detach().data.numpy().squeeze()
    return np.argmax(q_values)
```

### EGreedyStrategy

Fixed epsilon greedy: with probability ε select random action, otherwise select greedy action.

**Implementation:** [notebooks/chapter_09/chapter-09.ipynb:358-375]()
**Parameters:** `epsilon=0.1` (default)

### EGreedyLinearStrategy

Linear epsilon decay from `init_epsilon` to `min_epsilon` over `max_steps`.

**Implementation:** [notebooks/chapter_10/chapter-10.ipynb:384-412]()
**Parameters:** 
- `init_epsilon=1.0`
- `min_epsilon=0.1`
- `max_steps=20000`

**Decay formula:**
```
epsilon(t) = max(min_epsilon, init_epsilon - (init_epsilon - min_epsilon) * t / max_steps)
```

### EGreedyExpStrategy

Exponential epsilon decay using logarithmically spaced values for faster initial decay.

**Implementation:** [notebooks/chapter_10/chapter-10.ipynb:421-449]()
**Parameters:**
- `init_epsilon=1.0`
- `min_epsilon=0.1`
- `decay_steps=20000`

Creates `epsilons` array using: `0.01 / np.logspace(-2, 0, decay_steps) - 0.01`

### SoftMaxStrategy

Temperature-based Boltzmann exploration. Actions selected probabilistically according to:
```
P(a|s) ∝ exp(Q(s,a) / temperature)
```

**Implementation:** [notebooks/chapter_10/chapter-10.ipynb:458-492]()
**Parameters:**
- `init_temp=1.0`
- `min_temp=0.3`
- `exploration_ratio=0.8`
- `max_steps=25000`

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-492](), [notebooks/chapter_10/chapter-10.ipynb:343-492]()

---

## Replay Buffer

### ReplayBuffer Class

The `ReplayBuffer` implements a circular buffer for storing and sampling agent experiences. This is a core component enabling off-policy learning in DQN and its variants.

**Implementation:** [notebooks/chapter_10/chapter-10.ipynb:501-544]()

**Key Components:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `ss_mem` | `np.ndarray` | States |
| `as_mem` | `np.ndarray` | Actions |
| `rs_mem` | `np.ndarray` | Rewards |
| `ps_mem` | `np.ndarray` | Next states (prime states) |
| `ds_mem` | `np.ndarray` | Done flags |
| `_idx` | `int` | Current insertion index |
| `size` | `int` | Current buffer size |

**Methods:**

1. `store(sample)`: Stores a single (s, a, r, s', done) transition
2. `sample(batch_size)`: Returns random batch of experiences
3. `__len__()`: Returns current buffer size

**Circular Buffer Behavior:**

```mermaid
graph LR
    subgraph "Buffer Storage"
        Mem0["Memory[0]"]
        Mem1["Memory[1]"]
        Mem2["Memory[2]"]
        MemDots["..."]
        MemN["Memory[max_size-1]"]
    end
    
    Store["store(sample)"]
    Index["_idx = _idx % max_size"]
    
    Store -->|"1. Write at _idx"| Mem0
    Store -->|"2. Increment _idx"| Index
    Index -->|"3. Wrap around"| Mem0
    
    Sample["sample(batch_size)"]
    Random["np.random.choice()"]
    Batch["Return batch"]
    
    Sample --> Random
    Random --> Mem0
    Random --> Mem1
    Random --> MemN
    Mem0 --> Batch
    Mem1 --> Batch
    MemN --> Batch
```

**Usage Pattern:**
```python
# Initialize
replay_buffer = ReplayBuffer(max_size=10000, batch_size=64)

# Store experience
experience = (state, action, reward, next_state, done)
replay_buffer.store(experience)

# Sample batch
experiences = replay_buffer.sample()  # Returns tuple of 5 arrays
states, actions, rewards, next_states, dones = experiences
```

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:501-544]()

---

## Algorithm Implementations

### Neural Fitted Q-Iteration (NFQ)

NFQ is the baseline deep Q-learning algorithm that trains a neural network to approximate Q-values without experience replay or target networks.

**Implementation:** [notebooks/chapter_08/chapter-08.ipynb:405-632]()

**Training Loop Structure:**

```mermaid
graph TB
    Init["Initialize:<br/>- online_model<br/>- value_optimizer<br/>- training_strategy<br/>- experiences = []"]
    Episode["Episode Loop"]
    Reset["env.reset()"]
    Step["interaction_step():<br/>- Select action<br/>- Execute in env<br/>- Store in experiences[]"]
    CheckBatch{"len(experiences)<br/>>= batch_size?"}
    Optimize["Batch Update Loop:<br/>for _ in range(epochs):<br/>  optimize_model()"]
    ClearExp["experiences.clear()"]
    Terminal{"is_terminal?"}
    Evaluate["evaluate()<br/>save_checkpoint()"]
    Done{"Training<br/>complete?"}
    
    Init --> Episode
    Episode --> Reset
    Reset --> Step
    Step --> CheckBatch
    CheckBatch -->|"Yes"| Optimize
    Optimize --> ClearExp
    ClearExp --> Terminal
    CheckBatch -->|"No"| Terminal
    Terminal -->|"No"| Step
    Terminal -->|"Yes"| Evaluate
    Evaluate --> Done
    Done -->|"No"| Episode
    Done -->|"Yes"| End["Return results"]
```

**Key Characteristics:**

1. **No experience replay buffer**: Experiences accumulated during episode, then batch updated
2. **No target network**: Single network used for both current Q and target Q
3. **Multiple epochs per batch**: `epochs` parameter controls number of gradient updates per batch

**optimize_model() Logic:**
```
1. max_a_q_sp = online_model(next_states).detach().max(1)[0]
2. target_q_s = rewards + gamma * max_a_q_sp * (1 - is_terminals)
3. q_sa = online_model(states).gather(1, actions)
4. td_errors = q_sa - target_q_s
5. value_loss = td_errors.pow(2).mul(0.5).mean()
6. Backpropagate and update
```

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:405-632]()

### Deep Q-Network (DQN)

DQN adds experience replay and target networks to stabilize training. While not explicitly defined as a separate class in chapter 9, the implementation patterns are demonstrated.

**Key Innovations:**

1. **Experience Replay**: Store transitions in `ReplayBuffer`, sample random minibatches
2. **Target Network**: Separate network for computing target Q-values, updated periodically
3. **Fixed Q-targets**: Target network provides stable targets during training

**Target Network Update:**
```python
# Soft update (tau mixing)
for target, online in zip(target_model.parameters(), online_model.parameters()):
    target.data.copy_(tau * online.data + (1.0 - tau) * target.data)
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:273-2096]()

### Double Deep Q-Network (DDQN)

DDQN addresses overestimation bias in DQN by using the online network to select actions and the target network to evaluate them.

**Key Modification in optimize_model():**

Standard DQN:
```python
max_a_q_sp = target_model(next_states).detach().max(1)[0]
```

Double DQN:
```python
argmax_a_q_sp = online_model(next_states).max(1)[1]  # Online selects action
q_sp = target_model(next_states).detach()             # Target evaluates
max_a_q_sp = q_sp[np.arange(batch_size), argmax_a_q_sp]  # Select Q-value
```

This decoupling reduces the overestimation bias inherent in standard Q-learning.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:273-2096]()

### Dueling DDQN

The `DuelingDDQN` class combines the dueling architecture with double Q-learning and experience replay.

**Implementation:** [notebooks/chapter_10/chapter-10.ipynb:615-1037]()

**Class Structure:**

```mermaid
graph TB
    subgraph "Initialization Parameters"
        RBFn["replay_buffer_fn"]
        VMFn["value_model_fn"]
        VOFn["value_optimizer_fn"]
        VOLR["value_optimizer_lr"]
        MaxGrad["max_gradient_norm"]
        TrainStrat["training_strategy_fn"]
        EvalStrat["evaluation_strategy_fn"]
        Warmup["n_warmup_batches"]
        TargetUpdate["update_target_every_steps"]
        Tau["tau (soft update)"]
    end
    
    subgraph "Core Methods"
        Train["train():<br/>Main training loop"]
        OptModel["optimize_model():<br/>Double DQN update"]
        IntStep["interaction_step():<br/>Environment interaction"]
        UpdateNet["update_network():<br/>Soft target update"]
        Eval["evaluate():<br/>Policy evaluation"]
        SaveCkpt["save_checkpoint():<br/>Model persistence"]
    end
    
    subgraph "Training State"
        OnlineModel["online_model<br/>(FCDuelingQ)"]
        TargetModel["target_model<br/>(FCDuelingQ)"]
        ReplayBuf["replay_buffer<br/>(ReplayBuffer)"]
        Metrics["episode_reward<br/>episode_timestep<br/>evaluation_scores"]
    end
    
    Train --> IntStep
    Train --> OptModel
    Train --> UpdateNet
    Train --> Eval
    Train --> SaveCkpt
    
    IntStep --> ReplayBuf
    OptModel --> OnlineModel
    OptModel --> TargetModel
    UpdateNet --> TargetModel
```

**optimize_model() Implementation:**

[notebooks/chapter_10/chapter-10.ipynb:638-655]()

Key steps:
1. **Action selection** (online network): `argmax_a_q_sp = self.online_model(next_states).max(1)[1]`
2. **Q-value evaluation** (target network): `q_sp = self.target_model(next_states).detach()`
3. **Target computation**: `target_q_sa = rewards + gamma * max_a_q_sp * (1 - is_terminals)`
4. **Loss computation**: `value_loss = td_error.pow(2).mul(0.5).mean()`
5. **Gradient clipping**: `torch.nn.utils.clip_grad_norm_(self.online_model.parameters(), max_gradient_norm)`

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:615-1037]()

### Prioritized Experience Replay (PER)

While PER is mentioned in the chapter title and README, the provided notebook excerpts focus on Dueling DDQN. PER would modify the `ReplayBuffer` to:

1. Store priority values alongside experiences
2. Sample proportionally to priority (typically TD error magnitude)
3. Apply importance sampling weights to correct bias

**Expected modifications:**
- `store(sample, priority)`: Store experience with priority
- `sample()`: Sample based on priorities, return importance sampling weights
- Update priorities after each optimization step based on new TD errors

**Sources:** [README.md:120-124](), [notebooks/chapter_10/chapter-10.ipynb:1-50]()

---

## Training and Evaluation Patterns

### Standard Training Loop

All algorithms follow a consistent training pattern implemented in their `train()` method:

```mermaid
graph TB
    Setup["Setup:<br/>1. Create environment<br/>2. Initialize networks<br/>3. Initialize optimizer<br/>4. Initialize strategies<br/>5. Initialize replay buffer"]
    
    EpisodeLoop["Episode Loop"]
    EpisodeStart["Episode Start:<br/>- Reset environment<br/>- Initialize episode metrics"]
    
    StepLoop["Step Loop"]
    Interact["interaction_step():<br/>- Select action<br/>- Execute in environment<br/>- Store experience<br/>- Update metrics"]
    
    CheckWarmup{"Replay buffer<br/>size > min_samples?"}
    Sample["Sample batch from<br/>replay buffer"]
    Optimize["optimize_model()<br/>with batch"]
    
    CheckUpdate{"Total steps %<br/>update_target_every?"}
    UpdateTarget["update_network()<br/>(soft update)"]
    
    CheckTerminal{"Episode<br/>done?"}
    
    EvalSave["Evaluate policy<br/>Save checkpoint<br/>Log metrics"]
    
    CheckDone{"Training<br/>complete?"}
    
    FinalEval["Final evaluation<br/>(100 episodes)"]
    Cleanup["Clean checkpoints<br/>Return results"]
    
    Setup --> EpisodeLoop
    EpisodeLoop --> EpisodeStart
    EpisodeStart --> StepLoop
    StepLoop --> Interact
    Interact --> CheckWarmup
    CheckWarmup -->|"Yes"| Sample
    CheckWarmup -->|"No"| CheckUpdate
    Sample --> Optimize
    Optimize --> CheckUpdate
    CheckUpdate -->|"Yes"| UpdateTarget
    CheckUpdate -->|"No"| CheckTerminal
    UpdateTarget --> CheckTerminal
    CheckTerminal -->|"No"| StepLoop
    CheckTerminal -->|"Yes"| EvalSave
    EvalSave --> CheckDone
    CheckDone -->|"No"| EpisodeLoop
    CheckDone -->|"Yes"| FinalEval
    FinalEval --> Cleanup
```

**Training Termination Conditions:**

1. `reached_max_minutes`: Wallclock time exceeds `max_minutes * 60`
2. `reached_max_episodes`: Episode count reaches `max_episodes`
3. `reached_goal_mean_reward`: Mean evaluation score over last 100 episodes exceeds `goal_mean_100_reward`

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:678-823]()

### Interaction Step

The `interaction_step()` method encapsulates one environment step:

**Implementation:** [notebooks/chapter_10/chapter-10.ipynb:657-667]()

```python
def interaction_step(self, state, env):
    # 1. Select action using training strategy
    action = self.training_strategy.select_action(self.online_model, state)
    
    # 2. Execute action in environment
    new_state, reward, is_terminal, info = env.step(action)
    
    # 3. Detect truncation vs. true failure
    is_truncated = 'TimeLimit.truncated' in info and info['TimeLimit.truncated']
    is_failure = is_terminal and not is_truncated
    
    # 4. Store experience
    experience = (state, action, reward, new_state, float(is_failure))
    self.replay_buffer.store(experience)
    
    # 5. Update episode metrics
    self.episode_reward[-1] += reward
    self.episode_timestep[-1] += 1
    self.episode_exploration[-1] += int(self.training_strategy.exploratory_action_taken)
    
    return new_state, is_terminal
```

**Key Detail:** The `is_failure` flag distinguishes between:
- **TimeLimit.truncated**: Episode ended due to time limit (not a true terminal state)
- **True failure**: Episode ended due to actual terminal condition (e.g., pole fell)

This distinction ensures correct bootstrapping in the Bellman update.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:657-667]()

### Evaluation Protocol

**evaluate() Method:** [notebooks/chapter_08/chapter-08.ipynb:566-576](), [notebooks/chapter_10/chapter-10.ipynb:825-835]()

```python
def evaluate(self, eval_policy_model, eval_env, n_episodes=1):
    rs = []
    for _ in range(n_episodes):
        s, d = eval_env.reset(), False
        rs.append(0)
        for _ in count():
            # Use evaluation strategy (typically greedy)
            a = self.evaluation_strategy.select_action(eval_policy_model, s)
            s, r, d, _ = eval_env.step(a)
            rs[-1] += r
            if d: break
    return np.mean(rs), np.std(rs)
```

**Usage:**
- Called after each training episode with `n_episodes=1`
- Called at end of training with `n_episodes=100` for final evaluation
- Uses `evaluation_strategy` (typically `GreedyStrategy`) not `training_strategy`

### Checkpoint Management

**save_checkpoint():** [notebooks/chapter_08/chapter-08.ipynb:629-631]()
```python
def save_checkpoint(self, episode_idx, model):
    torch.save(model.state_dict(), 
               os.path.join(self.checkpoint_dir, 'model.{}.tar'.format(episode_idx)))
```

**get_cleaned_checkpoints():** [notebooks/chapter_08/chapter-08.ipynb:578-596]()

Reduces stored checkpoints to `n_checkpoints=5` evenly spaced models:
1. Lists all `.tar` files in `checkpoint_dir`
2. Selects `n_checkpoints` linearly spaced episode indices
3. Deletes all other checkpoints
4. Returns dictionary mapping episode index to checkpoint path

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:566-631](), [notebooks/chapter_10/chapter-10.ipynb:825-1037]()

---

## Demonstration and Visualization

### Demo Methods

Both `demo_last()` and `demo_progression()` create videos of agent behavior at different training stages.

**demo_last():** [notebooks/chapter_08/chapter-08.ipynb:598-611]()

Shows the final trained agent:
1. Creates environment with `monitor_mode='evaluation'` and `record=True`
2. Loads last checkpoint
3. Runs `n_episodes=3` evaluation episodes
4. Converts videos to GIFs and returns HTML for notebook display

**demo_progression():** [notebooks/chapter_08/chapter-08.ipynb:613-627]()

Shows training progression:
1. Loads each of the 5 cleaned checkpoints sequentially
2. Runs 1 evaluation episode per checkpoint
3. Returns HTML showing progression from untrained to trained

**Visualization Utilities:**

- `get_videos_html()`: [notebooks/chapter_09/chapter-09.ipynb:184-208]() - Embeds MP4 videos
- `get_gif_html()`: [notebooks/chapter_09/chapter-09.ipynb:216-267]() - Converts videos to GIFs using ffmpeg and ImageMagick

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:598-627](), [notebooks/chapter_09/chapter-09.ipynb:184-267]()

---

## Results and Metrics

### Tracked Metrics

Each algorithm tracks the following metrics during training:

| Metric Array | Description | Updated When |
|--------------|-------------|--------------|
| `episode_reward` | Cumulative reward per episode | Each step |
| `episode_timestep` | Steps per episode | Each step |
| `episode_seconds` | Wall-clock time per episode | Episode end |
| `episode_exploration` | Count of exploratory actions per episode | Each step |
| `evaluation_scores` | Evaluation score per episode | Episode end |

### Result Storage Format

Training results are stored as numpy arrays in the `results/` directory:

**Directory Structure:**
```
results/
  ├── dqn/
  │   ├── max_rt.npy
  │   ├── mean_sec.npy
  │   └── ...
  ├── ddqn/
  │   ├── max_rt.npy
  │   └── ...
  ├── per/
  │   └── ...
  └── dueling_ddqn/
      └── ...
```

**File Naming Convention:**
- `max_rt`: Maximum return
- `mean_sec`: Mean seconds per episode
- `min_r`: Minimum reward
- Statistics computed over multiple seeds defined in `SEEDS = (12, 34, 56, 78, 90)`

**Result Array Structure:**

Returned by `train()` as shape `(max_episodes, 5)`:
```python
result[episode-1] = [
    total_step,           # Cumulative steps
    mean_100_reward,      # Mean training reward (last 100 episodes)
    mean_100_eval_score,  # Mean evaluation score (last 100 episodes)
    training_time,        # Cumulative training time (seconds)
    wallclock_elapsed     # Total elapsed time (seconds)
]
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:97-98](), [notebooks/chapter_10/chapter-10.ipynb:98-99]()

### Debug Output Format

Console output during training follows this pattern:

```
el HH:MM:SS, ep EEEE, ts TTTTTT, ar 10 RRR.R±RRR.R, 100 RRR.R±RRR.R, ex 100 EE.E±EE.E, ev RRR.R±RRR.R
```

Where:
- `el`: Elapsed time (HH:MM:SS)
- `ep`: Episode number (zero-indexed)
- `ts`: Total timesteps
- `ar 10`: Average reward over last 10 episodes (mean ± std)
- `100`: Average reward over last 100 episodes (mean ± std)
- `ex 100`: Exploration rate over last 100 episodes (mean ± std)
- `ev`: Evaluation score over last 100 episodes (mean ± std)

**Example:**
```
el 00:03:09, ep 2193, ts 191639, ar 10 183.6±094.2, 100 187.5±138.1, ex 100 0.3±0.1, ev 475.4±048.5
--> reached_goal_mean_reward ✓
```

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:536-553](), [notebooks/chapter_10/chapter-10.ipynb:788-813]()

---

## Common Utilities and Helpers

### Environment Creation

**get_make_env_fn():** [notebooks/chapter_09/chapter-09.ipynb:149-176]()

Factory function that returns environment creation function with configured parameters:

```python
make_env_fn, kargs = get_make_env_fn(**kargs)
env = make_env_fn(
    env_name='CartPole-v1',
    seed=seed,
    render=True,
    record=True,
    monitor_mode='evaluation',
    inner_wrappers=[DiscountedCartPole],  # Applied before Monitor
    outer_wrappers=None                     # Applied after Monitor
)
```

**Parameters:**
- `seed`: Random seed for reproducibility
- `render`: Enable rendering
- `record`: Enable video recording
- `monitor_mode`: Gym Monitor mode ('evaluation' or 'training')
- `inner_wrappers`: List of wrappers applied before Monitor
- `outer_wrappers`: List of wrappers applied after Monitor

### Environment Wrappers

**DiscountedCartPole:** [notebooks/chapter_08/chapter-08.ipynb:276-289]()

Modifies CartPole reward structure:
- Default: +1 reward per step
- Modified: 0 reward when upright, -1 when pole falls

This reward shaping makes the problem more suitable for NFQ training.

```python
class DiscountedCartPole(gym.Wrapper):
    def step(self, a):
        o, r, d, _ = self.env.step(a)
        (x, x_dot, theta, theta_dot) = o
        pole_fell = x < -threshold or x > threshold or 
                    theta < -angle or theta > angle
        r = -1 if pole_fell else 0
        return o, r, d, _
```

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:276-289](), [notebooks/chapter_09/chapter-09.ipynb:149-176]()

---

## Key Hyperparameters

### Typical Configurations

Based on the implementations across chapters 8-10:

| Parameter | NFQ | DQN/DDQN | Dueling DDQN |
|-----------|-----|----------|--------------|
| Hidden dimensions | (32, 32) | (32, 32) | (32, 32) |
| Learning rate | 0.001 | 0.001 | 0.001 |
| Batch size | Full episode | 64 | 64 |
| Replay buffer size | N/A | 10000 | 10000 |
| Gamma (γ) | 0.99 | 0.99 | 0.99 |
| Target update frequency | N/A | Variable | Variable |
| Tau (soft update) | N/A | 0.001-1.0 | 0.001-1.0 |
| Gradient clipping | None | 1.0 | 1.0 |
| Warmup batches | N/A | Variable | Variable |

**Exploration Strategy Defaults:**
- Training: `EGreedyExpStrategy(init_epsilon=1.0, min_epsilon=0.1, decay_steps=20000)`
- Evaluation: `GreedyStrategy()`

**Sources:** [notebooks/chapter_08/chapter-08.ipynb:1-632](), [notebooks/chapter_09/chapter-09.ipynb:1-2096](), [notebooks/chapter_10/chapter-10.ipynb:1-1037]()

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document details the neural network architectures used for value-based deep reinforcement learning in Chapters 8-10. Specifically, it covers the `FCQ` (Fully Connected Q-network) and `FCDuelingQ` (Dueling Q-network) implementations that serve as function approximators for Q-values in DQN-based algorithms.

For action selection strategies that use these networks, see [4.1.4](#4.1.4). For the DQN and Double DQN algorithms that utilize these architectures, see [4.1.2](#4.1.2). For Prioritized Experience Replay integration, see [4.1.3](#4.1.3).

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-11](), [notebooks/chapter_10/chapter-10.ipynb:1-11]()

## Architecture Overview

The codebase implements two primary neural network architectures for Q-value approximation:

| Architecture | Class | Primary Use | Key Feature |
|-------------|-------|-------------|-------------|
| Standard Q-Network | `FCQ` | DQN, Double DQN | Direct Q-value output |
| Dueling Q-Network | `FCDuelingQ` | Dueling DQN | Separate value and advantage streams |

Both architectures are fully-connected feedforward networks that map state observations to action-value estimates, but differ in their output layer structure and how they compute final Q-values.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:553-607]()

## FCQ: Standard Q-Network Architecture

### Network Structure

```mermaid
graph TB
    Input["State Input<br/>(input_dim)"]
    
    Input --> InputLayer["nn.Linear<br/>input_layer<br/>(input_dim → hidden_dims[0])"]
    
    InputLayer --> Act1["activation_fc<br/>(F.relu)"]
    
    Act1 --> Hidden1["nn.Linear<br/>hidden_layers[0]<br/>(hidden_dims[0] → hidden_dims[1])"]
    
    Hidden1 --> Act2["activation_fc"]
    
    Act2 --> HiddenN["...<br/>additional hidden_layers"]
    
    HiddenN --> OutputLayer["nn.Linear<br/>output_layer<br/>(hidden_dims[-1] → output_dim)"]
    
    OutputLayer --> QValues["Q-values<br/>(one per action)"]
```

The `FCQ` class implements a standard fully-connected architecture with the following components:

- **Input Layer**: `self.input_layer = nn.Linear(input_dim, hidden_dims[0])`
- **Hidden Layers**: `self.hidden_layers = nn.ModuleList()` containing `nn.Linear` layers between consecutive hidden dimensions
- **Output Layer**: `self.output_layer = nn.Linear(hidden_dims[-1], output_dim)` producing Q-values for each action

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-298]()

### Forward Pass Implementation

```mermaid
graph LR
    State["state"] --> Format["_format(state)<br/>Convert to tensor<br/>Add batch dimension"]
    
    Format --> Input["input_layer(x)"]
    
    Input --> ActIn["activation_fc"]
    
    ActIn --> Loop["Iterate hidden_layers<br/>Apply layer + activation"]
    
    Loop --> Output["output_layer(x)"]
    
    Output --> Q["Return Q-values"]
```

The forward pass in `FCQ`:

1. **Input Formatting**: `x = self._format(state)` converts numpy arrays to PyTorch tensors, ensures float32 dtype, moves to device, and adds batch dimension if needed
2. **Input Processing**: `x = self.activation_fc(self.input_layer(x))`
3. **Hidden Layers**: Iterates through `self.hidden_layers`, applying each layer followed by activation
4. **Output**: `x = self.output_layer(x)` produces raw Q-values without final activation

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:314-321](), [notebooks/chapter_09/chapter-09.ipynb:305-313]()

## FCDuelingQ: Dueling Q-Network Architecture

### Network Structure with Value/Advantage Decomposition

```mermaid
graph TB
    Input["State Input<br/>(input_dim)"]
    
    Input --> InputLayer["nn.Linear<br/>input_layer"]
    
    InputLayer --> Act1["activation_fc"]
    
    Act1 --> SharedHidden["Shared Hidden Layers<br/>hidden_layers ModuleList"]
    
    SharedHidden --> Split{" "}
    
    Split --> ValueStream["Value Stream<br/>output_value<br/>(hidden_dims[-1] → 1)"]
    
    Split --> AdvStream["Advantage Stream<br/>output_layer<br/>(hidden_dims[-1] → output_dim)"]
    
    ValueStream --> V["V(s)<br/>State Value"]
    
    AdvStream --> A["A(s,a)<br/>Advantages"]
    
    V --> Combine["Q = V + A - mean(A)"]
    A --> Combine
    
    Combine --> QValues["Q-values<br/>(per action)"]
```

The `FCDuelingQ` class extends the standard architecture by splitting into two streams after the shared hidden layers:

- **Shared Layers**: `self.input_layer` and `self.hidden_layers` (identical to `FCQ`)
- **Value Stream**: `self.output_value = nn.Linear(hidden_dims[-1], 1)` estimates state value V(s)
- **Advantage Stream**: `self.output_layer = nn.Linear(hidden_dims[-1], output_dim)` estimates advantages A(s,a)

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:553-574]()

### Dueling Forward Pass: Q-Value Computation

```mermaid
graph TB
    SharedFeatures["x = shared layers(state)"]
    
    SharedFeatures --> ComputeV["v = output_value(x)"]
    SharedFeatures --> ComputeA["a = output_layer(x)"]
    
    ComputeV --> ExpandV["v.expand_as(a)"]
    ComputeA --> MeanA["a.mean(1, keepdim=True)<br/>.expand_as(a)"]
    
    ExpandV --> Combine["q = v + a - mean(a)"]
    ComputeA --> Combine
    MeanA --> Combine
    
    Combine --> Return["Return q"]
```

The dueling architecture computes Q-values using the formula:

**Q(s,a) = V(s) + (A(s,a) - mean(A(s,·)))**

Implementation in the forward pass:
1. Process input through shared layers: `x = self.activation_fc(self.input_layer(x))` followed by hidden layers
2. Compute value: `v = self.output_value(x).expand_as(a)`
3. Compute advantages: `a = self.output_layer(x)`
4. Combine: `q = v + a - a.mean(1, keepdim=True).expand_as(a)`

The subtraction of the mean advantage ensures identifiability - it removes ambiguity between value and advantage by forcing advantages to have zero mean.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:585-593]()

## Common Functionality

Both architectures share essential utility methods for device management and data handling:

### Device Management

```mermaid
graph LR
    Init["__init__"] --> CheckCUDA{"torch.cuda<br/>.is_available()"}
    
    CheckCUDA -->|True| SetGPU["device = 'cuda:0'"]
    CheckCUDA -->|False| SetCPU["device = 'cpu'"]
    
    SetGPU --> CreateDevice["self.device =<br/>torch.device(device)"]
    SetCPU --> CreateDevice
    
    CreateDevice --> ToDevice["self.to(self.device)"]
```

Both classes automatically detect GPU availability and move the model to the appropriate device during initialization:

```python
device = "cpu"
if torch.cuda.is_available():
    device = "cuda:0"
self.device = torch.device(device)
self.to(self.device)
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:299-304](), [notebooks/chapter_10/chapter-10.ipynb:570-574]()

### Input Formatting: `_format` Method

The `_format` method ensures inputs are properly formatted as PyTorch tensors:

| Operation | Purpose |
|-----------|---------|
| Type check | `if not isinstance(x, torch.Tensor)` |
| Tensor conversion | `torch.tensor(x, device=self.device, dtype=torch.float32)` |
| Batch dimension | `x.unsqueeze(0)` adds dimension for single states |
| Device placement | Automatically places on `self.device` |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:305-313](), [notebooks/chapter_10/chapter-10.ipynb:576-583]()

### Experience Loading: `load` Method

```mermaid
graph TB
    Experiences["experiences tuple<br/>(states, actions, new_states,<br/>rewards, is_terminals)"]
    
    Experiences --> Unpack["Unpack arrays"]
    
    Unpack --> ConvertStates["states =<br/>torch.from_numpy(states)<br/>.float().to(device)"]
    
    Unpack --> ConvertActions["actions =<br/>torch.from_numpy(actions)<br/>.long().to(device)"]
    
    Unpack --> ConvertNewStates["new_states =<br/>torch.from_numpy(new_states)<br/>.float().to(device)"]
    
    Unpack --> ConvertRewards["rewards =<br/>torch.from_numpy(rewards)<br/>.float().to(device)"]
    
    Unpack --> ConvertTerminals["is_terminals =<br/>torch.from_numpy(is_terminals)<br/>.float().to(device)"]
    
    ConvertStates --> Return["Return converted tuple"]
    ConvertActions --> Return
    ConvertNewStates --> Return
    ConvertRewards --> Return
    ConvertTerminals --> Return
```

The `load` method batch-converts numpy arrays from replay buffer samples into device-resident PyTorch tensors with appropriate dtypes:
- States and new states: `float()`
- Actions: `long()` (integer indices)
- Rewards and terminals: `float()`

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:326-334](), [notebooks/chapter_10/chapter-10.ipynb:599-607]()

## Architecture Comparison

### Structural Differences

| Component | FCQ | FCDuelingQ |
|-----------|-----|------------|
| Shared layers | `input_layer`, `hidden_layers` | `input_layer`, `hidden_layers` (identical) |
| Output structure | Single `output_layer` → Q-values | Dual streams: `output_value` → V(s), `output_layer` → A(s,a) |
| Q-value computation | Direct from output layer | **Q = V + A - mean(A)** |
| Number of output heads | 1 | 2 (value + advantage) |

### Computational Flow Comparison

```mermaid
graph TB
    subgraph FCQ["FCQ Forward Pass"]
        direction TB
        FCQInput["State"] --> FCQShared["Shared Layers"]
        FCQShared --> FCQOutput["output_layer"]
        FCQOutput --> FCQQ["Q-values"]
    end
    
    subgraph FCDuelingQ["FCDuelingQ Forward Pass"]
        direction TB
        DuelInput["State"] --> DuelShared["Shared Layers"]
        DuelShared --> Split{" "}
        Split --> DuelValue["output_value → V"]
        Split --> DuelAdv["output_layer → A"]
        DuelValue --> Combine["V + A - mean(A)"]
        DuelAdv --> Combine
        Combine --> DuelQ["Q-values"]
    end
```

The key advantage of the dueling architecture is that it explicitly separates the estimation of state value from action advantages, which can lead to better learning efficiency when many actions have similar values.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:553-607]()

### Usage in Agent Classes

| Algorithm | Network Class | File Location |
|-----------|--------------|---------------|
| DQN | `FCQ` | chapter_09/chapter-09.ipynb |
| Double DQN | `FCQ` | chapter_09/chapter-09.ipynb |
| Dueling DQN | `FCDuelingQ` | chapter_10/chapter-10.ipynb |

Both architectures are instantiated twice in their respective agent implementations - once as `online_model` for training and once as `target_model` for stable target Q-value computation.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:282-334](), [notebooks/chapter_10/chapter-10.ipynb:553-607](), [notebooks/chapter_10/chapter-10.ipynb:615-865]()

---

# Page: DQN and Double DQN

# DQN and Double DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document explains the implementation of DQN (Deep Q-Network) and Double DQN algorithms, which are foundational value-based deep reinforcement learning methods. These algorithms extend classical Q-learning by using neural networks to approximate Q-values, enabling learning in high-dimensional state spaces.

**Related Pages:**
- For the neural network architectures used, see [Neural Network Architectures](#4.1.1)
- For Dueling DQN architecture and Prioritized Experience Replay, see [Dueling DQN and Prioritized Experience Replay](#4.1.3)
- For exploration strategies, see [Action Selection Strategies](#4.1.4)
- For replay buffer implementation, see [Replay Buffer Implementation](#4.1.5)

**Sources:** notebooks/chapter_09/chapter-09.ipynb:1-10, README.md:30-134

---

## Algorithm Overview

### DQN (Deep Q-Network)

DQN introduced three key innovations to stabilize deep reinforcement learning:

1. **Experience Replay**: Stores transitions in a replay buffer and samples random mini-batches for training, breaking temporal correlations
2. **Target Network**: Maintains a separate network for computing target Q-values, updated periodically to stabilize learning
3. **Neural Network Approximation**: Uses deep neural networks (FCQ) to approximate Q-values for high-dimensional state spaces

### Double DQN (DDQN)

Double DQN addresses the overestimation bias inherent in DQN by decoupling action selection from action evaluation:
- **Online network** selects the best action for the next state
- **Target network** evaluates the Q-value of that selected action

This prevents the maximization bias that occurs when the same network both selects and evaluates actions.

**Sources:** notebooks/chapter_09/chapter-09.ipynb:1-10, notebooks/chapter_10/chapter-10.ipynb:1-10

---

## DQN Components and Architecture

```mermaid
graph TB
    subgraph "DQN Agent"
        OnlineNet["Online Network<br/>(FCQ)"]
        TargetNet["Target Network<br/>(FCQ)"]
        ReplayBuf["ReplayBuffer<br/>store/sample"]
        Strategy["Training Strategy<br/>(EGreedyStrategy)"]
    end
    
    subgraph "Environment Interaction"
        Env["Gym Environment"]
        State["Current State"]
        Action["Action"]
        Reward["Reward"]
        NextState["Next State"]
    end
    
    subgraph "Training Loop"
        InteractionStep["interaction_step()"]
        OptimizeModel["optimize_model()"]
        UpdateNetwork["update_network()"]
    end
    
    Strategy -->|"select_action()"| OnlineNet
    OnlineNet -->|"Q-values"| Action
    Action --> Env
    Env --> Reward
    Env --> NextState
    
    InteractionStep -->|"store experience"| ReplayBuf
    ReplayBuf -->|"sample batch"| OptimizeModel
    OptimizeModel -->|"forward pass"| OnlineNet
    OptimizeModel -->|"target Q-values"| TargetNet
    OptimizeModel -->|"backprop + optimize"| OnlineNet
    
    UpdateNetwork -->|"soft update:<br/>tau * online +<br/>(1-tau) * target"| TargetNet
```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:615-865

---

## FCQ Network Architecture

The `FCQ` (Fully Connected Q-network) class implements the neural network that approximates Q-values:

| Component | Description |
|-----------|-------------|
| **Input Layer** | `nn.Linear(input_dim, hidden_dims[0])` - Maps state to first hidden layer |
| **Hidden Layers** | Configurable depth with activation function (default: `F.relu`) |
| **Output Layer** | `nn.Linear(hidden_dims[-1], output_dim)` - Outputs Q-value for each action |
| **Device Management** | Automatically moves to GPU if available (`cuda:0`) |
| **Input Formatting** | `_format()` method converts numpy arrays to torch tensors |

### Key Methods

```mermaid
graph LR
    Input["State<br/>(numpy/tensor)"]
    Format["_format()<br/>Convert to tensor"]
    Forward["forward()<br/>Pass through network"]
    Output["Q-values<br/>(one per action)"]
    
    Input --> Format
    Format --> Forward
    Forward --> Output
```

The `forward()` method implements the forward pass:
1. Format input state as tensor
2. Apply activation to input layer
3. Pass through hidden layers with activation
4. Output layer produces Q-values (no activation)

**Sources:** notebooks/chapter_09/chapter-09.ipynb:282-334

---

## Double DQN Update Rule

### Standard DQN Update

In standard DQN, the target Q-value is computed as:

```
target_q = reward + gamma * max(target_network(next_state))
```

This can lead to **overestimation bias** because the same network selects and evaluates actions.

### Double DQN Update

```mermaid
graph TB
    NextState["Next State s'"]
    
    subgraph "Action Selection"
        OnlineNet["Online Network"]
        SelectAction["argmax_a Q_online(s', a)"]
    end
    
    subgraph "Action Evaluation"
        TargetNet["Target Network"]
        EvalAction["Q_target(s', a_selected)"]
    end
    
    TargetQ["Target Q-value:<br/>r + γ * Q_target(s', a_selected)"]
    Loss["TD Error & Loss:<br/>(Q_online(s,a) - target)²"]
    
    NextState --> OnlineNet
    OnlineNet --> SelectAction
    SelectAction -->|"Best action index"| EvalAction
    NextState --> TargetNet
    TargetNet --> EvalAction
    EvalAction --> TargetQ
    TargetQ --> Loss
```

### Implementation in `optimize_model`

The Double DQN logic is implemented as follows:

```python
# 1. Use online network to SELECT best action
argmax_a_q_sp = self.online_model(next_states).max(1)[1]

# 2. Use target network to EVALUATE that action
q_sp = self.target_model(next_states).detach()
max_a_q_sp = q_sp[np.arange(batch_size), argmax_a_q_sp].unsqueeze(1)

# 3. Compute target Q-value
target_q_sa = rewards + (self.gamma * max_a_q_sp * (1 - is_terminals))

# 4. Compute current Q-value prediction
q_sa = self.online_model(states).gather(1, actions)

# 5. Compute TD error and loss
td_error = q_sa - target_q_sa
value_loss = td_error.pow(2).mul(0.5).mean()
```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:638-655

---

## Training Loop Flow

```mermaid
graph TD
    Init["Initialize:<br/>- online_model (FCQ)<br/>- target_model (FCQ)<br/>- replay_buffer<br/>- optimizer"]
    
    EpisodeStart["Start Episode:<br/>state = env.reset()"]
    
    InteractionStep["interaction_step():<br/>1. select_action()<br/>2. env.step()<br/>3. store experience"]
    
    CheckBuffer{"len(buffer) ><br/>min_samples?"}
    
    Sample["Sample batch<br/>from replay_buffer"]
    
    Optimize["optimize_model():<br/>1. Compute Double DQN targets<br/>2. Compute loss<br/>3. Backprop & update"]
    
    CheckUpdate{"Total steps %<br/>update_freq == 0?"}
    
    UpdateTarget["update_network():<br/>Soft update target network"]
    
    CheckTerminal{"Terminal?"}
    
    Evaluate["evaluate():<br/>Test performance"]
    
    CheckGoal{"Reached<br/>goal?"}
    
    End["Training Complete"]
    
    Init --> EpisodeStart
    EpisodeStart --> InteractionStep
    InteractionStep --> CheckBuffer
    
    CheckBuffer -->|No| CheckUpdate
    CheckBuffer -->|Yes| Sample
    Sample --> Optimize
    Optimize --> CheckUpdate
    
    CheckUpdate -->|Yes| UpdateTarget
    CheckUpdate -->|No| CheckTerminal
    UpdateTarget --> CheckTerminal
    
    CheckTerminal -->|No| InteractionStep
    CheckTerminal -->|Yes| Evaluate
    
    Evaluate --> CheckGoal
    CheckGoal -->|No| EpisodeStart
    CheckGoal -->|Yes| End
```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:678-797

---

## Interaction Step

The `interaction_step()` method handles environment interaction during training:

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Select action using training strategy | `training_strategy.select_action(online_model, state)` |
| 2 | Execute action in environment | `env.step(action)` |
| 3 | Determine if failure (not truncation) | Check `TimeLimit.truncated` in info |
| 4 | Store experience in replay buffer | `replay_buffer.store((s, a, r, s', done))` |
| 5 | Update episode statistics | Accumulate reward, timesteps, exploration count |

```python
def interaction_step(self, state, env):
    action = self.training_strategy.select_action(self.online_model, state)
    new_state, reward, is_terminal, info = env.step(action)
    
    # Distinguish true failure from time limit truncation
    is_truncated = 'TimeLimit.truncated' in info and info['TimeLimit.truncated']
    is_failure = is_terminal and not is_truncated
    
    experience = (state, action, reward, new_state, float(is_failure))
    self.replay_buffer.store(experience)
    
    # Update statistics
    self.episode_reward[-1] += reward
    self.episode_timestep[-1] += 1
    self.episode_exploration[-1] += int(self.training_strategy.exploratory_action_taken)
    
    return new_state, is_terminal
```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:657-667

---

## Target Network Updates

DQN uses **soft updates** to gradually sync the target network with the online network:

```python
def update_network(self, tau=None):
    tau = self.tau if tau is None else tau
    for target, online in zip(self.target_model.parameters(), 
                              self.online_model.parameters()):
        target_ratio = (1.0 - tau) * target.data
        online_ratio = tau * online.data
        mixed_weights = target_ratio + online_ratio
        target.data.copy_(mixed_weights)
```

| Parameter | Typical Value | Description |
|-----------|---------------|-------------|
| `tau` | 0.001 - 0.01 | Soft update coefficient |
| `update_target_every_steps` | 100 - 1000 | Frequency of target updates |

**Update formula:** `θ_target ← (1 - τ) * θ_target + τ * θ_online`

- When `tau = 1.0`: Hard update (complete copy)
- When `tau = 0.001`: Very gradual update (99.9% old, 0.1% new)

**Sources:** notebooks/chapter_10/chapter-10.ipynb:669-676

---

## Key Hyperparameters

| Hyperparameter | Purpose | Typical Range |
|----------------|---------|---------------|
| `n_warmup_batches` | Number of batches to fill replay buffer before training | 10 - 100 |
| `update_target_every_steps` | Frequency of target network updates | 100 - 1000 steps |
| `tau` | Soft update coefficient for target network | 0.001 - 0.01 |
| `max_gradient_norm` | Gradient clipping threshold | 1.0 - 10.0 |
| `gamma` | Discount factor | 0.95 - 0.999 |
| `batch_size` | Mini-batch size for training | 32 - 128 |
| `replay_buffer_size` | Maximum number of transitions stored | 10,000 - 1,000,000 |

**Sources:** notebooks/chapter_10/chapter-10.ipynb:615-637

---

## DQN vs Double DQN Comparison

```mermaid
graph TB
    subgraph "DQN (Single Network for Both)"
        DQN_Next["Next State s'"]
        DQN_Target["Target Network"]
        DQN_Max["max_a Q_target(s', a)"]
        DQN_Result["May overestimate:<br/>Same network selects<br/>and evaluates"]
        
        DQN_Next --> DQN_Target
        DQN_Target --> DQN_Max
        DQN_Max --> DQN_Result
    end
    
    subgraph "Double DQN (Decoupled Selection & Evaluation)"
        DDQN_Next["Next State s'"]
        DDQN_Online["Online Network"]
        DDQN_Target["Target Network"]
        DDQN_Select["Select: argmax_a Q_online(s', a)"]
        DDQN_Eval["Evaluate: Q_target(s', a_selected)"]
        DDQN_Result["Reduced overestimation:<br/>Different networks for<br/>selection vs evaluation"]
        
        DDQN_Next --> DDQN_Online
        DDQN_Next --> DDQN_Target
        DDQN_Online --> DDQN_Select
        DDQN_Select --> DDQN_Eval
        DDQN_Target --> DDQN_Eval
        DDQN_Eval --> DDQN_Result
    end
```

### Performance Impact

Double DQN typically:
- **Reduces overestimation bias** in Q-value estimates
- **Improves stability** during training
- **Achieves better final performance** on many benchmarks
- **Requires minimal additional computation** (just an extra forward pass)

**Sources:** notebooks/chapter_10/chapter-10.ipynb:638-655

---

## Training Statistics Tracking

The training loop tracks comprehensive metrics:

```mermaid
graph LR
    subgraph "Per-Episode Metrics"
        EpReward["episode_reward<br/>(cumulative reward)"]
        EpTimestep["episode_timestep<br/>(steps taken)"]
        EpExplore["episode_exploration<br/>(exploratory actions)"]
        EpSeconds["episode_seconds<br/>(wall-clock time)"]
    end
    
    subgraph "Evaluation"
        EvalScore["evaluation_scores<br/>(greedy performance)"]
    end
    
    subgraph "Aggregated Statistics"
        Mean10["mean_10_reward"]
        Mean100["mean_100_reward"]
        Mean100Eval["mean_100_eval_score"]
        ExploreRatio["mean_100_exp_rat"]
    end
    
    EpReward --> Mean10
    EpReward --> Mean100
    EvalScore --> Mean100Eval
    EpExplore --> ExploreRatio
    EpTimestep --> ExploreRatio
```

These statistics are used for:
- **Progress monitoring**: Console output every N seconds
- **Convergence detection**: Check if `mean_100_eval_score >= goal_mean_100_reward`
- **Debugging**: Track exploration ratio decay over time
- **Analysis**: Saved to `.npy` files for post-training analysis

**Sources:** notebooks/chapter_10/chapter-10.ipynb:692-797

---

## Model Checkpointing and Evaluation

### Checkpoint Management

The `save_checkpoint()` method saves model state after each episode:

```python
def save_checkpoint(self, episode_idx, model):
    torch.save(model.state_dict(), 
               os.path.join(self.checkpoint_dir, 'model.{}.tar'.format(episode_idx)))
```

The `get_cleaned_checkpoints()` method retains only key checkpoints:
- Linearly samples `n_checkpoints` (default: 5) from training progression
- Deletes intermediate checkpoints to save disk space

### Evaluation

The `evaluate()` method tests the learned policy without exploration:
- Uses `evaluation_strategy` (typically `GreedyStrategy`)
- Runs for `n_episodes` (default: 1 during training, 100 for final evaluation)
- Returns mean and standard deviation of episode returns

**Sources:** notebooks/chapter_10/chapter-10.ipynb:799-829, 862-865

---

## Usage Example Pattern

The typical workflow for using DQN/DDQN:

1. **Define environment factory**
   ```python
   make_env_fn, make_env_kargs = get_make_env_fn(...)
   ```

2. **Configure agent**
   ```python
   agent = DuelingDDQN(
       replay_buffer_fn=lambda: ReplayBuffer(max_size=100000, batch_size=64),
       value_model_fn=lambda nS, nA: FCQ(nS, nA, hidden_dims=(512, 256)),
       value_optimizer_fn=lambda model, lr: optim.Adam(model.parameters(), lr=lr),
       value_optimizer_lr=0.0001,
       max_gradient_norm=float('inf'),
       training_strategy_fn=lambda: EGreedyExpStrategy(...),
       evaluation_strategy_fn=lambda: GreedyStrategy(),
       n_warmup_batches=5,
       update_target_every_steps=10,
       tau=0.001
   )
   ```

3. **Train**
   ```python
   result, final_score, training_time, wallclock_time = agent.train(
       make_env_fn=make_env_fn,
       make_env_kargs=make_env_kargs,
       seed=42,
       gamma=0.99,
       max_minutes=60,
       max_episodes=1000,
       goal_mean_100_reward=475
   )
   ```

4. **Visualize**
   ```python
   agent.demo_last()          # Show final policy
   agent.demo_progression()   # Show learning progression
   ```

**Sources:** notebooks/chapter_10/chapter-10.ipynb:615-865

---

## Key Differences from Standard Q-Learning

| Aspect | Tabular Q-Learning | DQN/Double DQN |
|--------|-------------------|-----------------|
| **State Representation** | Discrete state table | Neural network approximation |
| **Experience Usage** | Single-step updates | Batch updates from replay buffer |
| **Target Stability** | Direct Q-value updates | Separate target network |
| **Overestimation** | Present in both | DDQN addresses via decoupling |
| **Scalability** | Limited to small state spaces | Handles high-dimensional states |
| **Update Rule** | Q(s,a) ← Q(s,a) + α[...] | Gradient descent on MSE loss |

**Sources:** notebooks/chapter_09/chapter-09.ipynb:1-10, notebooks/chapter_10/chapter-10.ipynb:638-655

---

# Page: Dueling DQN and Prioritized Experience Replay

# Dueling DQN and Prioritized Experience Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document describes the advanced value-based deep reinforcement learning techniques implemented in Chapter 10 of the repository: **Dueling DQN** (Dueling Deep Q-Network) architecture and **Prioritized Experience Replay (PER)**. These methods extend the Double DQN algorithm (see [4.1.2](#4.1.2)) with architectural improvements and more efficient experience sampling.

Dueling DQN introduces a network architecture that explicitly separates the estimation of state value and action advantages, leading to more stable learning and better generalization. PER modifies the experience replay mechanism to prioritize learning from more "surprising" or informative transitions.

For the base neural network architectures, see [4.1.1](#4.1.1). For the replay buffer implementation details, see [4.1.5](#4.1.5). For action selection strategies used during training, see [4.1.4](#4.1.4).

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:1-10]()

---

## Dueling DQN Architecture

### Value-Advantage Decomposition

Dueling DQN reformulates the Q-function architecture to explicitly separate two components:

1. **State Value Function V(s)**: Represents the value of being in a state, independent of which action is taken
2. **Advantage Function A(s,a)**: Represents the relative advantage of taking action `a` in state `s` compared to other actions

The Q-value is reconstructed as:

```
Q(s,a) = V(s) + (A(s,a) - mean_a'[A(s,a')])
```

The subtraction of the mean advantage ensures identifiability—without it, you could add any constant to V and subtract it from A without changing Q. This constraint forces V to represent the average value across actions.

**Key benefits**:
- The network learns which states are valuable independent of action selection
- Particularly effective in environments where many actions have similar effects
- Faster convergence in domains with redundant or similar actions
- Better gradient flow during backpropagation

### FCDuelingQ Implementation

The `FCDuelingQ` class implements the dueling architecture using fully-connected layers:

```
FCDuelingQ Network Structure:
input_layer -> hidden_layers -> { output_value (V)
                                  output_layer (A) }
```

**Key architectural features**:

| Component | Description | Output Shape |
|-----------|-------------|--------------|
| `input_layer` | First hidden layer processing state | `(batch, hidden_dims[0])` |
| `hidden_layers` | Shared feature extraction layers | `(batch, hidden_dims[-1])` |
| `output_value` | Single neuron outputting V(s) | `(batch, 1)` |
| `output_layer` | Action advantages A(s,a) | `(batch, n_actions)` |

The forward pass [notebooks/chapter_10/chapter-10.ipynb:585-593]() computes:

1. Process state through shared layers
2. Compute value `v` from `output_value` layer
3. Compute advantages `a` from `output_layer`
4. Combine: `q = v + a - a.mean(1, keepdim=True)`

The mean subtraction across actions (dimension 1) enforces the identifiability constraint and ensures V learns the state value while A learns relative action advantages.

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:553-607]()

---

### Dueling Architecture Diagram

```mermaid
graph TB
    State["State Input<br/>(nS dimensions)"]
    
    InputLayer["input_layer<br/>nn.Linear(input_dim, hidden_dims[0])"]
    
    HiddenLayers["hidden_layers<br/>ModuleList of Linear layers<br/>(shared feature extraction)"]
    
    SharedFeatures["Shared Features<br/>(hidden_dims[-1] dimensions)"]
    
    ValueStream["output_value<br/>nn.Linear(hidden_dims[-1], 1)<br/>Outputs: V(s)"]
    
    AdvantageStream["output_layer<br/>nn.Linear(hidden_dims[-1], output_dim)<br/>Outputs: A(s,a)"]
    
    ValueExpanded["V(s) expanded<br/>to match actions"]
    
    MeanAdvantage["mean(A(s,a))<br/>across actions"]
    
    Aggregation["Q(s,a) = V(s) + A(s,a) - mean(A)"]
    
    QValues["Q-values<br/>(output_dim actions)"]
    
    State --> InputLayer
    InputLayer --> HiddenLayers
    HiddenLayers --> SharedFeatures
    SharedFeatures --> ValueStream
    SharedFeatures --> AdvantageStream
    ValueStream --> ValueExpanded
    AdvantageStream --> MeanAdvantage
    AdvantageStream --> Aggregation
    ValueExpanded --> Aggregation
    MeanAdvantage --> Aggregation
    Aggregation --> QValues
```

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:553-607]()

---

## Prioritized Experience Replay (PER)

### Motivation and Concept

Standard experience replay samples transitions uniformly from the replay buffer, treating all experiences as equally important for learning. However, some transitions contain more valuable learning signal than others. PER addresses this by:

1. **Assigning priorities** to transitions based on their TD (Temporal Difference) error
2. **Sampling more frequently** from high-priority transitions
3. **Applying importance-sampling corrections** to maintain unbiased gradient estimates

**Core principle**: Transitions where the agent's prediction was most wrong (high TD error) are likely to provide the most learning value and should be revisited more often.

### Priority Calculation

Priorities are typically based on the magnitude of TD error:

```
TD error = |Q(s,a) - (r + γ * max_a' Q(s',a'))|
priority = (|TD error| + ε)^α
```

Where:
- `ε` is a small constant preventing zero priority
- `α` controls how much prioritization is used (α=0 is uniform sampling, α=1 is fully prioritized)

### Sampling Strategy

The probability of sampling transition `i` is:

```
P(i) = priority_i^α / Σ_k priority_k^α
```

To correct for the non-uniform sampling distribution, importance-sampling weights are applied:

```
weight_i = (N * P(i))^(-β) / max_j(weight_j)
```

Where:
- `N` is the buffer size
- `β` controls importance-sampling correction (typically annealed from ~0.4 to 1.0 during training)

**Trade-offs**:
- **Benefits**: Faster learning, better sample efficiency, improved final performance
- **Costs**: Additional computational overhead for maintaining priority queue, potential bias toward outliers
- **Hyperparameters**: Requires tuning α (prioritization strength) and β (IS correction)

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:1-10](), Conceptual documentation

---

## DuelingDDQN Agent

### Agent Architecture Overview

The `DuelingDDQN` class [notebooks/chapter_10/chapter-10.ipynb:615-865]() combines multiple advanced techniques:

1. **Dueling architecture**: Via `FCDuelingQ` network
2. **Double Q-Learning**: Decouples action selection from evaluation
3. **Target network**: Stabilizes training with soft updates
4. **Experience replay**: Breaks temporal correlations

**Constructor parameters** [notebooks/chapter_10/chapter-10.ipynb:616-636]():

| Parameter | Purpose |
|-----------|---------|
| `replay_buffer_fn` | Factory for replay buffer (enables PER variants) |
| `value_model_fn` | Factory for dueling Q-network |
| `training_strategy_fn` | Exploration strategy during training |
| `evaluation_strategy_fn` | Greedy strategy for evaluation |
| `n_warmup_batches` | Steps before training begins |
| `update_target_every_steps` | Frequency of target network updates |
| `tau` | Soft update coefficient for target network |

### Training Process Flow

```mermaid
graph TB
    Init["Initialize:<br/>- online_model (FCDuelingQ)<br/>- target_model (FCDuelingQ)<br/>- replay_buffer<br/>- training_strategy"]
    
    Reset["env.reset()<br/>Initialize episode"]
    
    Interact["interaction_step()<br/>- Select action via training_strategy<br/>- Execute in environment<br/>- Store (s,a,r,s',d) in replay_buffer"]
    
    CheckWarmup{"len(replay_buffer) ><br/>n_warmup_batches<br/>* batch_size?"}
    
    Sample["Sample batch<br/>from replay_buffer"]
    
    Optimize["optimize_model()<br/>- Double DQN TD target<br/>- MSE loss<br/>- Gradient clipping<br/>- Backprop"]
    
    CheckUpdate{"Total steps %<br/>update_target_every_steps<br/>== 0?"}
    
    UpdateTarget["update_network()<br/>Soft update:<br/>θ_target = τ*θ_online +<br/>(1-τ)*θ_target"]
    
    CheckTerminal{"Episode<br/>terminal?"}
    
    Evaluate["Evaluate policy<br/>Save checkpoint"]
    
    CheckGoal{"Training<br/>complete?"}
    
    Done["Return results"]
    
    Init --> Reset
    Reset --> Interact
    Interact --> CheckWarmup
    CheckWarmup -->|No| CheckUpdate
    CheckWarmup -->|Yes| Sample
    Sample --> Optimize
    Optimize --> CheckUpdate
    CheckUpdate -->|Yes| UpdateTarget
    CheckUpdate -->|No| CheckTerminal
    UpdateTarget --> CheckTerminal
    CheckTerminal -->|No| Interact
    CheckTerminal -->|Yes| Evaluate
    Evaluate --> CheckGoal
    CheckGoal -->|No| Reset
    CheckGoal -->|Yes| Done
```

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:678-797]()

---

### Optimization with Double DQN

The `optimize_model` method [notebooks/chapter_10/chapter-10.ipynb:638-656]() implements the Double DQN update rule adapted for the dueling architecture:

**Step 1: Action selection** (using online network)
```python
argmax_a_q_sp = self.online_model(next_states).max(1)[1]
```
Selects the best action in next state according to online network.

**Step 2: Q-value evaluation** (using target network)
```python
q_sp = self.target_model(next_states).detach()
max_a_q_sp = q_sp[np.arange(batch_size), argmax_a_q_sp].unsqueeze(1)
```
Evaluates the selected action using the target network. This decoupling reduces overestimation bias.

**Step 3: TD target computation**
```python
target_q_sa = rewards + (self.gamma * max_a_q_sp * (1 - is_terminals))
```
Computes the Bootstrap target with discount factor `gamma`.

**Step 4: Loss calculation**
```python
q_sa = self.online_model(states).gather(1, actions)
td_error = q_sa - target_q_sa
value_loss = td_error.pow(2).mul(0.5).mean()
```
Mean squared TD error across the batch.

**Step 5: Gradient update**
```python
self.value_optimizer.zero_grad()
value_loss.backward()
torch.nn.utils.clip_grad_norm_(self.online_model.parameters(), 
                               self.max_gradient_norm)
self.value_optimizer.step()
```
Includes gradient clipping for stability.

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:638-656]()

---

### Network Update Strategy

The `update_network` method [notebooks/chapter_10/chapter-10.ipynb:669-676]() performs **soft updates** (Polyak averaging) of the target network:

```python
for target, online in zip(self.target_model.parameters(), 
                          self.online_model.parameters()):
    target_ratio = (1.0 - tau) * target.data
    online_ratio = tau * online.data
    mixed_weights = target_ratio + online_ratio
    target.data.copy_(mixed_weights)
```

This gradual update (with `tau` typically ~0.001) provides smoother learning compared to hard updates, reducing training variance.

**Update schedule**: Target network is updated every `update_target_every_steps` environment steps (line 729 in training loop).

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:669-676](), [notebooks/chapter_10/chapter-10.ipynb:729-730]()

---

## Code Entity Reference

### Class Hierarchy

```mermaid
graph TB
    FCDuelingQ["FCDuelingQ<br/>nn.Module<br/>(Dueling Q-Network)"]
    
    DuelingDDQN["DuelingDDQN<br/>(Agent)"]
    
    ReplayBuffer["ReplayBuffer<br/>(Experience Storage)"]
    
    Strategy["Training Strategy<br/>EGreedyExpStrategy,<br/>EGreedyLinearStrategy,<br/>SoftMaxStrategy"]
    
    GreedyStrategy["Evaluation Strategy<br/>GreedyStrategy"]
    
    Optimizer["torch.optim.Optimizer<br/>(Adam/RMSprop)"]
    
    DuelingDDQN -->|"uses 2x"| FCDuelingQ
    DuelingDDQN -->|"samples from"| ReplayBuffer
    DuelingDDQN -->|"explores with"| Strategy
    DuelingDDQN -->|"evaluates with"| GreedyStrategy
    DuelingDDQN -->|"optimizes with"| Optimizer
    
    FCDuelingQ -->|"input_layer"| InputLayer["nn.Linear"]
    FCDuelingQ -->|"hidden_layers"| HiddenLayers["nn.ModuleList"]
    FCDuelingQ -->|"output_value"| OutputValue["nn.Linear"]
    FCDuelingQ -->|"output_layer"| OutputLayer["nn.Linear"]
```

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:553-865]()

---

### Key Methods

| Class | Method | Lines | Purpose |
|-------|--------|-------|---------|
| `FCDuelingQ` | `forward(state)` | 585-593 | Compute Q-values via V+A decomposition |
| `FCDuelingQ` | `load(experiences)` | 599-606 | Convert numpy arrays to torch tensors on device |
| `DuelingDDQN` | `train(...)` | 678-797 | Main training loop with episode management |
| `DuelingDDQN` | `optimize_model(experiences)` | 638-656 | Double DQN optimization step |
| `DuelingDDQN` | `interaction_step(state, env)` | 657-667 | Single environment interaction |
| `DuelingDDQN` | `update_network(tau)` | 669-676 | Soft update of target network |
| `DuelingDDQN` | `evaluate(eval_policy_model, eval_env, n_episodes)` | 799-809 | Evaluate policy performance |
| `DuelingDDQN` | `save_checkpoint(episode_idx, model)` | 862-864 | Persist model weights |
| `DuelingDDQN` | `demo_last(...)` | 831-844 | Generate visualization of trained policy |

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:615-865]()

---

## Integration with Training Infrastructure

### Environment and Strategy Configuration

The agent is instantiated with factory functions that enable flexible configuration:

```python
agent = DuelingDDQN(
    replay_buffer_fn=lambda: ReplayBuffer(max_size=50000, batch_size=64),
    value_model_fn=lambda nS, nA: FCDuelingQ(nS, nA, hidden_dims=(512,)),
    value_optimizer_fn=lambda model, lr: optim.Adam(model.parameters(), lr=lr),
    training_strategy_fn=lambda: EGreedyExpStrategy(init_epsilon=1.0, min_epsilon=0.1),
    evaluation_strategy_fn=lambda: GreedyStrategy(),
    # ... other parameters
)
```

This design pattern (dependency injection via factory functions) allows:
- Easy experimentation with different network architectures
- Swapping replay buffers (standard vs. prioritized)
- Testing various exploration strategies
- Consistent evaluation methodology

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:615-636]()

---

### Checkpoint Management

The agent maintains model checkpoints during training for:
1. **Progressive visualization**: `demo_progression()` shows policy improvement over time
2. **Best model recovery**: Load checkpoint with highest evaluation score
3. **Training analysis**: Compare intermediate performance snapshots

Checkpoints are saved every episode [notebooks/chapter_10/chapter-10.ipynb:741]() and cleaned to keep a representative subset via `get_cleaned_checkpoints()` [notebooks/chapter_10/chapter-10.ipynb:811-829](), which retains `n_checkpoints` (default 5) evenly spaced throughout training.

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:811-864]()

---

## Performance Characteristics

### Advantages of Dueling + Double DQN

1. **Better value estimates**: Dueling architecture learns state values explicitly, improving learning efficiency in states where action choice matters less
2. **Reduced overestimation**: Double DQN decouples action selection from evaluation
3. **Faster convergence**: Combining both techniques often reaches goal performance in fewer episodes than standard DQN
4. **More stable training**: Explicit value/advantage separation provides cleaner gradients

### Computational Overhead

- **Memory**: Dueling network has same parameter count as standard DQN (same total hidden units split differently)
- **Forward pass**: Minimal additional cost (one mean operation)
- **Training time**: Comparable to Double DQN (the bottleneck remains environment interaction)

### Hyperparameter Sensitivity

Key hyperparameters requiring tuning:

| Parameter | Typical Range | Impact |
|-----------|---------------|--------|
| `hidden_dims` | (128,128) - (512,512) | Network capacity |
| `tau` | 0.0001 - 0.01 | Target network update rate |
| `update_target_every_steps` | 100 - 1000 | Target network sync frequency |
| `learning_rate` | 1e-5 - 1e-3 | Optimization step size |
| `gamma` | 0.95 - 0.999 | Discount factor |

**Sources**: [notebooks/chapter_10/chapter-10.ipynb:615-797]()

---

# Page: Action Selection Strategies

# Action Selection Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document describes the action selection strategies used in value-based deep reinforcement learning algorithms. These strategies control the exploration-exploitation tradeoff during training by determining how actions are selected based on Q-values from the neural network. The implementations covered are `GreedyStrategy`, `EGreedyStrategy`, `EGreedyLinearStrategy`, `EGreedyExpStrategy`, and `SoftMaxStrategy`.

For information about the neural network architectures that produce Q-values, see [Neural Network Architectures](#4.1.1). For the training loop that uses these strategies, see [DQN and Double DQN](#4.1.2).

---

## Strategy Interface

All action selection strategies implement a common interface centered around the `select_action` method. Each strategy maintains an `exploratory_action_taken` attribute to track whether exploration occurred.

**Common Interface Pattern:**
- `select_action(model, state)` → returns integer action
- `exploratory_action_taken` → boolean attribute indicating if last action was exploratory

The `model` parameter is a PyTorch neural network (typically `FCQ` or `FCDuelingQ`) that outputs Q-values for each action given a state. Strategies use these Q-values to make action selection decisions, either greedily or with exploration.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-375](), [notebooks/chapter_10/chapter-10.ipynb:343-493]()

---

## Strategy Architecture

```mermaid
graph TB
    subgraph "Strategy Interface"
        SI["select_action(model, state)"]
        EA["exploratory_action_taken"]
    end
    
    subgraph "Greedy Strategies"
        GS["GreedyStrategy"]
        GS -->|"implements"| SI
        GS -->|"sets"| EA
    end
    
    subgraph "Epsilon-Greedy Family"
        EG["EGreedyStrategy<br/>fixed epsilon"]
        EGL["EGreedyLinearStrategy<br/>linear decay"]
        EGE["EGreedyExpStrategy<br/>exponential decay"]
        
        EG -->|"implements"| SI
        EGL -->|"implements"| SI
        EGE -->|"implements"| SI
        
        EG -->|"sets"| EA
        EGL -->|"sets"| EA
        EGE -->|"sets"| EA
    end
    
    subgraph "Temperature-Based"
        SMS["SoftMaxStrategy<br/>Boltzmann exploration"]
        SMS -->|"implements"| SI
        SMS -->|"sets"| EA
    end
    
    Model["PyTorch Model<br/>FCQ or FCDuelingQ"]
    Model -->|"Q-values"| SI
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-436](), [notebooks/chapter_10/chapter-10.ipynb:343-493]()

---

## GreedyStrategy

The simplest strategy that always selects the action with the highest Q-value. This is a pure exploitation strategy with no exploration.

**Implementation Location:** [notebooks/chapter_09/chapter-09.ipynb:342-350]()

**Key Characteristics:**
- Always selects `argmax(Q(s, a))`
- `exploratory_action_taken` is always `False`
- Used during evaluation, not training
- No parameters to configure

**Pseudocode:**
```python
def select_action(model, state):
    q_values = model(state).detach().numpy()
    return argmax(q_values)
```

**Usage:** This strategy is typically assigned to the `evaluation_strategy` in agent configurations, ensuring that performance evaluations use deterministic, optimal action selection.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-350](), [notebooks/chapter_10/chapter-10.ipynb:343-351]()

---

## Epsilon-Greedy Strategies

Epsilon-greedy strategies form the core exploration approach in DQN variants. With probability ε, they select a random action (explore); otherwise, they select the greedy action (exploit).

### EGreedyStrategy (Fixed Epsilon)

Uses a constant epsilon value throughout training.

**Implementation Location:** [notebooks/chapter_09/chapter-09.ipynb:358-375]()

**Parameters:**
- `epsilon` (default: 0.1) - Probability of random action selection

**Behavior:**
```python
def select_action(model, state):
    q_values = model(state).detach().numpy()
    if random() > epsilon:
        action = argmax(q_values)  # exploit
    else:
        action = random_int(num_actions)  # explore
    exploratory_action_taken = (action != argmax(q_values))
    return action
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:358-375](), [notebooks/chapter_10/chapter-10.ipynb:359-376]()

---

### EGreedyLinearStrategy (Linear Decay)

Linearly decreases epsilon from an initial value to a minimum over a specified number of steps.

**Implementation Location:** [notebooks/chapter_09/chapter-09.ipynb:407-436]()

**Parameters:**
- `init_epsilon` (default: 1.0) - Starting exploration rate
- `min_epsilon` (default: 0.1) - Minimum exploration rate
- `decay_steps` (default: 20000) - Steps over which to decay

**Decay Formula:**
```
epsilon(t) = (init_epsilon - min_epsilon) * (1 - t/decay_steps) + min_epsilon
epsilon(t) = clip(epsilon(t), min_epsilon, init_epsilon)
```

**Key Features:**
- Maintains internal timestep counter `self.t`
- Updates epsilon after each action via `_epsilon_update()`
- Epsilon reaches `min_epsilon` at step `decay_steps` and remains constant

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:407-436](), [notebooks/chapter_10/chapter-10.ipynb:384-413]()

---

### EGreedyExpStrategy (Exponential Decay)

Uses exponential decay to decrease epsilon more rapidly in early training, then more slowly later.

**Implementation Location:** [notebooks/chapter_10/chapter-10.ipynb:421-450]()

**Parameters:**
- `init_epsilon` (default: 1.0) - Starting exploration rate  
- `min_epsilon` (default: 0.1) - Minimum exploration rate
- `decay_steps` (default: 20000) - Steps over which to decay

**Decay Implementation:**
```python
# Pre-compute epsilon values
epsilons = 0.01 / logspace(-2, 0, decay_steps, endpoint=False) - 0.01
epsilons = epsilons * (init_epsilon - min_epsilon) + min_epsilon
```

**Key Features:**
- Pre-computes entire decay schedule using `np.logspace`
- Provides faster initial decay than linear schedule
- More gradual decay in later training phases
- Epsilon lookup is O(1) after initialization

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:421-450]()

---

## SoftMaxStrategy (Boltzmann Exploration)

Uses a temperature-based probability distribution over actions instead of epsilon-greedy selection. Higher Q-values receive higher probabilities, with temperature controlling the randomness.

**Implementation Location:** [notebooks/chapter_10/chapter-10.ipynb:458-493]()

**Parameters:**
- `init_temp` (default: 1.0) - Initial temperature
- `min_temp` (default: 0.3) - Minimum temperature  
- `exploration_ratio` (default: 0.8) - Fraction of max_steps used for decay
- `max_steps` (default: 25000) - Total training steps

**Temperature Decay:**
```
temp(t) = (init_temp - min_temp) * (1 - t/(max_steps * exploration_ratio)) + min_temp
temp(t) = clip(temp(t), min_temp, init_temp)
```

**Action Selection:**
```python
def select_action(model, state):
    q_values = model(state).detach().numpy()
    temp = _update_temp()
    
    # Compute softmax probabilities
    scaled_qs = q_values / temp
    norm_qs = scaled_qs - scaled_qs.max()  # numerical stability
    exp_qs = exp(norm_qs)
    probs = exp_qs / sum(exp_qs)
    
    # Sample action from distribution
    action = random_choice(actions, p=probs)
    return action
```

**Key Features:**
- High temperature → more uniform distribution (more exploration)
- Low temperature → peaked distribution (more exploitation)
- Naturally handles action preference based on Q-value magnitudes
- No hard cutoff between exploration and exploitation

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:458-493]()

---

## Integration with Training Loop

Action selection strategies are integrated into the agent's `interaction_step` method, which is called repeatedly during training episodes.

```mermaid
graph LR
    subgraph "Training Episode Loop"
        State["Current State"]
        Strategy["training_strategy<br/>select_action"]
        Env["Environment<br/>env.step"]
        NextState["Next State"]
        Buffer["ReplayBuffer<br/>store"]
        
        State -->|"state"| Strategy
        Model["online_model<br/>Q-values"] -->|"q_values"| Strategy
        Strategy -->|"action"| Env
        Env -->|"next_state,<br/>reward,<br/>done"| NextState
        State -->|"experience"| Buffer
        NextState -->|"loop"| State
    end
    
    subgraph "Strategy Types"
        Train["training_strategy<br/>EGreedy variants<br/>SoftMax"]
        Eval["evaluation_strategy<br/>GreedyStrategy"]
    end
    
    Train -.->|"used during<br/>interaction_step"| Strategy
    Eval -.->|"used during<br/>evaluate"| Strategy
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:39-116](), [notebooks/chapter_10/chapter-10.ipynb:657-667]()

---

## DQN Agent Integration

The following table shows how strategies are configured in DQN-based agents:

| Agent Method | Strategy Parameter | Typical Value |
|--------------|-------------------|---------------|
| `__init__` | `training_strategy_fn` | Lambda returning `EGreedyLinearStrategy()` or `EGreedyExpStrategy()` |
| `__init__` | `evaluation_strategy_fn` | Lambda returning `GreedyStrategy()` |
| `train` | `self.training_strategy` | Instantiated from `training_strategy_fn` |
| `train` | `self.evaluation_strategy` | Instantiated from `evaluation_strategy_fn` |
| `interaction_step` | Uses `self.training_strategy` | Called on each environment step |
| `evaluate` | Uses `self.evaluation_strategy` | Called during periodic evaluation |

**Code Example from DQN Agent:**

[notebooks/chapter_10/chapter-10.ipynb:657-667]() shows the `interaction_step` method:
```python
def interaction_step(self, state, env):
    action = self.training_strategy.select_action(self.online_model, state)
    new_state, reward, is_terminal, info = env.step(action)
    # ... store experience ...
    self.episode_exploration[-1] += int(self.training_strategy.exploratory_action_taken)
    return new_state, is_terminal
```

The `exploratory_action_taken` attribute is used to track exploration statistics during training.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:615-865]()

---

## Decay Schedule Comparison

The different epsilon-greedy variants produce distinct exploration schedules. Understanding these differences helps in selecting the appropriate strategy for a given problem.

```mermaid
graph TB
    subgraph "Decay Characteristics"
        Fixed["EGreedyStrategy<br/>Constant: ε = 0.1<br/>No decay"]
        Linear["EGreedyLinearStrategy<br/>Linear: ε(t) = 1.0 - 0.9*(t/20000)<br/>Uniform decay rate"]
        Exp["EGreedyExpStrategy<br/>Exponential: ε(t) via logspace<br/>Fast early, slow late"]
    end
    
    subgraph "Training Phases"
        Early["Early Training<br/>t < 5000"]
        Mid["Mid Training<br/>5000 ≤ t < 15000"]
        Late["Late Training<br/>t ≥ 15000"]
    end
    
    Exp -->|"High exploration"| Early
    Linear -->|"Medium exploration"| Early
    Fixed -->|"Low exploration"| Early
    
    Exp -->|"Medium exploration"| Mid
    Linear -->|"Medium exploration"| Mid
    Fixed -->|"Low exploration"| Mid
    
    Exp -->|"Low exploration"| Late
    Linear -->|"Low exploration"| Late
    Fixed -->|"Low exploration"| Late
```

**Typical Epsilon Values at Different Steps:**

| Strategy | Step 0 | Step 5000 | Step 10000 | Step 20000+ |
|----------|--------|-----------|------------|-------------|
| EGreedyStrategy | 0.10 | 0.10 | 0.10 | 0.10 |
| EGreedyLinearStrategy | 1.00 | 0.55 | 0.10 | 0.10 |
| EGreedyExpStrategy | 1.00 | ~0.15 | ~0.10 | 0.10 |

**Visualization Example:** [notebooks/chapter_09/chapter-09.ipynb:394-398]() demonstrates plotting epsilon values over time for `EGreedyStrategy`.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:394-398](), [notebooks/chapter_09/chapter-09.ipynb:407-436](), [notebooks/chapter_10/chapter-10.ipynb:421-450]()

---

## Temperature vs Epsilon Comparison

SoftMaxStrategy uses temperature instead of epsilon, providing a fundamentally different exploration mechanism:

| Aspect | Epsilon-Greedy | SoftMax (Boltzmann) |
|--------|----------------|---------------------|
| **Selection Method** | Binary: random or greedy | Probabilistic over all actions |
| **Parameter** | ε ∈ [0, 1] | τ (temperature) ∈ (0, ∞) |
| **Exploration Type** | Uniform random over actions | Weighted by Q-values |
| **Action Preferences** | All non-greedy actions equal | Higher Q → higher probability |
| **Greedy Limit** | ε → 0 | τ → 0 |
| **Random Limit** | ε → 1 | τ → ∞ |

**SoftMax Probability Formula:**
```
P(a|s) = exp(Q(s,a)/τ) / Σ_a' exp(Q(s,a')/τ)
```

Where τ is temperature. As τ decreases, the distribution becomes more peaked around the highest Q-value.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:458-493]()

---

## Practical Usage Examples

### Configuration for DQN Training

Typical configuration when instantiating a DQN agent:

```python
# Training strategy with linear decay
training_strategy_fn = lambda: EGreedyLinearStrategy(
    init_epsilon=1.0,
    min_epsilon=0.1,
    decay_steps=20000
)

# Evaluation strategy (always greedy)
evaluation_strategy_fn = lambda: GreedyStrategy()

# Agent initialization
agent = DDQN(
    # ... other parameters ...
    training_strategy_fn=training_strategy_fn,
    evaluation_strategy_fn=evaluation_strategy_fn,
    # ...
)
```

### Exploration Rate Tracking

The training loop tracks exploration statistics:

[notebooks/chapter_10/chapter-10.ipynb:752-755]() shows exploration ratio calculation:
```python
lst_100_exp_rat = np.array(
    self.episode_exploration[-100:]) / np.array(self.episode_timestep[-100:])
mean_100_exp_rat = np.mean(lst_100_exp_rat)
```

This computes the fraction of actions that were exploratory in the last 100 episodes, providing insight into the exploration-exploitation balance.

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:678-787]()

---

## Strategy Selection Guidelines

| Use Case | Recommended Strategy | Rationale |
|----------|---------------------|-----------|
| **Fast prototyping** | `EGreedyStrategy(epsilon=0.1)` | Simple, no hyperparameters to tune |
| **Standard training** | `EGreedyLinearStrategy()` | Balanced exploration schedule |
| **Sample-efficient learning** | `EGreedyExpStrategy()` | Rapid early exploration, careful late exploitation |
| **Continuous control** | `SoftMaxStrategy()` | Smooth probability distributions |
| **Evaluation/testing** | `GreedyStrategy()` | Deterministic, optimal behavior |

**Key Hyperparameters to Tune:**
- **Decay steps**: Should roughly match total training steps divided by 2-4
- **Min epsilon**: Typically 0.01-0.1 for continued exploration
- **Init epsilon**: Usually 1.0 to ensure thorough early exploration
- **Temperature ratio**: For SoftMax, adjust based on Q-value scales

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:342-436](), [notebooks/chapter_10/chapter-10.ipynb:343-493]()

---

# Page: Replay Buffer Implementation

# Replay Buffer Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document explains the `ReplayBuffer` class implementation used in value-based deep RL algorithms (DQN, DDQN, Dueling DQN). The replay buffer provides experience replay functionality through circular buffer storage and uniform random sampling. For prioritized experience replay (PER) which uses importance-based sampling, see [4.1.3](#4.1.3). For the complete DQN/DDQN agent implementations that use this buffer, see [4.1.2](#4.1.2).

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:500-545]()

---

## Overview

Experience replay is a core technique in off-policy deep RL that breaks temporal correlations in training data by storing experiences in a buffer and sampling them randomly during optimization. The `ReplayBuffer` class implements a fixed-size circular buffer that stores state transitions and provides uniform random sampling for training.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:500-545](), [notebooks/chapter_09/chapter-09.ipynb:715-730]()

---

## Data Structure Design

### Memory Arrays

The replay buffer stores experiences as separate NumPy arrays for each component of the transition tuple:

```
Experience tuple: (state, action, reward, next_state, done)
```

| Array | Contents | Description |
|-------|----------|-------------|
| `ss_mem` | States | Current state observations |
| `as_mem` | Actions | Actions taken |
| `rs_mem` | Rewards | Rewards received |
| `ps_mem` | Next states | Resulting state observations (p for "prime") |
| `ds_mem` | Done flags | Terminal state indicators |

Each array is pre-allocated with shape `(max_size,)` and dtype `np.ndarray`, allowing storage of arbitrary-shaped observations and scalar values.

**Replay Buffer Data Structure**

```mermaid
graph TB
    subgraph ReplayBuffer["ReplayBuffer"]
        max_size["max_size<br/>(capacity)"]
        batch_size["batch_size<br/>(sampling size)"]
        _idx["_idx<br/>(write pointer)"]
        size["size<br/>(current count)"]
        
        ss_mem["ss_mem[max_size]<br/>(states)"]
        as_mem["as_mem[max_size]<br/>(actions)"]
        rs_mem["rs_mem[max_size]<br/>(rewards)"]
        ps_mem["ps_mem[max_size]<br/>(next states)"]
        ds_mem["ds_mem[max_size]<br/>(done flags)"]
    end
    
    max_size -.defines capacity.-> ss_mem
    max_size -.defines capacity.-> as_mem
    max_size -.defines capacity.-> rs_mem
    max_size -.defines capacity.-> ps_mem
    max_size -.defines capacity.-> ds_mem
    
    _idx -.circular write index.-> ss_mem
    size -.tracks fill level.-> ss_mem
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:502-510]()

---

## Circular Buffer Storage

### Store Method

The `store` method implements circular buffer behavior by maintaining a write pointer (`_idx`) that wraps around when reaching capacity:

1. **Unpack experience**: Extract `(s, a, r, p, d)` components from the input tuple
2. **Write to arrays**: Store each component at index `_idx`
3. **Increment pointer**: Advance `_idx` and wrap using modulo: `_idx = _idx % max_size`
4. **Update size**: Increment `size` up to `max_size`

This design efficiently overwrites old experiences when the buffer is full, maintaining the most recent `max_size` transitions.

**Circular Buffer Write Operation**

```mermaid
graph LR
    subgraph "Store Operation"
        experience["experience<br/>(s,a,r,p,d)"]
        unpack["Unpack tuple"]
        write["Write to arrays<br/>at _idx"]
        increment["_idx = (_idx + 1)<br/>% max_size"]
        update_size["size = min(size+1,<br/>max_size)"]
    end
    
    experience --> unpack
    unpack --> write
    write --> increment
    increment --> update_size
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:516-528]()

---

## Random Sampling

### Sample Method

The `sample` method provides uniform random sampling without replacement for training batches:

1. **Determine batch size**: Use provided size or default `self.batch_size`
2. **Generate indices**: Use `np.random.choice(self.size, batch_size, replace=False)` for uniform sampling
3. **Extract experiences**: Index into all arrays simultaneously
4. **Stack batches**: Use `np.vstack` to create batch-first tensors
5. **Return tuple**: Output `(states, actions, rewards, next_states, dones)` ready for neural network consumption

The `replace=False` parameter ensures no duplicate experiences within a single batch, maintaining diversity.

**Sampling Process Flow**

```mermaid
graph TB
    sample_call["sample(batch_size)"]
    choose_indices["np.random.choice(size,<br/>batch_size,<br/>replace=False)"]
    index_arrays["Index all arrays:<br/>ss_mem[idxs]<br/>as_mem[idxs]<br/>..."]
    vstack["np.vstack each array"]
    return_tuple["Return (states, actions,<br/>rewards, next_states,<br/>dones)"]
    
    sample_call --> choose_indices
    choose_indices --> index_arrays
    index_arrays --> vstack
    vstack --> return_tuple
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:530-541]()

---

## Integration with Training Loop

### Initialization

The replay buffer is instantiated during agent initialization using a factory function pattern:

```
self.replay_buffer = self.replay_buffer_fn()
```

The `replay_buffer_fn` typically creates a `ReplayBuffer(max_size=..., batch_size=...)` instance with algorithm-specific parameters.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:705]()

### Experience Storage During Interaction

Within the `interaction_step` method, each environment transition is immediately stored:

```
experience = (state, action, reward, new_state, float(is_failure))
self.replay_buffer.store(experience)
```

Note that `is_failure` is distinguished from `is_terminal` to exclude truncations (timeouts), ensuring only true terminal states are marked as done.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:657-667]()

### Warm-Up Phase

Training doesn't begin until sufficient experiences are collected:

```python
min_samples = self.replay_buffer.batch_size * self.n_warmup_batches
if len(self.replay_buffer) > min_samples:
    experiences = self.replay_buffer.sample()
    experiences = self.online_model.load(experiences)
    self.optimize_model(experiences)
```

The `n_warmup_batches` parameter (typically 5-10) ensures the buffer contains diverse experiences before training begins.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:723-727]()

### Training Loop Integration Flow

```mermaid
graph TB
    env_step["env.step(action)"]
    create_exp["Create experience tuple<br/>(s, a, r, s', done)"]
    store["replay_buffer.store(experience)"]
    check_warmup{"len(buffer) ><br/>min_samples?"}
    sample["experiences = buffer.sample()"]
    load["experiences = model.load()"]
    optimize["optimize_model(experiences)"]
    
    env_step --> create_exp
    create_exp --> store
    store --> check_warmup
    check_warmup -->|Yes| sample
    check_warmup -->|No| env_step
    sample --> load
    load --> optimize
    optimize --> env_step
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:720-727]()

---

## Memory Efficiency Considerations

### Array Pre-allocation

The buffer pre-allocates all arrays at initialization with `np.empty(shape=(max_size), dtype=np.ndarray)`. This avoids dynamic resizing and ensures O(1) write operations. Each array element stores a reference to the actual data (states, actions, etc.), allowing variable-sized observations.

### Size Tracking

The `size` attribute tracks the current fill level, preventing sampling from uninitialized array positions. The `__len__` method returns this value, enabling standard Python length checks: `if len(self.replay_buffer) > threshold`.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:543-544]()

---

## Usage Pattern Example

The typical usage pattern within DQN-family agents follows this sequence:

| Stage | Operation | Code Location |
|-------|-----------|---------------|
| 1. Instantiation | `replay_buffer = ReplayBuffer(max_size=50000, batch_size=64)` | Constructor |
| 2. Interaction | `replay_buffer.store((s, a, r, s', done))` | `interaction_step` |
| 3. Check readiness | `if len(replay_buffer) > min_samples:` | Training loop |
| 4. Sample | `experiences = replay_buffer.sample()` | Training loop |
| 5. Train | `optimize_model(experiences)` | Training loop |

This decouples experience collection from learning, enabling off-policy training where the agent learns from past experiences rather than only the most recent trajectory.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:657-727]()

---

## Key Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_size` | 10000 | Buffer capacity; older experiences are overwritten |
| `batch_size` | 64 | Default sampling size for training batches |

These values are configurable based on:
- **Memory constraints**: Larger buffers require more RAM
- **Sample efficiency**: Larger buffers provide more diverse samples but slower updates
- **Batch size**: Affects gradient estimation quality and training stability

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:502-504]()

---

## Relationship to Other Components

```mermaid
graph TB
    subgraph "Agent (DQN/DDQN)"
        init["__init__:<br/>self.replay_buffer =<br/>replay_buffer_fn()"]
        interaction["interaction_step:<br/>store experience"]
        train_loop["train:<br/>sample and optimize"]
    end
    
    subgraph "ReplayBuffer"
        store_method["store(experience)"]
        sample_method["sample(batch_size)"]
        len_method["__len__()"]
    end
    
    subgraph "Neural Network"
        load_method["model.load(experiences)"]
        optimize["optimize_model(experiences)"]
    end
    
    init -.creates.-> ReplayBuffer
    interaction --> store_method
    train_loop --> len_method
    len_method -.checks size.-> train_loop
    train_loop --> sample_method
    sample_method --> load_method
    load_method --> optimize
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:615-727]()

---

# Page: Policy-Based Deep RL (Chapters 11-12)

# Policy-Based Deep RL (Chapters 11-12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This section documents the policy-based and actor-critic deep reinforcement learning implementations in Chapters 11 and 12. These chapters cover algorithms that directly learn policy functions using neural networks, contrasting with the value-based methods documented in [Value-Based Deep RL (Chapters 8-10)](#4.1).

**Chapter 11** implements classical policy gradient and actor-critic methods for discrete action spaces (CartPole environment):
- REINFORCE (Monte Carlo Policy Gradient)
- VPG (Vanilla Policy Gradient with baseline)
- A3C (Asynchronous Advantage Actor-Critic)
- GAE (Generalized Advantage Estimation)
- A2C (Synchronous Advantage Actor-Critic)

**Chapter 12** implements advanced actor-critic methods for continuous action spaces (Pendulum, PyBullet environments):
- DDPG (Deep Deterministic Policy Gradient)
- TD3 (Twin Delayed DDPG)
- SAC (Soft Actor-Critic)
- PPO (Proximal Policy Optimization)

For information about classical tabular policy methods, see [Control Methods (Chapter 6)](#3.5). For utility functions and visualization helpers, see [Utility Functions and Helpers](#3.7).

**Sources:** [README.md:125-141](), [notebooks/chapter_11/chapter-11.ipynb:1-10](), [notebooks/chapter_12/chapter-12.ipynb:1-10]()

---

## Algorithm Taxonomy and Progression

Policy-based methods learn a parameterized policy π(a|s;θ) directly rather than deriving it from a value function. This enables learning stochastic policies, handling continuous action spaces, and providing theoretical convergence guarantees through policy gradient theorems.

```mermaid
graph TB
    subgraph "Discrete Actions (Chapter 11)"
        REINFORCE["REINFORCE<br/>Monte Carlo Returns<br/>No Baseline"]
        VPG["VPG<br/>Monte Carlo Returns<br/>Value Baseline"]
        A3C["A3C<br/>n-step Returns<br/>Asynchronous Workers"]
        GAE["GAE<br/>λ-Returns<br/>Generalized Advantage"]
        A2C["A2C<br/>n-step Returns<br/>Synchronous Workers"]
        
        REINFORCE -->|"Add baseline"| VPG
        VPG -->|"Multi-threading"| A3C
        A3C -->|"Better advantage"| GAE
        GAE -->|"Synchronous"| A2C
    end
    
    subgraph "Continuous Actions (Chapter 12)"
        DDPG["DDPG<br/>Deterministic Policy<br/>Off-Policy"]
        TD3["TD3<br/>Twin Critics<br/>Delayed Updates"]
        SAC["SAC<br/>Stochastic Policy<br/>Entropy Regularization"]
        PPO["PPO<br/>Trust Region<br/>Clipped Objective"]
        
        DDPG -->|"Reduce overestimation"| TD3
        DDPG -->|"Maximum entropy"| SAC
        A2C -.->|"Trust region"| PPO
    end
    
    VPG -.->|"Extend to continuous"| DDPG
    
    style REINFORCE fill:#f9f9f9
    style DDPG fill:#f9f9f9
```

**Key Distinctions:**

| Property | REINFORCE/VPG/A3C/A2C | DDPG/TD3 | SAC | PPO |
|----------|----------------------|----------|-----|-----|
| Policy Type | Stochastic | Deterministic | Stochastic | Stochastic |
| Action Space | Discrete | Continuous | Continuous | Both |
| Learning | On-Policy | Off-Policy | Off-Policy | On-Policy |
| Replay Buffer | No | Yes | Yes | No |
| Key Innovation | Policy Gradient Theorem | Actor-Critic for Continuous | Entropy Maximization | Trust Region |

**Sources:** [README.md:125-141](), [notebooks/chapter_11/chapter-11.ipynb:333-609](), [notebooks/chapter_12/chapter-12.ipynb:298-817]()

---

## Network Architectures

### FCDAP: Fully Connected Discrete Action Policy

The `FCDAP` class implements a stochastic policy network for discrete action spaces using a categorical distribution over actions.

```mermaid
graph LR
    Input["State<br/>torch.Tensor"] --> InputLayer["nn.Linear<br/>input_dim → hidden_dims[0]"]
    InputLayer --> Activation1["F.relu"]
    Activation1 --> Hidden["Hidden Layers<br/>nn.ModuleList"]
    Hidden --> Output["nn.Linear<br/>hidden_dims[-1] → output_dim"]
    Output --> Logits["Action Logits"]
    
    Logits --> Dist["torch.distributions.Categorical"]
    Dist --> Sample["action.sample()"]
    Dist --> LogProb["log_prob(action)"]
    Dist --> Entropy["entropy()"]
    
    Sample --> Action["Selected Action"]
    LogProb --> Training["Policy Gradient<br/>Loss Calculation"]
    Entropy --> Training
```

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `forward(state)` | Compute action logits | Tensor of shape (batch, n_actions) |
| `full_pass(state)` | Sample action and compute training statistics | (action, is_exploratory, log_prob, entropy) |
| `select_action(state)` | Sample action from policy | Integer action index |
| `select_greedy_action(state)` | Deterministic action selection | argmax(logits) |

**Implementation Details:**
- Uses `torch.distributions.Categorical(logits=logits)` for sampling
- Log probabilities enable policy gradient computation: ∇log π(a|s)
- Entropy term can be used for exploration bonus
- `is_exploratory` flag indicates if action differs from greedy choice

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

### FCDP: Fully Connected Deterministic Policy

The `FCDP` class implements a deterministic policy network for continuous action spaces with automatic action bound rescaling.

```mermaid
graph TB
    State["State Input"] --> Format["_format()<br/>Convert to Tensor"]
    Format --> Input["nn.Linear<br/>input_dim → hidden[0]"]
    Input --> Act1["activation_fc<br/>Default: F.relu"]
    Act1 --> Hidden["Hidden Layers<br/>nn.ModuleList"]
    Hidden --> OutputLayer["nn.Linear<br/>hidden[-1] → action_dim"]
    OutputLayer --> OutAct["out_activation_fc<br/>Default: F.tanh"]
    OutAct --> NNRange["Output ∈ [nn_min, nn_max]"]
    
    NNRange --> Rescale["rescale_fn"]
    Bounds["env_min, env_max<br/>From action_space.low/high"] --> Rescale
    Rescale --> Action["Action ∈ [env_min, env_max]"]
```

**Action Rescaling Formula:**
```
rescale_fn = (x - nn_min) * (env_max - env_min) / (nn_max - nn_min) + env_min
```

Where:
- `nn_min = tanh(-∞) = -1`
- `nn_max = tanh(∞) = +1`
- `env_min, env_max` from `action_space.low`, `action_space.high`

**GPU Support:**
- Automatically detects CUDA availability
- Moves model and bounds tensors to device
- Device: `"cuda:0"` if available, else `"cpu"`

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:371-428]()

---

### FCQV: Fully Connected Q-Value Critic

The `FCQV` class implements a critic network that estimates Q(s,a) for continuous action spaces, used in actor-critic algorithms.

```mermaid
graph TB
    State["State"] --> StateFormat["_format(state)"]
    Action["Action"] --> ActionFormat["_format(action)"]
    
    StateFormat --> Input["nn.Linear<br/>input_dim → hidden[0]"]
    Input --> Act1["activation_fc"]
    Act1 --> Concat["torch.cat((x, u), dim=1)"]
    ActionFormat --> Concat
    
    Concat --> Hidden1["nn.Linear<br/>hidden[0]+action_dim → hidden[1]"]
    Hidden1 --> Act2["activation_fc"]
    Act2 --> HiddenRest["Remaining Hidden Layers"]
    HiddenRest --> Output["nn.Linear<br/>hidden[-1] → 1"]
    Output --> QValue["Q(s,a) Value"]
```

**Architecture Features:**
- **Late fusion:** Actions concatenated after first hidden layer
- Follows DDPG architecture design from Lillicrap et al. (2015)
- Single scalar output: Q-value estimate
- `load()` method converts numpy experiences to device tensors

**Batch Loading:**
```python
states, actions, new_states, rewards, is_terminals = experiences
# Convert to torch tensors on device
states = torch.from_numpy(states).float().to(self.device)
actions = torch.from_numpy(actions).float().to(self.device)
# ... similar for other tensors
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:307-363]()

---

## REINFORCE Algorithm Implementation

REINFORCE is the foundational policy gradient algorithm using Monte Carlo returns without a value function baseline.

### Class Structure

```mermaid
graph TB
    subgraph "REINFORCE Class"
        Init["__init__()<br/>policy_model_fn<br/>policy_optimizer_fn<br/>policy_optimizer_lr"]
        Train["train()<br/>Episode Loop"]
        Optimize["optimize_model()<br/>Policy Gradient Update"]
        Interact["interaction_step()<br/>Collect Experience"]
        Evaluate["evaluate()<br/>Greedy Rollouts"]
    end
    
    subgraph "Episode Execution"
        Reset["env.reset()"] --> Step["interaction_step()"]
        Step --> Collect["Store logpas, rewards"]
        Collect --> Terminal{"is_terminal?"}
        Terminal -->|No| Step
        Terminal -->|Yes| Optimize
        Optimize --> Stats["Track Metrics"]
    end
    
    Train --> Reset
    Stats --> CheckGoal{"Goal Reached?"}
    CheckGoal -->|No| Reset
    CheckGoal -->|Yes| Final["Final Evaluation"]
```

### Monte Carlo Return Calculation

The core of REINFORCE is computing discounted returns for each timestep:

```mermaid
graph LR
    Rewards["rewards = [r₀, r₁, ..., rₜ]"] --> Discounts["discounts = [γ⁰, γ¹, ..., γᵀ]"]
    Discounts --> Returns["Gₜ = Σ γᵏ⁻ᵗ rₖ"]
    Returns --> Loss["Loss = -Σ discounts * returns * log π(aₜ|sₜ)"]
```

**Implementation:**
```python
T = len(self.rewards)
discounts = np.logspace(0, T, num=T, base=self.gamma, endpoint=False)
returns = np.array([np.sum(discounts[:T-t] * self.rewards[t:]) for t in range(T)])
policy_loss = -(discounts * returns * self.logpas).mean()
```

### Training Loop Pattern

| Phase | Actions | Tracked Metrics |
|-------|---------|-----------------|
| **Episode Collection** | Execute policy, store (logpa, reward) | `episode_reward`, `episode_timestep`, `episode_exploration` |
| **Optimization** | Compute returns, update policy | `policy_loss` |
| **Evaluation** | Greedy policy evaluation | `evaluation_scores` |
| **Checkpointing** | Save model state | `checkpoint_dir/model.{ep}.tar` |
| **Statistics** | Compute rolling averages | `mean_100_reward`, `mean_100_eval_score` |

**Termination Conditions:**
- `reached_max_minutes`: Wallclock time exceeds limit
- `reached_max_episodes`: Episode count exceeds limit
- `reached_goal_mean_reward`: 100-episode mean eval score ≥ goal

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:399-609]()

---

## DDPG Algorithm Implementation

DDPG extends the actor-critic framework to continuous action spaces with deterministic policies and experience replay.

### Component Architecture

```mermaid
graph TB
    subgraph "DDPG Agent Components"
        OnlinePolicy["online_policy_model<br/>FCDP"]
        TargetPolicy["target_policy_model<br/>FCDP"]
        OnlineValue["online_value_model<br/>FCQV"]
        TargetValue["target_value_model<br/>FCQV"]
        Buffer["replay_buffer<br/>ReplayBuffer"]
        TrainStrat["training_strategy<br/>NormalNoiseStrategy"]
        EvalStrat["evaluation_strategy<br/>GreedyStrategy"]
    end
    
    subgraph "Update Flow"
        Experience["Environment<br/>Interaction"] --> Buffer
        Buffer --> Sample["Sample Batch"]
        Sample --> ValueOpt["Optimize Value<br/>TD Error"]
        ValueOpt --> PolicyOpt["Optimize Policy<br/>Q-Maximization"]
        PolicyOpt --> TargetUpdate["Soft Target Update<br/>τ = 0.005"]
    end
    
    OnlinePolicy --> Experience
    TrainStrat --> Experience
    TargetPolicy --> ValueOpt
    TargetValue --> ValueOpt
    OnlineValue --> ValueOpt
    OnlineValue --> PolicyOpt
    OnlinePolicy --> PolicyOpt
    
    TargetUpdate --> TargetPolicy
    TargetUpdate --> TargetValue
```

### Dual Optimization Process

DDPG performs two separate optimization steps per training iteration:

**Value Network Update (Critic):**
```python
# Compute target Q-values using target networks
argmax_a_q_sp = self.target_policy_model(next_states)
max_a_q_sp = self.target_value_model(next_states, argmax_a_q_sp)
target_q_sa = rewards + self.gamma * max_a_q_sp * (1 - is_terminals)

# TD error
q_sa = self.online_value_model(states, actions)
td_error = q_sa - target_q_sa.detach()
value_loss = td_error.pow(2).mul(0.5).mean()
```

**Policy Network Update (Actor):**
```python
# Maximize Q-value of selected actions
argmax_a_q_s = self.online_policy_model(states)
max_a_q_s = self.online_value_model(states, argmax_a_q_s)
policy_loss = -max_a_q_s.mean()  # Gradient ascent on Q
```

### Soft Target Network Updates

Unlike DQN's hard updates, DDPG uses soft (Polyak averaging) updates every step:

```python
def update_networks(self, tau=0.005):
    for target, online in zip(self.target_value_model.parameters(), 
                              self.online_value_model.parameters()):
        target.data.copy_((1.0 - tau) * target.data + tau * online.data)
    
    for target, online in zip(self.target_policy_model.parameters(), 
                              self.online_policy_model.parameters()):
        target.data.copy_((1.0 - tau) * target.data + tau * online.data)
```

**Target update formula:** θ' ← (1-τ)θ' + τθ

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:536-817]()

---

## Action Selection Strategies

Policy-based methods require different exploration strategies than value-based methods due to the direct policy representation.

### Strategy Comparison

```mermaid
graph TB
    subgraph "Discrete Actions (Chapter 11)"
        StochasticPolicy["FCDAP.full_pass()"]
        StochasticPolicy --> Categorical["Categorical Distribution"]
        Categorical --> Sample["action.sample()"]
        Categorical --> Greedy["argmax(logits)"]
    end
    
    subgraph "Continuous Actions (Chapter 12)"
        DeterministicPolicy["FCDP.forward()"]
        DeterministicPolicy --> NormalNoise["NormalNoiseStrategy"]
        DeterministicPolicy --> GreedyStrat["GreedyStrategy"]
        
        NormalNoise --> Noisy["action = μ(s) + N(0, σ)"]
        GreedyStrat --> Pure["action = μ(s)"]
    end
    
    Sample --> LogProb["log_prob(action)<br/>For Policy Gradient"]
    Noisy --> Clip["np.clip(action, low, high)"]
```

### NormalNoiseStrategy

Adds Gaussian noise to deterministic policy outputs for exploration:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `bounds` | (low, high) action space bounds | From `action_space.low/high` |
| `exploration_noise_ratio` | Noise scale relative to action range | 0.1 |
| `max_exploration` | Use full action range as noise scale | False (during warmup) |

**Noise Injection Tracking:**
```python
self.ratio_noise_injected = np.mean(abs((greedy_action - action)/(self.high - self.low)))
```

This ratio measures how much exploration is occurring, useful for debugging and analysis.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:507-528]()

### GreedyStrategy

Pure exploitation strategy used during evaluation:

```python
def select_action(self, model, state):
    with torch.no_grad():
        greedy_action = model(state).cpu().detach().data.numpy().squeeze()
    action = np.clip(greedy_action, self.low, self.high)
    return np.reshape(action, self.high.shape)
```

**Key Features:**
- No gradient computation (`torch.no_grad()`)
- Clips actions to valid bounds
- Used by `evaluate()` method for consistent performance measurement

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:488-499]()

---

## Replay Buffer for Off-Policy Learning

DDPG, TD3, and SAC use experience replay to decorrelate training samples and enable off-policy learning.

### ReplayBuffer Implementation

```mermaid
graph TB
    subgraph "Circular Buffer Storage"
        State["ss_mem[max_size]<br/>State Arrays"]
        Action["as_mem[max_size]<br/>Action Arrays"]
        Reward["rs_mem[max_size]<br/>Reward Arrays"]
        NextState["ps_mem[max_size]<br/>Next State Arrays"]
        Done["ds_mem[max_size]<br/>Done Flags"]
    end
    
    subgraph "Operations"
        Store["store(sample)<br/>Add (s,a,r,s',d)"]
        Sample["sample(batch_size)<br/>Random Sampling"]
        Index["_idx: Current Position<br/>size: Filled Elements"]
    end
    
    Store --> State
    Store --> Action
    Store --> Reward
    Store --> NextState
    Store --> Done
    
    Sample --> State
    Sample --> Action
    Sample --> Reward
    Sample --> NextState
    Sample --> Done
    
    Index --> Store
    Index --> Sample
```

### Memory Structure

| Array | Data Type | Shape | Contents |
|-------|-----------|-------|----------|
| `ss_mem` | np.ndarray (objects) | (max_size,) | Current states |
| `as_mem` | np.ndarray (objects) | (max_size,) | Actions taken |
| `rs_mem` | np.ndarray (objects) | (max_size,) | Rewards received |
| `ps_mem` | np.ndarray (objects) | (max_size,) | Next states |
| `ds_mem` | np.ndarray (objects) | (max_size,) | Terminal flags |

**Circular Buffer Logic:**
```python
def store(self, sample):
    s, a, r, p, d = sample
    self.ss_mem[self._idx] = s
    # ... store other components
    self._idx = (self._idx + 1) % self.max_size
    self.size = min(self.size + 1, self.max_size)
```

### Sampling Process

```python
def sample(self, batch_size=None):
    idxs = np.random.choice(self.size, batch_size, replace=False)
    experiences = (np.vstack(self.ss_mem[idxs]),
                   np.vstack(self.as_mem[idxs]),
                   np.vstack(self.rs_mem[idxs]),
                   np.vstack(self.ps_mem[idxs]),
                   np.vstack(self.ds_mem[idxs]))
    return experiences
```

**Key Properties:**
- **Uniform sampling:** Each stored transition equally likely
- **No replacement:** Batch contains unique samples
- **Stacking:** `np.vstack()` converts list of arrays to batch tensor
- **Size tracking:** `self.size` tracks filled capacity

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:436-480]()

---

## Training Loop Structure

All policy-based agents follow a consistent training loop pattern with algorithm-specific variations.

### Common Training Flow

```mermaid
graph TB
    Start["train() Initialization"] --> EnvSetup["Create Environment<br/>Set Seeds"]
    EnvSetup --> ModelSetup["Initialize Networks<br/>Optimizers, Buffers"]
    ModelSetup --> EpisodeLoop["Episode Loop"]
    
    EpisodeLoop --> Reset["state = env.reset()"]
    Reset --> StepLoop["Timestep Loop"]
    
    StepLoop --> Interact["interaction_step(state, env)"]
    Interact --> StoreExp["Store Experience"]
    StoreExp --> CheckBuffer{"Buffer<br/>Full Enough?"}
    
    CheckBuffer -->|Yes| OptModel["optimize_model()"]
    CheckBuffer -->|No| SkipOpt["Skip Optimization"]
    
    OptModel --> CheckTarget{"Target<br/>Update<br/>Time?"}
    SkipOpt --> CheckTarget
    
    CheckTarget -->|Yes| UpdateTarget["update_networks(tau)"]
    CheckTarget -->|No| CheckTerm{"Terminal?"}
    UpdateTarget --> CheckTerm
    
    CheckTerm -->|No| StepLoop
    CheckTerm -->|Yes| EvalEpisode["evaluate() Policy"]
    
    EvalEpisode --> SaveCkpt["save_checkpoint()"]
    SaveCkpt --> Stats["Compute Statistics"]
    Stats --> CheckGoal{"Goal<br/>Reached?"}
    
    CheckGoal -->|No| EpisodeLoop
    CheckGoal -->|Yes| FinalEval["Final Evaluation<br/>100 Episodes"]
    FinalEval --> Cleanup["Close Environment<br/>Clean Checkpoints"]
```

### Algorithm-Specific Differences

| Algorithm | Optimization Trigger | Target Updates | Experience Collection |
|-----------|---------------------|----------------|----------------------|
| **REINFORCE** | End of episode (Monte Carlo) | None | Full episode rollout |
| **A3C/A2C** | Every n-steps | Periodic hard copy | n-step rollouts |
| **DDPG** | Every step (if buffer ready) | Every step (soft update τ=0.005) | Single transitions |
| **TD3** | Every step | Every 2 policy steps | Single transitions |
| **SAC** | Every step | Every step (soft update) | Single transitions |
| **PPO** | End of epoch | None (on-policy) | Multiple parallel rollouts |

### Warmup Phase

Off-policy methods (DDPG, TD3, SAC) fill the replay buffer before training:

```python
min_samples = self.replay_buffer.batch_size * self.n_warmup_batches
if len(self.replay_buffer) > min_samples:
    experiences = self.replay_buffer.sample()
    self.optimize_model(experiences)
```

**Typical warmup settings:**
- `n_warmup_batches = 5`
- `batch_size = 256`
- Minimum samples before training: 1,280 transitions

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:432-538](), [notebooks/chapter_12/chapter-12.ipynb:627-749]()

---

## Performance Tracking and Metrics

Policy-based agents track comprehensive statistics during training for monitoring convergence and debugging.

### Tracked Metrics

```mermaid
graph LR
    subgraph "Episode Metrics"
        Reward["episode_reward<br/>Cumulative reward per episode"]
        Timestep["episode_timestep<br/>Episode length"]
        Exploration["episode_exploration<br/>Exploration ratio"]
        Seconds["episode_seconds<br/>Training time"]
    end
    
    subgraph "Evaluation Metrics"
        EvalScore["evaluation_scores<br/>Greedy policy performance"]
    end
    
    subgraph "Rolling Statistics"
        Mean10["mean_10_reward<br/>Recent performance"]
        Mean100Reward["mean_100_reward<br/>Training performance"]
        Mean100Eval["mean_100_eval_score<br/>Evaluation performance"]
        Mean100Exp["mean_100_exp_rat<br/>Exploration rate"]
    end
    
    Reward --> Mean10
    Reward --> Mean100Reward
    EvalScore --> Mean100Eval
    Exploration --> Mean100Exp
```

### Result Array Structure

Each training run returns a numpy array of shape `(max_episodes, 5)`:

| Column | Metric | Description |
|--------|--------|-------------|
| 0 | `total_step` | Cumulative environment steps |
| 1 | `mean_100_reward` | Rolling 100-episode mean training reward |
| 2 | `mean_100_eval_score` | Rolling 100-episode mean evaluation score |
| 3 | `training_time` | Cumulative time spent training (seconds) |
| 4 | `wallclock_elapsed` | Total elapsed wallclock time (seconds) |

**Multi-seed training:**
```python
reinforce_results = []
for seed in SEEDS:  # SEEDS = (12, 34, 56, 78, 90)
    result, final_eval_score, training_time, wallclock_time = agent.train(...)
    reinforce_results.append(result)
reinforce_results = np.array(reinforce_results)  # Shape: (5, max_episodes, 5)
```

### Debug Message Format

```python
debug_message = 'el {}, ep {:04}, ts {:06}, '
debug_message += 'ar 10 {:05.1f}±{:05.1f}, '
debug_message += '100 {:05.1f}±{:05.1f}, '
debug_message += 'ex 100 {:02.1f}±{:02.1f}, '
debug_message += 'ev {:05.1f}±{:05.1f}'
```

**Output example:**
```
el 00:01:29, ep 0681, ts 112224, ar 10 303.8±132.4, 100 397.9±106.0, ex 100 0.3±0.0, ev 475.1±057.4
```

**Abbreviations:**
- `el`: Elapsed time (HH:MM:SS)
- `ep`: Episode number
- `ts`: Total timesteps
- `ar 10`: Average reward (last 10 episodes) ± std
- `100`: Average reward (last 100 episodes) ± std
- `ex 100`: Exploration ratio (last 100 episodes) ± std
- `ev`: Evaluation score (last 100 episodes) ± std

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:484-528](), [notebooks/chapter_12/chapter-12.ipynb:696-738]()

---

## Evaluation and Visualization

Policy-based agents provide methods for evaluating trained policies and visualizing agent behavior.

### Evaluation Method

```mermaid
graph LR
    Start["evaluate(policy, env, n_episodes)"] --> Loop["For each episode"]
    Loop --> Reset["s = env.reset()"]
    Reset --> Select["a = strategy.select_action(policy, s)"]
    Select --> Step["s', r, d = env.step(a)"]
    Step --> Accumulate["rs[-1] += r"]
    Accumulate --> Check{"d?"}
    Check -->|No| Select
    Check -->|Yes| NextEp{"More<br/>episodes?"}
    NextEp -->|Yes| Loop
    NextEp -->|No| Stats["np.mean(rs), np.std(rs)"]
```

**Evaluation vs Training:**

| Aspect | Training | Evaluation |
|--------|----------|------------|
| Strategy | `training_strategy` (exploration) | `evaluation_strategy` (greedy) |
| Gradient | Enabled | Disabled (`torch.no_grad()`) |
| Frequency | Every episode | Configurable (default: 1 per training episode) |
| Purpose | Policy improvement | Performance monitoring |

### Checkpoint Management

```python
def get_cleaned_checkpoints(self, n_checkpoints=5):
    paths = glob.glob(os.path.join(self.checkpoint_dir, '*.tar'))
    paths_dic = {int(path.split('.')[-2]): path for path in paths}
    last_ep = max(paths_dic.keys())
    checkpoint_idxs = np.linspace(1, last_ep+1, n_checkpoints, 
                                   endpoint=True, dtype=np.int)-1
    
    # Keep only selected checkpoints
    for idx, path in paths_dic.items():
        if idx in checkpoint_idxs:
            self.checkpoint_paths[idx] = path
        else:
            os.unlink(path)  # Delete intermediate checkpoints
```

**Checkpoint selection:**
- Linearly spaced across training (e.g., episodes 0, 170, 341, 511, 681)
- Saves disk space by removing intermediate models
- Enables progression visualization

### Demonstration Methods

**demo_last()** - Show fully trained agent:
```python
def demo_last(self, title='Fully-trained {} Agent', n_episodes=3):
    env = self.make_env_fn(**self.make_env_kargs, 
                           monitor_mode='evaluation', 
                           render=True, record=True)
    
    checkpoint_paths = self.get_cleaned_checkpoints()
    last_ep = max(checkpoint_paths.keys())
    self.policy_model.load_state_dict(torch.load(checkpoint_paths[last_ep]))
    
    self.evaluate(self.policy_model, env, n_episodes=n_episodes)
    env.close()
    return HTML(data=get_gif_html(env.videos, title, max_n_videos))
```

**demo_progression()** - Show learning progression:
```python
def demo_progression(self, title='{} Agent progression', max_n_videos=5):
    env = self.make_env_fn(**self.make_env_kargs, 
                           monitor_mode='evaluation', 
                           render=True, record=True)
    
    checkpoint_paths = self.get_cleaned_checkpoints()
    for i in sorted(checkpoint_paths.keys()):
        self.policy_model.load_state_dict(torch.load(checkpoint_paths[i]))
        self.evaluate(self.policy_model, env, n_episodes=1)
    
    env.close()
    return HTML(data=get_gif_html(env.videos, title, 
                                   subtitle_eps=sorted(checkpoint_paths.keys())))
```

**Video generation workflow:**
1. Monitor wrapper records episodes as MP4
2. `get_gif_html()` converts MP4 to GIF using ffmpeg
3. Base64 encoding embeds in HTML
4. Inline display in Jupyter notebooks

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:540-609](), [notebooks/chapter_12/chapter-12.ipynb:751-816](), [notebooks/chapter_11/chapter-11.ipynb:189-276]()

---

## Environment Wrappers for Policy Learning

Policy-based methods in Chapter 11 use custom environment wrappers to modify the reward structure of CartPole for better learning dynamics.

### Wrapper Implementations

```mermaid
graph TB
    subgraph "CartPole Reward Modifications"
        Standard["CartPole-v1<br/>+1 per timestep"]
        Discounted["DiscountedCartPole<br/>-1 when pole falls, 0 otherwise"]
        MC["MCCartPole<br/>0 when fail, max_steps when success"]
    end
    
    Standard --> |"Wrapper"| Discounted
    Standard --> |"Wrapper"| MC
    
    Discounted --> REINFORCE["REINFORCE Training"]
    MC --> REINFORCE
```

### DiscountedCartPole

Sparse negative rewards encourage the agent to maximize episode length:

```python
class DiscountedCartPole(gym.Wrapper):
    def step(self, a):
        o, r, d, _ = self.env.step(a)
        (x, x_dot, theta, theta_dot) = o
        pole_fell = x < -self.env.unwrapped.x_threshold \
                    or x > self.env.unwrapped.x_threshold \
                    or theta < -self.env.unwrapped.theta_threshold_radians \
                    or theta > self.env.unwrapped.theta_threshold_radians
        r = -1 if pole_fell else 0
        return o, r, d, _
```

**Reward structure:**
- **Failure:** r = -1 (pole falls or cart exits bounds)
- **Success:** r = 0 (pole balanced)
- Encourages minimizing negative reward = maximizing episode length

### MCCartPole

Binary outcome rewards suited for Monte Carlo methods:

```python
class MCCartPole(gym.Wrapper):
    def step(self, a):
        o, r, d, _ = self.env.step(a)
        # ... check pole_fell ...
        if d:
            if pole_fell:
                r = 0  # Done in failure
            else:
                r = self.env._max_episode_steps  # Done successfully
        return o, r, d, _
```

**Reward structure:**
- **Premature termination:** r = 0
- **Successful completion:** r = 500 (max episode steps for CartPole-v1)
- Only provides reward at episode end, pure Monte Carlo signal

**Usage pattern:**
```python
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='CartPole-v1',
    inner_wrappers=[DiscountedCartPole,]  # or [MCCartPole,]
)
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:287-327]()

---

## Hyperparameter Configurations

Policy-based methods require careful hyperparameter tuning. Below are the configurations used in the implementations.

### Chapter 11: Discrete Action Policies (CartPole)

**REINFORCE Configuration:**

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| Environment | `CartPole-v1` | Gym discrete control task |
| Policy Network | `FCDAP(4, 2, hidden_dims=(128, 64))` | 2-layer network |
| Optimizer | `Adam(lr=0.0005)` | Policy optimizer |
| Discount γ | 1.00 | No discounting (episodic) |
| Max Episodes | 10,000 | Training budget |
| Max Minutes | 10 | Wallclock time limit |
| Goal Reward | 475 | Success threshold (100-ep mean eval) |
| Seeds | (12, 34, 56, 78, 90) | 5 random seeds for reproducibility |

**Training command pattern:**
```python
environment_settings = {
    'env_name': 'CartPole-v1',
    'gamma': 1.00,
    'max_minutes': 10,
    'max_episodes': 10000,
    'goal_mean_100_reward': 475
}

policy_model_fn = lambda nS, nA: FCDAP(nS, nA, hidden_dims=(128,64))
policy_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)
policy_optimizer_lr = 0.0005

agent = REINFORCE(policy_model_fn, policy_optimizer_fn, policy_optimizer_lr)
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:669-698]()

### Chapter 12: Continuous Action Policies (Pendulum)

**DDPG Configuration:**

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| Environment | `Pendulum-v0` | Continuous control task |
| Policy Network | `FCDP(3, bounds, hidden_dims=(256, 256))` | Deterministic policy |
| Value Network | `FCQV(3, 1, hidden_dims=(256, 256))` | Q-function critic |
| Policy Optimizer | `Adam(lr=0.0003)` | Actor optimizer |
| Value Optimizer | `Adam(lr=0.0003)` | Critic optimizer |
| Replay Buffer | `max_size=100000, batch_size=256` | Experience replay |
| Warmup Batches | 5 | Fill buffer before training |
| Noise Strategy | `NormalNoiseStrategy(exploration_noise_ratio=0.1)` | Gaussian exploration |
| Target Update | `τ=0.005, every step` | Soft Polyak averaging |
| Discount γ | 0.99 | Standard discounting |
| Max Episodes | 500 | Training budget |
| Max Minutes | 20 | Wallclock time limit |
| Goal Reward | -150 | Success threshold |

**Training command pattern:**
```python
policy_model_fn = lambda nS, bounds: FCDP(nS, bounds, hidden_dims=(256,256))
value_model_fn = lambda nS, nA: FCQV(nS, nA, hidden_dims=(256,256))

training_strategy_fn = lambda bounds: NormalNoiseStrategy(bounds, 
                                                           exploration_noise_ratio=0.1)
evaluation_strategy_fn = lambda bounds: GreedyStrategy(bounds)

replay_buffer_fn = lambda: ReplayBuffer(max_size=100000, batch_size=256)

agent = DDPG(replay_buffer_fn,
             policy_model_fn, float('inf'),
             policy_optimizer_fn, 0.0003,
             value_model_fn, float('inf'),
             value_optimizer_fn, 0.0003,
             training_strategy_fn,
             evaluation_strategy_fn,
             n_warmup_batches=5,
             update_target_every_steps=1,
             tau=0.005)
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:865-892]()

---

## Code Organization Summary

### File Structure

```mermaid
graph TB
    subgraph "Chapter 11: Discrete Policies"
        Ch11["chapter_11/chapter-11.ipynb"]
        Ch11 --> FCDAP["FCDAP Network<br/>Lines 342-391"]
        Ch11 --> REINFORCE["REINFORCE Agent<br/>Lines 399-609"]
        Ch11 --> Wrappers["Environment Wrappers<br/>Lines 287-327"]
    end
    
    subgraph "Chapter 12: Continuous Policies"
        Ch12["chapter_12/chapter-12.ipynb"]
        Ch12 --> FCDP["FCDP Network<br/>Lines 371-428"]
        Ch12 --> FCQV["FCQV Critic<br/>Lines 307-363"]
        Ch12 --> DDPG["DDPG Agent<br/>Lines 536-817"]
        Ch12 --> Buffer["ReplayBuffer<br/>Lines 436-480"]
        Ch12 --> Strategies["Action Strategies<br/>Lines 488-528"]
    end
    
    subgraph "Shared Utilities"
        EnvFactory["get_make_env_fn()<br/>Ch11:154-181, Ch12:158-185"]
        VideoUtils["get_gif_html()<br/>Ch11:221-272, Ch12:225-276"]
        RenderWrapper["RenderUint8<br/>Ch12:284-292"]
    end
```

### Key Class Locations

| Class | File | Lines | Purpose |
|-------|------|-------|---------|
| `FCDAP` | chapter_11/chapter-11.ipynb | 342-391 | Discrete action policy network |
| `REINFORCE` | chapter_11/chapter-11.ipynb | 399-609 | Monte Carlo policy gradient agent |
| `DiscountedCartPole` | chapter_11/chapter-11.ipynb | 287-301 | Sparse negative reward wrapper |
| `MCCartPole` | chapter_11/chapter-11.ipynb | 309-327 | Binary outcome reward wrapper |
| `FCQV` | chapter_12/chapter-12.ipynb | 307-363 | Continuous action critic network |
| `FCDP` | chapter_12/chapter-12.ipynb | 371-428 | Deterministic policy network |
| `ReplayBuffer` | chapter_12/chapter-12.ipynb | 436-480 | Experience replay buffer |
| `GreedyStrategy` | chapter_12/chapter-12.ipynb | 488-499 | Greedy action selection |
| `NormalNoiseStrategy` | chapter_12/chapter-12.ipynb | 507-528 | Gaussian noise exploration |
| `DDPG` | chapter_12/chapter-12.ipynb | 536-817 | Deep deterministic policy gradient agent |
| `RenderUint8` | chapter_12/chapter-12.ipynb | 284-292 | Render type conversion wrapper |

### Training Patterns

All agents follow this initialization and training pattern:

```python
# 1. Define environment settings
environment_settings = {
    'env_name': 'EnvName-v0',
    'gamma': 0.99,
    'max_minutes': 20,
    'max_episodes': 1000,
    'goal_mean_100_reward': target_score
}

# 2. Define model factories
policy_model_fn = lambda nS, nA: PolicyNetwork(nS, nA, ...)
value_model_fn = lambda nS, nA: ValueNetwork(nS, nA, ...)  # For actor-critic

# 3. Define optimizer factories
policy_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)
value_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)

# 4. Create environment factory
make_env_fn, make_env_kargs = get_make_env_fn(env_name=env_name)

# 5. Initialize and train agent
agent = AgentClass(...)
result, final_eval_score, training_time, wallclock_time = agent.train(
    make_env_fn, make_env_kargs, seed, gamma, 
    max_minutes, max_episodes, goal_mean_100_reward)
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:1-700](), [notebooks/chapter_12/chapter-12.ipynb:1-900]()

---

# Page: REINFORCE and VPG (Chapter 11)

# REINFORCE and VPG (Chapter 11)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the implementation of policy gradient methods introduced in Chapter 11 of Grokking Deep Reinforcement Learning. It covers:

- **REINFORCE**: The foundational Monte Carlo policy gradient algorithm
- **VPG (Vanilla Policy Gradient)**: REINFORCE with value function baselines to reduce variance
- **Actor-Critic foundations**: Establishing the groundwork for advanced methods

The focus is on discrete action spaces using stochastic policies. For continuous action control methods (DDPG, TD3, SAC) and advanced actor-critic algorithms (A3C, A2C, PPO), see [4.2.2](#4.2.2) and [4.2.3](#4.2.3), [4.2.4](#4.2.4).

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-10]()

---

## Algorithm Overview

Policy gradient methods directly parameterize and optimize the policy π(a|s;θ) without requiring a value function. The fundamental insight is to maximize expected return by adjusting policy parameters in the direction that increases the probability of actions that yield higher returns.

```mermaid
graph TB
    subgraph "Policy Gradient Family"
        PG["Policy Gradient<br/>Methods"]
        PG --> REINFORCE["REINFORCE<br/>(Monte Carlo)"]
        PG --> VPG["VPG<br/>(with baseline)"]
        PG --> AC["Actor-Critic<br/>(with critic)"]
        
        REINFORCE -->|"add baseline"| VPG
        VPG -->|"bootstrap value"| AC
        AC -->|"async/sync variants"| Advanced["A3C, A2C, GAE"]
    end
    
    subgraph "Key Components"
        Policy["Policy Network<br/>π(a|s;θ)"]
        Returns["Returns<br/>G_t"]
        LogProb["Log Probabilities<br/>log π(a|s;θ)"]
        Baseline["Baseline<br/>b(s)"]
    end
    
    REINFORCE --> Policy
    REINFORCE --> Returns
    REINFORCE --> LogProb
    VPG --> Baseline
    
    style REINFORCE fill:#f9f9f9
    style VPG fill:#f9f9f9
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:9-10]()

---

## REINFORCE Algorithm

REINFORCE is a Monte Carlo policy gradient algorithm that updates the policy after complete episode rollouts. The policy gradient theorem provides an unbiased estimate of the gradient by weighting log probabilities with observed returns.

### Core Principle

The policy gradient objective is:

∇J(θ) = E[∑_t γ^t G_t ∇log π(a_t|s_t;θ)]

Where G_t is the discounted return from timestep t, computed as the sum of all future rewards.

```mermaid
graph LR
    subgraph "REINFORCE Update Cycle"
        Rollout["Episode Rollout<br/>Collect trajectory"]
        Rollout --> Compute["Compute Returns<br/>G_t for all t"]
        Compute --> Weight["Weight by Discounts<br/>γ^t"]
        Weight --> Gradient["Policy Gradient<br/>∇log π * G_t"]
        Gradient --> Update["Update θ<br/>θ ← θ + α∇J"]
        Update --> Rollout
    end
    
    subgraph "Data Flow"
        States["states"]
        Actions["actions"]
        Rewards["rewards"]
        LogProbabilities["log_probabilities"]
        Returns["returns"]
        
        States --> Actions
        Actions --> Rewards
        Actions --> LogProbabilities
        Rewards --> Returns
        LogProbabilities --> Gradient
        Returns --> Gradient
    end
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:405-417]()

---

## Policy Network Architecture

### FCDAP Class

The `FCDAP` (Fully Connected Discrete Action Policy) class implements a neural network that outputs a categorical distribution over discrete actions.

```mermaid
graph TB
    subgraph "FCDAP Network Structure"
        Input["Input Layer<br/>nn.Linear(input_dim, hidden[0])"]
        Input --> Hidden1["Hidden Layers<br/>nn.ModuleList()"]
        Hidden1 --> Output["Output Layer<br/>nn.Linear(hidden[-1], output_dim)"]
        Output --> Logits["Logits<br/>(unnormalized)"]
        Logits --> Categorical["Categorical Distribution<br/>torch.distributions.Categorical"]
        Categorical --> Sample["Sample Action<br/>dist.sample()"]
        Categorical --> LogProb["Log Probability<br/>dist.log_prob(action)"]
        Categorical --> Entropy["Entropy<br/>dist.entropy()"]
    end
    
    subgraph "Forward Pass Methods"
        Forward["forward(state)<br/>→ logits"]
        FullPass["full_pass(state)<br/>→ action, is_exploratory,<br/>logpa, entropy"]
        SelectAction["select_action(state)<br/>→ action"]
        SelectGreedy["select_greedy_action(state)<br/>→ greedy_action"]
    end
    
    Logits --> Forward
    Sample --> FullPass
    Sample --> SelectAction
    Logits --> SelectGreedy
```

**Architecture Details**:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Input Layer | `nn.Linear(input_dim, hidden_dims[0])` | State embedding |
| Hidden Layers | `nn.ModuleList()` with ReLU activation | Feature extraction |
| Output Layer | `nn.Linear(hidden_dims[-1], output_dim)` | Action logits |
| Distribution | `torch.distributions.Categorical(logits=logits)` | Stochastic policy |

**Key Methods**:

- **`_format(state)`** [notebooks/chapter_11/chapter-11.ipynb:358-364](): Converts state to torch.Tensor
- **`forward(state)`** [notebooks/chapter_11/chapter-11.ipynb:366-371](): Computes action logits
- **`full_pass(state)`** [notebooks/chapter_11/chapter-11.ipynb:373-380](): Returns action, exploration flag, log probability, and entropy for training
- **`select_action(state)`** [notebooks/chapter_11/chapter-11.ipynb:382-386](): Samples action from policy
- **`select_greedy_action(state)`** [notebooks/chapter_11/chapter-11.ipynb:388-390](): Returns argmax action for evaluation

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

## REINFORCE Class Implementation

The `REINFORCE` class orchestrates the complete training pipeline, from environment interaction to policy optimization.

```mermaid
graph TB
    subgraph "REINFORCE Class Architecture"
        Init["__init__()<br/>policy_model_fn,<br/>policy_optimizer_fn,<br/>policy_optimizer_lr"]
        
        Train["train()<br/>Main training loop"]
        InteractionStep["interaction_step()<br/>Agent-environment interaction"]
        OptimizeModel["optimize_model()<br/>Policy gradient update"]
        Evaluate["evaluate()<br/>Performance assessment"]
        
        Init --> Train
        Train --> InteractionStep
        Train --> OptimizeModel
        Train --> Evaluate
    end
    
    subgraph "Episode Data Storage"
        EpisodeReward["episode_reward[]"]
        EpisodeTimestep["episode_timestep[]"]
        EpisodeExploration["episode_exploration[]"]
        EpisodeSeconds["episode_seconds[]"]
        EvaluationScores["evaluation_scores[]"]
        
        Logpas["logpas[]<br/>Log probabilities"]
        Rewards["rewards[]<br/>Per-step rewards"]
    end
    
    InteractionStep --> Logpas
    InteractionStep --> Rewards
    InteractionStep --> EpisodeReward
    InteractionStep --> EpisodeTimestep
    
    OptimizeModel --> Logpas
    OptimizeModel --> Rewards
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:399-609]()

### Monte Carlo Return Computation

The algorithm computes discounted returns for each timestep in the trajectory using numpy operations for efficiency.

```mermaid
graph LR
    subgraph "Return Calculation"
        T["Episode Length T"]
        Gamma["Discount Factor γ"]
        RewardsArray["Rewards Array<br/>[r_0, r_1, ..., r_T-1]"]
        
        T --> Discounts["Discount Powers<br/>[1, γ, γ², ..., γ^(T-1)]"]
        Discounts --> Returns["Returns G_t<br/>Σ_{k=t}^{T-1} γ^(k-t) r_k"]
        RewardsArray --> Returns
        
        Returns --> TorchTensor["torch.FloatTensor"]
    end
    
    subgraph "Implementation"
        LogSpace["np.logspace(0, T, num=T,<br/>base=gamma, endpoint=False)"]
        SumRewards["np.sum(discounts[:T-t] * rewards[t:])"]
        
        LogSpace --> Discounts
        SumRewards --> Returns
    end
```

**Code implementation**:
```python
T = len(self.rewards)
discounts = np.logspace(0, T, num=T, base=self.gamma, endpoint=False)
returns = np.array([np.sum(discounts[:T-t] * self.rewards[t:]) for t in range(T)])
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:406-411]()

### Policy Gradient Update

The policy loss is computed as the negative expected return (since we maximize by minimizing negative loss).

**Loss Formulation**:
```python
policy_loss = -(discounts * returns * self.logpas).mean()
```

This implements: -E[γ^t G_t log π(a_t|s_t)]

| Component | Shape | Purpose |
|-----------|-------|---------|
| `discounts` | (T, 1) | Discount factors γ^t |
| `returns` | (T, 1) | Monte Carlo returns G_t |
| `logpas` | (T, 1) | Log probabilities log π(a_t\|s_t) |
| Element-wise product | (T, 1) | Weighted policy gradient |
| `.mean()` | scalar | Average over trajectory |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:410-417]()

---

## Training Loop Workflow

```mermaid
graph TB
    subgraph "Training Loop - train() method"
        Initialize["Initialize Environment<br/>Set seeds, create policy model"]
        
        EpisodeLoop["For episode = 1 to max_episodes"]
        Reset["env.reset()"]
        StepLoop["For step in count()"]
        
        InteractionStep["interaction_step(state, env)<br/>- select action from policy<br/>- step environment<br/>- store logpa and reward"]
        
        CheckTerminal{"is_terminal?"}
        
        OptimizeModel["optimize_model()<br/>- compute returns<br/>- compute policy gradient<br/>- update policy parameters"]
        
        Evaluate["evaluate(policy_model, env)<br/>Greedy evaluation"]
        
        SaveCheckpoint["save_checkpoint(episode, model)"]
        
        CheckGoal{"Training<br/>complete?"}
        
        Initialize --> EpisodeLoop
        EpisodeLoop --> Reset
        Reset --> StepLoop
        StepLoop --> InteractionStep
        InteractionStep --> CheckTerminal
        CheckTerminal -->|No| StepLoop
        CheckTerminal -->|Yes| OptimizeModel
        OptimizeModel --> Evaluate
        Evaluate --> SaveCheckpoint
        SaveCheckpoint --> CheckGoal
        CheckGoal -->|No| EpisodeLoop
        CheckGoal -->|Yes| FinalEval["Final Evaluation<br/>100 episodes"]
    end
    
    subgraph "Termination Conditions"
        MaxMinutes["reached_max_minutes"]
        MaxEpisodes["reached_max_episodes"]
        GoalReward["reached_goal_mean_reward"]
        
        MaxMinutes --> CheckGoal
        MaxEpisodes --> CheckGoal
        GoalReward --> CheckGoal
    end
```

**Training configuration** (from experiment runs):
- Environment: `CartPole-v1`
- Policy network: `FCDAP(nS, nA, hidden_dims=(128,64))`
- Optimizer: `Adam(lr=0.0005)`
- Discount factor: `gamma=1.00`
- Goal: `mean_100_reward >= 475`
- Max episodes: `10000`

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:432-538](), [notebooks/chapter_11/chapter-11.ipynb:668-699]()

---

## Interaction Step Details

The `interaction_step()` method handles the agent-environment interaction loop, collecting the trajectory data needed for policy updates.

```mermaid
graph TB
    subgraph "interaction_step Flow"
        Input["Input: state, env"]
        
        FullPass["policy_model.full_pass(state)<br/>→ action, is_exploratory,<br/>logpa, entropy"]
        
        EnvStep["env.step(action)<br/>→ new_state, reward,<br/>is_terminal, info"]
        
        Store["Store trajectory data:<br/>- self.logpas.append(logpa)<br/>- self.rewards.append(reward)"]
        
        UpdateMetrics["Update episode metrics:<br/>- episode_reward[-1] += reward<br/>- episode_timestep[-1] += 1<br/>- episode_exploration[-1] += is_exploratory"]
        
        Return["Return: new_state, is_terminal"]
        
        Input --> FullPass
        FullPass --> EnvStep
        EnvStep --> Store
        Store --> UpdateMetrics
        UpdateMetrics --> Return
    end
    
    subgraph "Data Accumulated Per Episode"
        LogPas["self.logpas<br/>List of log probabilities"]
        Rewards["self.rewards<br/>List of rewards"]
        
        Store --> LogPas
        Store --> Rewards
    end
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:419-430]()

---

## VPG (Vanilla Policy Gradient)

VPG extends REINFORCE by introducing a value function baseline to reduce gradient variance without introducing bias. While the notebook primarily demonstrates REINFORCE, VPG is the natural progression toward actor-critic methods.

### Baseline Reduction

The policy gradient with baseline becomes:

∇J(θ) = E[∑_t γ^t (G_t - b(s_t)) ∇log π(a_t|s_t;θ)]

Where b(s_t) is typically a learned value function V(s_t;w).

**Advantages**:
1. **Variance Reduction**: Subtracting baseline reduces gradient variance
2. **Unbiased**: E[b(s) ∇log π] = 0, so gradient expectation unchanged
3. **Faster Learning**: Lower variance enables more stable updates

```mermaid
graph TB
    subgraph "REINFORCE vs VPG"
        REINFORCE_Grad["REINFORCE Gradient:<br/>∇J = E[G_t ∇log π(a_t|s_t)]"]
        
        VPG_Grad["VPG Gradient:<br/>∇J = E[(G_t - V(s_t)) ∇log π(a_t|s_t)]"]
        
        Advantage["Advantage Function:<br/>A(s_t, a_t) = G_t - V(s_t)"]
        
        REINFORCE_Grad -->|"add baseline"| VPG_Grad
        VPG_Grad --> Advantage
    end
    
    subgraph "Components"
        Returns["Returns G_t<br/>(REINFORCE)"]
        ValueFunction["Value Function V(s;w)<br/>(VPG baseline)"]
        AdvantageEst["Advantage Estimate<br/>A = G_t - V(s_t)"]
        
        Returns --> AdvantageEst
        ValueFunction --> AdvantageEst
    end
    
    subgraph "Progression to Actor-Critic"
        VPG_Grad --> BootstrapValue["Bootstrap with V(s_t+1)<br/>instead of Monte Carlo"]
        BootstrapValue --> AC["Actor-Critic Methods<br/>A3C, A2C, GAE"]
    end
```

**VPG modification to REINFORCE**:
```python
# REINFORCE (implemented)
policy_loss = -(discounts * returns * self.logpas).mean()

# VPG (conceptual)
# advantages = returns - value_model(states)
# policy_loss = -(discounts * advantages * self.logpas).mean()
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:9]()

---

## Environment Wrappers

Chapter 11 introduces custom Gym wrappers for CartPole to modify reward structures for different learning objectives.

### DiscountedCartPole Wrapper

Modifies CartPole rewards to penalize failures, making the agent optimize for episode length.

```mermaid
graph LR
    subgraph "DiscountedCartPole Wrapper"
        Step["step(action)"]
        EnvStep["env.step(action)<br/>→ o, r, d, info"]
        
        CheckFail{"Pole fell or<br/>cart out of bounds?"}
        
        SetReward["Set reward:<br/>r = -1 if failed<br/>r = 0 otherwise"]
        
        Return["Return: o, r, d, info"]
        
        Step --> EnvStep
        EnvStep --> CheckFail
        CheckFail --> SetReward
        SetReward --> Return
    end
    
    subgraph "Failure Conditions"
        XThreshold["|x| > x_threshold"]
        ThetaThreshold["|θ| > θ_threshold_radians"]
        
        XThreshold --> CheckFail
        ThetaThreshold --> CheckFail
    end
```

**Implementation**:
- Original CartPole: +1 reward per timestep
- DiscountedCartPole: 0 reward per step, -1 penalty for terminal failure
- Effect: Encourages maximizing episode length through negative reward avoidance

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-300]()

### MCCartPole Wrapper

Designed for Monte Carlo algorithms, provides sparse terminal rewards based on success or failure.

```mermaid
graph TB
    subgraph "MCCartPole Wrapper"
        Step["step(action)"]
        EnvStep["env.step(action)"]
        
        CheckDone{"Episode<br/>done?"}
        
        CheckPole{"Pole fell?"}
        
        SetFailure["r = 0<br/>(failure)"]
        SetSuccess["r = max_episode_steps<br/>(success)"]
        
        Step --> EnvStep
        EnvStep --> CheckDone
        CheckDone -->|Yes| CheckPole
        CheckDone -->|No| Return["Return: o, r, d, info"]
        CheckPole -->|Yes| SetFailure
        CheckPole -->|No| SetSuccess
        SetFailure --> Return
        SetSuccess --> Return
    end
```

**Reward Structure**:

| Condition | Reward | Purpose |
|-----------|--------|---------|
| Step continues | Original reward | Default behavior |
| Episode ends (failure) | 0 | No credit for partial success |
| Episode ends (success) | `max_episode_steps` (typically 500) | Large terminal reward |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:309-327]()

---

## Evaluation and Checkpointing

### Evaluation Method

The `evaluate()` method assesses policy performance using greedy action selection over multiple episodes.

```mermaid
graph LR
    subgraph "evaluate() Method"
        Input["Input:<br/>eval_policy_model,<br/>eval_env,<br/>n_episodes=1,<br/>greedy=True"]
        
        EpisodeLoop["For n_episodes"]
        Reset["eval_env.reset()"]
        
        SelectAction{"greedy?"}
        GreedyAction["select_greedy_action(s)"]
        StochasticAction["select_action(s)"]
        
        Step["eval_env.step(a)"]
        Accumulate["Accumulate reward"]
        
        CheckDone{"done?"}
        
        Stats["Compute statistics:<br/>mean(rewards),<br/>std(rewards)"]
        
        Input --> EpisodeLoop
        EpisodeLoop --> Reset
        Reset --> SelectAction
        SelectAction -->|Yes| GreedyAction
        SelectAction -->|No| StochasticAction
        GreedyAction --> Step
        StochasticAction --> Step
        Step --> Accumulate
        Accumulate --> CheckDone
        CheckDone -->|No| SelectAction
        CheckDone -->|Yes| Stats
    end
```

**Key features**:
- **Greedy evaluation** (default): Uses `select_greedy_action()` for deterministic performance assessment
- **Stochastic evaluation**: Uses `select_action()` to test policy distribution
- Returns mean and standard deviation of episode returns

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:540-553]()

### Checkpoint Management

```mermaid
graph TB
    subgraph "Checkpoint Workflow"
        SaveCheckpoint["save_checkpoint(episode_idx, model)<br/>Save every episode"]
        
        GetCleaned["get_cleaned_checkpoints(n_checkpoints=5)<br/>Retain representative checkpoints"]
        
        DemoLast["demo_last()<br/>Visualize fully-trained agent"]
        
        DemoProgression["demo_progression()<br/>Show learning progression"]
        
        SaveCheckpoint -->|"End of training"| GetCleaned
        GetCleaned --> DemoLast
        GetCleaned --> DemoProgression
    end
    
    subgraph "Checkpoint Selection Strategy"
        AllCheckpoints["All checkpoints:<br/>model.0.tar, model.1.tar, ...,<br/>model.N.tar"]
        
        LinearSample["np.linspace(1, N+1, n_checkpoints)<br/>Evenly spaced episodes"]
        
        KeepSelected["Keep selected checkpoints"]
        DeleteRest["Delete others"]
        
        AllCheckpoints --> LinearSample
        LinearSample --> KeepSelected
        LinearSample --> DeleteRest
    end
```

**Checkpoint storage**:
- Location: `tempfile.mkdtemp()` (temporary directory)
- Naming: `model.{episode_idx}.tar`
- Content: `model.state_dict()` (policy network parameters)

**Cleanup strategy**:
- Keeps 5 evenly-spaced checkpoints by default
- Uses `np.linspace()` to select representative episodes
- Deletes intermediate checkpoints to save storage

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:555-573](), [notebooks/chapter_11/chapter-11.ipynb:606-608]()

---

## Demonstration and Visualization

### Demo Methods

The REINFORCE agent provides methods to visualize learned behaviors through video recording and GIF generation.

```mermaid
graph TB
    subgraph "demo_last() - Fully Trained Agent"
        LoadLast["Load last checkpoint:<br/>checkpoint_paths[last_ep]"]
        CreateEnv["Create evaluation env<br/>with monitor_mode='evaluation'<br/>and record=True"]
        Evaluate["evaluate(policy_model, env,<br/>n_episodes=3)"]
        Convert["get_gif_html(env.videos)"]
        Display["Return HTML for display"]
        
        LoadLast --> CreateEnv
        CreateEnv --> Evaluate
        Evaluate --> Convert
        Convert --> Display
    end
    
    subgraph "demo_progression() - Learning Trajectory"
        LoadAll["Load all cleaned checkpoints"]
        EvalEach["For each checkpoint:<br/>- Load model weights<br/>- evaluate(n_episodes=1)"]
        ConvertAll["get_gif_html(env.videos,<br/>subtitle_eps=checkpoint_idxs)"]
        DisplayAll["Return HTML showing progression"]
        
        LoadAll --> EvalEach
        EvalEach --> ConvertAll
        ConvertAll --> DisplayAll
    end
```

**Video recording configuration**:
- Uses Gym's `wrappers.Monitor` with `video_callable=lambda e_idx: record`
- Saves to temporary directory
- Converts MP4 to GIF for inline notebook display

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:575-604]()

---

## Experiment Results

The notebook demonstrates REINFORCE training on CartPole-v1 over 5 random seeds. Here's a summary of typical training progression:

### Training Metrics

| Metric | Description | Tracked Variable |
|--------|-------------|------------------|
| `ts` | Total timesteps | `np.sum(episode_timestep)` |
| `ar 10` | Average reward (10 episodes) | `np.mean(episode_reward[-10:])` |
| `ar 100` | Average reward (100 episodes) | `np.mean(episode_reward[-100:])` |
| `ex 100` | Exploration ratio (100 episodes) | `np.mean(episode_exploration[-100:] / episode_timestep[-100:])` |
| `ev` | Evaluation score | `np.mean(evaluation_scores[-100:])` |

**Example training output**:
```
el 00:01:29, ep 0681, ts 112224, ar 10 303.8±132.4, 100 397.9±106.0, ex 100 0.3±0.0, ev 475.1±057.4
--> reached_goal_mean_reward ✓
Training complete.
Final evaluation score 497.59±9.90 in 71.56s training time, 94.82s wall-clock time.
```

**Convergence characteristics**:
- Typical convergence: 600-950 episodes
- Average timesteps to solve: 90,000-160,000
- Training time: 65-105 seconds (wall-clock)
- Final performance: ~495-500 (near-perfect on CartPole-v1)

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:620-664]()

---

## Key Differences from Value-Based Methods

| Aspect | Value-Based (DQN) | Policy Gradient (REINFORCE) |
|--------|-------------------|----------------------------|
| **What is learned** | Action-value function Q(s,a) | Policy π(a\|s;θ) |
| **Action selection** | ε-greedy on Q-values | Sample from policy distribution |
| **Optimization** | TD error minimization | Policy gradient ascent |
| **Experience reuse** | Replay buffer (off-policy) | Episode rollouts (on-policy) |
| **Convergence** | Can diverge with function approximation | Guaranteed to converge to local optimum |
| **Sample efficiency** | High (replay buffer) | Low (on-policy, single-use) |
| **Stochastic policies** | Requires additional mechanisms | Natural representation |
| **Continuous actions** | Difficult (requires discretization) | Natural with appropriate distributions |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-10](), [notebooks/chapter_09/chapter-09.ipynb:1-10]()

---

## Connection to Advanced Methods

REINFORCE and VPG establish the foundation for more sophisticated algorithms covered in subsequent sections:

```mermaid
graph LR
    subgraph "Chapter 11 Foundations"
        REINFORCE["REINFORCE<br/>Monte Carlo returns"]
        VPG["VPG<br/>Value baseline"]
    end
    
    subgraph "Chapter 11 Actor-Critic"
        A3C["A3C<br/>Asynchronous parallel training"]
        GAE["GAE<br/>Generalized advantage estimation"]
        A2C["A2C<br/>Synchronous parallel training"]
    end
    
    subgraph "Chapter 12 Advanced"
        PPO["PPO<br/>Trust region optimization"]
        DDPG["DDPG<br/>Continuous control"]
        TD3["TD3<br/>Twin delayed critics"]
        SAC["SAC<br/>Maximum entropy"]
    end
    
    REINFORCE --> VPG
    VPG --> A3C
    VPG --> GAE
    A3C --> A2C
    GAE --> A2C
    A2C --> PPO
    VPG --> DDPG
    DDPG --> TD3
    A2C --> SAC
```

**Progression paths**:
1. **Variance reduction**: REINFORCE → VPG (baseline) → GAE (temporal baseline)
2. **Bootstrapping**: Monte Carlo returns → TD-style value bootstrapping
3. **Parallelization**: Single agent → A3C (async) → A2C (sync)
4. **Continuous control**: Discrete actions → Deterministic policies (DDPG, TD3)
5. **Exploration**: Stochastic policies → Maximum entropy (SAC)
6. **Stability**: Unconstrained updates → Trust regions (PPO)

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:9](), [notebooks/chapter_12/chapter-12.ipynb:9]()

---

## Summary

REINFORCE and VPG represent the fundamental building blocks of modern policy gradient methods:

**REINFORCE strengths**:
- Simple, intuitive algorithm
- Provably convergent to local optimum
- Direct policy optimization
- Natural stochastic policy representation

**REINFORCE limitations**:
- High variance in gradient estimates
- Poor sample efficiency (on-policy, Monte Carlo)
- Requires complete episode rollouts
- Can be slow to converge

**VPG improvements**:
- Reduced gradient variance through baselines
- Maintains unbiased gradient estimates
- Foundation for actor-critic architectures
- Enables more stable learning

The implementations in [notebooks/chapter_11/chapter-11.ipynb]() provide complete, working examples that demonstrate these concepts on CartPole-v1, establishing the groundwork for understanding advanced actor-critic methods like A3C, A2C, GAE, and the continuous control algorithms in Chapter 12.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-699]()

---

# Page: Actor-Critic Methods (Chapter 11)

# Actor-Critic Methods (Chapter 11)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the actor-critic methods implemented in Chapter 11 of the repository, specifically covering:

- **A3C (Asynchronous Advantage Actor-Critic)**: Parallel actor-learners that asynchronously update a shared model
- **GAE (Generalized Advantage Estimation)**: A technique for computing advantages with bias-variance tradeoff control
- **A2C (Synchronous Advantage Actor-Critic)**: A synchronous variant of A3C with coordinated updates

For pure policy gradient methods (REINFORCE and VPG), see [4.2.1](#4.2.1). For advanced actor-critic methods (DDPG, TD3, SAC, PPO), see [4.2.3](#4.2.3) and [4.2.4](#4.2.4).

**Sources**: [README.md:125-133](), [notebooks/chapter_11/chapter-11.ipynb:1-10]()

---

## Actor-Critic Architecture Overview

Actor-critic methods combine two components to learn optimal policies:

```mermaid
graph TB
    subgraph "Actor-Critic Architecture"
        State[("State s")]
        Actor["Actor Network<br/>(Policy π)"]
        Critic["Critic Network<br/>(Value Function V)"]
        Action[("Action a")]
        Reward[("Reward r")]
        NextState[("Next State s'")]
        
        State -->|"forward pass"| Actor
        State -->|"forward pass"| Critic
        Actor -->|"samples action"| Action
        Action -->|"env.step(a)"| Env["Environment"]
        Env -->|"returns"| Reward
        Env -->|"returns"| NextState
        
        Critic -->|"V(s)"| Advantage["Advantage Estimation<br/>A(s,a) = r + γV(s') - V(s)"]
        Reward --> Advantage
        NextState -->|"forward pass"| CriticNext["Critic Network"]
        CriticNext -->|"V(s')"| Advantage
        
        Advantage -->|"policy loss"| ActorUpdate["Actor Optimizer<br/>∇θ log π(a|s) A(s,a)"]
        Advantage -->|"value loss"| CriticUpdate["Critic Optimizer<br/>(V(s) - target)²"]
        
        ActorUpdate -->|"updates"| Actor
        CriticUpdate -->|"updates"| Critic
    end
    
    style Actor fill:#f9f9f9
    style Critic fill:#f9f9f9
    style Advantage fill:#f0f0f0
```

**Key Differences from Pure Policy Gradients:**

| Aspect | REINFORCE/VPG | Actor-Critic |
|--------|---------------|--------------|
| Return Estimation | Monte Carlo (full episode) | Bootstrapping (TD learning) |
| Variance | High | Lower |
| Bias | None | Some (from value approximation) |
| Update Frequency | End of episode | Every step |
| Sample Efficiency | Lower | Higher |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-700](), [README.md:125-133]()

---

## Network Architecture Components

### FCDAP: Fully Connected Discrete Action Policy

The actor network for discrete action spaces uses stochastic policies with categorical distributions.

```mermaid
graph LR
    subgraph "FCDAP Network"
        Input["State Input<br/>(nS dims)"]
        InputLayer["nn.Linear<br/>(nS → hidden[0])"]
        Act1["activation_fc<br/>(ReLU)"]
        Hidden["Hidden Layers<br/>(hidden[i] → hidden[i+1])"]
        Output["nn.Linear<br/>(hidden[-1] → nA)"]
        
        Logits["Logits<br/>(action scores)"]
        Dist["Categorical<br/>Distribution"]
        Sample["Sample Action"]
        LogProb["Log Probability<br/>log π(a|s)"]
        Entropy["Entropy<br/>H(π)"]
        
        Input --> InputLayer
        InputLayer --> Act1
        Act1 --> Hidden
        Hidden --> Output
        Output --> Logits
        Logits --> Dist
        Dist --> Sample
        Dist --> LogProb
        Dist --> Entropy
    end
    
    style FCDAP fill:#f9f9f9
```

**Implementation Details:**

The `FCDAP` class ([notebooks/chapter_11/chapter-11.ipynb:342-391]()) provides:

- **`forward(state)`**: Returns logits for action probabilities
- **`full_pass(state)`**: Returns `(action, is_exploratory, log_prob, entropy)`
  - Samples action from categorical distribution
  - Computes log probability for gradient calculation
  - Computes entropy for exploration bonus
- **`select_action(state)`**: Samples action for evaluation
- **`select_greedy_action(state)`**: Returns argmax action

**Key Parameters:**
- `input_dim`: State space dimensionality
- `output_dim`: Number of discrete actions
- `hidden_dims=(32, 32)`: Hidden layer sizes
- `activation_fc=F.relu`: Activation function

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

## A3C: Asynchronous Advantage Actor-Critic

A3C uses multiple parallel workers that asynchronously interact with separate environment instances and update a shared model.

### Architecture

```mermaid
graph TB
    subgraph "Shared Model"
        SharedActor["Shared Actor<br/>Parameters θ"]
        SharedCritic["Shared Critic<br/>Parameters w"]
    end
    
    subgraph "Worker 1"
        W1Actor["Local Actor Copy<br/>θ₁"]
        W1Critic["Local Critic Copy<br/>w₁"]
        W1Env["Environment 1"]
        W1Grad["Compute Gradients<br/>∇θ₁, ∇w₁"]
    end
    
    subgraph "Worker 2"
        W2Actor["Local Actor Copy<br/>θ₂"]
        W2Critic["Local Critic Copy<br/>w₂"]
        W2Env["Environment 2"]
        W2Grad["Compute Gradients<br/>∇θ₂, ∇w₂"]
    end
    
    subgraph "Worker N"
        WNActor["Local Actor Copy<br/>θₙ"]
        WNCritic["Local Critic Copy<br/>wₙ"]
        WNEnv["Environment N"]
        WNGrad["Compute Gradients<br/>∇θₙ, ∇wₙ"]
    end
    
    SharedActor -.->|"copy parameters"| W1Actor
    SharedActor -.->|"copy parameters"| W2Actor
    SharedActor -.->|"copy parameters"| WNActor
    
    SharedCritic -.->|"copy parameters"| W1Critic
    SharedCritic -.->|"copy parameters"| W2Critic
    SharedCritic -.->|"copy parameters"| WNCritic
    
    W1Grad -->|"async update"| SharedActor
    W1Grad -->|"async update"| SharedCritic
    W2Grad -->|"async update"| SharedActor
    W2Grad -->|"async update"| SharedCritic
    WNGrad -->|"async update"| SharedActor
    WNGrad -->|"async update"| SharedCritic
    
    W1Actor --> W1Env
    W2Actor --> W2Env
    WNActor --> WNEnv
```

### Training Process

```mermaid
sequenceDiagram
    participant Worker as Worker Thread
    participant LocalModel as Local Model Copy
    participant SharedModel as Shared Model
    participant Env as Environment
    
    Worker->>SharedModel: Copy parameters (θ, w)
    SharedModel-->>LocalModel: θ, w
    
    loop For t_max steps or until terminal
        Worker->>LocalModel: Get action a = π(s; θ)
        Worker->>Env: Execute action a
        Env-->>Worker: Observe (s', r, done)
        Worker->>Worker: Store (s, a, r)
    end
    
    Worker->>Worker: Compute n-step returns<br/>R = Σ γⁱr_i + γⁿV(s')
    Worker->>Worker: Compute advantages<br/>A = R - V(s)
    Worker->>Worker: Compute gradients<br/>∇θ, ∇w
    
    Worker->>SharedModel: Async update with gradients
    SharedModel-->>Worker: Updated parameters
```

### Key Features

| Feature | Description |
|---------|-------------|
| **Parallelization** | Multiple workers explore simultaneously with different random seeds |
| **Async Updates** | Workers update shared model without waiting for synchronization |
| **Local Rollouts** | Each worker collects `t_max` steps before updating |
| **Advantage Estimation** | Uses n-step TD advantage: `A(s,a) = Σγⁱr_i + γⁿV(s') - V(s)` |
| **Entropy Bonus** | Adds entropy term to policy loss for exploration |

**Sources**: [README.md:131](), [notebooks/chapter_11/chapter-11.ipynb:1-700]()

---

## Generalized Advantage Estimation (GAE)

GAE provides a method to estimate advantages with explicit bias-variance tradeoff control via parameter λ.

### GAE Formula

The GAE advantage estimator combines multiple n-step advantages:

```
A^GAE(λ)(s_t, a_t) = Σ(γλ)ⁱ δ_{t+i}
```

where TD errors are:
```
δ_t = r_t + γV(s_{t+1}) - V(s_t)
```

### Bias-Variance Tradeoff

```mermaid
graph LR
    subgraph "GAE Parameter λ"
        Lambda0["λ = 0<br/>1-step TD<br/>Low variance, High bias"]
        LambdaMid["λ ∈ (0,1)<br/>GAE<br/>Balanced"]
        Lambda1["λ = 1<br/>Monte Carlo<br/>High variance, Low bias"]
    end
    
    Lambda0 -.->|"increasing λ"| LambdaMid
    LambdaMid -.->|"increasing λ"| Lambda1
```

### Implementation Pattern

```mermaid
graph TB
    Rollout["Collect Episode<br/>Trajectory"]
    ComputeDeltas["Compute TD Errors<br/>δ_t = r_t + γV(s_{t+1}) - V(s_t)"]
    ComputeGAE["Compute GAE<br/>A_t = Σ(γλ)ⁱ δ_{t+i}"]
    ComputeReturns["Compute Returns<br/>R_t = A_t + V(s_t)"]
    
    PolicyLoss["Policy Loss<br/>-Σ log π(a_t|s_t) A_t"]
    ValueLoss["Value Loss<br/>Σ (V(s_t) - R_t)²"]
    
    Rollout --> ComputeDeltas
    ComputeDeltas --> ComputeGAE
    ComputeGAE --> ComputeReturns
    
    ComputeGAE --> PolicyLoss
    ComputeReturns --> ValueLoss
    
    PolicyLoss --> Update["Update Actor"]
    ValueLoss --> Update2["Update Critic"]
```

**Key Parameters:**

| Parameter | Typical Value | Effect |
|-----------|---------------|--------|
| `gamma (γ)` | 0.99 | Discount factor for future rewards |
| `lambda (λ)` | 0.95 | GAE parameter controlling bias-variance |
| Higher λ | → 1.0 | Lower bias, higher variance |
| Lower λ | → 0.0 | Higher bias, lower variance |

**Sources**: [README.md:132](), [notebooks/chapter_11/chapter-11.ipynb:1-700]()

---

## A2C: Synchronous Advantage Actor-Critic

A2C is a synchronous variant of A3C that coordinates worker updates to stabilize training.

### Architecture Comparison

```mermaid
graph TB
    subgraph "A3C - Asynchronous"
        A3C_Workers["Multiple Workers<br/>async updates"]
        A3C_Shared["Shared Model"]
        A3C_Workers -->|"independent timing"| A3C_Shared
    end
    
    subgraph "A2C - Synchronous"
        A2C_Workers["Multiple Workers<br/>parallel rollouts"]
        A2C_Wait["Synchronization<br/>Barrier"]
        A2C_Batch["Batch Gradients"]
        A2C_Shared["Shared Model"]
        
        A2C_Workers -->|"wait for all"| A2C_Wait
        A2C_Wait --> A2C_Batch
        A2C_Batch -->|"single update"| A2C_Shared
    end
    
    style A3C_Workers fill:#f9f9f9
    style A2C_Workers fill:#f9f9f9
```

### Training Loop Structure

```mermaid
graph TB
    Init["Initialize Shared Model<br/>and N Workers"]
    
    subgraph "Parallel Rollout Phase"
        W1["Worker 1<br/>Collect k steps"]
        W2["Worker 2<br/>Collect k steps"]
        WN["Worker N<br/>Collect k steps"]
    end
    
    Sync["Synchronization Barrier<br/>Wait for all workers"]
    
    subgraph "Update Phase"
        Concat["Concatenate All<br/>Worker Experiences"]
        CompAdv["Compute Advantages<br/>using GAE or n-step"]
        CompGrad["Compute Gradients<br/>from all experiences"]
        ApplyGrad["Apply Single<br/>Gradient Update"]
    end
    
    Init --> W1
    Init --> W2
    Init --> WN
    
    W1 --> Sync
    W2 --> Sync
    WN --> Sync
    
    Sync --> Concat
    Concat --> CompAdv
    CompAdv --> CompGrad
    CompGrad --> ApplyGrad
    
    ApplyGrad -.->|"next iteration"| W1
    ApplyGrad -.->|"next iteration"| W2
    ApplyGrad -.->|"next iteration"| WN
```

### Key Differences from A3C

| Aspect | A3C | A2C |
|--------|-----|-----|
| **Updates** | Asynchronous, independent | Synchronous, coordinated |
| **Gradient Application** | Multiple small updates | Single batched update |
| **Stability** | Can have stale gradients | More stable, consistent |
| **Throughput** | Higher (no waiting) | Lower (synchronization overhead) |
| **GPU Utilization** | Lower (async nature) | Higher (batched operations) |
| **Reproducibility** | Harder (race conditions) | Easier (deterministic) |

**Sources**: [README.md:133](), [notebooks/chapter_11/chapter-11.ipynb:1-700]()

---

## Common Training Components

### Environment Wrappers

The chapter uses custom reward shaping wrappers for CartPole:

#### DiscountedCartPole

```mermaid
graph LR
    Original["CartPole-v1<br/>r = +1 per step"]
    Wrapper["DiscountedCartPole"]
    Modified["r = -1 if pole fell<br/>r = 0 otherwise"]
    
    Original --> Wrapper
    Wrapper --> Modified
```

Modifies rewards to: `r = -1` when pole falls, `r = 0` otherwise. This encourages longer episodes through negative rewards for failure.

**Implementation**: [notebooks/chapter_11/chapter-11.ipynb:287-301]()

#### MCCartPole

```mermaid
graph LR
    Original["CartPole-v1<br/>r = +1 per step"]
    Wrapper["MCCartPole"]
    Modified["r = 0 if pole fell<br/>r = max_steps if success"]
    
    Original --> Wrapper
    Wrapper --> Modified
```

Provides sparse rewards: `r = 0` if episode ends in failure, `r = max_episode_steps` if successful. Suitable for Monte Carlo learning.

**Implementation**: [notebooks/chapter_11/chapter-11.ipynb:309-327]()

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:278-327]()

---

## Loss Functions and Optimization

### Policy Loss (Actor)

The actor is optimized using the policy gradient with advantage weighting:

```
L_policy = -E[log π(a|s; θ) * A(s,a) + β * H(π)]
```

Where:
- `log π(a|s; θ)`: Log probability of selected action
- `A(s,a)`: Advantage estimate (from GAE or n-step)
- `H(π)`: Entropy of policy (for exploration)
- `β`: Entropy coefficient (typically 0.01)

### Value Loss (Critic)

The critic is trained using mean squared error:

```
L_value = E[(V(s; w) - R)²]
```

Where:
- `V(s; w)`: Predicted state value
- `R`: Target return (from n-step or GAE)

### Code Mapping

```mermaid
graph TB
    subgraph "Training Step Components"
        InteractionStep["interaction_step(state, env)"]
        OptimizeModel["optimize_model()"]
        Evaluate["evaluate(policy_model, env)"]
        SaveCheckpoint["save_checkpoint(episode, model)"]
    end
    
    subgraph "Model Components"
        FullPass["policy_model.full_pass(state)"]
        Forward["value_model.forward(state)"]
    end
    
    subgraph "Loss Computation"
        PolicyLoss["policy_loss = -(discounts * returns * logpas).mean()"]
        ValueLoss["value_loss = (V(s) - target)²"]
    end
    
    InteractionStep -->|"collect experience"| OptimizeModel
    OptimizeModel -->|"uses"| FullPass
    OptimizeModel -->|"computes"| PolicyLoss
    OptimizeModel -->|"computes"| ValueLoss
    
    PolicyLoss -->|"backward()"| PolicyOptim["policy_optimizer.step()"]
    ValueLoss -->|"backward()"| ValueOptim["value_optimizer.step()"]
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:399-609]()

---

## Training Loop Pattern

The base training pattern used across actor-critic methods:

```mermaid
graph TB
    Start["Initialize Environment<br/>Models, Optimizers"]
    
    subgraph "Episode Loop"
        Reset["env.reset()"]
        
        subgraph "Step Loop"
            GetAction["Get action from policy<br/>a, log_p, entropy = policy.full_pass(s)"]
            EnvStep["Execute: s', r, done = env.step(a)"]
            Store["Store experience<br/>(s, a, r, log_p)"]
            CheckDone{"Terminal<br/>state?"}
        end
        
        Optimize["optimize_model()<br/>Compute advantages<br/>Update actor & critic"]
        EvalStep["evaluate(policy_model, env)"]
        SaveCkpt["save_checkpoint(model)"]
    end
    
    CheckGoal{"Reached<br/>goal?"}
    
    Start --> Reset
    Reset --> GetAction
    GetAction --> EnvStep
    EnvStep --> Store
    Store --> CheckDone
    CheckDone -->|"No"| GetAction
    CheckDone -->|"Yes"| Optimize
    Optimize --> EvalStep
    EvalStep --> SaveCkpt
    SaveCkpt --> CheckGoal
    CheckGoal -->|"No"| Reset
    CheckGoal -->|"Yes"| End["Training Complete"]
```

### Key Training Loop Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `train()` | Main training loop coordinator | [notebooks/chapter_11/chapter-11.ipynb:432-538]() |
| `interaction_step()` | Single environment step with action selection | [notebooks/chapter_11/chapter-11.ipynb:419-430]() |
| `optimize_model()` | Compute gradients and update networks | [notebooks/chapter_11/chapter-11.ipynb:405-417]() |
| `evaluate()` | Evaluate policy without exploration | [notebooks/chapter_11/chapter-11.ipynb:540-553]() |
| `save_checkpoint()` | Persist model weights | [notebooks/chapter_11/chapter-11.ipynb:606-608]() |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:399-609]()

---

## Hyperparameters and Configuration

### Typical Settings for CartPole-v1

```python
environment_settings = {
    'env_name': 'CartPole-v1',
    'gamma': 1.00,                    # Discount factor
    'max_minutes': 10,                # Training time limit
    'max_episodes': 10000,            # Episode limit
    'goal_mean_100_reward': 475       # Success threshold
}

# Actor network
policy_model_fn = lambda nS, nA: FCDAP(nS, nA, hidden_dims=(128, 64))
policy_optimizer_lr = 0.0005

# For A3C/A2C
n_workers = 4                         # Number of parallel workers
t_max = 5                             # Steps per worker rollout
lambda_gae = 0.95                     # GAE lambda parameter
entropy_coef = 0.01                   # Entropy bonus weight
```

### Performance Metrics Tracked

| Metric | Description | Variable Name |
|--------|-------------|---------------|
| Episode Reward | Total reward per episode | `episode_reward` |
| Episode Timesteps | Steps taken in episode | `episode_timestep` |
| Evaluation Score | Mean reward over evaluation episodes | `evaluation_scores` |
| Exploration Ratio | Proportion of exploratory actions | `episode_exploration` |
| Training Time | Cumulative training seconds | `training_time` |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:668-698](), [README.md:125-133]()

---

## Utility Functions

### Environment Factory

```mermaid
graph LR
    GetMakeEnv["get_make_env_fn(**kargs)"]
    MakeEnv["make_env_fn()"]
    
    GymMake["gym.make(env_name)"]
    Seed["env.seed(seed)"]
    Wrappers["Apply inner/outer wrappers"]
    Monitor["gym.wrappers.Monitor<br/>for video recording"]
    
    GetMakeEnv -->|"returns"| MakeEnv
    MakeEnv --> GymMake
    GymMake --> Seed
    Seed --> Wrappers
    Wrappers --> Monitor
    Monitor --> FinalEnv["Configured Environment"]
```

The `get_make_env_fn` factory function ([notebooks/chapter_11/chapter-11.ipynb:154-181]()) creates environment constructors with:
- Seed control for reproducibility
- Render mode configuration
- Video recording setup
- Wrapper chains (inner and outer)
- Monitor integration for tracking

### Visualization Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `get_videos_html()` | Generate HTML video player embeds | [notebooks/chapter_11/chapter-11.ipynb:189-213]() |
| `get_gif_html()` | Convert videos to GIFs and embed | [notebooks/chapter_11/chapter-11.ipynb:221-272]() |
| `demo_last()` | Show final trained agent performance | [notebooks/chapter_11/chapter-11.ipynb:575-588]() |
| `demo_progression()` | Show agent improvement over training | [notebooks/chapter_11/chapter-11.ipynb:590-604]() |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-272](), [notebooks/chapter_11/chapter-11.ipynb:575-604]()

---

## Code Organization Summary

### Main Classes and Their Roles

```mermaid
graph TB
    subgraph "Network Architectures"
        FCDAP["FCDAP<br/>Discrete Action Policy<br/>for Actor"]
        FCQV["FCQV<br/>State-Action Value<br/>for Critic"]
    end
    
    subgraph "Algorithm Implementations"
        REINFORCE["REINFORCE<br/>Pure Policy Gradient"]
        VPG["VPG<br/>Policy Gradient + Baseline"]
        A3C["A3C<br/>Async Actor-Critic"]
        A2C["A2C<br/>Sync Actor-Critic"]
    end
    
    subgraph "Environment Wrappers"
        DiscountedCP["DiscountedCartPole<br/>Negative rewards"]
        MCCP["MCCartPole<br/>Sparse rewards"]
    end
    
    subgraph "Utilities"
        MakeEnv["get_make_env_fn<br/>Environment factory"]
        Visualize["get_gif_html<br/>Visualization"]
    end
    
    FCDAP -.->|"used by"| REINFORCE
    FCDAP -.->|"used by"| VPG
    FCDAP -.->|"actor in"| A3C
    FCDAP -.->|"actor in"| A2C
    
    FCQV -.->|"critic in"| A3C
    FCQV -.->|"critic in"| A2C
    
    DiscountedCP -.->|"shapes rewards"| A3C
    MCCP -.->|"shapes rewards"| REINFORCE
```

### File Structure

```
notebooks/chapter_11/
├── chapter-11.ipynb           # Main implementation notebook
│   ├── Environment setup      # Lines 1-107
│   ├── Plotting config       # Lines 109-146
│   ├── Utility functions     # Lines 154-272
│   ├── Cart Pole wrappers    # Lines 278-327
│   ├── FCDAP network         # Lines 342-391
│   ├── REINFORCE class       # Lines 399-609
│   ├── VPG implementation    # (Further in notebook)
│   ├── A3C implementation    # (Further in notebook)
│   ├── GAE implementation    # (Further in notebook)
│   └── A2C implementation    # (Further in notebook)
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:1-700](), [README.md:125-133]()

---

# Page: DDPG and TD3 (Chapter 12)

# DDPG and TD3 (Chapter 12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the implementation of **Deep Deterministic Policy Gradient (DDPG)** and **Twin Delayed DDPG (TD3)** algorithms, which are actor-critic methods designed for continuous action spaces. These algorithms combine policy gradient methods (actor) with value function approximation (critic) to learn deterministic policies for environments with continuous control.

For policy gradient methods with stochastic policies (REINFORCE, VPG), see [4.2.1](#4.2.1). For asynchronous actor-critic methods (A3C, A2C), see [4.2.2](#4.2.2). For other advanced methods (SAC, PPO), see [4.2.4](#4.2.4).

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:1-10]()

---

## Algorithm Overview

DDPG and TD3 are **off-policy** actor-critic algorithms that learn deterministic policies for continuous action spaces. Unlike stochastic policy methods, these algorithms directly output actions rather than probability distributions. Both use experience replay and target networks for stability.

```mermaid
graph TB
    subgraph "DDPG Architecture"
        Actor["Actor Network<br/>(FCDP)<br/>π(s)→a"]
        Critic["Critic Network<br/>(FCQV)<br/>Q(s,a)→value"]
        TargetActor["Target Actor<br/>π'(s)"]
        TargetCritic["Target Critic<br/>Q'(s,a)"]
        
        State[State s] --> Actor
        State --> Critic
        Actor -->|action a| Critic
        
        Actor -.->|soft update τ| TargetActor
        Critic -.->|soft update τ| TargetCritic
        
        NextState[Next State s'] --> TargetActor
        TargetActor -->|a'| TargetCritic
        TargetCritic -->|Q'| TDTarget["TD Target<br/>r + γQ'(s',a')"]
        
        Critic -->|Q(s,a)| Loss["TD Error<br/>(Q-Target)²"]
        TDTarget --> Loss
        
        Loss -->|∇θ_Q| UpdateCritic[Update Critic]
        Critic --> PolicyGrad["Policy Gradient<br/>∇θ_μ Q(s,μ(s))"]
        PolicyGrad -->|maximize Q| UpdateActor[Update Actor]
    end
    
    subgraph "Experience Flow"
        Env[Environment] -->|s,r,s',done| ReplayBuffer[ReplayBuffer]
        Actor -->|action + noise| Env
        ReplayBuffer -->|sample batch| Loss
    end
    
    style Actor fill:#f9f9f9
    style Critic fill:#f9f9f9
    style TargetActor fill:#e8e8e8
    style TargetCritic fill:#e8e8e8
```

**Key characteristics**:

| Feature | DDPG | TD3 |
|---------|------|-----|
| **Policy Type** | Deterministic | Deterministic |
| **Action Space** | Continuous | Continuous |
| **Learning** | Off-policy | Off-policy |
| **Critic Networks** | Single Q-network | Twin Q-networks (Double Q-learning) |
| **Policy Updates** | Every step | Delayed (every d steps) |
| **Target Noise** | None | Smoothing noise on target actions |
| **Experience Replay** | Yes | Yes |

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:298-299](), [notebooks/chapter_12/chapter-12.ipynb:536-625]()

---

## Network Architectures

### Critic Network (FCQV)

The `FCQV` (Fully Connected Q-Value) network implements the critic, which estimates the action-value function Q(s,a). It takes both state and action as inputs and outputs a scalar Q-value.

```mermaid
graph LR
    subgraph "FCQV Architecture"
        StateInput["State Input<br/>nS dimensions"] --> InputLayer["Linear Layer<br/>nS → hidden[0]"]
        InputLayer --> Activation1["ReLU"]
        
        ActionInput["Action Input<br/>nA dimensions"] --> Concat["Concatenate"]
        Activation1 --> Concat
        
        Concat --> Hidden1["Hidden Layer 1<br/>hidden[0]+nA → hidden[1]"]
        Hidden1 --> Activation2["ReLU"]
        Activation2 --> Hidden2["Hidden Layer 2<br/>hidden[1] → hidden[2]"]
        Hidden2 --> Activation3["ReLU"]
        Activation3 --> OutputLayer["Output Layer<br/>hidden[-1] → 1"]
        
        OutputLayer --> QValue["Q(s,a)<br/>scalar value"]
    end
    
    style StateInput fill:#f9f9f9
    style ActionInput fill:#f9f9f9
    style QValue fill:#e8e8e8
```

**Key implementation details**:

- **Action injection**: Action is concatenated after the first hidden layer [notebooks/chapter_12/chapter-12.ipynb:349-351]()
- **Device management**: Automatically moves to GPU if available [notebooks/chapter_12/chapter-12.ipynb:326-330]()
- **Batch processing**: `load` method converts numpy experiences to GPU tensors [notebooks/chapter_12/chapter-12.ipynb:355-362]()

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:307-363]()

---

### Actor Network (FCDP)

The `FCDP` (Fully Connected Deterministic Policy) network implements the actor, which maps states directly to continuous actions. It outputs actions in the environment's action space bounds.

```mermaid
graph LR
    subgraph "FCDP Architecture"
        StateInput["State Input<br/>nS dimensions"] --> InputLayer["Linear Layer<br/>nS → hidden[0]"]
        InputLayer --> Act1["ReLU"]
        Act1 --> Hidden1["Hidden Layer<br/>hidden[0] → hidden[1]"]
        Hidden1 --> Act2["ReLU"]
        Act2 --> OutputLayer["Output Layer<br/>hidden[-1] → nA"]
        OutputLayer --> Tanh["tanh Activation"]
        Tanh --> Rescale["Rescale to<br/>[env_min, env_max]"]
        Rescale --> Action["Action a<br/>nA dimensions"]
    end
    
    style StateInput fill:#f9f9f9
    style Action fill:#e8e8e8
```

**Action rescaling**: The network uses `tanh` activation and rescales output to environment bounds:

$$\text{action} = \frac{(\tanh(x) - \tanh(-\infty)) \cdot (\text{env\_max} - \text{env\_min})}{\tanh(\infty) - \tanh(-\infty)} + \text{env\_min}$$

This ensures actions always fall within valid bounds `[env_min, env_max]` [notebooks/chapter_12/chapter-12.ipynb:404-409]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:371-428]()

---

## Exploration Strategies

### NormalNoiseStrategy

`NormalNoiseStrategy` adds Gaussian noise to actions for exploration during training. This is crucial for DDPG since the policy is deterministic.

```mermaid
graph LR
    State[State s] --> Actor["Actor π(s)"]
    Actor --> GreedyAction["Greedy Action<br/>a = π(s)"]
    NoiseScale["Noise Scale<br/>ε × action_bounds"] --> GaussianNoise["N(0, σ²)"]
    GaussianNoise --> Noise["Noise δ"]
    GreedyAction --> Add["a + δ"]
    Noise --> Add
    Add --> Clip["Clip to bounds<br/>[low, high]"]
    Clip --> NoisyAction["Noisy Action"]
    
    style GreedyAction fill:#f9f9f9
    style NoisyAction fill:#e8e8e8
```

**Key features**:
- **Exploration ratio**: `exploration_noise_ratio` controls noise magnitude (default 0.1) [notebooks/chapter_12/chapter-12.ipynb:508-510]()
- **Warmup phase**: Can use maximum exploration during warmup [notebooks/chapter_12/chapter-12.ipynb:514-517]()
- **Noise tracking**: `ratio_noise_injected` tracks exploration amount [notebooks/chapter_12/chapter-12.ipynb:526]()

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:507-528]()

---

### GreedyStrategy

`GreedyStrategy` selects actions deterministically without noise, used during evaluation.

**Implementation**: Directly queries the actor network and clips to bounds [notebooks/chapter_12/chapter-12.ipynb:488-499]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:488-499]()

---

## DDPG Agent Implementation

### Class Structure and Initialization

```mermaid
graph TB
    subgraph "DDPG Class Components"
        Init["__init__<br/>Initialize hyperparameters"] --> Models["Create 4 Networks:<br/>online_policy_model<br/>target_policy_model<br/>online_value_model<br/>target_value_model"]
        
        Models --> Optimizers["Create Optimizers:<br/>policy_optimizer<br/>value_optimizer"]
        
        Init --> Buffer["replay_buffer_fn<br/>ReplayBuffer"]
        Init --> Strategies["Strategies:<br/>training_strategy_fn<br/>evaluation_strategy_fn"]
        
        Init --> Hyperparams["Hyperparameters:<br/>n_warmup_batches<br/>update_target_every_steps<br/>tau (soft update)"]
    end
    
    subgraph "Training Components"
        InteractionStep["interaction_step<br/>Collect experience"] --> Store["Store in<br/>ReplayBuffer"]
        Store --> Sample["Sample batch"]
        Sample --> OptimizeModel["optimize_model<br/>Update networks"]
        OptimizeModel --> UpdateNetworks["update_networks<br/>Soft update targets"]
    end
    
    Models --> InteractionStep
    Buffer --> Store
    
    style Init fill:#f9f9f9
    style OptimizeModel fill:#e8e8e8
```

The `DDPG` class constructor accepts function factories for models, optimizers, and strategies, enabling flexible configuration [notebooks/chapter_12/chapter-12.ipynb:536-569]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:536-569]()

---

### Experience Replay Buffer

The `ReplayBuffer` stores transitions and samples minibatches for off-policy learning.

| Component | Type | Purpose |
|-----------|------|---------|
| `ss_mem` | `np.ndarray[max_size]` | State storage |
| `as_mem` | `np.ndarray[max_size]` | Action storage |
| `rs_mem` | `np.ndarray[max_size]` | Reward storage |
| `ps_mem` | `np.ndarray[max_size]` | Next state storage |
| `ds_mem` | `np.ndarray[max_size]` | Terminal flag storage |

**Circular buffer**: Uses modulo indexing for efficient memory reuse [notebooks/chapter_12/chapter-12.ipynb:459-463]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:436-480]()

---

### Optimization Process

The `optimize_model` method performs one step of gradient descent on both critic and actor networks.

```mermaid
graph TB
    subgraph "Critic Update"
        Experiences["Sampled Batch<br/>(s,a,r,s',done)"] --> TargetAction["Target Action<br/>a' = π'(s')"]
        TargetAction --> TargetQ["Target Q-value<br/>Q'(s',a')"]
        TargetQ --> TDTarget["TD Target<br/>y = r + γQ'(s',a')(1-done)"]
        
        Experiences --> CurrentQ["Current Q-value<br/>Q(s,a)"]
        CurrentQ --> TDError["TD Error<br/>δ = Q(s,a) - y"]
        TDTarget --> TDError
        
        TDError --> ValueLoss["Value Loss<br/>½δ²"]
        ValueLoss --> GradQ["∇θ_Q L"]
        GradQ --> ClipQ["Clip Gradients<br/>max_grad_norm"]
        ClipQ --> UpdateQ["Update Critic θ_Q"]
    end
    
    subgraph "Actor Update"
        States["States s"] --> PolicyAction["Policy Action<br/>a = π(s)"]
        PolicyAction --> QValue["Q-value<br/>Q(s,π(s))"]
        QValue --> PolicyLoss["Policy Loss<br/>-mean(Q(s,π(s)))"]
        PolicyLoss --> GradPi["∇θ_π L"]
        GradPi --> ClipPi["Clip Gradients<br/>max_grad_norm"]
        ClipPi --> UpdatePi["Update Actor θ_π"]
    end
    
    style ValueLoss fill:#f9f9f9
    style PolicyLoss fill:#f9f9f9
```

**Critic update steps**:
1. Compute target actions from target actor: `argmax_a_q_sp = target_policy_model(next_states)` [notebooks/chapter_12/chapter-12.ipynb:575]()
2. Compute target Q-values: `max_a_q_sp = target_value_model(next_states, argmax_a_q_sp)` [notebooks/chapter_12/chapter-12.ipynb:576]()
3. Compute TD target: `target_q_sa = rewards + gamma * max_a_q_sp * (1 - is_terminals)` [notebooks/chapter_12/chapter-12.ipynb:577]()
4. Compute current Q: `q_sa = online_value_model(states, actions)` [notebooks/chapter_12/chapter-12.ipynb:578]()
5. Minimize squared TD error [notebooks/chapter_12/chapter-12.ipynb:579-585]()

**Actor update steps**:
1. Compute policy actions: `argmax_a_q_s = online_policy_model(states)` [notebooks/chapter_12/chapter-12.ipynb:587]()
2. Evaluate Q-values: `max_a_q_s = online_value_model(states, argmax_a_q_s)` [notebooks/chapter_12/chapter-12.ipynb:588]()
3. Maximize Q-values (minimize negative): `policy_loss = -max_a_q_s.mean()` [notebooks/chapter_12/chapter-12.ipynb:589]()
4. Apply gradient clipping [notebooks/chapter_12/chapter-12.ipynb:592-594]()

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:571-594]()

---

### Target Network Updates

DDPG uses **soft updates** (Polyak averaging) to slowly track online networks, providing stable learning targets.

$$\theta' \leftarrow \tau \theta + (1-\tau)\theta'$$

Where:
- $\theta'$ = target network parameters
- $\theta$ = online network parameters  
- $\tau$ = soft update coefficient (typically 0.001-0.01)

```mermaid
graph LR
    OnlineValue["Online Value<br/>Network θ_Q"] -->|τ weight| Mix1["Weighted Mix"]
    TargetValue["Target Value<br/>Network θ'_Q"] -->|"(1-τ) weight"| Mix1
    Mix1 --> UpdateTarget1["Update θ'_Q"]
    
    OnlinePolicy["Online Policy<br/>Network θ_π"] -->|τ weight| Mix2["Weighted Mix"]
    TargetPolicy["Target Policy<br/>Network θ'_π"] -->|"(1-τ) weight"| Mix2
    Mix2 --> UpdateTarget2["Update θ'_π"]
    
    style OnlineValue fill:#f9f9f9
    style OnlinePolicy fill:#f9f9f9
```

The `update_networks` method performs this soft update for both value and policy networks [notebooks/chapter_12/chapter-12.ipynb:611-625]().

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:611-625]()

---

### Training Loop

The `train` method implements the main training loop with warmup, exploration, optimization, and evaluation phases.

```mermaid
graph TB
    Start[Initialize] --> CreateEnv["Create Environment<br/>Set seeds"]
    CreateEnv --> CreateNetworks["Create Networks:<br/>online + target<br/>policy + value"]
    CreateNetworks --> InitBuffer["Initialize ReplayBuffer<br/>and Strategies"]
    
    InitBuffer --> EpisodeLoop{Episode Loop}
    
    EpisodeLoop -->|episode < max| ResetEnv["Reset Environment"]
    ResetEnv --> StepLoop{Step Loop}
    
    StepLoop -->|not done| InteractionStep["interaction_step<br/>Select action with noise<br/>Execute in environment<br/>Store experience"]
    InteractionStep --> CheckWarmup{Warmup<br/>Complete?}
    CheckWarmup -->|yes| OptimizeModel["optimize_model<br/>Sample batch<br/>Update networks"]
    CheckWarmup -->|no| StepLoop
    OptimizeModel --> CheckUpdate{Update<br/>Target?}
    CheckUpdate -->|"every N steps"| SoftUpdate["update_networks<br/>Soft update targets"]
    CheckUpdate -->|no| StepLoop
    SoftUpdate --> StepLoop
    
    StepLoop -->|done| Evaluate["Evaluate Policy<br/>Greedy strategy"]
    Evaluate --> SaveCheckpoint["Save Checkpoint"]
    SaveCheckpoint --> CheckGoal{Goal<br/>Reached?}
    CheckGoal -->|no| EpisodeLoop
    CheckGoal -->|yes| FinalEval["Final Evaluation"]
    EpisodeLoop -->|max reached| FinalEval
    FinalEval --> End[Return Results]
    
    style InteractionStep fill:#f9f9f9
    style OptimizeModel fill:#e8e8e8
```

**Key phases**:

1. **Warmup**: Collect `n_warmup_batches × batch_size` experiences with maximum exploration before training [notebooks/chapter_12/chapter-12.ipynb:597-600]()

2. **Interaction**: Execute action with exploration noise, handle truncation vs. failure termination [notebooks/chapter_12/chapter-12.ipynb:596-609]()

3. **Optimization**: Sample batch, optimize both networks every step [notebooks/chapter_12/chapter-12.ipynb:571-594]()

4. **Target updates**: Soft update target networks every `update_target_every_steps` [notebooks/chapter_12/chapter-12.ipynb:611-625]()

5. **Evaluation**: Periodic greedy evaluation for monitoring progress

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:627-onwards]()

---

## TD3 Improvements

TD3 (Twin Delayed DDPG) addresses overestimation bias and instability in DDPG through three key modifications:

```mermaid
graph TB
    subgraph "TD3 Enhancements"
        Twin["Twin Critic Networks<br/>Q1(s,a) and Q2(s,a)<br/>Take minimum for targets"]
        Delayed["Delayed Policy Updates<br/>Update actor every d steps<br/>Update critics every step"]
        TargetNoise["Target Policy Smoothing<br/>Add noise to target actions<br/>Clip to bounds"]
    end
    
    subgraph "Problem Addressed"
        Twin --> P1["Overestimation Bias<br/>Critic overestimates<br/>Q-values"]
        Delayed --> P2["High Variance<br/>Frequent policy updates<br/>destabilize learning"]
        TargetNoise --> P3["Exploiting Errors<br/>Policy exploits<br/>critic mistakes"]
    end
    
    style Twin fill:#f9f9f9
    style Delayed fill:#f9f9f9
    style TargetNoise fill:#f9f9f9
```

### 1. Clipped Double Q-Learning

Use two critic networks and take the minimum Q-value for computing targets:

$$y = r + \gamma \min_{i=1,2} Q'_i(s', a')$$

This reduces overestimation by being conservative with value estimates.

### 2. Delayed Policy Updates

Update the actor and target networks less frequently than the critic (e.g., every 2-3 critic updates):
- Reduces error propagation from critic to actor
- Allows critic to stabilize before policy changes

### 3. Target Policy Smoothing

Add noise to target actions to make learning more robust to critic errors:

$$a' = \pi'(s') + \epsilon, \quad \epsilon \sim \text{clip}(\mathcal{N}(0, \sigma), -c, c)$$

This smooths the Q-function, making it harder for the policy to exploit narrow peaks.

**Sources**: Based on TD3 algorithm improvements (implementation details would be in truncated portion of [notebooks/chapter_12/chapter-12.ipynb]())

---

## Implementation Patterns

### Environment Compatibility

Both DDPG and TD3 work with continuous control environments through PyBullet integration:

- **PyBullet environments**: Imported via `import pybullet_envs` [notebooks/chapter_12/chapter-12.ipynb:79]()
- **Rendering wrapper**: `RenderUint8` converts render output to uint8 format [notebooks/chapter_12/chapter-12.ipynb:284-292]()

### GPU Acceleration

Networks automatically use GPU when available:
```python
device = "cuda:0" if torch.cuda.is_available() else "cpu"
self.device = torch.device(device)
```

### Truncation vs. Failure

The `interaction_step` method distinguishes between episode truncation (time limit) and true failure:

```python
is_truncated = 'TimeLimit.truncated' in info and info['TimeLimit.truncated']
is_failure = is_terminal and not is_truncated
```

This ensures the agent only learns to avoid true failures, not time limits [notebooks/chapter_12/chapter-12.ipynb:602-604]().

### Checkpoint Management

Similar to other agents, DDPG/TD3 provide:
- `save_checkpoint`: Save model weights [notebooks/chapter_12/chapter-12.ipynb:606-609]()
- `get_cleaned_checkpoints`: Keep subset of checkpoints
- `demo_last`: Visualize final policy
- `demo_progression`: Show learning progression

For details on these common patterns, see [7.2](#7.2).

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:284-292](), [notebooks/chapter_12/chapter-12.ipynb:596-609](), [notebooks/chapter_12/chapter-12.ipynb:326-330]()

---

# Page: SAC and PPO (Chapter 12)

# SAC and PPO (Chapter 12)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the implementation of two advanced actor-critic algorithms in Chapter 12: **Soft Actor-Critic (SAC)** and **Proximal Policy Optimization (PPO)**. These algorithms represent state-of-the-art policy-based deep reinforcement learning methods that improve upon the approaches covered in Chapter 11.

SAC combines off-policy learning with maximum entropy reinforcement learning, making it highly sample-efficient and robust. PPO uses on-policy learning with a clipped surrogate objective to ensure stable policy updates through trust region constraints.

For foundational actor-critic methods (REINFORCE, VPG, A3C, A2C), see [4.2.2](#4.2.2). For deterministic policy gradients (DDPG, TD3), see [4.2.3](#4.2.3). For policy network architectures, see [4.2.5](#4.2.5).

**Sources:** [README.md:134-141](), [notebooks/chapter_12/chapter-12.ipynb:1-10]()

---

## Algorithm Overview

Both SAC and PPO address critical challenges in policy gradient methods but take fundamentally different approaches:

| Aspect | SAC | PPO |
|--------|-----|-----|
| **Learning Type** | Off-policy | On-policy |
| **Policy Type** | Stochastic (Gaussian for continuous) | Stochastic |
| **Key Innovation** | Maximum entropy objective | Clipped surrogate objective |
| **Sample Efficiency** | High (uses replay buffer) | Moderate (uses episode rollouts) |
| **Stability** | High (entropy regularization) | High (trust region constraint) |
| **Primary Use Case** | Continuous control tasks | Both discrete and continuous |

### SAC Objectives

SAC maximizes both expected return and policy entropy:

$$J(\pi) = \mathbb{E}_{\tau \sim \pi} \left[\sum_t \gamma^t (r(s_t, a_t) + \alpha \mathcal{H}(\pi(\cdot|s_t)))\right]$$

where $\alpha$ is the temperature parameter controlling exploration.

### PPO Objectives

PPO constrains policy updates using a clipped probability ratio:

$$J^{CLIP}(\theta) = \mathbb{E}_t \left[\min(r_t(\theta) \hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon) \hat{A}_t)\right]$$

where $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{old}}(a_t|s_t)}$ is the probability ratio.

**Sources:** [README.md:137-141](), [notebooks/chapter_12/chapter-12.ipynb:9]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Chapter 12 Advanced Actor-Critic"
        DDPG["DDPG<br/>(Deterministic)"]
        TD3["TD3<br/>(Twin Delayed)"]
        SAC["SAC<br/>(Entropy-Regularized)"]
        PPO["PPO<br/>(Clipped Objective)"]
    end
    
    subgraph "Shared Components"
        FCQV["FCQV<br/>Critic Network"]
        FCDP["FCDP<br/>Deterministic Policy"]
        FCDAP["FCDAP<br/>Stochastic Policy"]
        ReplayBuffer["ReplayBuffer<br/>Experience Storage"]
        Strategies["Action Strategies<br/>Greedy, NormalNoise"]
    end
    
    subgraph "Training Infrastructure"
        EnvFactory["get_make_env_fn<br/>Environment Factory"]
        Checkpoint["save_checkpoint<br/>Model Persistence"]
        Evaluate["evaluate<br/>Policy Evaluation"]
        Demo["demo_last, demo_progression<br/>Visualization"]
    end
    
    DDPG --> FCQV
    DDPG --> FCDP
    DDPG --> ReplayBuffer
    DDPG --> Strategies
    
    TD3 --> FCQV
    TD3 --> FCDP
    TD3 --> ReplayBuffer
    
    SAC --> FCQV
    SAC --> FCDAP
    SAC --> ReplayBuffer
    
    PPO --> FCQV
    PPO --> FCDAP
    
    DDPG --> EnvFactory
    SAC --> EnvFactory
    PPO --> EnvFactory
    
    DDPG --> Checkpoint
    SAC --> Checkpoint
    PPO --> Checkpoint
    
    DDPG --> Evaluate
    SAC --> Evaluate
    PPO --> Evaluate
    
    DDPG --> Demo
    SAC --> Demo
    PPO --> Demo
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:1-817](), [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

## Neural Network Architectures

### Critic Network: FCQV

The `FCQV` (Fully Connected Q-Value) network serves as the critic for value-based actor-critic methods. It concatenates state and action inputs to predict Q-values.

**Architecture:**
- **Input Layer:** Processes state observations
- **Action Injection:** Action concatenated after first hidden layer
- **Hidden Layers:** Configurable depth with activation functions
- **Output Layer:** Single Q-value prediction

**Key Implementation Details:**

```
Class: FCQV
Location: notebooks/chapter_12/chapter-12.ipynb:307-363

Methods:
  - __init__(input_dim, output_dim, hidden_dims, activation_fc)
  - _format(state, action): Converts inputs to tensors
  - forward(state, action): Returns Q(s,a)
  - load(experiences): Batch loads from replay buffer
```

The network automatically moves to GPU if available using `torch.cuda.is_available()` [notebooks/chapter_12/chapter-12.ipynb:327-330]().

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:307-363]()

### Stochastic Policy Networks

For SAC and PPO, stochastic policies are required. The `FCDAP` class from Chapter 11 implements discrete action policies:

**Architecture for Discrete Actions:**
- **Input Layer:** State observations
- **Hidden Layers:** Fully connected with ReLU activation
- **Output Layer:** Logits over action space
- **Distribution:** Categorical distribution for sampling

**Key Methods:**

```
Class: FCDAP
Location: notebooks/chapter_11/chapter-11.ipynb:342-391

Methods:
  - forward(state): Returns action logits
  - full_pass(state): Returns (action, is_exploratory, log_prob, entropy)
  - select_action(state): Samples action from distribution
  - select_greedy_action(state): Returns argmax action
```

The `full_pass` method [notebooks/chapter_11/chapter-11.ipynb:373-380]() is crucial for policy gradient methods as it returns:
- Sampled action
- Exploration flag
- Log probability of action (for gradient computation)
- Entropy (for SAC's entropy bonus)

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391]()

### Continuous Policy Networks

For continuous control tasks, SAC requires a stochastic policy that outputs Gaussian distributions. This typically extends the `FCDP` architecture:

**Expected Architecture for SAC:**
- **Mean Network:** Outputs mean actions
- **Log-Std Network:** Outputs log standard deviations
- **Reparameterization Trick:** Enables backpropagation through sampling
- **Action Bounds:** Enforces environment action limits via tanh squashing

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:371-428]()

---

## Replay Buffer for Off-Policy Learning

SAC uses off-policy learning with experience replay, sharing the same buffer implementation as DDPG.

```mermaid
graph LR
    subgraph "ReplayBuffer Implementation"
        Store["store(s,a,r,s',d)"]
        Sample["sample(batch_size)"]
        
        SSMem["ss_mem<br/>States"]
        ASMem["as_mem<br/>Actions"]
        RSMem["rs_mem<br/>Rewards"]
        PSMem["ps_mem<br/>Next States"]
        DSMem["ds_mem<br/>Dones"]
    end
    
    Store --> SSMem
    Store --> ASMem
    Store --> RSMem
    Store --> PSMem
    Store --> DSMem
    
    SSMem --> Sample
    ASMem --> Sample
    RSMem --> Sample
    PSMem --> Sample
    DSMem --> Sample
    
    Sample --> Batch["Batched<br/>Experiences"]
```

**Implementation Details:**

| Attribute | Purpose |
|-----------|---------|
| `max_size` | Maximum buffer capacity (default: 10000) |
| `batch_size` | Number of samples per batch (default: 64) |
| `_idx` | Current write position (circular buffer) |
| `size` | Current number of stored experiences |

The buffer uses NumPy arrays with `dtype=np.ndarray` to store variable-sized experiences [notebooks/chapter_12/chapter-12.ipynb:440-444]().

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:436-480]()

---

## Action Selection Strategies

### GreedyStrategy

Used during evaluation for deterministic action selection:

```
Class: GreedyStrategy
Location: notebooks/chapter_12/chapter-12.ipynb:488-499

select_action(model, state):
  - Runs forward pass without gradients
  - Clips action to environment bounds
  - Returns reshaped action
```

### NormalNoiseStrategy

Used during SAC training for exploration:

```
Class: NormalNoiseStrategy  
Location: notebooks/chapter_12/chapter-12.ipynb:507-528

Parameters:
  - exploration_noise_ratio: Scale of Gaussian noise (default: 0.1)
  
select_action(model, state, max_exploration):
  - Computes greedy action from model
  - Adds Gaussian noise scaled by exploration_noise_ratio
  - Clips to environment bounds
  - Tracks ratio_noise_injected for logging
```

The `max_exploration` flag enables full-scale noise for initial warm-up phases [notebooks/chapter_12/chapter-12.ipynb:514-517]().

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:488-528]()

---

## SAC Algorithm Implementation

While the full SAC implementation is not visible in the provided excerpts, we can infer its structure from the DDPG pattern and SAC's algorithmic requirements.

### Expected SAC Class Structure

```mermaid
graph TB
    subgraph "SAC Components"
        PolicyNet["Online Policy Network<br/>π_θ (stochastic)"]
        Q1Net["Q-Network 1<br/>Q_φ1"]
        Q2Net["Q-Network 2<br/>Q_φ2"]
        TargetQ1["Target Q1<br/>Q_φ1'"]
        TargetQ2["Target Q2<br/>Q_φ2'"]
        AlphaParam["Temperature α<br/>(learnable or fixed)"]
    end
    
    subgraph "Training Loop"
        Sample["Sample batch<br/>from replay buffer"]
        ComputeQ["Compute Q-targets<br/>with entropy bonus"]
        UpdateQ["Update Q-networks<br/>minimize MSE"]
        UpdatePolicy["Update policy<br/>maximize Q + entropy"]
        UpdateAlpha["Update α<br/>match target entropy"]
        SoftUpdate["Soft update<br/>target networks"]
    end
    
    Sample --> ComputeQ
    ComputeQ --> UpdateQ
    UpdateQ --> UpdatePolicy
    UpdatePolicy --> UpdateAlpha
    UpdateAlpha --> SoftUpdate
    
    Q1Net --> UpdateQ
    Q2Net --> UpdateQ
    PolicyNet --> UpdatePolicy
    AlphaParam --> ComputeQ
    AlphaParam --> UpdatePolicy
```

### Key SAC Characteristics

**Twin Q-Networks:** SAC uses two Q-networks to mitigate overestimation bias, similar to TD3. The minimum of the two Q-values is used for policy updates:

$$Q_{target} = r + \gamma \min_{i=1,2} Q_{\phi_i'}(s', a') - \alpha \log \pi_\theta(a'|s')$$

**Entropy-Regularized Objective:** The policy maximizes both expected return and entropy:

$$\nabla_\theta J(\theta) = \nabla_\theta \log \pi_\theta(a|s) (Q(s,a) - \alpha \log \pi_\theta(a|s) - V(s))$$

**Automatic Temperature Tuning:** The temperature parameter $\alpha$ can be learned to maintain a target entropy level, ensuring consistent exploration throughout training.

**Sources:** [README.md:137-141](), [notebooks/chapter_12/chapter-12.ipynb:536-817]() (pattern inference from DDPG)

---

## PPO Algorithm Implementation

PPO differs fundamentally from SAC by using on-policy learning without a replay buffer.

### Expected PPO Class Structure

```mermaid
graph TB
    subgraph "PPO Components"
        PolicyNet["Policy Network<br/>π_θ"]
        ValueNet["Value Network<br/>V_φ"]
        OldPolicy["Old Policy<br/>π_θ_old"]
    end
    
    subgraph "Episode Collection"
        Rollout["Collect trajectories<br/>using π_θ"]
        ComputeAdv["Compute advantages<br/>GAE or n-step returns"]
        NormAdv["Normalize advantages"]
    end
    
    subgraph "PPO Update"
        ComputeRatio["Compute ratio<br/>π_θ / π_θ_old"]
        ClipRatio["Clip ratio<br/>[1-ε, 1+ε]"]
        MinObj["Take minimum<br/>conservative update"]
        UpdatePolicy["Update policy<br/>multiple epochs"]
        UpdateValue["Update value<br/>MSE loss"]
    end
    
    PolicyNet --> Rollout
    Rollout --> ComputeAdv
    ComputeAdv --> NormAdv
    NormAdv --> ComputeRatio
    ComputeRatio --> ClipRatio
    ClipRatio --> MinObj
    MinObj --> UpdatePolicy
    UpdatePolicy --> OldPolicy
    ComputeAdv --> UpdateValue
```

### Key PPO Characteristics

**Clipped Objective:** PPO prevents large policy updates by clipping the probability ratio:

$$L^{CLIP}(\theta) = \mathbb{E}_t[\min(r_t(\theta)\hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_t)]$$

where $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{old}}(a_t|s_t)}$ and typical $\epsilon = 0.2$.

**Multiple Epochs:** PPO reuses collected experience for multiple gradient update epochs (typically 3-10), improving sample efficiency while maintaining stability through clipping.

**Generalized Advantage Estimation (GAE):** PPO typically uses GAE from Chapter 11 to compute advantage estimates with reduced variance:

$$\hat{A}_t^{GAE} = \sum_{l=0}^{\infty} (\gamma \lambda)^l \delta_{t+l}$$

where $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$ is the TD error.

**Sources:** [README.md:137-141](), [notebooks/chapter_11/chapter-11.ipynb:1-609]() (GAE implementation)

---

## Training Loop Patterns

### Common Training Structure

Both SAC and PPO follow the standard training pattern established in earlier chapters:

```
def train(self, make_env_fn, make_env_kargs, seed, gamma,
          max_minutes, max_episodes, goal_mean_100_reward):
    
    1. Initialize environment and set seeds
    2. Create policy and value networks
    3. Initialize optimizers
    4. Create replay buffer (SAC) or rollout storage (PPO)
    5. Training loop:
        a. Collect experience (interaction_step or rollout)
        b. Optimize model(s)
        c. Update target networks (SAC) or old policy (PPO)
        d. Evaluate and checkpoint
        e. Check termination conditions
    6. Final evaluation and cleanup
```

**Implementation Pattern:**

```
Core Methods (both SAC and PPO):
  - train(): Main training loop
  - interaction_step(): Environment interaction (SAC)
  - optimize_model(): Gradient updates
  - evaluate(): Policy evaluation without exploration
  - save_checkpoint(): Model persistence
  - get_cleaned_checkpoints(): Manages checkpoint files
  - demo_last(): Visualizes fully-trained agent
  - demo_progression(): Shows learning progression
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:627-817](), [notebooks/chapter_11/chapter-11.ipynb:432-609]()

### SAC-Specific Training Details

```
SAC Training Loop:
  - Warmup phase: Fill replay buffer with exploration
  - Sample batch from replay buffer
  - Update both Q-networks to minimize Bellman error
  - Update policy to maximize Q-value and entropy
  - Optionally update temperature parameter α
  - Soft update target networks (τ typically 0.005)
  - Log exploration ratio (noise injection)
```

Typical hyperparameters for SAC on continuous control:
- Replay buffer size: 100,000 - 1,000,000
- Batch size: 256
- Target update frequency: Every step (τ=0.005)
- Initial temperature: 0.2 (auto-tuned)

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:627-749]() (DDPG pattern, SAC follows similar structure)

### PPO-Specific Training Details

```
PPO Training Loop:
  - Collect N steps of experience (typically 2048-4096)
  - Compute returns and advantages using GAE
  - Normalize advantages (mean 0, std 1)
  - Multiple optimization epochs (3-10):
      - Shuffle data into minibatches
      - Compute clipped policy loss
      - Compute value function loss
      - Update networks
  - Replace old policy with current policy
  - Evaluate and checkpoint
```

Typical hyperparameters for PPO:
- Steps per rollout: 2048
- Minibatch size: 64
- Optimization epochs: 10
- Clip epsilon: 0.2
- GAE lambda: 0.95

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:432-538]() (foundational patterns)

---

## Optimization and Network Updates

### SAC Network Updates

SAC maintains separate optimizers for policy, Q-networks, and optionally temperature:

```
Typical SAC Update Sequence:
  1. Critic Update:
     - Sample next actions from current policy
     - Compute target Q-values with entropy bonus
     - Update Q1 and Q2 to minimize MSE
     - Gradient clipping (optional)
  
  2. Actor Update:
     - Sample actions from current policy
     - Compute Q-values for sampled actions
     - Maximize Q + α * entropy
     - Gradient clipping (optional)
  
  3. Temperature Update (if auto-tuned):
     - Compute policy entropy
     - Adjust α to match target entropy
  
  4. Target Network Update:
     - Polyak averaging: θ' ← τθ + (1-τ)θ'
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:571-625]() (DDPG update pattern)

### PPO Network Updates

PPO uses a different update strategy optimized for on-policy learning:

```
Typical PPO Update Sequence:
  1. Compute advantages for collected trajectories
  
  2. For multiple epochs:
     a. Shuffle experiences
     b. For each minibatch:
        - Compute probability ratio
        - Compute clipped objective
        - Compute value loss
        - Compute entropy bonus (optional)
        - Combined loss: L_CLIP - c1*L_VF + c2*H
        - Single backward pass
        - Gradient clipping (typically max_norm=0.5)
  
  3. Update old policy to current policy
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:405-418]() (optimization pattern)

---

## Environment Interaction

### Environment Factory

Both algorithms use the standard `get_make_env_fn` factory:

```
Function: get_make_env_fn
Location: notebooks/chapter_12/chapter-12.ipynb:158-185

Creates environment factory with options:
  - env_name: Gym environment ID
  - seed: Random seed for reproducibility  
  - render: Rendering mode
  - record: Whether to record videos
  - unwrapped: Access unwrapped environment
  - monitor_mode: 'training' or 'evaluation'
  - inner_wrappers: Applied before Monitor
  - outer_wrappers: Applied after Monitor
```

For continuous control, the `RenderUint8` wrapper [notebooks/chapter_12/chapter-12.ipynb:284-292]() ensures proper video encoding for PyBullet environments.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:158-185](), [notebooks/chapter_12/chapter-12.ipynb:284-292]()

### Interaction Step Methods

**SAC Interaction** (off-policy):
```
def interaction_step(self, state, env):
    - Check warmup phase
    - Select action using training_strategy
    - Execute action in environment
    - Store experience in replay buffer
    - Handle time limit vs failure termination
    - Update episode statistics
    - Return new_state, is_terminal
```

**PPO Interaction** (on-policy):
```
def collect_rollout(self, env, n_steps):
    - Reset episode if needed
    - For n_steps:
        - Select action from current policy
        - Execute action in environment
        - Store (s,a,r,logp,v,done) in rollout buffer
        - Update state
    - Return complete trajectories
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:596-609](), [notebooks/chapter_11/chapter-11.ipynb:419-430]()

---

## Evaluation and Visualization

Both algorithms share evaluation and demonstration infrastructure:

### Evaluation Method

```
def evaluate(self, eval_policy_model, eval_env, n_episodes=1):
    - Run policy without exploration
    - Use evaluation_strategy (greedy or deterministic)
    - Collect episode returns
    - Return mean and std of returns
```

Called after each training episode for progress tracking [notebooks/chapter_12/chapter-12.ipynb:693]().

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:751-761]()

### Checkpointing

```
def save_checkpoint(self, episode_idx, model):
    - Saves model.state_dict() as .tar file
    - Named: model.{episode_idx}.tar
    - Stored in checkpoint_dir

def get_cleaned_checkpoints(self, n_checkpoints=4):
    - Keeps n_checkpoints evenly spaced
    - Deletes intermediate checkpoints
    - Returns dict mapping episode_idx to path
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:763-781](), [notebooks/chapter_12/chapter-12.ipynb:814-816]()

### Demonstration Methods

```
def demo_last(self, title, n_episodes=2, max_n_videos=2):
    - Loads final checkpoint
    - Evaluates in recorded environment
    - Converts videos to GIF format
    - Returns HTML for notebook display

def demo_progression(self, title, max_n_videos=4):
    - Loads checkpoints at different training stages
    - Evaluates each checkpoint
    - Shows learning progression as GIFs
    - Returns HTML visualization
```

Both methods use `get_gif_html` [notebooks/chapter_12/chapter-12.ipynb:225-276]() to create embedded visualizations.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:783-816](), [notebooks/chapter_12/chapter-12.ipynb:225-276]()

---

## Comparison with Other Methods

### Algorithm Positioning

```mermaid
graph TB
    subgraph "Chapter 11: Foundations"
        REINFORCE["REINFORCE<br/>Basic PG"]
        VPG["VPG<br/>With Baseline"]
        A2C["A2C<br/>Advantage Actor-Critic"]
    end
    
    subgraph "Chapter 12: Continuous Control"
        DDPG["DDPG<br/>Deterministic"]
        TD3["TD3<br/>Twin Delayed"]
    end
    
    subgraph "Chapter 12: Advanced"
        SAC["SAC<br/>Entropy-Regularized<br/>Off-Policy"]
        PPO["PPO<br/>Trust Region<br/>On-Policy"]
    end
    
    REINFORCE --> VPG
    VPG --> A2C
    A2C --> PPO
    
    DDPG --> TD3
    TD3 --> SAC
    
    A2C -.->|"Stochastic<br/>Policies"| SAC
    DDPG -.->|"Continuous<br/>Actions"| PPO
```

### Key Differences

| Algorithm | Policy Type | Learning | Sample Efficiency | Stability | Hyperparameter Sensitivity |
|-----------|-------------|----------|-------------------|-----------|---------------------------|
| REINFORCE | Stochastic | On-policy | Low | Low | High |
| A2C | Stochastic | On-policy | Low | Medium | Medium |
| DDPG | Deterministic | Off-policy | High | Medium | High |
| TD3 | Deterministic | Off-policy | High | High | Medium |
| **SAC** | Stochastic | Off-policy | **Very High** | **Very High** | **Low** |
| **PPO** | Stochastic | On-policy | Medium | **Very High** | **Low** |

### When to Use Each

**Use SAC when:**
- Sample efficiency is critical
- Continuous action spaces
- Robust exploration is needed
- Off-policy learning is acceptable

**Use PPO when:**
- Stability is paramount
- Discrete or continuous actions
- On-policy data is available
- Simpler hyperparameter tuning is desired
- Parallel environment rollouts are possible

**Sources:** [README.md:125-141](), [notebooks/chapter_12/chapter-12.ipynb:1-10]()

---

## Training Results Structure

Both algorithms save training results in the same format as DDPG:

```
Result Array Shape: (max_episodes, 5)
Columns:
  0: total_step - Cumulative environment steps
  1: mean_100_reward - Mean reward over last 100 episodes
  2: mean_100_eval_score - Mean evaluation score over last 100 episodes
  3: training_time - Cumulative training time (seconds)
  4: wallclock_elapsed - Total elapsed time (seconds)
```

Debug output during training:
```
Format: "el {elapsed}, ep {episode:04d}, ts {total_step:07d}, 
         ar 10 {mean_10_reward:05.1f}±{std_10_reward:05.1f},
         100 {mean_100_reward:05.1f}±{std_100_reward:05.1f},
         ex 100 {mean_100_exp:02.1f}±{std_100_exp:02.1f},
         ev {mean_100_eval:05.1f}±{std_100_eval:05.1f}"
```

Training terminates when:
- `reached_max_minutes`: Wall-clock time exceeds limit
- `reached_max_episodes`: Episode count reaches limit
- `reached_goal_mean_reward`: Target performance achieved (✓)

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:662-749]()

---

## Usage Example Pattern

While complete SAC/PPO training code is not visible in the excerpts, the pattern follows DDPG:

```python
# Environment settings
environment_settings = {
    'env_name': 'Pendulum-v0',  # or PyBullet environments
    'gamma': 0.99,
    'max_minutes': 20,
    'max_episodes': 500,
    'goal_mean_100_reward': -150
}

# Model functions (SAC/PPO would use stochastic policies)
policy_model_fn = lambda nS, bounds: FCDP(nS, bounds, hidden_dims=(256,256))
value_model_fn = lambda nS, nA: FCQV(nS, nA, hidden_dims=(256,256))

# Optimizers
policy_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)
value_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)

# Strategies
training_strategy_fn = lambda bounds: NormalNoiseStrategy(bounds, 0.1)
evaluation_strategy_fn = lambda bounds: GreedyStrategy(bounds)

# Create and train agent
agent = SAC(...)  # or PPO(...)
result, final_score, train_time, wall_time = agent.train(
    make_env_fn, make_env_kargs, seed, gamma,
    max_minutes, max_episodes, goal_mean_100_reward)
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:865-896]()

---

# Page: Policy Network Architectures

# Policy Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This document describes the neural network architectures used for policy and value function approximation in policy-based deep reinforcement learning algorithms. Specifically, it covers three fully-connected network architectures: `FCDAP` for discrete action spaces (used in REINFORCE, VPG, A3C, A2C), `FCDP` for continuous deterministic policies (used in DDPG, TD3), and `FCQV` for critic networks (used in all actor-critic methods). For the overall algorithms that use these networks, see [4.2.1](#4.2.1) for REINFORCE/VPG, [4.2.2](#4.2.2) for actor-critic methods, [4.2.3](#4.2.3) for DDPG/TD3, and [4.2.4](#4.2.4) for SAC/PPO.

---

## Network Architecture Types and Usage

The codebase implements three primary policy network architectures, each designed for specific action space types and algorithm requirements:

```mermaid
graph TB
    subgraph "Discrete Action Space"
        FCDAP["FCDAP<br/>Fully Connected Discrete Action Policy"]
    end
    
    subgraph "Continuous Action Space"
        FCDP["FCDP<br/>Fully Connected Deterministic Policy"]
        FCQV["FCQV<br/>Fully Connected Q-Value Critic"]
    end
    
    subgraph "Chapter 11 Algorithms"
        REINFORCE["REINFORCE"]
        VPG["VPG"]
        A3C["A3C"]
        A2C["A2C"]
    end
    
    subgraph "Chapter 12 Algorithms"
        DDPG["DDPG"]
        TD3["TD3"]
        SAC["SAC"]
        PPO["PPO"]
    end
    
    FCDAP --> REINFORCE
    FCDAP --> VPG
    FCDAP --> A3C
    FCDAP --> A2C
    
    FCDP --> DDPG
    FCDP --> TD3
    
    FCQV --> DDPG
    FCQV --> TD3
    FCQV --> A3C
    FCQV --> A2C
```

**Network Selection by Action Space:**

| Network | Action Space | Output | Algorithms | Location |
|---------|--------------|--------|------------|----------|
| `FCDAP` | Discrete | Logits over actions | REINFORCE, VPG, A3C, A2C | [chapter_11:342-391]() |
| `FCDP` | Continuous | Deterministic action | DDPG, TD3 | [chapter_12:371-428]() |
| `FCQV` | Continuous (critic) | Q-value estimate | DDPG, TD3, SAC | [chapter_12:307-363]() |

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391](), [notebooks/chapter_12/chapter-12.ipynb:307-428]()

---

## FCDAP: Discrete Action Policy Network

### Architecture Overview

`FCDAP` (Fully Connected Discrete Action Policy) is a feedforward neural network that outputs action logits for discrete action spaces. It uses a categorical distribution over the logits to enable stochastic policy gradient methods.

```mermaid
graph LR
    subgraph "FCDAP Network Flow"
        Input["State<br/>shape: (nS,)"]
        InputLayer["nn.Linear<br/>input_layer"]
        ReLU1["activation_fc<br/>(default: F.relu)"]
        
        Hidden1["nn.Linear<br/>hidden_layers[0]"]
        ReLU2["activation_fc"]
        
        HiddenN["nn.Linear<br/>hidden_layers[n-1]"]
        ReLUN["activation_fc"]
        
        OutputLayer["nn.Linear<br/>output_layer"]
        Logits["Action Logits<br/>shape: (nA,)"]
        
        Input --> InputLayer
        InputLayer --> ReLU1
        ReLU1 --> Hidden1
        Hidden1 --> ReLU2
        ReLU2 --> HiddenN
        HiddenN --> ReLUN
        ReLUN --> OutputLayer
        OutputLayer --> Logits
    end
```

### Key Components

**Constructor Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `input_dim` | int | State space dimensionality (nS) |
| `output_dim` | int | Action space dimensionality (nA) |
| `hidden_dims` | tuple | Hidden layer sizes (default: (32, 32)) |
| `activation_fc` | function | Activation function (default: F.relu) |

**Core Methods:**

```mermaid
graph TD
    subgraph "FCDAP Methods"
        Init["__init__<br/>Construct layers"]
        Format["_format(state)<br/>Convert to tensor"]
        Forward["forward(state)<br/>Compute logits"]
        FullPass["full_pass(state)<br/>Sample action + log_prob + entropy"]
        SelectAction["select_action(state)<br/>Sample action"]
        SelectGreedy["select_greedy_action(state)<br/>Argmax action"]
    end
    
    Init --> Format
    Format --> Forward
    Forward --> FullPass
    Forward --> SelectAction
    Forward --> SelectGreedy
```

### Network Construction

The network is constructed with a configurable number of hidden layers:

```python
# From notebooks/chapter_11/chapter-11.ipynb:342-391
def __init__(self, input_dim, output_dim, hidden_dims=(32,32), activation_fc=F.relu):
    self.input_layer = nn.Linear(input_dim, hidden_dims[0])
    self.hidden_layers = nn.ModuleList()
    for i in range(len(hidden_dims)-1):
        hidden_layer = nn.Linear(hidden_dims[i], hidden_dims[i+1])
        self.hidden_layers.append(hidden_layer)
    self.output_layer = nn.Linear(hidden_dims[-1], output_dim)
```

### Action Selection Mechanisms

**1. Full Pass (Training):** Returns action, exploration flag, log probability, and entropy for policy gradient updates.

```mermaid
graph LR
    State["State Input"] --> Forward["forward(state)"]
    Forward --> Logits["Logits"]
    Logits --> Dist["Categorical(logits)"]
    Dist --> Sample["dist.sample()"]
    Dist --> LogProb["dist.log_prob(action)"]
    Dist --> Entropy["dist.entropy()"]
    Sample --> Action["Action"]
    LogProb --> LP["Log Probability"]
    Entropy --> Ent["Entropy"]
```

**2. Stochastic Selection (Evaluation):** Samples from the learned distribution.

**3. Greedy Selection (Testing):** Returns the action with maximum probability (`argmax`).

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391]()

---

## FCDP: Continuous Deterministic Policy Network

### Architecture Overview

`FCDP` (Fully Connected Deterministic Policy) outputs deterministic continuous actions. It uses tanh activation on the output layer and rescales the output to match the environment's action bounds.

```mermaid
graph LR
    subgraph "FCDP Network Flow with Rescaling"
        Input["State<br/>shape: (nS,)"]
        InputLayer["nn.Linear<br/>input_layer"]
        Act1["activation_fc"]
        
        Hidden["nn.Linear<br/>hidden_layers"]
        ActN["activation_fc"]
        
        OutputLayer["nn.Linear<br/>output_layer<br/>size: len(action_space)"]
        Tanh["out_activation_fc<br/>(F.tanh)"]
        Rescale["rescale_fn<br/>(nn_min, nn_max)<br/>→ (env_min, env_max)"]
        Action["Continuous Action<br/>shape: (nA,)"]
        
        Input --> InputLayer
        InputLayer --> Act1
        Act1 --> Hidden
        Hidden --> ActN
        ActN --> OutputLayer
        OutputLayer --> Tanh
        Tanh --> Rescale
        Rescale --> Action
    end
```

### Action Rescaling Mechanism

The network performs a critical rescaling step to map tanh outputs ([-1, 1]) to the environment's action bounds:

| Stage | Range | Computation |
|-------|-------|-------------|
| Pre-activation | (-∞, ∞) | Linear layer output |
| Post-tanh | [-1, 1] | `tanh(output)` |
| Rescaled | [env_min, env_max] | Linear interpolation |

**Rescaling Formula:**

```
rescale_fn = (x - nn_min) * (env_max - env_min) / (nn_max - nn_min) + env_min

where:
    nn_min = tanh(-∞) = -1
    nn_max = tanh(+∞) = +1
    env_min, env_max = environment action bounds
```

### Device Management

Both `FCDP` and `FCQV` include automatic GPU device selection:

```python
# From notebooks/chapter_12/chapter-12.ipynb:390-394, 326-330
device = "cpu"
if torch.cuda.is_available():
    device = "cuda:0"
self.device = torch.device(device)
self.to(self.device)
```

The action bounds are also transferred to the appropriate device:

```python
self.env_min = torch.tensor(self.env_min, device=self.device, dtype=torch.float32)
self.env_max = torch.tensor(self.env_max, device=self.device, dtype=torch.float32)
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:371-428]()

---

## FCQV: Critic Network Architecture

### Architecture Overview

`FCQV` (Fully Connected Q-Value) implements a critic network for continuous control. Unlike the policy networks, it takes both state and action as inputs and outputs a scalar Q-value estimate.

```mermaid
graph LR
    subgraph "FCQV Network Flow with Action Concatenation"
        State["State<br/>shape: (nS,)"]
        Action["Action<br/>shape: (nA,)"]
        
        InputLayer["nn.Linear<br/>input_layer<br/>size: nS → hidden[0]"]
        Act1["activation_fc"]
        
        Concat["torch.cat<br/>(state_features, action)"]
        
        Hidden1["nn.Linear<br/>hidden_layers[0]<br/>size: hidden[0]+nA → hidden[1]"]
        Act2["activation_fc"]
        
        HiddenN["nn.Linear<br/>hidden_layers[n-1]"]
        ActN["activation_fc"]
        
        OutputLayer["nn.Linear<br/>output_layer<br/>size: hidden[-1] → 1"]
        QValue["Q-Value<br/>shape: (1,)"]
        
        State --> InputLayer
        InputLayer --> Act1
        Act1 --> Concat
        Action --> Concat
        Concat --> Hidden1
        Hidden1 --> Act2
        Act2 --> HiddenN
        HiddenN --> ActN
        ActN --> OutputLayer
        OutputLayer --> QValue
    end
```

### Action Integration Strategy

The critic uses **late action concatenation**, where actions are concatenated after the first hidden layer rather than at the input:

```python
# From notebooks/chapter_12/chapter-12.ipynb:346-353
def forward(self, state, action):
    x, u = self._format(state, action)
    x = self.activation_fc(self.input_layer(x))  # Process state first
    for i, hidden_layer in enumerate(self.hidden_layers):
        if i == 0:
            x = torch.cat((x, u), dim=1)  # Concatenate action after first layer
        x = self.activation_fc(hidden_layer(x))
    return self.output_layer(x)
```

**Architectural Rationale:**

| Approach | Layer Sizes | Advantages |
|----------|-------------|------------|
| Early concat (input) | `[nS+nA, h1, h2, 1]` | Simpler structure |
| Late concat (after layer 1) | `[nS, h1] → [h1+nA, h2, 1]` | Better state feature extraction |

The late concatenation approach allows the network to first extract meaningful state features before combining them with action information.

### Experience Loading

`FCQV` includes a `load` method to prepare batched experiences for training:

```python
# From notebooks/chapter_12/chapter-12.ipynb:355-362
def load(self, experiences):
    states, actions, new_states, rewards, is_terminals = experiences
    states = torch.from_numpy(states).float().to(self.device)
    actions = torch.from_numpy(actions).float().to(self.device)
    new_states = torch.from_numpy(new_states).float().to(self.device)
    rewards = torch.from_numpy(rewards).float().to(self.device)
    is_terminals = torch.from_numpy(is_terminals).float().to(self.device)
    return states, actions, new_states, rewards, is_terminals
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:307-363]()

---

## Network Architecture Patterns

### Common Design Elements

All three network architectures share several design patterns:

```mermaid
graph TD
    subgraph "Shared Architecture Patterns"
        ModularLayers["Modular Layer Construction<br/>nn.ModuleList for hidden layers"]
        Format["_format Method<br/>Tensor conversion + device placement"]
        Activation["Configurable Activation<br/>activation_fc parameter"]
        Device["Automatic Device Selection<br/>CPU vs CUDA"]
    end
    
    subgraph "Network-Specific Features"
        FCDAP_Dist["FCDAP: Categorical Distribution"]
        FCDP_Rescale["FCDP: Action Rescaling"]
        FCQV_Concat["FCQV: Late Action Concatenation"]
    end
    
    ModularLayers --> FCDAP_Dist
    ModularLayers --> FCDP_Rescale
    ModularLayers --> FCQV_Concat
    
    Format --> Device
    Activation --> ModularLayers
```

### Hidden Layer Construction Pattern

All networks use a consistent pattern for constructing variable-depth architectures:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Input layer | `nn.Linear(input_dim, hidden_dims[0])` | First transformation |
| Hidden layers | `nn.ModuleList([nn.Linear(h[i], h[i+1]) for i in ...])` | Intermediate processing |
| Output layer | `nn.Linear(hidden_dims[-1], output_dim)` | Final projection |

### Tensor Formatting

Each network implements a `_format` method that handles:

1. **Type checking:** Converts numpy arrays to PyTorch tensors
2. **Device placement:** Moves tensors to CPU or GPU
3. **Batch dimension:** Adds batch dimension if needed (`unsqueeze(0)`)
4. **Data type:** Ensures `float32` precision

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:342-391](), [notebooks/chapter_12/chapter-12.ipynb:307-428]()

---

## Integration with Algorithms

### FCDAP Usage in Policy Gradient Methods

```mermaid
graph TB
    subgraph "REINFORCE/VPG/A3C/A2C Training Loop"
        State["Environment State"]
        Policy["FCDAP.full_pass(state)"]
        Action["action, is_exploratory, logpa, entropy"]
        Step["env.step(action)"]
        Reward["reward, next_state"]
        
        Collect["Collect Episode"]
        Optimize["Compute Returns<br/>Policy Gradient Loss<br/>= -(discounts * returns * logpas).mean()"]
        Update["policy_optimizer.step()"]
    end
    
    State --> Policy
    Policy --> Action
    Action --> Step
    Step --> Reward
    Reward --> Collect
    Collect --> Optimize
    Optimize --> Update
```

**Policy Gradient Loss Computation:**
```python
# From notebooks/chapter_11/chapter-11.ipynb:405-417
policy_loss = -(discounts * returns * self.logpas).mean()
self.policy_optimizer.zero_grad()
policy_loss.backward()
self.policy_optimizer.step()
```

### FCDP and FCQV Usage in DDPG

```mermaid
graph TB
    subgraph "DDPG Actor-Critic Update"
        States["Batch of States"]
        Actions["Batch of Actions"]
        
        subgraph "Critic Update"
            FCQV_Online["FCQV online_value_model"]
            FCQV_Target["FCQV target_value_model"]
            QValues["Q(s, a)"]
            TargetQ["Target Q-values"]
            ValueLoss["Value Loss<br/>= MSE(Q, Target)"]
        end
        
        subgraph "Actor Update"
            FCDP_Online["FCDP online_policy_model"]
            ArgmaxA["argmax_a = policy(states)"]
            MaxQ["max_Q = value(states, argmax_a)"]
            PolicyLoss["Policy Loss<br/>= -max_Q.mean()"]
        end
    end
    
    States --> FCQV_Online
    Actions --> FCQV_Online
    FCQV_Online --> QValues
    
    States --> FCQV_Target
    FCQV_Target --> TargetQ
    
    QValues --> ValueLoss
    TargetQ --> ValueLoss
    
    States --> FCDP_Online
    FCDP_Online --> ArgmaxA
    ArgmaxA --> FCQV_Online
    FCQV_Online --> MaxQ
    MaxQ --> PolicyLoss
```

**Critic Loss:**
```python
# From notebooks/chapter_12/chapter-12.ipynb:575-585
argmax_a_q_sp = self.target_policy_model(next_states)
max_a_q_sp = self.target_value_model(next_states, argmax_a_q_sp)
target_q_sa = rewards + self.gamma * max_a_q_sp * (1 - is_terminals)
q_sa = self.online_value_model(states, actions)
td_error = q_sa - target_q_sa.detach()
value_loss = td_error.pow(2).mul(0.5).mean()
```

**Actor Loss:**
```python
# From notebooks/chapter_12/chapter-12.ipynb:587-594
argmax_a_q_s = self.online_policy_model(states)
max_a_q_s = self.online_value_model(states, argmax_a_q_s)
policy_loss = -max_a_q_s.mean()
```

### Instantiation Examples

**FCDAP for CartPole:**
```python
# From notebooks/chapter_11/chapter-11.ipynb:680-681
policy_model_fn = lambda nS, nA: FCDAP(nS, nA, hidden_dims=(128,64))
policy_optimizer_fn = lambda net, lr: optim.Adam(net.parameters(), lr=lr)
policy_optimizer_lr = 0.0005
```

**FCDP and FCQV for Continuous Control:**
```python
# Usage pattern from chapter 12 training code
nS = env.observation_space.shape[0]
nA = env.action_space.shape[0]
action_bounds = env.action_space.low, env.action_space.high

online_policy_model = FCDP(nS, action_bounds, hidden_dims=(256, 256))
online_value_model = FCQV(nS, nA, hidden_dims=(256, 256))

target_policy_model = FCDP(nS, action_bounds, hidden_dims=(256, 256))
target_value_model = FCQV(nS, nA, hidden_dims=(256, 256))
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:399-609, 669-699](), [notebooks/chapter_12/chapter-12.ipynb:536-626, 627-789]()

---

# Page: Results and Data Management

# Results and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/results/ddqn/max_rt.npy](notebooks/results/ddqn/max_rt.npy)
- [notebooks/results/ddqn/max_sec.npy](notebooks/results/ddqn/max_sec.npy)
- [notebooks/results/per/max_rt.npy](notebooks/results/per/max_rt.npy)
- [notebooks/results/per/max_sec.npy](notebooks/results/per/max_sec.npy)
- [notebooks/results/per/mean_rt.npy](notebooks/results/per/mean_rt.npy)
- [notebooks/results/per/mean_sec.npy](notebooks/results/per/mean_sec.npy)
- [notebooks/results/per/min_rt.npy](notebooks/results/per/min_rt.npy)
- [notebooks/results/per/min_sec.npy](notebooks/results/per/min_sec.npy)

</details>



This document explains how the GDRL codebase stores, organizes, and manages experimental results from reinforcement learning training runs. It covers the directory structure for persisted data, metric naming conventions, the NumPy-based persistence format, and patterns for loading results for subsequent analysis and visualization.

For information about the training loops that generate these results, see [Training Loop Structure](#7.1). For details on visualization utilities that consume these results, see [Analysis and Visualization](#5.4).

---

## Overview

The GDRL system implements a two-phase workflow: a training phase that executes RL algorithms and persists performance metrics, followed by an analysis phase that loads these metrics for visualization and comparison. This separation enables iterative analysis without re-running computationally expensive training experiments. All results are stored as NumPy binary files (`.npy`) in a structured directory hierarchy under `notebooks/results/`.

**Sources**: [README.md:1-145](), Diagram 6 from high-level architecture

---

## 5.1 Results Directory Structure

The results directory follows a hierarchical organization where each subdirectory corresponds to a specific deep RL algorithm. The structure enables systematic comparison of different algorithms on the same tasks.

### Directory Layout

```mermaid
graph TD
    Results["notebooks/results/"]
    
    Results --> DQN["dqn/"]
    Results --> DDQN["ddqn/"]
    Results --> PER["per/"]
    Results --> DDPG["ddpg/"]
    Results --> Dueling["dueling_ddqn/"]
    
    DQN --> DQN_max_rt["max_rt.npy"]
    DQN --> DQN_mean_rt["mean_rt.npy"]
    DQN --> DQN_min_rt["min_rt.npy"]
    DQN --> DQN_max_sec["max_sec.npy"]
    DQN --> DQN_mean_sec["mean_sec.npy"]
    DQN --> DQN_min_sec["min_sec.npy"]
    
    DDQN --> DDQN_max_rt["max_rt.npy"]
    DDQN --> DDQN_mean_rt["mean_rt.npy"]
    DDQN --> DDQN_min_rt["min_rt.npy"]
    DDQN --> DDQN_max_sec["max_sec.npy"]
    DDQN --> DDQN_mean_sec["mean_sec.npy"]
    DDQN --> DDQN_min_sec["min_sec.npy"]
    
    PER --> PER_max_rt["max_rt.npy"]
    PER --> PER_mean_rt["mean_rt.npy"]
    PER --> PER_min_rt["min_rt.npy"]
    PER --> PER_max_sec["max_sec.npy"]
    PER --> PER_mean_sec["mean_sec.npy"]
    PER --> PER_min_sec["min_sec.npy"]
    
    DDPG --> DDPG_files["*.npy files"]
    Dueling --> Dueling_files["*.npy files"]
```

**Directory Organization by Algorithm**

| Algorithm Directory | Purpose | Chapters |
|-------------------|---------|----------|
| `results/dqn/` | Deep Q-Network baseline results | Chapter 9 |
| `results/ddqn/` | Double DQN results | Chapter 9 |
| `results/per/` | Prioritized Experience Replay results | Chapter 10 |
| `results/dueling_ddqn/` | Dueling DQN architecture results | Chapter 10 |
| `results/ddpg/` | Deep Deterministic Policy Gradient results | Chapter 12 |

Each algorithm directory contains a standardized set of `.npy` files storing aggregated statistics across training episodes. This structure facilitates cross-algorithm performance comparisons by maintaining consistent file naming across all directories.

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/max_rt.npy:1-6](), [notebooks/results/ddqn/max_sec.npy:1-6](), [README.md:113-144]()

---

## 5.2 Performance Metrics

The codebase tracks multiple performance metrics during training and computes statistical aggregations (maximum, minimum, mean) for each metric type. The file naming convention uses a two-part pattern: `{statistic}_{metric}.npy`.

### Metric Naming Convention

```mermaid
graph LR
    FileFormat["File Pattern: {statistic}_{metric}.npy"]
    
    FileFormat --> Statistics["Statistics"]
    FileFormat --> Metrics["Metrics"]
    
    Statistics --> max["max"]
    Statistics --> mean["mean"]
    Statistics --> min["min"]
    
    Metrics --> rt["rt (return/reward total)"]
    Metrics --> sec["sec (seconds/duration)"]
    Metrics --> r["r (reward per step)"]
    Metrics --> s["s (state count)"]
    Metrics --> t["t (time steps)"]
```

**Metric Definitions**

| Metric Code | Full Name | Description | Typical Use |
|------------|-----------|-------------|-------------|
| `rt` | Return/Reward Total | Cumulative reward over full episode | Primary performance indicator |
| `sec` | Seconds/Duration | Episode wall-clock time in seconds | Training efficiency measurement |
| `r` | Reward | Per-step reward values | Step-level reward analysis |
| `s` | State | State-related metrics | State space coverage |
| `t` | Time/Steps | Number of timesteps per episode | Episode length tracking |

**Statistical Aggregations**

| Statistic | Computation | Purpose |
|-----------|------------|---------|
| `max` | Maximum value across episodes | Best-case performance |
| `mean` | Average value across episodes | Expected performance |
| `min` | Minimum value across episodes | Worst-case performance |

### Example File Interpretation

- `max_rt.npy`: Maximum return (total reward) achieved in any episode
- `mean_sec.npy`: Average episode duration in seconds
- `min_rt.npy`: Minimum return achieved in any episode

The arrays stored in these files typically have shape `(n_episodes,)` where `n_episodes` is the total number of training episodes (commonly 10,000 based on the file structure).

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/mean_sec.npy:1-6](), [notebooks/results/per/min_rt.npy:1-6]()

---

## 5.3 Data Persistence with NumPy

All metrics are persisted using NumPy's binary `.npy` format via `numpy.save()` and loaded with `numpy.load()`. This format provides efficient storage and fast loading for numerical arrays.

### Data Flow from Training to Persistence

```mermaid
graph TB
    TrainingLoop["Training Loop<br/>(Episode Iteration)"]
    
    TrainingLoop --> MetricCollection["Metric Collection<br/>Per Episode"]
    
    MetricCollection --> Rewards["episode_rewards[]"]
    MetricCollection --> Durations["episode_durations[]"]
    MetricCollection --> Returns["episode_returns[]"]
    
    Rewards --> Aggregation["Statistical Aggregation"]
    Durations --> Aggregation
    Returns --> Aggregation
    
    Aggregation --> MaxCalc["max(values)"]
    Aggregation --> MeanCalc["mean(values)"]
    Aggregation --> MinCalc["min(values)"]
    
    MaxCalc --> SaveMax["numpy.save()<br/>max_*.npy"]
    MeanCalc --> SaveMean["numpy.save()<br/>mean_*.npy"]
    MinCalc --> SaveMin["numpy.save()<br/>min_*.npy"]
    
    SaveMax --> ResultsDir["results/{algorithm}/"]
    SaveMean --> ResultsDir
    SaveMin --> ResultsDir
```

### File Format Specification

Each `.npy` file contains a NumPy array with the following characteristics:

**Array Properties**

| Property | Value | Notes |
|----------|-------|-------|
| Format | NumPy binary (`.npy`) | Created by `numpy.save()` |
| Data type | `float64` (`<f8`) | Double precision floating point |
| Shape | `(10000,)` | One value per training episode |
| Fortran order | False | C-contiguous array layout |
| Byte order | Little-endian (`<`) | Standard for x86 architecture |

### Typical Persistence Pattern

Training notebooks follow this pattern for saving results:

```python
# During training: collect metrics
episode_returns = []
episode_durations = []

for episode in range(n_episodes):
    # ... training logic ...
    episode_returns.append(total_reward)
    episode_durations.append(episode_time)

# After training: compute and save statistics
import numpy as np

results_dir = f'results/{algorithm_name}/'
np.save(f'{results_dir}max_rt.npy', np.array([max(episode_returns[:i+1]) 
                                                for i in range(len(episode_returns))]))
np.save(f'{results_dir}mean_rt.npy', np.array([np.mean(episode_returns[:i+1]) 
                                                 for i in range(len(episode_returns))]))
np.save(f'{results_dir}min_rt.npy', np.array([min(episode_returns[:i+1]) 
                                                for i in range(len(episode_returns))]))
```

Note: The arrays often store running statistics, where each index `i` contains the statistic computed over all episodes from 0 to `i`, enabling progressive learning curve visualization.

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/max_sec.npy:1-6](), Diagram 6 from high-level architecture

---

## 5.4 Analysis and Visualization

Analysis notebooks load the persisted `.npy` files to generate performance plots, compare algorithms, and evaluate training progress. This separation of concerns allows researchers to experiment with visualization techniques without re-executing expensive training runs.

### Analysis Workflow

```mermaid
graph TB
    subgraph "Analysis Phase"
        AnalysisNB["Analysis Notebook"]
        
        AnalysisNB --> LoadResults["numpy.load()"]
        
        LoadResults --> DQN_data["DQN Results<br/>max_rt, mean_rt, etc."]
        LoadResults --> DDQN_data["DDQN Results<br/>max_rt, mean_rt, etc."]
        LoadResults --> PER_data["PER Results<br/>max_rt, mean_rt, etc."]
        
        DQN_data --> Compare["Algorithm Comparison"]
        DDQN_data --> Compare
        PER_data --> Compare
        
        Compare --> Matplotlib["matplotlib/seaborn<br/>Plotting"]
        
        Matplotlib --> LearningCurves["Learning Curves"]
        Matplotlib --> Performance["Performance Comparison"]
        Matplotlib --> Efficiency["Training Efficiency"]
    end
    
    subgraph "Persisted Data"
        ResultFiles["results/{algorithm}/"]
        ResultFiles --> MaxRT["max_rt.npy"]
        ResultFiles --> MeanRT["mean_rt.npy"]
        ResultFiles --> MeanSec["mean_sec.npy"]
    end
    
    ResultFiles --> LoadResults
```

### Common Loading Patterns

**Loading Single Algorithm Results**

```python
import numpy as np

# Load all metrics for one algorithm
algorithm = 'ddqn'
results_path = f'results/{algorithm}/'

max_returns = np.load(f'{results_path}max_rt.npy')
mean_returns = np.load(f'{results_path}mean_rt.npy')
min_returns = np.load(f'{results_path}min_rt.npy')

max_durations = np.load(f'{results_path}max_sec.npy')
mean_durations = np.load(f'{results_path}mean_sec.npy')
```

**Cross-Algorithm Comparison**

```python
import numpy as np
import matplotlib.pyplot as plt

algorithms = ['dqn', 'ddqn', 'per']
results = {}

for algo in algorithms:
    results[algo] = {
        'returns': np.load(f'results/{algo}/mean_rt.npy'),
        'durations': np.load(f'results/{algo}/mean_sec.npy')
    }

# Plot learning curves
for algo in algorithms:
    plt.plot(results[algo]['returns'], label=algo.upper())
plt.xlabel('Episode')
plt.ylabel('Mean Return')
plt.legend()
plt.show()
```

### Typical Visualizations

| Visualization Type | Data Sources | Purpose |
|-------------------|--------------|---------|
| Learning Curves | `mean_rt.npy` across episodes | Track learning progress |
| Performance Bands | `max_rt.npy`, `min_rt.npy`, `mean_rt.npy` | Show performance variance |
| Training Efficiency | `mean_sec.npy` | Compare computational cost |
| Convergence Analysis | `max_rt.npy` plateau detection | Identify optimal stopping point |
| Algorithm Comparison | Multiple `mean_rt.npy` files | Benchmark different methods |

### Integration with Model Checkpoints

While metric files track performance over time, model checkpoints (saved separately, typically in `checkpoint_dir/`) can be loaded to demonstrate trained agent behavior at specific episodes. Analysis workflows often combine loading metrics for plotting with loading checkpoints for qualitative evaluation:

```python
# Load metrics for quantitative analysis
max_performance_episode = np.argmax(np.load('results/ddqn/max_rt.npy'))

# Load corresponding checkpoint for demonstration (separate system)
checkpoint_path = f'checkpoint_dir/model.{max_performance_episode}.tar'
# ... load and evaluate checkpoint ...
```

For details on checkpoint management and agent demonstration, see [Model Checkpointing and Evaluation](#7.2).

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/mean_rt.npy:1-6](), [notebooks/results/per/mean_sec.npy:1-6](), Diagram 6 from high-level architecture

---

## Data File Characteristics

### File Size and Memory Considerations

Each `.npy` file storing 10,000 float64 values occupies approximately 80KB (10,000 × 8 bytes). A complete results directory for one algorithm with 6 metric files totals approximately 480KB, making the persistence system lightweight and suitable for version control systems.

### Array Shape Consistency

All metric arrays maintain consistent shape `(10000,)` across algorithms, which:
- Simplifies cross-algorithm comparison (no shape matching required)
- Enables direct array operations (e.g., `ddqn_returns - dqn_returns`)
- Facilitates batch processing across multiple algorithms

### Data Integrity

The NumPy binary format includes a header specifying data type, shape, and byte order, providing automatic validation when loading files. Attempting to load a corrupted file raises a `ValueError`, preventing silent data corruption.

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/max_sec.npy:1-6](), [notebooks/results/ddqn/max_sec.npy:1-6]()

---

# Page: Results Directory Structure

# Results Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/results/ddqn/max_rt.npy](notebooks/results/ddqn/max_rt.npy)
- [notebooks/results/ddqn/max_sec.npy](notebooks/results/ddqn/max_sec.npy)
- [notebooks/results/ddqn/mean_rt.npy](notebooks/results/ddqn/mean_rt.npy)
- [notebooks/results/per/max_rt.npy](notebooks/results/per/max_rt.npy)
- [notebooks/results/per/max_sec.npy](notebooks/results/per/max_sec.npy)
- [notebooks/results/per/mean_rt.npy](notebooks/results/per/mean_rt.npy)
- [notebooks/results/per/mean_sec.npy](notebooks/results/per/mean_sec.npy)
- [notebooks/results/per/min_rt.npy](notebooks/results/per/min_rt.npy)
- [notebooks/results/per/min_sec.npy](notebooks/results/per/min_sec.npy)

</details>



## Purpose and Scope

This document describes the organization of experimental results within the `notebooks/results/` directory. It covers the directory hierarchy by algorithm, file naming conventions, and the structural patterns used to store training metrics. For detailed information about the specific performance metrics tracked, see [Performance Metrics](#5.2). For implementation details of how NumPy is used to persist data, see [Data Persistence with NumPy](#5.3).

---

## Directory Hierarchy

The results directory follows a flat, algorithm-based organization scheme where each subdirectory corresponds to a specific deep reinforcement learning algorithm implemented in the repository.

```
notebooks/results/
├── dqn/
├── ddqn/
├── dueling_ddqn/
├── per/
└── ddpg/
```

Each algorithm subdirectory contains multiple `.npy` files storing numerical arrays of performance metrics collected during training runs.

**Sources:** Diagram 1 and Diagram 6 from high-level architecture

---

## Algorithm-Specific Subdirectories

The repository organizes results by algorithm to facilitate comparative analysis across different approaches. The following subdirectories are present:

| Directory | Algorithm | Chapter Reference |
|-----------|-----------|-------------------|
| `dqn/` | Deep Q-Network | Chapter 9 |
| `ddqn/` | Double DQN | Chapter 9 |
| `dueling_ddqn/` | Dueling DQN | Chapter 10 |
| `per/` | Prioritized Experience Replay | Chapter 10 |
| `ddpg/` | Deep Deterministic Policy Gradient | Chapter 12 |

Each subdirectory maintains an identical file naming scheme, enabling direct comparison of metrics across algorithms.

**Sources:** [notebooks/results/ddqn/max_sec.npy](), [notebooks/results/per/max_rt.npy](), Diagram 6 from high-level architecture

---

## File Naming Convention

### Metric File Pattern

Files follow the pattern `{statistic}_{metric}.npy` where:

- **{statistic}**: The aggregation function applied to the metric
  - `max` - Maximum value observed
  - `min` - Minimum value observed  
  - `mean` - Mean (average) value
  
- **{metric}**: The performance measure being tracked
  - `rt` - Returns (cumulative rewards)
  - `sec` - Seconds (episode duration)
  - `r` - Rewards (individual step rewards)
  - `s` - States
  - `t` - Time steps

### Common File Examples

```
max_rt.npy      # Maximum returns across episodes
mean_rt.npy     # Mean returns across episodes
min_rt.npy      # Minimum returns across episodes
max_sec.npy     # Maximum episode duration
mean_sec.npy    # Mean episode duration
min_sec.npy     # Minimum episode duration
```

**Diagram: File Naming Structure**

```mermaid
graph LR
    File["File Name"] --> Pattern["{statistic}_{metric}.npy"]
    Pattern --> Stat["Statistic"]
    Pattern --> Met["Metric"]
    
    Stat --> Max["max"]
    Stat --> Min["min"]
    Stat --> Mean["mean"]
    
    Met --> RT["rt (returns)"]
    Met --> Sec["sec (seconds)"]
    Met --> R["r (rewards)"]
    Met --> S["s (states)"]
    Met --> T["t (timesteps)"]
    
    Max --> Ex1["max_rt.npy"]
    Mean --> Ex2["mean_sec.npy"]
    Min --> Ex3["min_r.npy"]
```

**Sources:** [notebooks/results/ddqn/max_rt.npy](), [notebooks/results/ddqn/mean_rt.npy](), [notebooks/results/per/mean_sec.npy]()

---

## File Structure and Format

All metric files are stored in NumPy's binary `.npy` format. Each file contains a 1-dimensional float64 array with shape `(10000,)`, representing 10,000 data points collected during training.

### Array Characteristics

```python
# Example file header from max_rt.npy
{
    'descr': '<f8',           # Little-endian float64
    'fortran_order': False,   # C-contiguous
    'shape': (10000,)         # 10,000 elements
}
```

Each index in the array corresponds to a training episode or evaluation checkpoint, allowing time-series analysis of learning progress.

**Sources:** [notebooks/results/ddqn/max_rt.npy:1-2](), [notebooks/results/per/max_rt.npy:1-2]()

---

## Directory Structure Diagram

**Diagram: Complete Results Directory Organization**

```mermaid
graph TB
    Root["notebooks/results/"]
    
    Root --> DQN["dqn/"]
    Root --> DDQN["ddqn/"]
    Root --> Dueling["dueling_ddqn/"]
    Root --> PER["per/"]
    Root --> DDPG["ddpg/"]
    
    DDQN --> DDQN_max_rt["max_rt.npy"]
    DDQN --> DDQN_mean_rt["mean_rt.npy"]
    DDQN --> DDQN_min_rt["min_rt.npy"]
    DDQN --> DDQN_max_sec["max_sec.npy"]
    DDQN --> DDQN_mean_sec["mean_sec.npy"]
    DDQN --> DDQN_min_sec["min_sec.npy"]
    
    PER --> PER_max_rt["max_rt.npy"]
    PER --> PER_mean_rt["mean_rt.npy"]
    PER --> PER_min_rt["min_rt.npy"]
    PER --> PER_max_sec["max_sec.npy"]
    PER --> PER_mean_sec["mean_sec.npy"]
    PER --> PER_min_sec["min_sec.npy"]
    
    DQN --> DQN_files["max_rt.npy, mean_rt.npy, ..."]
    Dueling --> Dueling_files["max_rt.npy, mean_rt.npy, ..."]
    DDPG --> DDPG_files["max_rt.npy, mean_rt.npy, ..."]
```

**Sources:** [notebooks/results/ddqn/](), [notebooks/results/per/](), Diagram 1 and Diagram 6 from high-level architecture

---

## Integration with Training Pipeline

The results directory structure is populated during the training phase as metrics are computed and aggregated. The following diagram illustrates how training code interacts with the results storage.

**Diagram: Training to Storage Flow**

```mermaid
graph LR
    Training["Training Loop<br/>(Chapter Notebooks)"]
    Metrics["Metric Tracking<br/>(rewards, durations)"]
    Aggregation["Statistical<br/>Aggregation"]
    
    Training --> Metrics
    Metrics --> Aggregation
    
    Aggregation --> Max["max values"]
    Aggregation --> Min["min values"]
    Aggregation --> Mean["mean values"]
    
    Max --> Save1["numpy.save()<br/>max_rt.npy"]
    Min --> Save2["numpy.save()<br/>min_sec.npy"]
    Mean --> Save3["numpy.save()<br/>mean_rt.npy"]
    
    Save1 --> Storage["results/{algorithm}/"]
    Save2 --> Storage
    Save3 --> Storage
    
    Storage --> Analysis["Analysis Phase<br/>(numpy.load)"]
```

**Sources:** Diagram 6 from high-level architecture (Data Flow from Training to Analysis)

---

## File Access Patterns

### Saving Results During Training

During training, notebooks save aggregated statistics using `numpy.save()`:

```python
# Typical save pattern
import numpy as np

results_dir = 'results/ddqn/'
np.save(f'{results_dir}max_rt.npy', max_returns_array)
np.save(f'{results_dir}mean_rt.npy', mean_returns_array)
```

### Loading Results for Analysis

Analysis notebooks load stored metrics for visualization and comparison:

```python
# Typical load pattern
max_returns = np.load('results/ddqn/max_rt.npy')
mean_returns = np.load('results/ddqn/mean_rt.npy')
```

**Sources:** Diagram 6 from high-level architecture (Persistence Layer and Analysis & Visualization)

---

## Cross-Algorithm Comparison Structure

The consistent directory and file naming structure enables straightforward comparative analysis:

```python
# Loading same metric across algorithms
ddqn_returns = np.load('results/ddqn/mean_rt.npy')
per_returns = np.load('results/per/mean_rt.npy')
dueling_returns = np.load('results/dueling_ddqn/mean_rt.npy')
```

This organization supports the educational goals of the repository by allowing students to easily compare performance across different algorithmic approaches covered in separate chapters.

**Sources:** Diagram 1 and Diagram 6 from high-level architecture

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/results/ddqn/max_rt.npy](notebooks/results/ddqn/max_rt.npy)
- [notebooks/results/ddqn/max_sec.npy](notebooks/results/ddqn/max_sec.npy)
- [notebooks/results/per/max_rt.npy](notebooks/results/per/max_rt.npy)
- [notebooks/results/per/max_sec.npy](notebooks/results/per/max_sec.npy)
- [notebooks/results/per/mean_rt.npy](notebooks/results/per/mean_rt.npy)
- [notebooks/results/per/mean_sec.npy](notebooks/results/per/mean_sec.npy)
- [notebooks/results/per/min_rt.npy](notebooks/results/per/min_rt.npy)
- [notebooks/results/per/min_sec.npy](notebooks/results/per/min_sec.npy)

</details>



This page documents the performance metrics tracked during reinforcement learning agent training, their naming conventions, statistical aggregations, and data formats. These metrics enable quantitative evaluation and comparison of different algorithms across training runs.

For information about the directory structure organizing these metrics, see [Results Directory Structure](#5.1). For details on how these metrics are persisted as `.npy` files, see [Data Persistence with NumPy](#5.3). For loading and visualizing metrics, see [Analysis and Visualization](#5.4).

---

## Overview

During training, RL agents generate various performance metrics at each episode or evaluation checkpoint. These raw metrics are aggregated into statistical summaries (maximum, minimum, mean) and persisted as NumPy arrays in algorithm-specific subdirectories under `notebooks/results/`. Each metric file contains a time series of values across the training process, enabling learning curve analysis and algorithm comparison.

**Sources:** Diagram 6 in system overview, [notebooks/results/ddqn/](), [notebooks/results/per/]()

---

## Metric Types

The system tracks five primary metric types, each capturing different aspects of agent performance:

| Metric Suffix | Full Name | Description | Unit |
|---------------|-----------|-------------|------|
| `rt` | Return | Cumulative discounted reward over an episode | Scalar reward sum |
| `sec` | Seconds | Wall-clock time duration of episode execution | Seconds |
| `r` | Reward | Individual step rewards or episode reward | Scalar reward |
| `s` | States | Number of states visited or episode length | Count |
| `t` | Timesteps | Training timesteps or environment steps | Count |

### Return (rt)

The cumulative return represents the total reward accumulated during an episode, potentially with discounting applied. This is the primary metric for evaluating agent performance in achieving task objectives.

### Seconds (sec)

Episode duration in wall-clock time, capturing computational efficiency. Longer episodes may indicate either better performance (agent survives longer) or computational bottlenecks.

### Reward (r)

Instantaneous or episode-aggregated rewards. Differs from return in that it may not include discounting or may represent different aggregation strategies.

### States (s)

Episode length measured in states visited or steps taken. For episodic tasks, longer episodes often correlate with better performance.

### Timesteps (t)

Global training timesteps, used to track when specific performance milestones were achieved during the training process.

**Sources:** Diagram 6 "Data Flow from Training to Analysis", [notebooks/results/ddqn/max_rt.npy:1-2](), [notebooks/results/ddqn/max_sec.npy:1-2]()

---

## Statistical Aggregations

```mermaid
graph TD
    RawMetrics["Raw Episode Metrics<br/>(rewards, durations, steps)"]
    
    RawMetrics --> MaxCalc["Maximum Calculation"]
    RawMetrics --> MinCalc["Minimum Calculation"]
    RawMetrics --> MeanCalc["Mean Calculation"]
    
    MaxCalc --> MaxFiles["max_*.npy files<br/>(peak performance)"]
    MinCalc --> MinFiles["min_*.npy files<br/>(worst performance)"]
    MeanCalc --> MeanFiles["mean_*.npy files<br/>(average performance)"]
    
    MaxFiles --> Analysis["Performance Analysis"]
    MinFiles --> Analysis
    MeanFiles --> Analysis
```

**Diagram: Statistical Aggregation Pipeline**

Each raw metric is aggregated into three statistical measures over a sliding window or cumulative training period:

### Maximum (max)

Peak performance achieved up to each training checkpoint. Files prefixed with `max_` contain the best values observed. This metric indicates the agent's potential when performing optimally.

### Minimum (min)

Worst performance observed up to each checkpoint. Files prefixed with `min_` track performance floor, useful for identifying instability or catastrophic forgetting.

### Mean (mean)

Average performance across episodes or evaluation runs. Files prefixed with `mean_` provide a robust estimate of typical agent behavior, less susceptible to outliers than maximum values.

**Sources:** Diagram 6 "Data Flow from Training to Analysis", [notebooks/results/per/min_sec.npy:1-2](), [notebooks/results/per/mean_sec.npy:1-2](), [notebooks/results/per/mean_rt.npy:1-2]()

---

## File Naming Convention

```mermaid
graph LR
    Pattern["{statistic}_{metric}.npy"]
    
    Pattern --> Statistic["Statistic Component<br/>max | min | mean"]
    Pattern --> Metric["Metric Component<br/>rt | sec | r | s | t"]
    
    Statistic --> Examples1["max_rt.npy<br/>min_sec.npy<br/>mean_r.npy"]
    Metric --> Examples1
    
    Examples1 --> Location["notebooks/results/{algorithm}/"]
    
    Location --> DDQN["ddqn/<br/>max_rt.npy, max_sec.npy, ..."]
    Location --> PER["per/<br/>max_rt.npy, min_sec.npy, ..."]
    Location --> DDPG["ddpg/<br/>mean_rt.npy, ..."]
```

**Diagram: File Naming Convention and Directory Structure**

Metric files follow the pattern: `{statistic}_{metric}.npy`

- **Statistic**: `max`, `min`, or `mean`
- **Metric**: `rt`, `sec`, `r`, `s`, or `t`
- **Extension**: `.npy` (NumPy binary format)

### Common File Names

| File Name | Contains |
|-----------|----------|
| `max_rt.npy` | Maximum returns per checkpoint |
| `max_sec.npy` | Maximum episode durations |
| `mean_rt.npy` | Mean returns per checkpoint |
| `mean_sec.npy` | Mean episode durations |
| `min_sec.npy` | Minimum episode durations |
| `min_r.npy` | Minimum rewards observed |

**Sources:** [notebooks/results/ddqn/max_rt.npy](), [notebooks/results/ddqn/max_sec.npy](), [notebooks/results/per/max_rt.npy](), [notebooks/results/per/min_sec.npy](), [notebooks/results/per/mean_sec.npy](), [notebooks/results/per/mean_rt.npy]()

---

## Data Format and Structure

All metric files use the NumPy `.npy` binary format with consistent structural characteristics:

### Array Properties

```python
# Example from max_rt.npy header
{
  'descr': '<f8',           # 64-bit float (double precision)
  'fortran_order': False,   # C-contiguous memory layout
  'shape': (10000,)         # 1D array with 10000 checkpoints
}
```

### Key Characteristics

- **Data Type**: `float64` (8-byte double precision floating point)
- **Shape**: `(n_checkpoints,)` - 1D array where each element corresponds to a training checkpoint
- **Typical Length**: 10,000 checkpoints for full training runs
- **Byte Order**: Little-endian (`<`)
- **Memory Layout**: Row-major (C-style)

### Data Representation

Each array index represents a temporal checkpoint during training:

```
Index 0:     Initial performance (episode 0 or checkpoint 0)
Index 100:   Performance after 100 checkpoints
Index 9999:  Final performance after complete training
```

Values are cumulative statistics computed over the training history up to each checkpoint, enabling learning curve visualization.

**Sources:** [notebooks/results/ddqn/max_rt.npy:1](), [notebooks/results/ddqn/max_sec.npy:1](), [notebooks/results/per/max_rt.npy:1]()

---

## Metric Collection in Training Loop

```mermaid
graph TD
    Episode["Episode Execution<br/>agent.interaction_step()"]
    
    Episode --> Tracking["Metric Tracking<br/>rewards[], durations[]"]
    
    Tracking --> EpisodeEnd["Episode Completion"]
    
    EpisodeEnd --> CalcStats["Calculate Statistics<br/>max(), min(), mean()"]
    
    CalcStats --> AppendMax["Append to max_rt array"]
    CalcStats --> AppendMin["Append to min_sec array"]
    CalcStats --> AppendMean["Append to mean_rt array"]
    
    AppendMax --> CheckSave["Checkpoint Interval?"]
    AppendMin --> CheckSave
    AppendMean --> CheckSave
    
    CheckSave -->|Yes| SaveNPY["numpy.save()<br/>to results/{algorithm}/"]
    CheckSave -->|No| Episode
    
    SaveNPY --> Episode
```

**Diagram: Metric Collection and Persistence Flow**

### Collection Process

1. **Episode Execution**: Agent interacts with environment, generating rewards and timestamps
2. **Accumulation**: Raw values accumulated in episode-level lists or accumulators
3. **Aggregation**: At episode completion, compute statistical summaries (max, min, mean) over recent history
4. **Append**: Add computed statistics to in-memory arrays
5. **Persistence**: Periodically save arrays to `.npy` files at checkpoint intervals

### Code Integration Points

The training loop typically follows this pattern:

- **Interaction**: Agent-environment steps tracked per episode
- **Episode Metrics**: Total return, duration computed at episode end
- **Rolling Statistics**: Update max/min/mean over sliding window or full history
- **Checkpointing**: Save accumulated metrics to disk at regular intervals

**Sources:** Diagram 3 "System Component Interaction Flow", Diagram 6 "Data Flow from Training to Analysis"

---

## Metrics by Algorithm

Different algorithms may track different subsets of metrics based on their evaluation needs:

| Algorithm | Available Metrics | Primary Files |
|-----------|-------------------|---------------|
| DQN | Returns, durations | `max_rt.npy`, `max_sec.npy` |
| DDQN | Returns, durations | `max_rt.npy`, `mean_sec.npy` |
| PER | Returns, durations, rewards | `max_rt.npy`, `min_sec.npy`, `mean_rt.npy` |
| DDPG | Returns, timesteps | `max_rt.npy`, `mean_t.npy` |
| Dueling DQN | Returns, durations | `max_rt.npy`, `max_sec.npy` |

### Algorithm-Specific Directories

```
notebooks/results/
├── dqn/
│   ├── max_rt.npy
│   ├── max_sec.npy
│   └── mean_rt.npy
├── ddqn/
│   ├── max_rt.npy
│   ├── max_sec.npy
│   └── mean_sec.npy
├── per/
│   ├── max_rt.npy
│   ├── min_sec.npy
│   ├── mean_sec.npy
│   └── mean_rt.npy
├── ddpg/
│   └── max_rt.npy
└── dueling_ddqn/
    ├── max_rt.npy
    └── max_sec.npy
```

**Sources:** [notebooks/results/ddqn/](), [notebooks/results/per/](), Diagram 1 "Overall System Architecture"

---

## Metric Semantics and Interpretation

### Return vs Reward

- **Return (`rt`)**: Cumulative sum of rewards over an episode, often with discount factor applied. This is the canonical metric for policy evaluation in RL.
- **Reward (`r`)**: Immediate or per-step rewards. May represent undiscounted sums or different aggregation strategies.

### Duration Metrics

Episode duration (`sec`) serves dual purposes:
1. **Performance Indicator**: In survival tasks, longer episodes indicate better performance
2. **Efficiency Metric**: In fixed-length tasks, longer durations may indicate computational inefficiency

### Checkpoint-Level vs Episode-Level

Metrics are computed at two granularities:
- **Episode-level**: Raw metrics from individual episode completions
- **Checkpoint-level**: Aggregated statistics saved to `.npy` files at periodic intervals

The checkpoint interval determines array length (e.g., 10,000 checkpoints over training).

**Sources:** Diagram 6 "Data Flow from Training to Analysis", [notebooks/results/ddqn/max_rt.npy:2-6](), [notebooks/results/per/mean_rt.npy:2]()

---

## Usage Patterns

### Loading Metrics for Analysis

```python
import numpy as np

# Load maximum returns for DDQN
max_returns = np.load('notebooks/results/ddqn/max_rt.npy')

# Load mean durations for PER
mean_durations = np.load('notebooks/results/per/mean_sec.npy')
```

### Comparing Algorithms

```python
# Compare peak performance across algorithms
dqn_max = np.load('notebooks/results/dqn/max_rt.npy')
ddqn_max = np.load('notebooks/results/ddqn/max_rt.npy')
per_max = np.load('notebooks/results/per/max_rt.npy')

# Final checkpoint performance
print(f"DQN: {dqn_max[-1]}")
print(f"DDQN: {ddqn_max[-1]}")
print(f"PER: {per_max[-1]}")
```

### Learning Curve Generation

Arrays enable direct plotting of training progress:

```python
import matplotlib.pyplot as plt

returns = np.load('notebooks/results/ddqn/max_rt.npy')
plt.plot(returns)
plt.xlabel('Checkpoint')
plt.ylabel('Maximum Return')
plt.title('DDQN Learning Curve')
```

**Sources:** Diagram 6 "Data Flow from Training to Analysis", [notebooks/results/ddqn/max_rt.npy](), [notebooks/results/per/max_rt.npy]()

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **File Format** | NumPy `.npy` binary |
| **Data Type** | `float64` (8-byte double precision) |
| **Array Shape** | `(n_checkpoints,)` typically `(10000,)` |
| **Naming Pattern** | `{statistic}_{metric}.npy` |
| **Statistics** | `max`, `min`, `mean` |
| **Metrics** | `rt` (return), `sec` (duration), `r` (reward), `s` (states), `t` (timesteps) |
| **Location** | `notebooks/results/{algorithm}/` |
| **Primary Use** | Learning curves, algorithm comparison, performance analysis |

**Sources:** All files in [notebooks/results/]() subdirectories

---

# Page: Data Persistence with NumPy

# Data Persistence with NumPy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/results/ddqn/max_rt.npy](notebooks/results/ddqn/max_rt.npy)
- [notebooks/results/ddqn/max_sec.npy](notebooks/results/ddqn/max_sec.npy)
- [notebooks/results/ddqn/mean_rt.npy](notebooks/results/ddqn/mean_rt.npy)
- [notebooks/results/per/max_rt.npy](notebooks/results/per/max_rt.npy)
- [notebooks/results/per/max_sec.npy](notebooks/results/per/max_sec.npy)
- [notebooks/results/per/mean_rt.npy](notebooks/results/per/mean_rt.npy)
- [notebooks/results/per/mean_sec.npy](notebooks/results/per/mean_sec.npy)
- [notebooks/results/per/min_rt.npy](notebooks/results/per/min_rt.npy)
- [notebooks/results/per/min_sec.npy](notebooks/results/per/min_sec.npy)

</details>



This document explains how NumPy's binary `.npy` file format is used to persist experimental results in the gdrl codebase. It covers the mechanisms for saving training metrics to disk, the structure of persisted data, and patterns for loading results in analysis workflows. For information about the organization and naming conventions of results directories, see [Results Directory Structure](#5.1). For details on the metrics themselves, see [Performance Metrics](#5.2). For loading and visualizing persisted data, see [Analysis and Visualization](#5.4).

## Purpose of NumPy Persistence

The gdrl repository uses NumPy's native `.npy` format to persist training metrics after running reinforcement learning experiments. This binary format provides efficient storage and loading of numerical arrays, enabling separation of expensive training runs from lightweight analysis phases. The persistence layer allows users to:

1. Train algorithms once and analyze results multiple times
2. Compare performance across different algorithms
3. Resume analysis after closing notebooks
4. Share experimental results without re-running training

**Sources:** High-level diagram "Data Flow from Training to Analysis"

## NumPy File Format

`.npy` files store NumPy arrays in a binary format with a small header containing metadata about array shape, data type, and byte order. The files observed in the results directories contain 1-dimensional arrays of float64 values with shape `(10000,)`, representing aggregated metrics over training episodes.

```mermaid
graph LR
    subgraph "NPY_File[.npy File Structure]"
        Header["Header<br/>dtype, shape, order"]
        Data["Binary Array Data<br/>float64 values"]
    end
    
    Header --> Data
    
    subgraph "Example_Files[Example Files]"
        MaxRT["max_rt.npy<br/>(10000,) float64"]
        MeanSec["mean_sec.npy<br/>(10000,) float64"]
        MinR["min_r.npy<br/>(10000,) float64"]
    end
    
    NPY_File -.->|"format"| Example_Files
```

**Sources:** notebooks/results/ddqn/max_rt.npy, notebooks/results/per/mean_sec.npy

## Data Persistence Workflow

The persistence workflow follows a three-phase pattern: training produces raw metrics, aggregation computes statistics, and persistence saves arrays to disk.

```mermaid
graph TD
    subgraph "Training_Phase[Training Phase]"
        Episode["Episode Loop"]
        Collect["Collect Metrics<br/>rewards, durations"]
    end
    
    subgraph "Aggregation_Phase[Aggregation Phase]"
        Compute["Compute Statistics"]
        Max["max_rt, max_sec, max_r"]
        Min["min_rt, min_sec, min_r"]
        Mean["mean_rt, mean_sec, mean_r"]
    end
    
    subgraph "Persistence_Phase[Persistence Phase]"
        SaveFunc["numpy.save()"]
        Files["results/{algorithm}/*.npy"]
    end
    
    subgraph "Analysis_Phase[Analysis Phase]"
        LoadFunc["numpy.load()"]
        Visualize["matplotlib/seaborn plots"]
    end
    
    Episode --> Collect
    Collect --> Compute
    Compute --> Max
    Compute --> Min
    Compute --> Mean
    Max --> SaveFunc
    Min --> SaveFunc
    Mean --> SaveFunc
    SaveFunc --> Files
    Files --> LoadFunc
    LoadFunc --> Visualize
```

**Sources:** High-level diagram "Data Flow from Training to Analysis"

## File Organization by Algorithm

Results are organized in subdirectories named after the algorithm, with each algorithm storing multiple metric files.

| Directory | Algorithm | Metric Files |
|-----------|-----------|--------------|
| `results/dqn/` | Deep Q-Network | max_rt.npy, max_sec.npy, mean_rt.npy, etc. |
| `results/ddqn/` | Double DQN | max_rt.npy, max_sec.npy, mean_rt.npy, etc. |
| `results/per/` | Prioritized Experience Replay | max_rt.npy, min_sec.npy, mean_rt.npy, etc. |
| `results/ddpg/` | Deep Deterministic Policy Gradient | max_rt.npy, mean_sec.npy, etc. |
| `results/dueling_ddqn/` | Dueling DQN | max_rt.npy, mean_sec.npy, etc. |

**Sources:** notebooks/results/ddqn/, notebooks/results/per/, High-level diagram "Data Flow from Training to Analysis"

## Metric File Naming Convention

Metric files follow the pattern `{statistic}_{metric}.npy` where:

- **Statistic**: `max`, `min`, or `mean`
- **Metric**: `rt` (return/total reward), `sec` (seconds/duration), `r` (reward), `s` (states), or `t` (timesteps)

Common files observed:

| Filename | Full Name | Description |
|----------|-----------|-------------|
| `max_rt.npy` | Maximum Return | Best cumulative reward achieved |
| `mean_rt.npy` | Mean Return | Average cumulative reward |
| `max_sec.npy` | Maximum Seconds | Longest episode duration |
| `mean_sec.npy` | Mean Seconds | Average episode duration |
| `min_sec.npy` | Minimum Seconds | Shortest episode duration |

**Sources:** notebooks/results/ddqn/max_rt.npy:1-2, notebooks/results/per/mean_sec.npy:1-2, High-level diagram "Data Flow from Training to Analysis"

## Saving Metrics with numpy.save()

Training notebooks use `numpy.save()` to persist aggregated statistics. The function takes a file path and a NumPy array.

```mermaid
graph LR
    subgraph "Training_Code[Training Notebook Code]"
        MetricArrays["Metric Arrays<br/>max_returns<br/>mean_durations"]
    end
    
    subgraph "NumPy_API[NumPy API]"
        SaveFunc["numpy.save(file, arr)"]
    end
    
    subgraph "FileSystem[File System]"
        NPYFile["results/{algorithm}/max_rt.npy"]
    end
    
    MetricArrays -->|"numpy.save('results/ddqn/max_rt.npy', max_returns)"| SaveFunc
    SaveFunc --> NPYFile
```

The typical pattern observed:
- Accumulate metrics during training in Python lists or arrays
- After training completes, convert to NumPy arrays
- Save each statistic to a separate file
- Use algorithm-specific subdirectories

**Sources:** High-level diagram "System Component Interaction Flow", notebooks/results/ddqn/, notebooks/results/per/

## Loading Metrics with numpy.load()

Analysis notebooks use `numpy.load()` to read persisted metrics back into memory for visualization and comparison.

```mermaid
graph LR
    subgraph "FileSystem[File System]"
        DDQNMax["results/ddqn/max_rt.npy"]
        DDQNMean["results/ddqn/mean_rt.npy"]
        PERMax["results/per/max_rt.npy"]
    end
    
    subgraph "NumPy_API[NumPy API]"
        LoadFunc["numpy.load(file)"]
    end
    
    subgraph "Analysis_Code[Analysis Notebook]"
        Arrays["NumPy Arrays"]
        Compare["Algorithm Comparison"]
        Plot["matplotlib.plot()"]
    end
    
    DDQNMax --> LoadFunc
    DDQNMean --> LoadFunc
    PERMax --> LoadFunc
    LoadFunc --> Arrays
    Arrays --> Compare
    Compare --> Plot
```

The loading pattern enables:
- Loading multiple algorithm results for comparison
- Selective loading of specific metrics
- Repeated analysis without re-running training
- Sharing results across notebooks

**Sources:** High-level diagram "Data Flow from Training to Analysis", High-level diagram "System Component Interaction Flow"

## Data Shape and Structure

All observed `.npy` files contain 1-dimensional float64 arrays with 10,000 elements, representing metrics aggregated over 10,000 training episodes.

```mermaid
graph TD
    subgraph "Array_Structure[Array Structure]"
        Shape["Shape: (10000,)"]
        DType["dtype: float64"]
        Order["order: C-contiguous"]
    end
    
    subgraph "Data_Content[Data Content]"
        Episodes["Episode Index: 0-9999"]
        Values["Metric Values<br/>returns, durations, etc."]
    end
    
    subgraph "Example_Values[Example max_rt.npy]"
        E0["[0]: 0.895"]
        E1["[1]: 0.732"]
        E2["[2]: 0.641"]
        Edots["..."]
        E9999["[9999]: 450.3"]
    end
    
    Shape --> Episodes
    DType --> Values
    Episodes --> Example_Values
    Values --> Example_Values
```

**Sources:** notebooks/results/ddqn/max_rt.npy:1-2, notebooks/results/per/max_rt.npy:1-2, notebooks/results/ddqn/mean_rt.npy:1-2

## Integration with Analysis Workflows

The persistence layer integrates with the broader analysis workflow by decoupling training from visualization.

```mermaid
graph TB
    subgraph "Chapter_Notebooks[Chapter Notebooks]"
        Ch9["chapter-09.ipynb<br/>DQN Training"]
        Ch10["chapter-10.ipynb<br/>DDQN/PER Training"]
    end
    
    subgraph "Persistence_Layer[Persistence Layer]"
        SaveOp["numpy.save()"]
        ResultsDir["results/ directory"]
        LoadOp["numpy.load()"]
    end
    
    subgraph "Analysis_Notebooks[Analysis Notebooks]"
        LoadResults["Load multiple algorithms"]
        Compare["Compare performance"]
        Visualize["Create plots"]
    end
    
    Ch9 -->|"save metrics"| SaveOp
    Ch10 -->|"save metrics"| SaveOp
    SaveOp --> ResultsDir
    ResultsDir --> LoadOp
    LoadOp --> LoadResults
    LoadResults --> Compare
    Compare --> Visualize
```

This separation provides:
- **Reproducibility**: Results persist beyond kernel restarts
- **Efficiency**: Skip expensive training during iterative analysis
- **Comparison**: Load results from multiple algorithms simultaneously
- **Sharing**: Transfer result files without notebooks or code

**Sources:** High-level diagram "System Component Interaction Flow", High-level diagram "Data Flow from Training to Analysis"

## Common Usage Patterns

### Pattern 1: Save After Training

Training notebooks accumulate metrics and save after completion:

1. Initialize empty lists for metrics during setup
2. Append values during each episode
3. Convert lists to NumPy arrays after training
4. Save arrays using `numpy.save()` with appropriate filenames

### Pattern 2: Load for Comparison

Analysis notebooks load multiple algorithm results:

1. Define paths to result files for different algorithms
2. Load arrays using `numpy.load()` for each algorithm
3. Align data by episode index (array position)
4. Plot comparative learning curves

### Pattern 3: Selective Metric Loading

Load only specific metrics needed for analysis:

1. Identify required metrics (e.g., only max_rt for best performance)
2. Construct file paths for those specific files
3. Load selectively to minimize memory usage
4. Perform focused analysis on loaded data

**Sources:** High-level diagram "Data Flow from Training to Analysis", High-level diagram "Algorithm Progression and Learning Pathway"

## Binary Format Benefits

The `.npy` format provides several advantages over alternative formats:

| Format | Advantages | Disadvantages |
|--------|-----------|---------------|
| `.npy` | Fast I/O, compact size, preserves dtype/shape, no parsing overhead | Binary (not human-readable) |
| `.csv` | Human-readable, widely compatible | Slow to load, requires parsing, larger files |
| `.json` | Human-readable, flexible structure | Very large files, slow parsing for arrays |
| `.pickle` | Python-native, flexible | Security risks, Python-specific |

The `.npy` format is optimal for the gdrl use case because:
- Training generates large numerical arrays (10,000 elements)
- No need for human inspection of raw values
- Fast loading critical for interactive analysis
- dtype preservation ensures numerical precision

**Sources:** notebooks/results/ddqn/max_sec.npy, notebooks/results/per/mean_rt.npy

---

# Page: Analysis and Visualization

# Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)
- [notebooks/results/ddqn/max_rt.npy](notebooks/results/ddqn/max_rt.npy)
- [notebooks/results/ddqn/max_sec.npy](notebooks/results/ddqn/max_sec.npy)

</details>



This page documents the analysis and visualization subsystem used to evaluate trained RL agents, generate performance plots, and create video demonstrations. After training completes and results are persisted to `.npy` files (see [5.3](#5.3)), this subsystem enables comparative analysis through plots and visual demonstrations of agent behavior.

For information about the metrics being analyzed, see [5.2](#5.2). For the directory structure where results are stored, see [5.1](#5.1).

## Overview

The visualization system provides three primary capabilities:

1. **Video/GIF Generation**: Converting recorded agent interactions into embeddable formats
2. **Performance Plotting**: Visualizing learning curves and comparative metrics using matplotlib
3. **Agent Demonstration**: Loading trained models from checkpoints to generate evaluation rollouts

All notebooks share common visualization utilities defined at the beginning of each chapter notebook, with consistent matplotlib styling and video conversion functions.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:56-125](), [notebooks/chapter_09/chapter-09.ipynb:56-121](), [notebooks/chapter_10/chapter-10.ipynb:56-122]()

## Visualization Pipeline Architecture

```mermaid
graph TB
    subgraph "Training Phase Outputs"
        Ckpts["Model Checkpoints<br/>checkpoint_dir/*.tar"]
        Videos["Recorded Videos<br/>video_dir/*.mp4"]
        Metrics["Persisted Metrics<br/>results/*/*.npy"]
    end
    
    subgraph "Video Visualization Functions"
        Videos --> get_videos_html["get_videos_html()<br/>lines 184-208"]
        Videos --> get_gif_html["get_gif_html()<br/>lines 216-267"]
        get_videos_html --> HTML_MP4["HTML with<br/>base64 encoded MP4"]
        get_gif_html --> ffmpeg["ffmpeg subprocess<br/>video to frames"]
        ffmpeg --> convert["convert subprocess<br/>frames to GIF"]
        convert --> HTML_GIF["HTML with<br/>base64 encoded GIF"]
    end
    
    subgraph "Agent Demo Methods"
        Ckpts --> get_cleaned_checkpoints["get_cleaned_checkpoints()<br/>lines 555-573"]
        get_cleaned_checkpoints --> checkpoint_paths["Dictionary of<br/>episode -> path"]
        checkpoint_paths --> demo_last["demo_last()<br/>lines 575-588"]
        checkpoint_paths --> demo_progression["demo_progression()<br/>lines 590-604"]
        demo_last --> torch_load["torch.load()<br/>load_state_dict()"]
        demo_progression --> torch_load
        torch_load --> evaluate["evaluate()<br/>lines 540-553"]
    end
    
    subgraph "Plotting Utilities"
        Metrics --> numpy_load["numpy.load()<br/>load arrays"]
        numpy_load --> matplotlib["matplotlib.pyplot<br/>+ seaborn"]
        matplotlib --> Plots["Learning Curves<br/>Comparison Plots"]
    end
    
    HTML_MP4 --> Display["IPython.display.HTML"]
    HTML_GIF --> Display
    evaluate --> Videos
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:184-272](), [notebooks/chapter_11/chapter-11.ipynb:540-609]()

## Video and GIF Conversion Functions

Two primary functions handle video visualization, both accepting a list of video paths from `gym.wrappers.Monitor` and producing embeddable HTML.

### get_videos_html()

Embeds raw MP4 videos directly in HTML using base64 encoding.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_videos` | array | List of (video_path, meta_path) tuples from Monitor |
| `title` | str | HTML heading for the video display |
| `max_n_videos` | int | Maximum number of videos to display (default: 5) |

The function samples videos linearly across the episode range using `np.linspace`, reads each video file, encodes it as base64, and constructs HTML `<video>` tags with inline data URLs.

**Sources**: [notebooks/chapter_09/chapter-09.ipynb:184-208](), [notebooks/chapter_11/chapter-11.ipynb:189-213]()

### get_gif_html()

Converts MP4 videos to animated GIFs for lightweight embedding, particularly useful for displaying agent progression.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_videos` | array | List of (video_path, meta_path) tuples |
| `title` | str | HTML heading for the GIF display |
| `subtitle_eps` | list | Optional episode numbers for subtitles |
| `max_n_videos` | int | Maximum number of GIFs to display (default: 4) |

The conversion pipeline uses two subprocess calls:

1. **ffmpeg**: Extracts frames from MP4 at 7 fps, scales to 512 pixels wide, outputs PPM format
2. **convert**: ImageMagick command that optimizes frames into an animated GIF with deduplication

**Sources**: [notebooks/chapter_09/chapter-09.ipynb:216-267](), [notebooks/chapter_11/chapter-11.ipynb:221-272](), [notebooks/chapter_12/chapter-12.ipynb:225-276]()

## Matplotlib Configuration

All notebooks apply consistent styling to ensure publication-quality plots.

```mermaid
graph LR
    Style["plt.style.use()<br/>'fivethirtyeight'"] --> Params["pylab.rcParams.update()"]
    Params --> FigSize["figure.figsize: (15, 8)"]
    Params --> FontSize["font.size: 24"]
    Params --> LegendSize["legend.fontsize: 20"]
    Params --> AxisTitle["axes.titlesize: 28"]
    Params --> AxisLabel["axes.labelsize: 24"]
    Params --> TickSize["xtick/ytick.labelsize: 20"]
```

The configuration is applied immediately after imports and before any plotting operations.

**Sources**: [notebooks/chapter_09/chapter-09.ipynb:109-121](), [notebooks/chapter_11/chapter-11.ipynb:114-126](), [notebooks/chapter_10/chapter-10.ipynb:110-122]()

## Agent Demonstration Methods

All agent classes (REINFORCE, DQN, DDQN, DDPG, etc.) implement demonstration methods that load checkpoints and run evaluation episodes.

### Checkpoint Management

```mermaid
graph TB
    save_checkpoint["save_checkpoint(episode_idx, model)<br/>lines 606-608"] --> TarFile["model.{ep}.tar<br/>in checkpoint_dir"]
    TarFile --> glob_paths["glob.glob()<br/>find all .tar files"]
    glob_paths --> get_cleaned_checkpoints["get_cleaned_checkpoints(n_checkpoints=5)<br/>lines 555-573"]
    get_cleaned_checkpoints --> Filter["Filter checkpoints<br/>np.linspace() spacing"]
    Filter --> checkpoint_paths["self.checkpoint_paths<br/>dict: episode -> path"]
    Filter --> Delete["os.unlink()<br/>delete excess checkpoints"]
```

The `get_cleaned_checkpoints()` method reduces disk usage by keeping only a representative sample of checkpoints (default: 5) evenly spaced across training. It returns a dictionary mapping episode indices to file paths.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:555-573](), [notebooks/chapter_11/chapter-11.ipynb:606-608]()

### demo_last()

Demonstrates the fully-trained agent by loading the final checkpoint and running evaluation episodes.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `title` | str | 'Fully-trained {} Agent' | Title for HTML display |
| `n_episodes` | int | 3 | Number of evaluation episodes |
| `max_n_videos` | int | 3 | Maximum videos to display |

**Implementation Flow**:
1. Create environment with `monitor_mode='evaluation'`, `render=True`, `record=True`
2. Load final checkpoint: `self.policy_model.load_state_dict(torch.load(checkpoint_paths[last_ep]))`
3. Run `self.evaluate()` for specified episodes
4. Convert recorded videos using `get_gif_html()`
5. Return `HTML(data=data)` for notebook display

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:575-588]()

### demo_progression()

Shows agent behavior evolution by sampling checkpoints throughout training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `title` | str | '{} Agent progression' | Title for HTML display |
| `max_n_videos` | int | 5 | Maximum checkpoints to sample |

**Implementation Flow**:
1. Create evaluation environment with recording enabled
2. Iterate through `sorted(checkpoint_paths.keys())`
3. For each checkpoint:
   - Load model state: `self.policy_model.load_state_dict(torch.load(checkpoint_paths[i]))`
   - Run one evaluation episode
4. Convert all videos with `subtitle_eps=sorted(checkpoint_paths.keys())` to label by episode
5. Return HTML with all progression GIFs

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:590-604]()

### evaluate()

Core evaluation function that runs greedy or stochastic rollouts.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `eval_policy_model` | nn.Module | - | Model to evaluate |
| `eval_env` | gym.Env | - | Environment for evaluation |
| `n_episodes` | int | 1 | Number of episodes to run |
| `greedy` | bool | True | Use greedy action selection |

**Returns**: `(mean_reward, std_reward)` tuple

The function executes episodes using either `select_greedy_action()` or `select_action()` depending on the `greedy` flag, accumulating rewards until termination.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:540-553]()

## Loading and Analyzing Persisted Results

Analysis notebooks load numerical results saved during training to compare algorithm performance.

```mermaid
graph LR
    subgraph "Persisted Data"
        DQN_rt["results/dqn/max_rt.npy"]
        DDQN_rt["results/ddqn/max_rt.npy"]
        PER_rt["results/per/max_rt.npy"]
        DDPG_rt["results/ddpg/max_rt.npy"]
        Dueling_rt["results/dueling_ddqn/max_rt.npy"]
    end
    
    subgraph "Loading Process"
        DQN_rt --> np_load1["np.load()"]
        DDQN_rt --> np_load2["np.load()"]
        PER_rt --> np_load3["np.load()"]
        DDPG_rt --> np_load4["np.load()"]
        Dueling_rt --> np_load5["np.load()"]
    end
    
    subgraph "Analysis"
        np_load1 --> Combine["Combine arrays<br/>for comparison"]
        np_load2 --> Combine
        np_load3 --> Combine
        np_load4 --> Combine
        np_load5 --> Combine
        Combine --> plt_plot["plt.plot()<br/>learning curves"]
        Combine --> plt_fill_between["plt.fill_between()<br/>confidence intervals"]
        plt_plot --> Display["plt.show()"]
        plt_fill_between --> Display
    end
```

### Typical Analysis Pattern

The standard workflow for comparing algorithms:

```python
# Load results from multiple algorithm runs
dqn_max_rt = np.load('results/dqn/max_rt.npy')
ddqn_max_rt = np.load('results/ddqn/max_rt.npy')
per_max_rt = np.load('results/per/max_rt.npy')

# Compute statistics across seeds
dqn_mean = dqn_max_rt.mean(axis=0)
dqn_std = dqn_max_rt.std(axis=0)

# Plot with confidence intervals
plt.plot(dqn_mean, label='DQN')
plt.fill_between(range(len(dqn_mean)), 
                 dqn_mean - dqn_std, 
                 dqn_mean + dqn_std, 
                 alpha=0.3)
```

**Sources**: [notebooks/chapter_09/chapter-09.ipynb:109-121]()

## Environment Wrappers for Recording

The `get_make_env_fn()` factory creates environments with optional `gym.wrappers.Monitor` for video recording.

### Monitor Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `monitor_mode` | str | When to save: `'evaluation'`, `'training'`, or None |
| `record` | bool | Whether to record video for this episode |
| `video_callable` | lambda | Function determining which episodes to record |

The Monitor wrapper automatically saves videos to a temporary directory (`tempfile.mkdtemp()`) with metadata JSON files containing episode IDs and statistics.

**Sources**: [notebooks/chapter_09/chapter-09.ipynb:149-176](), [notebooks/chapter_11/chapter-11.ipynb:154-181]()

## Visualization Workflow Summary

```mermaid
sequenceDiagram
    participant Notebook
    participant Agent
    participant CheckpointDir
    participant Monitor
    participant VideoFunc
    participant Display
    
    Note over Notebook: After training completes
    
    Notebook->>Agent: agent.demo_progression()
    Agent->>CheckpointDir: get_cleaned_checkpoints()
    CheckpointDir-->>Agent: checkpoint_paths dict
    
    loop For each checkpoint
        Agent->>CheckpointDir: torch.load(path)
        CheckpointDir-->>Agent: state_dict
        Agent->>Agent: load_state_dict()
        Agent->>Monitor: evaluate(n_episodes=1)
        Monitor->>Monitor: Record video to temp dir
        Monitor-->>Agent: env.videos list
    end
    
    Agent->>VideoFunc: get_gif_html(env.videos)
    VideoFunc->>VideoFunc: ffmpeg + convert
    VideoFunc-->>Agent: HTML string
    Agent->>Display: return HTML(data=...)
    Display-->>Notebook: Render in notebook
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:590-604]()

## Common Constants and Configuration

All notebooks define standard constants for reproducibility and consistent output:

| Constant | Value | Purpose |
|----------|-------|---------|
| `LEAVE_PRINT_EVERY_N_SECS` | 30-300 | Debug print frequency during training |
| `ERASE_LINE` | `'\x1b[2K'` | ANSI escape to clear terminal line |
| `EPS` | `1e-6` | Numerical stability epsilon |
| `BEEP` | `lambda: os.system("printf '\a'")` | Audible notification on completion |
| `RESULTS_DIR` | `os.path.join('..', 'results')` | Path to results directory |
| `SEEDS` | `(12, 34, 56, 78, 90)` | Standard seeds for reproducibility |

**Sources**: [notebooks/chapter_09/chapter-09.ipynb:93-99](), [notebooks/chapter_11/chapter-11.ipynb:98-104](), [notebooks/chapter_10/chapter-10.ipynb:94-100]()

## Video Conversion Technical Details

### ffmpeg Command Parameters

The `get_gif_html()` function uses specific ffmpeg parameters for optimal conversion:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-i` | video_path | Input MP4 file |
| `-r` | '7' | Frame rate (7 fps) |
| `-f` | 'image2pipe' | Pipe output format |
| `-vcodec` | 'ppm' | Portable Pixmap format for convert |
| `-crf` | '20' | Constant Rate Factor (quality) |
| `-vf` | 'scale=512:-1' | Scale width to 512px, maintain aspect ratio |

### ImageMagick convert Parameters

The convert subprocess optimizes GIF size:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-coalesce` | - | Fully render all frames |
| `-delay` | '7' | Delay between frames (matches fps) |
| `-loop` | '0' | Infinite loop |
| `-fuzz` | '2%' | Color tolerance for optimization |
| `+dither` | - | Disable dithering |
| `-deconstruct` | - | Optimize by storing only changes |
| `-layers` | 'Optimize' | Further optimize layer data |

**Sources**: [notebooks/chapter_09/chapter-09.ipynb:230-251](), [notebooks/chapter_11/chapter-11.ipynb:235-256]()

---

# Page: Environment Wrappers and Utilities

# Environment Wrappers and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



This page documents the environment management infrastructure used across all RL algorithm implementations in the repository. These utilities provide consistent interfaces for environment creation, reward shaping through custom wrappers, and visualization of agent behavior through video recording. For information about specific environments (FrozenLake, GridWorld, etc.), see [MDP Foundations](#3.1). For training loop patterns that use these utilities, see [Training Loop Structure](#7.1).

---

## Overview of Environment Management

The repository uses a factory pattern combined with OpenAI Gym wrappers to provide flexible environment configuration. All algorithm implementations rely on the same core utilities to:

1. Create reproducible environment instances with consistent seeding
2. Apply custom reward transformations through wrapper chains
3. Record and visualize agent demonstrations
4. Support both training and evaluation modes

**Key Design Pattern**: The `get_make_env_fn()` function returns a factory that creates environments on-demand, enabling parallel execution in multi-threaded algorithms like A3C while maintaining isolation between environment instances.

---

## Environment Factory Pattern

### get_make_env_fn

The `get_make_env_fn()` function creates environment factory functions with configurable parameters. This indirection is necessary because:

- Environment objects cannot be safely pickled for multiprocessing
- Different training phases (warmup, training, evaluation) need different configurations
- Video recording requires temporary directories managed per-environment

```mermaid
graph TB
    GetMakeFn["get_make_env_fn(**kargs)"]
    GetMakeFn -->|returns| Factory["make_env_fn(env_name, seed, ...)"]
    
    Factory -->|creates| GymMake["gym.make(env_name)"]
    GymMake -->|optionally unwraps| Unwrapped["env.unwrapped"]
    Unwrapped -->|applies| InnerWrappers["inner_wrappers[]<br/>(DiscountedCartPole, MCCartPole)"]
    InnerWrappers -->|wraps in| Monitor["gym.wrappers.Monitor<br/>(video recording)"]
    Monitor -->|applies| OuterWrappers["outer_wrappers[]<br/>(RenderUint8)"]
    OuterWrappers -->|returns| FinalEnv["Configured Environment"]
    
    Factory -.->|creates| TempDir["tempfile.mkdtemp()<br/>(for recordings)"]
    TempDir -.-> Monitor
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_12/chapter-12.ipynb:158-185]()

### Function Signature and Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env_name` | str | Gym environment ID (e.g., "CartPole-v0") |
| `seed` | int or None | Random seed for reproducibility |
| `render` | bool or str | Rendering mode ('rgb_array', 'human', True) |
| `record` | bool | Whether to record episodes as videos |
| `unwrapped` | bool | Whether to access raw environment (bypassing TimeLimit wrappers) |
| `monitor_mode` | str or None | Monitor mode ('evaluation', 'training', None) |
| `inner_wrappers` | list or None | Wrappers to apply before Monitor (e.g., reward shaping) |
| `outer_wrappers` | list or None | Wrappers to apply after Monitor (e.g., rendering fixes) |

**Usage Pattern** across algorithms:

```python
# In REINFORCE, DDPG, etc. initialization
make_env_fn, make_env_kargs = get_make_env_fn(**some_config)

# During training
env = make_env_fn(**make_env_kargs, seed=self.seed)

# During evaluation with recording
eval_env = make_env_fn(**make_env_kargs, 
                       monitor_mode='evaluation', 
                       render=True, 
                       record=True)
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_12/chapter-12.ipynb:158-185]()

---

## Custom Gym Wrappers

The repository implements three custom wrappers that modify environment behavior to match specific algorithmic requirements. All inherit from `gym.Wrapper` and override the `step()` or `render()` methods.

### Wrapper Hierarchy

```mermaid
graph LR
    GymWrapper["gym.Wrapper<br/>(base class)"]
    GymWrapper --> DiscountedCartPole["DiscountedCartPole<br/>(sparse penalty)"]
    GymWrapper --> MCCartPole["MCCartPole<br/>(terminal rewards)"]
    GymWrapper --> RenderUint8["RenderUint8<br/>(render type fix)"]
    
    DiscountedCartPole -.->|used in| REINFORCE["REINFORCE<br/>policy gradient"]
    MCCartPole -.->|used in| MC["Monte Carlo<br/>algorithms"]
    RenderUint8 -.->|used in| DDPG["DDPG/TD3/SAC<br/>(pybullet envs)"]
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-327](), [notebooks/chapter_12/chapter-12.ipynb:284-292]()

### DiscountedCartPole

Transforms CartPole rewards from `+1` per timestep to a sparse penalty structure:
- Returns `-1` when the pole falls (terminal failure)
- Returns `0` for all other timesteps

This reward structure encourages maximizing episode length through discounted returns rather than accumulating positive rewards.

**Implementation Details**:
- Checks violation of `x_threshold` (cart position bounds)
- Checks violation of `theta_threshold_radians` (pole angle bounds)
- Only penalizes true failures, not time limit truncations

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-301]()

### MCCartPole

Transforms CartPole rewards for Monte Carlo learning:
- Returns `0` on terminal failure (pole falls)
- Returns `env._max_episode_steps` on success (episode completes without failure)

This creates a clear success/failure signal at episode termination, which is more suitable for Monte Carlo methods that compute returns from terminal states backward.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:309-327]()

### RenderUint8

Ensures render output is correctly typed as `uint8` for video encoding:

```python
def render(self, mode='rgb_array'):
    frame = self.env.render(mode=mode)
    return frame.astype(np.uint8)
```

This wrapper is necessary for PyBullet environments (Hopper, Walker2D, HalfCheetah) which may return float arrays from `render()`, causing video encoding errors.

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:284-292]()

### Wrapper Application Order

The wrapper order matters because each modifies the interface seen by the next layer:

```mermaid
graph TB
    Base["Base Environment<br/>(gym.make)"]
    Base -->|wraps| Inner["inner_wrappers<br/>(modify step/reset)"]
    Inner -->|wraps| Monitor["gym.wrappers.Monitor<br/>(record videos)"]
    Monitor -->|wraps| Outer["outer_wrappers<br/>(modify render)"]
    
    Note1["Reward shaping wrappers<br/>applied BEFORE monitoring<br/>so recorded behavior<br/>reflects transformed rewards"]
    Note2["Rendering fixes applied AFTER<br/>monitoring so video encoding<br/>receives correct dtypes"]
    
    Inner -.-> Note1
    Outer -.-> Note2
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:169-179](), [notebooks/chapter_12/chapter-12.ipynb:173-183]()

---

## Video Recording and Display

### Recording Configuration

The `gym.wrappers.Monitor` wrapper handles video recording when enabled:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `force=True` | Always | Overwrite existing recordings in temp directory |
| `mode=monitor_mode` | 'evaluation' or 'training' | Affects filename patterns |
| `video_callable=lambda e_idx: record` | Function | Records all episodes when `record=True` |

The Monitor automatically creates `.mp4` files and `.meta.json` metadata files in the temporary directory.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:172-175](), [notebooks/chapter_12/chapter-12.ipynb:176-179]()

### Video Display Utilities

```mermaid
graph TB
    Videos["env.videos<br/>[(video_path, meta_path), ...]"]
    Videos --> GetVideos["get_videos_html()<br/>(embed MP4 in notebook)"]
    Videos --> GetGif["get_gif_html()<br/>(convert to GIF)"]
    
    GetVideos -->|base64 encode| VideoHTML["HTML with &lt;video&gt; tags"]
    
    GetGif -->|ffmpeg| PPM["PPM image stream"]
    PPM -->|convert| GIF["Optimized GIF"]
    GIF -->|base64 encode| GifHTML["HTML with &lt;img&gt; tags"]
    
    VideoHTML --> Display["IPython.display.HTML"]
    GifHTML --> Display
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:189-272](), [notebooks/chapter_12/chapter-12.ipynb:193-276]()

### get_videos_html

Embeds recorded videos directly in Jupyter notebooks as HTML5 video players:

```python
get_videos_html(env_videos, title, max_n_videos=4)
```

**Process**:
1. Selects up to `max_n_videos` episodes via linear spacing across all recordings
2. Reads each `.mp4` file as binary data
3. Base64-encodes the video data
4. Generates HTML `<video>` tags with embedded data URLs
5. Reads metadata to display episode IDs

**Advantages**: Native browser video playback with controls, smaller file sizes than GIFs.

**Disadvantages**: May not render in all output formats (e.g., exported PDFs).

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:189-213](), [notebooks/chapter_12/chapter-12.ipynb:193-217]()

### get_gif_html

Converts videos to animated GIFs for broader compatibility:

```python
get_gif_html(env_videos, title, subtitle_eps=None, max_n_videos=4)
```

**Conversion Pipeline**:
1. Uses `ffmpeg` to decode video to PPM image stream at 7 fps
2. Scales to 512px width to reduce file size
3. Pipes to ImageMagick `convert` command
4. Applies optimization: decoalesce, fuzz, dither, layer optimization
5. Caches the resulting `.gif` file alongside the original video

**Parameters**:
- `subtitle_eps`: Optional list to map episode indices to meaningful labels (used in `demo_progression()`)

**Advantages**: Displays in any environment that supports images, including Markdown viewers.

**Disadvantages**: Larger file sizes, lower quality than video.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:221-272](), [notebooks/chapter_12/chapter-12.ipynb:225-276]()

### Video Utility Integration

These utilities are called by agent methods `demo_last()` and `demo_progression()`:

```mermaid
graph LR
    DemoLast["agent.demo_last()<br/>(show final performance)"]
    DemoProg["agent.demo_progression()<br/>(show learning curve)"]
    
    DemoLast -->|creates| EvalEnv1["make_env_fn(<br/>monitor_mode='evaluation',<br/>record=True)"]
    DemoProg -->|creates| EvalEnv2["make_env_fn(<br/>monitor_mode='evaluation',<br/>record=True)"]
    
    DemoLast -->|loads| LastCheckpoint["Last checkpoint<br/>model weights"]
    DemoProg -->|loads| AllCheckpoints["All checkpoint<br/>model weights"]
    
    DemoLast -->|runs| NEpisodes["n_episodes<br/>(default 3)"]
    DemoProg -->|runs| OneEach["1 episode per<br/>checkpoint"]
    
    EvalEnv1 --> GetGif1["get_gif_html(env.videos)"]
    EvalEnv2 --> GetGif2["get_gif_html(env.videos,<br/>subtitle_eps=checkpoints)"]
    
    GetGif1 --> HTML1["HTML(data)"]
    GetGif2 --> HTML2["HTML(data)"]
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:575-604](), [notebooks/chapter_12/chapter-12.ipynb:783-812]()

---

## System Dependencies

The video utilities require external tools installed in the Docker environment:

| Tool | Purpose | Docker Layer |
|------|---------|--------------|
| `ffmpeg` | Video decoding and frame extraction | System packages ([docker/Dockerfile:22]()) |
| `imagemagick` (convert) | GIF creation and optimization | System packages ([docker/Dockerfile:28]()) |
| `xvfb` | Virtual framebuffer for headless rendering | System packages ([docker/Dockerfile:59]()) |

The startup script wraps the Jupyter server with `xvfb-run` to enable headless rendering:

```bash
xvfb-run -s "-screen 0 1280x720x24" /usr/local/bin/start-notebook.sh
```

This allows environments to render frames even without a physical display, which is essential for remote training and video recording.

**Sources**: [docker/Dockerfile:11-61](), [docker/Dockerfile:249-253]()

---

## Usage Examples Across Algorithms

### REINFORCE with Custom Wrappers

```python
# Chapter 11 example
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='CartPole-v0',
    inner_wrappers=[MCCartPole]  # Apply MC reward structure
)

agent = REINFORCE(...)
agent.train(make_env_fn, make_env_kargs, seed=12, ...)
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-181]()

### DDPG with Rendering Fix

```python
# Chapter 12 example for PyBullet environments
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='HopperBulletEnv-v0',
    outer_wrappers=[RenderUint8]  # Fix render dtype for video recording
)

agent = DDPG(...)
agent.train(make_env_fn, make_env_kargs, seed=12, ...)
```

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:158-185]()

### Video Demonstration Pattern

All agents implement the same demonstration interface:

```python
# Show fully-trained agent
agent.demo_last(title='Trained Agent', n_episodes=3, max_n_videos=3)

# Show learning progression across checkpoints
agent.demo_progression(title='Learning Progression', max_n_videos=5)
```

Both methods return `IPython.display.HTML` objects that render inline in notebooks.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:575-604](), [notebooks/chapter_12/chapter-12.ipynb:783-812]()

---

## Summary Table

| Utility | Purpose | File Locations | Used By |
|---------|---------|----------------|---------|
| `get_make_env_fn()` | Environment factory creation | [chapter_11:154-181](), [chapter_12:158-185]() | All agents |
| `DiscountedCartPole` | Sparse penalty rewards | [chapter_11:287-301]() | REINFORCE |
| `MCCartPole` | Terminal-only rewards | [chapter_11:309-327]() | Monte Carlo methods |
| `RenderUint8` | Fix render output type | [chapter_12:284-292]() | DDPG, TD3, SAC |
| `get_videos_html()` | MP4 embedding | [chapter_11:189-213](), [chapter_12:193-217]() | Evaluation (rarely used) |
| `get_gif_html()` | GIF conversion & embedding | [chapter_11:221-272](), [chapter_12:225-276]() | `demo_last()`, `demo_progression()` |

---

# Page: Environment Creation and Configuration

# Environment Creation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the environment creation and configuration system used throughout the GDRL codebase. The system centers on the `get_make_env_fn` factory function, which provides a standardized interface for creating OpenAI Gym environments with consistent seeding, rendering, recording, and wrapper configuration across all chapters and algorithms.

For information about custom wrapper implementations like `DiscountedCartPole` and `MCCartPole`, see [Custom Gym Wrappers](#6.2). For video recording and display utilities, see [Video Recording and Display](#6.3).

## Overview

The environment creation system uses a factory pattern to defer environment instantiation while capturing configuration parameters. This design enables:

- Consistent environment creation across training, evaluation, and demonstration modes
- Reproducible experiments through centralized seeding
- Flexible wrapper composition for reward shaping and observation processing
- Automatic video recording for visualization

## The `get_make_env_fn` Factory Function

### Factory Pattern

The `get_make_env_fn` function implements a closure-based factory pattern that separates configuration from instantiation:

```mermaid
graph TB
    Config["Configuration Phase<br/>get_make_env_fn(**kargs)"] --> Factory["Returns: make_env_fn, kargs"]
    Factory --> Usage["Usage Phase<br/>make_env_fn(env_name, seed, ...)"]
    Usage --> Env["Gym Environment<br/>with wrappers applied"]
```

**Factory Pattern Workflow**

Sources: [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_09/chapter-09.ipynb:149-176]()

### Function Signature and Parameters

The inner `make_env_fn` accepts the following parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env_name` | str | Gym environment ID (e.g., "CartPole-v1") |
| `seed` | int or None | Random seed for reproducibility |
| `render` | bool or None | Rendering mode for visualization |
| `record` | bool | Whether to record episode videos |
| `unwrapped` | bool | Whether to access unwrapped environment |
| `monitor_mode` | str or None | Monitor mode ("training", "evaluation") |
| `inner_wrappers` | list or None | Wrappers applied before Monitor |
| `outer_wrappers` | list or None | Wrappers applied after Monitor |

Sources: [notebooks/chapter_11/chapter-11.ipynb:155-157](), [notebooks/chapter_12/chapter-12.ipynb:159-161]()

## Environment Creation Process

### Creation Flow

The `make_env_fn` follows a specific sequence to ensure proper environment setup:

```mermaid
graph TD
    Start["make_env_fn called"] --> TempDir["Create temporary directory<br/>tempfile.mkdtemp()"]
    TempDir --> TryRender{"render parameter<br/>provided?"}
    TryRender -->|Yes| RenderEnv["Try gym.make(env_name, render=render)"]
    RenderEnv --> RenderSuccess{"Success?"}
    RenderSuccess -->|No| DefaultEnv["gym.make(env_name)"]
    TryRender -->|No| DefaultEnv
    RenderSuccess -->|Yes| Seed
    DefaultEnv --> Seed{"seed provided?"}
    Seed -->|Yes| SetSeed["env.seed(seed)"]
    SetSeed --> Unwrap
    Seed -->|No| Unwrap{"unwrapped=True?"}
    Unwrap -->|Yes| UnwrapEnv["env = env.unwrapped"]
    Unwrap -->|No| Inner
    UnwrapEnv --> Inner{"inner_wrappers<br/>provided?"}
    Inner -->|Yes| ApplyInner["Apply each wrapper<br/>env = wrapper(env)"]
    ApplyInner --> Monitor
    Inner -->|No| Monitor{"monitor_mode<br/>provided?"}
    Monitor -->|Yes| ApplyMonitor["wrappers.Monitor(env, mdir,<br/>force=True, mode=monitor_mode,<br/>video_callable=lambda e_idx: record)"]
    ApplyMonitor --> Outer
    Monitor -->|No| Outer{"outer_wrappers<br/>provided?"}
    Outer -->|Yes| ApplyOuter["Apply each wrapper<br/>env = wrapper(env)"]
    ApplyOuter --> Return["Return env"]
    Outer -->|No| Return
```

**Environment Creation Sequence**

Sources: [notebooks/chapter_11/chapter-11.ipynb:158-179](), [notebooks/chapter_09/chapter-09.ipynb:153-175]()

### Temporary Directory Management

Each environment instance creates a temporary directory for storing monitor outputs (videos and metadata):

```python
mdir = tempfile.mkdtemp()
```

This directory is passed to the `Monitor` wrapper when recording is enabled. The temporary directories are automatically cleaned up by the operating system or can be managed by the training loop.

Sources: [notebooks/chapter_11/chapter-11.ipynb:158](), [notebooks/chapter_12/chapter-12.ipynb:162]()

## Seeding for Reproducibility

### Seed Application

When a `seed` parameter is provided, it is applied directly to the environment:

```python
if seed is not None: 
    env.seed(seed)
```

This ensures that environment dynamics (initial states, stochastic transitions) are reproducible across runs. The seed is typically set once at the beginning of training or evaluation.

### Multi-Component Seeding

Training loops complement environment seeding with additional random seed initialization:

```python
torch.manual_seed(self.seed)
np.random.seed(self.seed)
random.seed(self.seed)
```

This comprehensive seeding approach ensures reproducibility across PyTorch models, NumPy operations, and Python's built-in random module.

Sources: [notebooks/chapter_11/chapter-11.ipynb:167](), [notebooks/chapter_11/chapter-11.ipynb:443]()

## Rendering Configuration

### Render Parameter

The `render` parameter attempts to create an environment with rendering enabled:

```python
if render:
    try:
        env = gym.make(env_name, render=render)
    except:
        pass
```

This try-except pattern gracefully handles environments that don't support the `render` keyword argument during initialization. If the render-enabled creation fails, the function falls back to standard creation without rendering.

### Rendering Modes

Common rendering configurations:

| Mode | Usage | Purpose |
|------|-------|---------|
| `render=None` | Training | No rendering (headless) |
| `render=True` | Evaluation | Enable visual rendering |
| `render='rgb_array'` | Recording | Return frames as arrays |

Sources: [notebooks/chapter_11/chapter-11.ipynb:160-166](), [notebooks/chapter_09/chapter-09.ipynb:155-161]()

## Monitor Wrapper for Recording

### Monitor Integration

The `Monitor` wrapper from `gym.wrappers` provides automatic episode tracking and video recording:

```python
env = wrappers.Monitor(
    env, mdir, force=True, 
    mode=monitor_mode, 
    video_callable=lambda e_idx: record
) if monitor_mode else env
```

### Monitor Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `env` | Base environment | Environment to monitor |
| `mdir` | Temporary directory | Storage location for outputs |
| `force=True` | Boolean | Overwrite existing files |
| `mode` | "training" or "evaluation" | Episode categorization |
| `video_callable` | Lambda function | Controls when to record |

### Video Recording Control

The `video_callable` parameter uses a lambda that returns the `record` boolean:

```python
video_callable=lambda e_idx: record
```

When `record=True`, the Monitor records every episode. When `record=False`, no videos are saved. This provides fine-grained control over recording behavior without changing environment creation code.

Sources: [notebooks/chapter_11/chapter-11.ipynb:172-175](), [notebooks/chapter_10/chapter-10.ipynb:168-171]()

## Wrapper Application

### Wrapper Stacking Order

The environment creation process applies wrappers in a specific order to ensure proper functionality:

```mermaid
graph LR
    Base["Base Gym<br/>Environment"] --> Unwrap{"unwrapped?"}
    Unwrap -->|Yes| Unwrapped["env.unwrapped"]
    Unwrap -->|No| Inner["Inner Wrappers"]
    Unwrapped --> Inner
    Inner --> IW1["inner_wrappers[0]"]
    IW1 --> IW2["inner_wrappers[1]"]
    IW2 --> IWN["inner_wrappers[n]"]
    IWN --> Monitor["Monitor Wrapper<br/>(if monitor_mode)"]
    Monitor --> Outer["Outer Wrappers"]
    Outer --> OW1["outer_wrappers[0]"]
    OW1 --> OW2["outer_wrappers[1]"]
    OW2 --> OWN["outer_wrappers[n]"]
    OWN --> Final["Final Environment"]
```

**Wrapper Application Order**

### Inner vs. Outer Wrappers

The distinction between inner and outer wrappers is critical:

**Inner Wrappers** (applied before Monitor):
- Modify core environment behavior (rewards, observations, dynamics)
- Examples: `DiscountedCartPole`, `MCCartPole`
- Applied to the base environment before monitoring begins

**Outer Wrappers** (applied after Monitor):
- Process or transform data after monitoring
- Examples: `RenderUint8` (converts frame dtype)
- Applied after episode tracking is established

### Wrapper Application Code

```python
if inner_wrappers:
    for wrapper in inner_wrappers:
        env = wrapper(env)

# Monitor wrapper applied here

if outer_wrappers:
    for wrapper in outer_wrappers:
        env = wrapper(env)
```

This iterative application allows arbitrary wrapper chains while maintaining the critical Monitor position in the stack.

Sources: [notebooks/chapter_11/chapter-11.ipynb:169-178](), [notebooks/chapter_12/chapter-12.ipynb:174-183]()

## Usage Patterns

### Training Configuration

Typical training environment creation:

```python
make_env_fn, make_env_kargs = get_make_env_fn(env_name='CartPole-v1')
env = make_env_fn(**make_env_kargs, seed=12)
```

This creates a standard environment without rendering or recording, suitable for headless training.

### Evaluation Configuration

Evaluation with video recording:

```python
env = make_env_fn(
    **make_env_kargs, 
    monitor_mode='evaluation', 
    render=True, 
    record=True
)
```

This configuration enables rendering, activates the Monitor wrapper in evaluation mode, and records all episodes.

### Custom Wrapper Application

Applying custom wrappers for reward shaping:

```python
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='CartPole-v1',
    inner_wrappers=[MCCartPole]
)
```

The `MCCartPole` wrapper modifies the reward structure before the Monitor tracks episode statistics.

Sources: [notebooks/chapter_11/chapter-11.ipynb:688-693](), [notebooks/chapter_11/chapter-11.ipynb:576]()

## Integration with Training Loops

### Agent Training Interface

Training agents use the factory function to defer environment creation:

```python
def train(self, make_env_fn, make_env_kargs, seed, gamma, 
          max_minutes, max_episodes, goal_mean_100_reward):
    # Store factory and configuration
    self.make_env_fn = make_env_fn
    self.make_env_kargs = make_env_kargs
    self.seed = seed
    
    # Create environment with seed
    env = self.make_env_fn(**self.make_env_kargs, seed=self.seed)
    torch.manual_seed(self.seed)
    np.random.seed(self.seed)
    random.seed(self.seed)
    
    # Training loop...
```

This pattern allows agents to store the factory function and recreate environments as needed (e.g., for evaluation or demonstration).

### Environment Recreation

During evaluation or demonstration, the same factory function recreates environments with different configurations:

```python
def demo_last(self, title='Fully-trained {} Agent', n_episodes=3, max_n_videos=3):
    env = self.make_env_fn(
        **self.make_env_kargs, 
        monitor_mode='evaluation', 
        render=True, 
        record=True
    )
    # Evaluation logic...
```

This ensures consistency between training and evaluation environments while enabling visualization.

Sources: [notebooks/chapter_11/chapter-11.ipynb:432-443](), [notebooks/chapter_11/chapter-11.ipynb:575-577]()

## Environment Unwrapping

### Unwrapped Access

The `unwrapped` parameter provides direct access to the base environment:

```python
env = env.unwrapped if unwrapped else env
```

### Use Cases

Unwrapped environments are useful for:
- Accessing environment-specific attributes (e.g., `env.unwrapped.x_threshold`)
- Bypassing standard Gym wrappers
- Implementing custom control logic that requires internal state

Example from custom wrappers:

```python
pole_fell = x < -self.env.unwrapped.x_threshold \
            or x > self.env.unwrapped.x_threshold \
            or theta < -self.env.unwrapped.theta_threshold_radians \
            or theta > self.env.unwrapped.theta_threshold_radians
```

Sources: [notebooks/chapter_11/chapter-11.ipynb:168](), [notebooks/chapter_11/chapter-11.ipynb:295-298]()

## Code Entity Reference

### Key Functions and Classes

```mermaid
graph TB
    subgraph "Factory Function"
        GME["get_make_env_fn(**kargs)"] --> MEF["make_env_fn(env_name, seed, render, record,<br/>unwrapped, monitor_mode,<br/>inner_wrappers, outer_wrappers)"]
    end
    
    subgraph "Gym Integration"
        MEF --> GymMake["gym.make(env_name)"]
        MEF --> Seed["env.seed(seed)"]
        MEF --> Monitor["wrappers.Monitor(env, mdir, ...)"]
    end
    
    subgraph "Custom Wrappers"
        MEF --> DC["DiscountedCartPole"]
        MEF --> MC["MCCartPole"]
        MEF --> RU["RenderUint8"]
    end
    
    subgraph "Temporary Storage"
        MEF --> TempDir["tempfile.mkdtemp()"]
    end
    
    subgraph "Agent Integration"
        Train["Agent.train()"] --> UseFactory["make_env_fn(**make_env_kargs, seed)"]
        Demo["Agent.demo_last()"] --> UseFactory2["make_env_fn(**make_env_kargs,<br/>monitor_mode='evaluation',<br/>render=True, record=True)"]
    end
    
    UseFactory --> MEF
    UseFactory2 --> MEF
```

**Environment Creation System Code Entities**

Sources: [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_11/chapter-11.ipynb:287-327](), [notebooks/chapter_12/chapter-12.ipynb:284-292]()

## Summary

The environment creation system provides a flexible, reproducible framework for instantiating OpenAI Gym environments across the GDRL codebase. Key features include:

- **Factory Pattern**: Deferred instantiation with captured configuration
- **Reproducibility**: Comprehensive seeding across all random sources
- **Flexible Wrappers**: Inner/outer wrapper distinction for proper composition
- **Automatic Recording**: Monitor wrapper integration for video capture
- **Consistent Interface**: Uniform environment creation across all algorithms

This design enables the codebase to maintain clean separation between environment configuration (at the factory level) and environment instantiation (at runtime), supporting the diverse requirements of training, evaluation, and demonstration phases.

Sources: [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_09/chapter-09.ipynb:149-176](), [notebooks/chapter_12/chapter-12.ipynb:158-185](), [notebooks/chapter_10/chapter-10.ipynb:150-177]()

---

# Page: Custom Gym Wrappers

# Custom Gym Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



This document describes the custom OpenAI Gym environment wrappers implemented in the GDRL repository. These wrappers modify environment behavior for specific algorithmic requirements, primarily reward shaping and rendering compatibility.

For information about environment creation and configuration, see [Environment Creation and Configuration](#6.1). For video recording and display functionality, see [Video Recording and Display](#6.3).

---

## Overview

The repository implements three custom Gym wrappers that extend `gym.Wrapper` to modify environment behavior:

| Wrapper Name | Purpose | Primary Use Case |
|--------------|---------|------------------|
| `DiscountedCartPole` | Modifies reward structure to -1 for failure, 0 otherwise | Discounted return algorithms (Chapter 11) |
| `MCCartPole` | Provides Monte Carlo style rewards at episode termination | Monte Carlo REINFORCE (Chapter 11) |
| `RenderUint8` | Ensures render output is in uint8 format | Video recording compatibility (Chapter 12) |

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-327](), [notebooks/chapter_12/chapter-12.ipynb:284-292]()

---

## Wrapper Application Architecture

```mermaid
graph TB
    User["User Code"] -->|calls| GetMakeEnvFn["get_make_env_fn()"]
    GetMakeEnvFn -->|returns| EnvFactory["make_env_fn closure"]
    
    EnvFactory -->|"gym.make(env_name)"| BaseEnv["Base Gym Environment"]
    BaseEnv -->|apply| InnerWrappers["Inner Wrappers<br/>(e.g., DiscountedCartPole)"]
    InnerWrappers -->|apply| Monitor["gym.wrappers.Monitor<br/>(video recording)"]
    Monitor -->|apply| OuterWrappers["Outer Wrappers<br/>(e.g., RenderUint8)"]
    OuterWrappers -->|returns| WrappedEnv["Fully Wrapped Environment"]
    
    User -->|uses| WrappedEnv
    
    subgraph "Wrapper Order"
        InnerWrappers
        Monitor
        OuterWrappers
    end
```

**Diagram**: Wrapper Application Flow in Environment Factory

The `get_make_env_fn` function creates an environment factory closure that applies wrappers in a specific order: inner wrappers → Monitor → outer wrappers. This ordering ensures proper video recording of wrapper-modified behavior.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-180](), [notebooks/chapter_12/chapter-12.ipynb:158-184]()

---

## DiscountedCartPole Wrapper

### Purpose and Implementation

The `DiscountedCartPole` wrapper modifies the CartPole environment's reward structure to provide sparse, failure-based rewards instead of the default +1 per timestep.

```mermaid
graph LR
    State["Environment State"] --> Check{"Pole Fell?"}
    Check -->|Yes| Failure["reward = -1<br/>done = True"]
    Check -->|No| Success["reward = 0<br/>done = False"]
    
    Failure --> Return["Return (s', r, done, info)"]
    Success --> Return
```

**Diagram**: DiscountedCartPole Reward Logic

### Class Structure

| Method | Behavior |
|--------|----------|
| `__init__(self, env)` | Initializes wrapper with base environment |
| `reset(self, **kwargs)` | Passes through to base environment reset |
| `step(self, a)` | Executes action, modifies reward based on failure condition |

### Key Implementation Details

The wrapper checks if the pole has fallen using the CartPole environment's internal thresholds:
- Position threshold: `env.unwrapped.x_threshold`
- Angle threshold: `env.unwrapped.theta_threshold_radians`

When the pole falls (terminal state), reward is set to `-1`. Otherwise, reward is `0`. This encourages the agent to maximize episode length through discounted returns.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-301]()

---

## MCCartPole Wrapper

### Purpose and Implementation

The `MCCartPole` wrapper provides Monte Carlo style reward structure where rewards are only given at episode termination, making it suitable for REINFORCE-style policy gradient algorithms.

```mermaid
graph TB
    Step["env.step(action)"] --> Terminal{"Episode Done?"}
    Terminal -->|No| Continue["reward = 0<br/>done = False"]
    Terminal -->|Yes| CheckFail{"Pole Fell?"}
    
    CheckFail -->|Yes| Failure["reward = 0<br/>(failure)"]
    CheckFail -->|No| Success["reward = max_episode_steps<br/>(success)"]
    
    Continue --> Return["Return (s', r, done, info)"]
    Failure --> Return
    Success --> Return
```

**Diagram**: MCCartPole Reward Logic

### Reward Structure

| Episode Outcome | Reward Value | Meaning |
|----------------|--------------|---------|
| In progress | `0` | No reward during episode |
| Terminal (failure) | `0` | Pole fell or cart out of bounds |
| Terminal (success) | `env._max_episode_steps` | Successfully completed maximum steps |

This structure provides a single reward signal at episode end, where successful episodes (reaching max steps) receive a large positive reward equal to the episode length.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:309-327]()

---

## RenderUint8 Wrapper

### Purpose and Implementation

The `RenderUint8` wrapper ensures that environment rendering output is in `uint8` format, which is required for video encoding in some continuous control environments (e.g., PyBullet environments used in Chapter 12).

### Class Structure

```python
class RenderUint8(gym.Wrapper):
    def __init__(self, env)
    def reset(self, **kwargs)
    def render(self, mode='rgb_array')
```

| Method | Behavior |
|--------|----------|
| `__init__(self, env)` | Initializes wrapper via `super().__init__(env)` |
| `reset(self, **kwargs)` | Passes through to base environment |
| `render(self, mode='rgb_array')` | Converts render output to `uint8` dtype |

### Technical Details

The wrapper intercepts `render()` calls and applies `astype(np.uint8)` to the returned frame. This ensures compatibility with video encoding libraries that expect integer pixel values in the 0-255 range.

**Sources**: [notebooks/chapter_12/chapter-12.ipynb:284-292]()

---

## Usage Patterns

### Basic Usage in Training

```mermaid
graph TB
    TrainCode["Training Code"] -->|defines| WrapperList["wrapper_list = [DiscountedCartPole]"]
    WrapperList -->|passes to| GetMakeEnv["get_make_env_fn(<br/>env_name='CartPole-v1',<br/>inner_wrappers=wrapper_list)"]
    GetMakeEnv -->|returns| Factory["make_env_fn, kargs"]
    
    Factory -->|used by| Agent["Agent.train(make_env_fn, kargs)"]
    Agent -->|creates| Env["Wrapped Environment"]
    Env -->|used in| Loop["Training Loop"]
```

**Diagram**: Wrapper Usage in Training Pipeline

### Example Usage Patterns

**Pattern 1: Discounted CartPole for Policy Gradients**
```python
# Used in REINFORCE training
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='CartPole-v1',
    inner_wrappers=[DiscountedCartPole]
)
```

**Pattern 2: Monte Carlo CartPole for REINFORCE**
```python
# Alternative reward structure for MC methods
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='CartPole-v1',
    inner_wrappers=[MCCartPole]
)
```

**Pattern 3: RenderUint8 for Video Recording**
```python
# Used in DDPG/continuous control with recording
make_env_fn, make_env_kargs = get_make_env_fn(
    env_name='InvertedPendulumBulletEnv-v0',
    outer_wrappers=[RenderUint8],
    monitor_mode='evaluation',
    record=True
)
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:688-691](), [notebooks/chapter_12/chapter-12.ipynb:158-184]()

---

## Wrapper Integration with Environment Factory

### get_make_env_fn Function

The `get_make_env_fn` function provides a standardized interface for creating wrapped environments with consistent configuration across the codebase.

```mermaid
graph TB
    Input["get_make_env_fn(**kargs)"] --> Closure["Returns: make_env_fn closure"]
    
    Closure --> Step1["1. gym.make(env_name)"]
    Step1 --> Step2["2. Apply seed if specified"]
    Step2 --> Step3["3. Unwrap if requested"]
    Step3 --> Step4["4. Apply inner_wrappers"]
    Step4 --> Step5["5. Apply Monitor wrapper<br/>(if monitor_mode set)"]
    Step5 --> Step6["6. Apply outer_wrappers"]
    Step6 --> Output["Return configured env"]
    
    subgraph "Wrapper Application Points"
        Step4
        Step5
        Step6
    end
```

**Diagram**: Environment Factory Function Flow

### Key Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env_name` | `str` | Base Gym environment identifier |
| `seed` | `int` | Random seed for reproducibility |
| `render` | `bool/str` | Rendering mode for visualization |
| `record` | `bool` | Whether to record videos |
| `unwrapped` | `bool` | Access unwrapped environment |
| `monitor_mode` | `str` | Monitor mode ('training', 'evaluation', None) |
| `inner_wrappers` | `list` | Wrappers applied before Monitor |
| `outer_wrappers` | `list` | Wrappers applied after Monitor |

### Wrapper Ordering Rationale

The specific ordering (inner → Monitor → outer) ensures:
1. **Inner wrappers** modify core environment dynamics (rewards, observations)
2. **Monitor wrapper** records the modified behavior for analysis
3. **Outer wrappers** handle rendering/display compatibility without affecting recorded behavior

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-180](), [notebooks/chapter_12/chapter-12.ipynb:158-184]()

---

## Implementation Details

### Common Wrapper Pattern

All custom wrappers follow the standard Gym wrapper pattern:

```python
class CustomWrapper(gym.Wrapper):
    def __init__(self, env):
        gym.Wrapper.__init__(self, env)  # or super().__init__(env)
    
    def reset(self, **kwargs):
        return self.env.reset(**kwargs)
    
    def step(self, action):
        # Custom logic here
        obs, reward, done, info = self.env.step(action)
        # Modify reward/obs/done as needed
        return obs, modified_reward, done, info
```

### Access to Unwrapped Environment

Both CartPole wrappers access the unwrapped environment using `self.env.unwrapped` to retrieve threshold values:
- `self.env.unwrapped.x_threshold`
- `self.env.unwrapped.theta_threshold_radians`
- `self.env.unwrapped._max_episode_steps` (MCCartPole only)

This ensures the wrapper works correctly regardless of other wrappers in the chain.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:287-327]()

---

## Algorithmic Considerations

### Reward Shaping Impact

| Algorithm Type | Recommended Wrapper | Reason |
|----------------|---------------------|---------|
| Policy Gradient (REINFORCE) | `DiscountedCartPole` or `MCCartPole` | Provides clear failure signal for learning |
| Value-Based (DQN) | None (standard CartPole) | Works well with +1 per step rewards |
| Actor-Critic (A3C, A2C) | `DiscountedCartPole` | Sparse rewards emphasize episode length |
| Continuous Control (DDPG) | `RenderUint8` (if recording) | Ensures video compatibility |

### Training Implications

**DiscountedCartPole**: Encourages maximizing episode length through negative failure rewards. The discounted return becomes:
```
G_t = 0 + γ·0 + γ²·0 + ... + γ^T·(-1)
```
where T is the failure timestep.

**MCCartPole**: Provides a single large positive reward for successful episodes, making the return:
```
G_t = max_episode_steps  (if successful)
G_t = 0                   (if failed)
```

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:672-699]()

---

## Summary

The custom Gym wrappers in this repository serve three main purposes:

1. **Reward Shaping** (`DiscountedCartPole`, `MCCartPole`): Modify reward structures to match algorithmic assumptions in policy gradient methods
2. **Rendering Compatibility** (`RenderUint8`): Ensure video recording works across different environment implementations
3. **Modularity**: Enable easy switching between reward structures without modifying core algorithm code

These wrappers are applied through the `get_make_env_fn` factory function, which provides a consistent interface for environment creation across all notebooks. The wrappers follow standard Gym conventions and can be composed with other wrappers as needed.

**Sources**: [notebooks/chapter_11/chapter-11.ipynb:154-327](), [notebooks/chapter_12/chapter-12.ipynb:158-292]()

---

# Page: Video Recording and Display

# Video Recording and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This document describes the video recording and display system used throughout the GDRL notebooks to visualize trained agent behavior. The system captures episode recordings during evaluation, converts them to web-friendly formats, and embeds them inline in Jupyter notebooks for immediate viewing. This infrastructure supports the demonstration capabilities of all deep RL agents (Chapters 9-12) and policy gradient methods (Chapter 11).

For information about the evaluation workflow and checkpointing that drives video generation, see [Model Checkpointing and Evaluation](#7.2). For details on environment creation and wrapper configuration, see [Environment Creation and Configuration](#6.1).

---

## System Architecture

The video recording and display system consists of three main components: environment monitoring, format conversion, and inline rendering.

```mermaid
graph TB
    subgraph "Environment Setup"
        EnvFactory["get_make_env_fn()"]
        MonitorWrapper["gym.wrappers.Monitor"]
        TempDir["tempfile.mkdtemp()"]
    end
    
    subgraph "Training & Evaluation"
        Agent["Agent.evaluate()"]
        DemoLast["Agent.demo_last()"]
        DemoProg["Agent.demo_progression()"]
    end
    
    subgraph "Video Capture"
        MP4Files["*.mp4 files"]
        JSONMeta["*.meta.json files"]
        EnvVideos["env.videos list"]
    end
    
    subgraph "Format Conversion"
        GetVidHTML["get_videos_html()"]
        GetGifHTML["get_gif_html()"]
        FFmpeg["ffmpeg subprocess"]
        Convert["ImageMagick convert"]
        GIFFiles["*.gif files"]
    end
    
    subgraph "Display Output"
        Base64Enc["base64.b64encode()"]
        HTMLTag["HTML video/img tags"]
        IPythonHTML["IPython.display.HTML"]
    end
    
    EnvFactory -->|creates| MonitorWrapper
    TempDir -->|provides directory| MonitorWrapper
    MonitorWrapper -->|records| MP4Files
    MonitorWrapper -->|records| JSONMeta
    MP4Files -->|tracked in| EnvVideos
    JSONMeta -->|tracked in| EnvVideos
    
    Agent -->|uses| MonitorWrapper
    DemoLast -->|uses| MonitorWrapper
    DemoProg -->|uses| MonitorWrapper
    
    EnvVideos -->|input| GetVidHTML
    EnvVideos -->|input| GetGifHTML
    
    GetVidHTML -->|reads| MP4Files
    GetVidHTML -->|reads| JSONMeta
    GetVidHTML -->|encodes| Base64Enc
    
    GetGifHTML -->|converts via| FFmpeg
    FFmpeg -->|pipes to| Convert
    Convert -->|creates| GIFFiles
    GetGifHTML -->|reads| GIFFiles
    GetGifHTML -->|reads| JSONMeta
    GetGifHTML -->|encodes| Base64Enc
    
    Base64Enc -->|embeds in| HTMLTag
    HTMLTag -->|wrapped in| IPythonHTML
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_11/chapter-11.ipynb:189-272](), [notebooks/chapter_09/chapter-09.ipynb:149-176]()

---

## Video Recording with Gym Monitor

### Environment Configuration

The `get_make_env_fn` factory function creates environment instances with optional video recording capability. Recording is enabled by setting `monitor_mode` and `record` parameters when instantiating the environment.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `monitor_mode` | `str` | Activates `gym.wrappers.Monitor` (typically `'evaluation'`) |
| `record` | `bool` | Controls whether episodes are recorded (passed to `video_callable`) |
| `mdir` | `str` | Temporary directory for video storage (from `tempfile.mkdtemp()`) |

The `Monitor` wrapper is conditionally applied with this logic:

```python
env = wrappers.Monitor(
    env, mdir, force=True, 
    mode=monitor_mode, 
    video_callable=lambda e_idx: record
) if monitor_mode else env
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:154-181](), [notebooks/chapter_09/chapter-09.ipynb:149-176](), [notebooks/chapter_12/chapter-12.ipynb:158-185]()

### Video Recording Workflow

```mermaid
sequenceDiagram
    participant Agent
    participant EnvFactory as "get_make_env_fn()"
    participant Monitor as "gym.wrappers.Monitor"
    participant FS as "File System"
    
    Agent->>EnvFactory: Create env with record=True
    EnvFactory->>Monitor: Wrap environment
    Monitor->>FS: Create temp directory
    
    loop Each Episode
        Agent->>Monitor: env.reset()
        loop Each Step
            Agent->>Monitor: env.step(action)
            Monitor->>Monitor: Render frame
        end
        Monitor->>FS: Write video-{episode}.mp4
        Monitor->>FS: Write video-{episode}.meta.json
    end
    
    Agent->>Monitor: env.close()
    Monitor->>Monitor: Finalize env.videos list
```

The `Monitor` wrapper maintains an `env.videos` list containing tuples of `(video_path, meta_path)` for all recorded episodes. This list is consumed by display functions.

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:575-589](), [notebooks/chapter_09/chapter-09.ipynb:149-176]()

---

## Format Conversion Pipeline

### MP4 to HTML5 Video: `get_videos_html()`

This function embeds MP4 videos directly in notebook cells as HTML5 video elements with base64-encoded data URIs.

```mermaid
graph LR
    Input["env.videos list"]
    Select["Select n_videos<br/>via np.linspace"]
    ReadMP4["io.open(video_path)"]
    Encode["base64.b64encode()"]
    ReadMeta["json.load(meta_path)"]
    BuildHTML["Build video tags"]
    Output["HTML string"]
    
    Input --> Select
    Select --> ReadMP4
    Select --> ReadMeta
    ReadMP4 --> Encode
    Encode --> BuildHTML
    ReadMeta --> BuildHTML
    BuildHTML --> Output
```

**Function Signature:**
```python
def get_videos_html(env_videos, title, max_n_videos=5)
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env_videos` | `list` | - | List of `(video_path, meta_path)` tuples from `env.videos` |
| `title` | `str` | - | Header text for the HTML output |
| `max_n_videos` | `int` | `5` | Maximum number of videos to display |

**Implementation Details:**
- Selects evenly-spaced videos using `np.linspace(0, len(videos)-1, n_videos)`
- Reads raw MP4 bytes with `io.open(video_path, 'r+b').read()`
- Encodes to base64 using `base64.b64encode(video)`
- Extracts episode metadata from JSON companion files
- Generates HTML5 `<video>` tags with embedded data URIs: `data:video/mp4;base64,{encoded}`

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:189-213](), [notebooks/chapter_09/chapter-09.ipynb:184-208](), [notebooks/chapter_12/chapter-12.ipynb:193-217]()

### MP4 to Animated GIF: `get_gif_html()`

This function converts MP4 videos to optimized animated GIFs using external tools (`ffmpeg` and ImageMagick's `convert`), then embeds them as base64-encoded images.

```mermaid
graph TB
    Input["env.videos list"]
    Select["Select n_videos"]
    CheckGIF["os.path.exists(gif_path)?"]
    
    subgraph "Conversion Pipeline"
        FFmpeg["ffmpeg subprocess<br/>MP4 → PPM frames"]
        Pipe["subprocess.PIPE"]
        Convert["convert subprocess<br/>PPM → optimized GIF"]
    end
    
    ReadGIF["io.open(gif_path)"]
    Encode["base64.b64encode()"]
    ReadMeta["json.load(meta_path)"]
    BuildHTML["Build img tags"]
    Output["HTML string"]
    
    Input --> Select
    Select --> CheckGIF
    CheckGIF -->|No| FFmpeg
    FFmpeg --> Pipe
    Pipe --> Convert
    Convert -->|Creates| ReadGIF
    CheckGIF -->|Yes| ReadGIF
    ReadGIF --> Encode
    Select --> ReadMeta
    Encode --> BuildHTML
    ReadMeta --> BuildHTML
    BuildHTML --> Output
```

**Function Signature:**
```python
def get_gif_html(env_videos, title, subtitle_eps=None, max_n_videos=4)
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env_videos` | `list` | - | List of `(video_path, meta_path)` tuples |
| `title` | `str` | - | Header text for the HTML output |
| `subtitle_eps` | `list` | `None` | Optional list to map episode IDs to custom labels |
| `max_n_videos` | `int` | `4` | Maximum number of GIFs to display |

**Conversion Process:**

The function performs two-stage conversion:

1. **FFmpeg Stage:** Converts MP4 to PPM frame sequence
   ```python
   subprocess.Popen(
       ('ffmpeg', '-i', video_path, '-r', '7',
        '-f', 'image2pipe', '-vcodec', 'ppm',
        '-crf', '20', '-vf', 'scale=512:-1', '-'),
       stdout=subprocess.PIPE)
   ```
   - Frame rate: 7 fps (`-r '7'`)
   - Output format: PPM (`-vcodec', 'ppm'`)
   - Scaling: 512 pixels wide, proportional height (`scale=512:-1`)

2. **ImageMagick Stage:** Converts PPM frames to optimized GIF
   ```python
   subprocess.check_output(
       ('convert', '-coalesce', '-delay', '7', '-loop', '0',
        '-fuzz', '2%', '+dither', '-deconstruct',
        '-layers', 'Optimize', '-', gif_path),
       stdin=ps.stdout)
   ```
   - Frame delay: 7/100 seconds (`-delay '7'`)
   - Optimization: Color reduction with 2% fuzz tolerance
   - Layer deconstruction for smaller file size

**Caching:** GIFs are cached at `{video_path_without_ext}.gif`. If the GIF already exists, conversion is skipped.

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:221-272](), [notebooks/chapter_09/chapter-09.ipynb:216-267](), [notebooks/chapter_10/chapter-10.ipynb:217-268]()

---

## Integration with Agent Classes

### Agent Demo Methods

Both display functions are invoked by agent demonstration methods that load trained models and run evaluation episodes with recording enabled.

```mermaid
graph TB
    subgraph "Agent Class Methods"
        DemoLast["demo_last()"]
        DemoProg["demo_progression()"]
        GetCkpts["get_cleaned_checkpoints()"]
    end
    
    subgraph "Execution Flow"
        MakeEnv["make_env_fn(...,<br/>monitor_mode='evaluation',<br/>render=True,<br/>record=True)"]
        LoadModel["policy_model.load_state_dict()"]
        Evaluate["evaluate(model, env,<br/>n_episodes)"]
        CloseEnv["env.close()"]
        AccessVids["env.videos"]
    end
    
    subgraph "Display Generation"
        GetGif["get_gif_html()"]
        HTMLObj["HTML(data=...)"]
    end
    
    DemoLast --> GetCkpts
    DemoProg --> GetCkpts
    GetCkpts --> LoadModel
    
    DemoLast --> MakeEnv
    DemoProg --> MakeEnv
    MakeEnv --> LoadModel
    LoadModel --> Evaluate
    Evaluate --> CloseEnv
    CloseEnv --> AccessVids
    
    AccessVids --> GetGif
    GetGif --> HTMLObj
    
    DemoLast -.->|returns| HTMLObj
    DemoProg -.->|returns| HTMLObj
```

### `demo_last()` Method

Demonstrates the final trained agent by loading the last checkpoint and running evaluation episodes.

**Key Implementation Pattern:**
```python
def demo_last(self, title='Fully-trained {} Agent', 
              n_episodes=3, max_n_videos=3):
    env = self.make_env_fn(**self.make_env_kargs, 
                           monitor_mode='evaluation', 
                           render=True, record=True)
    
    checkpoint_paths = self.get_cleaned_checkpoints()
    last_ep = max(checkpoint_paths.keys())
    self.policy_model.load_state_dict(
        torch.load(checkpoint_paths[last_ep]))
    
    self.evaluate(self.policy_model, env, n_episodes=n_episodes)
    env.close()
    
    data = get_gif_html(env_videos=env.videos, 
                        title=title.format(self.__class__.__name__),
                        max_n_videos=max_n_videos)
    del env
    return HTML(data=data)
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:575-589](), [notebooks/chapter_09/chapter-09.ipynb (DQN class)]()

### `demo_progression()` Method

Shows agent learning progression by loading multiple checkpoints and recording one episode per checkpoint.

**Key Implementation Pattern:**
```python
def demo_progression(self, title='{} Agent progression', 
                     max_n_videos=5):
    env = self.make_env_fn(**self.make_env_kargs, 
                           monitor_mode='evaluation', 
                           render=True, record=True)
    
    checkpoint_paths = self.get_cleaned_checkpoints()
    for i in sorted(checkpoint_paths.keys()):
        self.policy_model.load_state_dict(
            torch.load(checkpoint_paths[i]))
        self.evaluate(self.policy_model, env, n_episodes=1)
    
    env.close()
    data = get_gif_html(env_videos=env.videos, 
                        title=title.format(self.__class__.__name__),
                        subtitle_eps=sorted(checkpoint_paths.keys()),
                        max_n_videos=max_n_videos)
    del env
    return HTML(data=data)
```

The `subtitle_eps` parameter maps video indices to checkpoint episode numbers for accurate labeling.

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:590-605](), [notebooks/chapter_09/chapter-09.ipynb (DQN class)]()

---

## Usage Patterns

### Typical Usage in Notebooks

```python
# Train agent
agent = REINFORCE(...)
agent.train(make_env_fn, make_env_kargs, ...)

# Display fully-trained agent
agent.demo_last(n_episodes=3, max_n_videos=3)

# Display learning progression
agent.demo_progression(max_n_videos=5)
```

The returned `HTML` objects render automatically in Jupyter notebook cells, displaying inline videos or animated GIFs.

### Video Selection Strategy

Both functions use the same selection logic to avoid overwhelming the notebook with too many videos:

```python
n_videos = max(1, min(max_n_videos, len(videos)))
idxs = np.linspace(0, len(videos)-1, n_videos).astype(int) \
       if n_videos > 1 else [-1,]
videos = videos[idxs,...]
```

This ensures:
- At least 1 video is shown (if available)
- At most `max_n_videos` are shown
- Videos are evenly distributed across the recorded episodes
- The last episode is always included (`[-1,]` when only showing one)

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:194-196](), [notebooks/chapter_11/chapter-11.ipynb:226-228]()

---

## Technical Dependencies

### External Tools

| Tool | Purpose | Key Parameters |
|------|---------|----------------|
| `ffmpeg` | Video decoding and frame extraction | `-r 7` (fps), `-vf scale=512:-1` (resize) |
| `convert` (ImageMagick) | GIF optimization | `-layers Optimize`, `-deconstruct`, `-fuzz 2%` |

### Python Libraries

| Module | Usage |
|--------|-------|
| `gym.wrappers.Monitor` | Episode recording |
| `subprocess` | External tool invocation |
| `tempfile` | Temporary directory creation |
| `base64` | Binary-to-text encoding |
| `io` | Binary file reading |
| `json` | Metadata parsing |
| `IPython.display.HTML` | Notebook rendering |

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:79-96](), [notebooks/chapter_09/chapter-09.ipynb:74-91](), [notebooks/chapter_12/chapter-12.ipynb:79-100]()

---

## File System Layout

### Video Storage

```
/tmp/{random_dir}/
├── openaigym.video.{video_id}.video000000.mp4
├── openaigym.video.{video_id}.video000000.meta.json
├── openaigym.video.{video_id}.video000001.mp4
├── openaigym.video.{video_id}.video000001.meta.json
└── ...
```

### Generated GIFs (Cached)

```
/tmp/{random_dir}/
├── openaigym.video.{video_id}.video000000.gif
├── openaigym.video.{video_id}.video000001.gif
└── ...
```

GIF files are created on-demand and persist alongside MP4 files, avoiding redundant conversion on subsequent calls.

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:158](), [notebooks/chapter_11/chapter-11.ipynb:227-234]()

---

## Performance Considerations

### Conversion Overhead

- **MP4 → Base64 HTML:** Fast (direct encoding), typically <100ms per video
- **MP4 → GIF → Base64 HTML:** Slower (requires `ffmpeg` and `convert`), typically 1-3 seconds per video
- **Caching:** GIF conversion results are cached to disk, avoiding repeated processing

### Memory Usage

Base64 encoding increases data size by approximately 33%. Large videos or many simultaneous displays may consume significant memory in the notebook kernel.

### Recommended Practices

1. Use `get_videos_html()` for high-quality playback in notebooks with video codec support
2. Use `get_gif_html()` for static HTML exports or when browser compatibility is critical
3. Limit `max_n_videos` to 3-5 to balance demonstration value with performance
4. Call `env.close()` and `del env` promptly to release file handles and temporary storage

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:575-605](), [notebooks/chapter_09/chapter-09.ipynb (agent demo methods)]()

---

# Page: Algorithm Implementation Patterns

# Algorithm Implementation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)
- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This document describes common implementation patterns used across all reinforcement learning algorithms in the codebase, from classical tabular methods (Chapters 5-7) to deep RL implementations (Chapters 8-12). It provides a reference for understanding the structural conventions and design patterns that enable consistent, maintainable algorithm implementations.

For environment setup and wrappers, see [Environment Wrappers and Utilities](#6). For specific algorithm implementations, see [Classical Reinforcement Learning](#3) for tabular methods and [Deep Reinforcement Learning](#4) for neural network-based approaches.

---

## Common Structural Elements

All algorithm implementations in this codebase follow consistent organizational patterns regardless of whether they use tabular representations or neural networks.

### Configuration and Setup

Every algorithm implementation begins with standard imports and configuration:

```python
LEAVE_PRINT_EVERY_N_SECS  # Progress reporting interval
ERASE_LINE                # Terminal control for clean output
EPS                       # Numerical stability epsilon
BEEP                      # Audio notification on completion
RESULTS_DIR               # Base directory for saving results
SEEDS                     # Standard random seeds for reproducibility
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:93-99](), [notebooks/chapter_11/chapter-11.ipynb:98-104](), [notebooks/chapter_12/chapter-12.ipynb:102-108]()

### Environment Factory Pattern

All implementations use the `get_make_env_fn` factory function to create environments with consistent configuration:

| Parameter | Purpose |
|-----------|---------|
| `env_name` | Gym environment identifier |
| `seed` | Random seed for reproducibility |
| `render` | Rendering mode |
| `record` | Whether to record videos |
| `unwrapped` | Access to unwrapped environment |
| `monitor_mode` | Gym Monitor configuration |
| `inner_wrappers` | Wrappers applied before Monitor |
| `outer_wrappers` | Wrappers applied after Monitor |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:149-176](), [notebooks/chapter_11/chapter-11.ipynb:154-181]()

---

## Training Loop Structure

### Episode-Based Training Loop

Most algorithms follow an episode-based training pattern with periodic evaluation and checkpointing.

```mermaid
graph TB
    Start["Training Start"] --> InitAgent["Initialize Agent<br/>(model, optimizer, buffer)"]
    InitAgent --> EpisodeLoop["Episode Loop<br/>(e = 0 to n_episodes)"]
    
    EpisodeLoop --> ResetEnv["env.reset()"]
    ResetEnv --> StepLoop["Step Loop<br/>(until done)"]
    
    StepLoop --> SelectAction["agent.select_action(state)"]
    SelectAction --> EnvStep["env.step(action)"]
    EnvStep --> StoreExp["Store Experience<br/>(buffer or trajectory)"]
    StoreExp --> UpdateState["state = next_state"]
    UpdateState --> CheckDone{"done?"}
    
    CheckDone -->|No| StepLoop
    CheckDone -->|Yes| Optimize["optimize_model()"]
    
    Optimize --> UpdateTarget["Update Target Networks<br/>(if applicable)"]
    UpdateTarget --> TrackMetrics["Track Metrics<br/>(rewards, returns, duration)"]
    
    TrackMetrics --> CheckEval{"e % eval_freq == 0?"}
    CheckEval -->|Yes| Evaluate["evaluate()<br/>Record Performance"]
    CheckEval -->|No| CheckSave
    Evaluate --> CheckSave{"e % save_freq == 0?"}
    
    CheckSave -->|Yes| SaveCheckpoint["save_checkpoint()"]
    CheckSave -->|No| CheckComplete
    SaveCheckpoint --> CheckComplete{"e < n_episodes?"}
    
    CheckComplete -->|Yes| EpisodeLoop
    CheckComplete -->|No| End["Training Complete"]
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-300](), [notebooks/chapter_11/chapter-11.ipynb:1-300]()

### Core Training Methods

#### Interaction Step Pattern

The `interaction_step` method encapsulates the agent-environment interaction cycle:

```python
def interaction_step(self, state, env):
    """
    Returns: (state, action, reward, next_state, done)
    """
    action = self.training_strategy.select_action(...)
    next_state, reward, done, _ = env.step(action)
    self.replay_buffer.store((state, action, reward, next_state, done))
    return next_state, reward, done
```

This pattern appears in all deep RL agents (DQN, DDQN, DDPG, etc.) and provides a consistent interface for stepping through episodes.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:280-350](), [notebooks/chapter_10/chapter-10.ipynb:280-350]()

#### Optimization Pattern

The `optimize_model` method implements the learning update and follows a consistent structure:

1. Check if sufficient experiences are available
2. Sample batch from replay buffer (for off-policy) or use collected trajectory (for on-policy)
3. Compute loss (TD error, policy gradient, actor-critic loss)
4. Backpropagate and update parameters
5. Return loss for tracking

```mermaid
graph LR
    CheckBuffer["Check Buffer<br/>len(buffer) > batch_size"] --> Sample["Sample Batch<br/>experiences = buffer.sample()"]
    Sample --> ComputeLoss["Compute Loss<br/>(TD error, PG loss, etc.)"]
    ComputeLoss --> Backward["optimizer.zero_grad()<br/>loss.backward()"]
    Backward --> ClipGrad["Gradient Clipping<br/>(optional)"]
    ClipGrad --> Update["optimizer.step()"]
    Update --> ReturnLoss["return loss.item()"]
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:350-450](), [notebooks/chapter_11/chapter-11.ipynb:350-450]()

### Tabular vs Deep RL Loop Differences

| Aspect | Tabular Methods | Deep RL Methods |
|--------|----------------|-----------------|
| **State Representation** | Direct indexing `Q[s][a]` | Neural network `model.forward(state)` |
| **Update Mechanism** | In-place value updates | Gradient descent via backpropagation |
| **Experience Storage** | Episode trajectories or online | Replay buffer (off-policy) or trajectories (on-policy) |
| **Convergence Tracking** | RMSE vs optimal values | Loss curves and performance metrics |
| **Target Updates** | Not applicable | Periodic target network synchronization |

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:1-500](), [notebooks/chapter_09/chapter-09.ipynb:1-500]()

---

## Model Checkpointing and Evaluation

### Checkpoint Management

All deep RL implementations use a consistent checkpointing pattern with the following structure:

```mermaid
graph TB
    SaveCall["save_checkpoint(episode)"] --> CreateDict["Build Checkpoint Dict"]
    
    CreateDict --> AddModel["model_state_dict:<br/>online_model.state_dict()"]
    CreateDict --> AddOptim["optimizer_state_dict:<br/>optimizer.state_dict()"]
    CreateDict --> AddReplay["replay_buffer:<br/>buffer state"]
    CreateDict --> AddMetrics["metrics:<br/>episode_rewards, etc."]
    
    AddModel --> SaveFile["torch.save(checkpoint,<br/>f'checkpoint_dir/model.{ep}.tar')"]
    AddOptim --> SaveFile
    AddReplay --> SaveFile
    AddMetrics --> SaveFile
    
    SaveFile --> CleanOld["get_cleaned_checkpoints()<br/>Remove old checkpoints"]
    CleanOld --> KeepRecent["Keep only recent<br/>+ periodic milestones"]
```

**Checkpoint Dictionary Structure:**
```python
checkpoint = {
    'episode': episode,
    'model_state_dict': self.online_model.state_dict(),
    'optimizer_state_dict': self.optimizer.state_dict(),
    'replay_buffer': self.replay_buffer,
    # Additional algorithm-specific state
}
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:450-550](), [notebooks/chapter_10/chapter-10.ipynb:450-550]()

### Checkpoint Cleaning Strategy

The `get_cleaned_checkpoints` function implements an intelligent retention policy:

```python
def get_cleaned_checkpoints(checkpoint_dir, n_checkpoints=4):
    """
    Keep:
    - The most recent checkpoint (always)
    - Evenly distributed historical checkpoints
    
    Returns: List of checkpoint paths to keep
    """
```

This ensures:
- Recent progress is preserved for continuation
- Long-term training trajectory is visible
- Disk space is managed efficiently

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:550-600]()

### Evaluation Pattern

The `evaluate` method provides consistent performance assessment:

```mermaid
graph LR
    EvalStart["evaluate(env, n_episodes)"] --> DisableExplore["Disable Exploration<br/>(greedy/deterministic)"]
    DisableExplore --> RunEpisodes["Run n_episodes"]
    RunEpisodes --> CollectMetrics["Collect Metrics:<br/>- Total rewards<br/>- Episode lengths<br/>- Success rates"]
    CollectMetrics --> ComputeStats["Compute Statistics:<br/>- Mean<br/>- Std<br/>- Min/Max"]
    ComputeStats --> EnableExplore["Re-enable Exploration"]
    EnableExplore --> ReturnResults["return eval_metrics"]
```

**Key Properties:**
- Uses deterministic/greedy action selection (no exploration)
- Runs multiple episodes for statistical validity
- Returns aggregate statistics (mean, std)
- Temporarily disables training-mode behaviors

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:600-700]()

### Demonstration and Visualization

Two methods provide visual feedback on agent performance:

#### `demo_last`
Records the most recently trained agent:
```python
def demo_last(self, env, n_episodes=1):
    """Records video of the final agent"""
    env = self.make_env_fn(record=True)
    # Run episodes with recording enabled
```

#### `demo_progression`
Shows learning progression by loading historical checkpoints:
```python
def demo_progression(self, env, checkpoints):
    """Records videos at different training stages"""
    for checkpoint_path in checkpoints:
        self.online_model.load_state_dict(...)
        # Record episodes at this stage
```

Both methods use `get_gif_html` or `get_videos_html` to embed results in notebooks.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:700-800](), [notebooks/chapter_11/chapter-11.ipynb:700-800]()

---

## Network Update Strategies

### Target Network Pattern

Deep RL algorithms that use target networks (DQN, DDQN, Dueling DQN, DDPG, TD3, SAC) maintain separate online and target networks to stabilize learning.

```mermaid
graph TB
    subgraph OnlineNetwork["Online Network"]
        Online["online_model"]
        OnlineOpt["optimizer"]
    end
    
    subgraph TargetNetwork["Target Network"]
        Target["target_model"]
    end
    
    Experience["Experience Sampling"] --> ComputeLoss["Compute TD Target:<br/>r + γ * target_model(s')"]
    ComputeLoss --> UpdateOnline["Update online_model<br/>via gradient descent"]
    
    UpdateOnline --> CheckUpdate{"episode %<br/>target_update_freq == 0"}
    
    CheckUpdate -->|Yes Hard Update| HardUpdate["target_model.load_state_dict(<br/>online_model.state_dict())"]
    CheckUpdate -->|Yes Soft Update| SoftUpdate["θ_target = τ*θ_online +<br/>(1-τ)*θ_target"]
    
    CheckUpdate -->|No| Continue["Continue Training"]
    HardUpdate --> Continue
    SoftUpdate --> Continue
```

### Hard Update (DQN Family)

Used in DQN, DDQN, and Dueling DQN implementations:

```python
class DQN:
    def __init__(self, ..., target_update_freq=10):
        self.online_model = FCQ(...)
        self.target_model = FCQ(...)
        self.target_update_freq = target_update_freq
        
    def optimize_model(self, experiences):
        # ... compute loss using target_model ...
        
        if self.episode % self.target_update_freq == 0:
            self.target_model.load_state_dict(
                self.online_model.state_dict()
            )
```

**Characteristics:**
- Complete parameter replacement at intervals
- `target_update_freq` typically 10-100 episodes
- Provides stability but creates discontinuities

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:280-400](), [notebooks/chapter_10/chapter-10.ipynb:280-400]()

### Soft Update (Actor-Critic Algorithms)

Used in DDPG, TD3, and SAC implementations:

```python
class DDPG:
    def __init__(self, ..., tau=0.005):
        self.online_q_net = FCQV(...)
        self.target_q_net = FCQV(...)
        self.tau = tau
        
    def update_target_networks(self):
        """Polyak averaging"""
        for target, online in zip(
            self.target_q_net.parameters(),
            self.online_q_net.parameters()
        ):
            target.data.copy_(
                self.tau * online.data + 
                (1.0 - self.tau) * target.data
            )
```

**Characteristics:**
- Gradual parameter blending every step
- `tau` typically 0.001-0.01 (1% to 10% online, 90% to 99% target)
- Smooth learning curves without discontinuities
- More stable for continuous control

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:400-500]()

### Update Strategy Comparison

| Algorithm | Update Type | Frequency | Tau/Freq Value | Use Case |
|-----------|-------------|-----------|----------------|----------|
| DQN | Hard | Every N episodes | freq=10 | Discrete action spaces |
| DDQN | Hard | Every N episodes | freq=10 | Discrete, reduces overestimation |
| Dueling DQN | Hard | Every N episodes | freq=10 | Discrete, complex state values |
| DDPG | Soft | Every step | tau=0.005 | Continuous control |
| TD3 | Soft | Every step | tau=0.005 | Continuous, stabilized |
| SAC | Soft | Every step | tau=0.005 | Continuous, entropy regularized |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-100](), [notebooks/chapter_10/chapter-10.ipynb:1-100](), [notebooks/chapter_12/chapter-12.ipynb:1-100]()

### Parameter Synchronization Methods

```mermaid
graph LR
    subgraph HardUpdateMethod["Hard Update (DQN)"]
        HardSource["online_model.state_dict()"]
        HardTarget["target_model"]
        HardSource -->|"load_state_dict()"| HardTarget
    end
    
    subgraph SoftUpdateMethod["Soft Update (DDPG)"]
        SoftOnline["online_params"]
        SoftTarget["target_params"]
        SoftCalc["θ_new = τ*θ_online +<br/>(1-τ)*θ_target"]
        SoftOnline --> SoftCalc
        SoftTarget --> SoftCalc
        SoftCalc -->|"data.copy_()"| SoftTarget
    end
```

**Implementation Details:**

Hard update implementation:
```python
# Complete replacement
self.target_model.load_state_dict(
    self.online_model.state_dict()
)
```

Soft update implementation:
```python
# Polyak averaging for each parameter
for target_param, online_param in zip(
    target_network.parameters(), 
    online_network.parameters()
):
    target_param.data.copy_(
        tau * online_param.data + 
        (1 - tau) * target_param.data
    )
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:350-400](), [notebooks/chapter_12/chapter-12.ipynb:450-500]()

---

## Metrics Tracking and Persistence

### Metrics Collection Pattern

All implementations track performance metrics during training:

```python
# Episode-level tracking
episode_rewards = []      # Total reward per episode
episode_durations = []    # Steps per episode
episode_losses = []       # Average loss per episode

# Aggregate statistics
max_rewards = []          # Maximum achieved reward
mean_rewards = []         # Moving average rewards
success_rates = []        # Task-specific success metrics
```

### Results Persistence

Training results are saved as NumPy arrays in standardized locations:

```
results/
├── dqn/
│   ├── max_rt.npy       # Maximum returns
│   ├── mean_rt.npy      # Mean returns
│   └── mean_sec.npy     # Mean durations (seconds)
├── ddqn/
│   ├── max_rt.npy
│   └── ...
├── per/
│   ├── max_rt.npy
│   └── ...
└── ddpg/
    ├── max_rt.npy
    └── ...
```

**Naming Convention:**
- `max_rt` - Maximum return (cumulative reward)
- `mean_rt` - Mean return
- `min_rt` - Minimum return
- `mean_sec` - Mean episode duration in seconds
- `max_sec` - Maximum duration
- `min_sec` - Minimum duration

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:800-900](), [notebooks/chapter_10/chapter-10.ipynb:800-900]()

### Loading Results for Analysis

Separate analysis notebooks load these results for comparative visualization:

```python
# Load results from multiple algorithms
dqn_results = np.load('results/dqn/max_rt.npy')
ddqn_results = np.load('results/ddqn/max_rt.npy')
per_results = np.load('results/per/max_rt.npy')

# Plot comparative learning curves
plt.plot(dqn_results, label='DQN')
plt.plot(ddqn_results, label='Double DQN')
plt.plot(per_results, label='PER')
```

This separation of training and analysis enables:
- Iterative analysis without re-training
- Cross-algorithm comparisons
- Reproducible research workflows

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:900-1000](), [notebooks/chapter_10/chapter-10.ipynb:900-1000]()

---

## Code Organization Patterns

### Neural Network Architecture Pattern

All neural network models follow a consistent structure:

```python
class FCQ(nn.Module):
    def __init__(self, input_dim, output_dim, hidden_dims=(32,32), 
                 activation_fc=F.relu):
        super(FCQ, self).__init__()
        
        # Store configuration
        self.activation_fc = activation_fc
        
        # Build layers
        self.input_layer = nn.Linear(input_dim, hidden_dims[0])
        self.hidden_layers = nn.ModuleList([...])
        self.output_layer = nn.Linear(hidden_dims[-1], output_dim)
        
        # Device management
        self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
        self.to(self.device)
    
    def _format(self, state):
        """Convert numpy/list to tensor on correct device"""
        ...
    
    def forward(self, state):
        """Forward pass through network"""
        x = self._format(state)
        x = self.activation_fc(self.input_layer(x))
        for layer in self.hidden_layers:
            x = self.activation_fc(layer(x))
        return self.output_layer(x)
```

**Key Components:**
- `__init__`: Network architecture definition
- `_format`: Input preprocessing and device placement
- `forward`: Forward propagation
- `device`: Automatic GPU/CPU selection

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:278-330](), [notebooks/chapter_10/chapter-10.ipynb:283-335]()

### Action Selection Strategy Pattern

Exploration strategies are encapsulated in separate classes:

```python
class EGreedyStrategy:
    def __init__(self, epsilon=0.1):
        self.epsilon = epsilon
    
    def select_action(self, model, state):
        if np.random.rand() < self.epsilon:
            return random.choice(actions)  # Explore
        else:
            return model(state).argmax()    # Exploit
```

Common strategies implemented:
- `GreedyStrategy` - Pure exploitation
- `EGreedyStrategy` - ε-greedy with fixed epsilon
- `EGreedyLinearStrategy` - Linear epsilon decay
- `EGreedyExpStrategy` - Exponential epsilon decay
- `SoftMaxStrategy` - Boltzmann exploration
- `NormalNoiseStrategy` - Gaussian noise for continuous actions
- `OrnsteinUhlenbeckNoiseStrategy` - Temporally correlated noise

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:330-450](), [notebooks/chapter_12/chapter-12.ipynb:330-450]()

### Replay Buffer Pattern

Off-policy algorithms use replay buffers with a standard interface:

```python
class ReplayBuffer:
    def __init__(self, max_size=10000):
        self.buffer = deque(maxlen=max_size)
    
    def store(self, experience):
        """Add experience tuple"""
        self.buffer.append(experience)
    
    def sample(self, batch_size):
        """Sample random batch"""
        return random.sample(self.buffer, batch_size)
    
    def __len__(self):
        return len(self.buffer)
```

Specialized versions:
- `PrioritizedReplayBuffer` - Importance-based sampling (PER)
- Standard `ReplayBuffer` - Uniform random sampling

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:450-550](), [notebooks/chapter_10/chapter-10.ipynb:450-550]()

---

## Summary

The codebase demonstrates consistent implementation patterns across all algorithms:

1. **Training Structure**: Episode-based loops with `interaction_step` and `optimize_model` methods
2. **Checkpointing**: Standardized checkpoint dictionaries with intelligent retention policies
3. **Evaluation**: Separate deterministic evaluation with statistical aggregation
4. **Network Updates**: Hard updates for DQN family, soft updates for actor-critic methods
5. **Metrics**: Consistent tracking and persistence in `results/` directory
6. **Code Organization**: Modular networks, strategies, and buffers with clear interfaces

These patterns enable:
- Easy algorithm comparison and experimentation
- Reproducible research with consistent seeding
- Efficient debugging through standardized structures
- Clean separation of training and analysis phases

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:1-1000](), [notebooks/chapter_10/chapter-10.ipynb:1-1000](), [notebooks/chapter_11/chapter-11.ipynb:1-1000](), [notebooks/chapter_12/chapter-12.ipynb:1-1000]()

---

# Page: Training Loop Structure

# Training Loop Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



This page documents the standard training loop structure used across all deep RL algorithm implementations in chapters 8-12. The training loop orchestrates the iterative process of agent-environment interaction, experience collection, model optimization, and evaluation. For environment setup and wrappers, see [Environment Creation and Configuration](#6.1). For model persistence and evaluation methods, see [Model Checkpointing and Evaluation](#7.2).

---

## Overview

All agent classes (`REINFORCE`, `DQN`, `DDQN`, `DuelingDDQN`, `DDPG`, etc.) implement a consistent training loop architecture with four primary components:

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| **Episode Loop** | Iterates through training episodes | `train()` outer loop |
| **Step Loop** | Manages within-episode timesteps | `train()` inner loop with `count()` |
| **Interaction** | Agent-environment interaction | `interaction_step()` |
| **Optimization** | Neural network updates | `optimize_model()` |

---

## Standard Training Loop Flow

```mermaid
graph TB
    train["train()<br/>(main entry point)"]
    init["Initialization<br/>• env creation<br/>• seed setting<br/>• model creation<br/>• optimizer creation<br/>• replay buffer setup"]
    episode_loop["Episode Loop<br/>for episode in range(1, max_episodes+1)"]
    reset_env["env.reset()<br/>Initialize episode metrics"]
    step_loop["Step Loop<br/>for step in count()"]
    interact["interaction_step()<br/>• select action<br/>• env.step()<br/>• store experience<br/>• update metrics"]
    check_warmup["len(replay_buffer) > min_samples?"]
    sample["replay_buffer.sample()"]
    optimize["optimize_model()<br/>• compute loss<br/>• backward()<br/>• clip gradients<br/>• optimizer.step()"]
    update_target["Update target network?<br/>(every N steps)"]
    call_update["update_network() or<br/>update_networks()"]
    terminal["is_terminal?"]
    stats["Episode Statistics<br/>• episode_elapsed<br/>• training_time"]
    evaluate["evaluate()<br/>greedy policy evaluation"]
    checkpoint["save_checkpoint()"]
    check_stop["Check stopping conditions<br/>• max_minutes<br/>• goal_mean_100_reward<br/>• max_episodes"]
    cleanup["env.close()<br/>get_cleaned_checkpoints()"]
    
    train --> init
    init --> episode_loop
    episode_loop --> reset_env
    reset_env --> step_loop
    step_loop --> interact
    interact --> check_warmup
    check_warmup -->|Yes| sample
    check_warmup -->|No| update_target
    sample --> optimize
    optimize --> update_target
    update_target -->|Yes| call_update
    update_target -->|No| terminal
    call_update --> terminal
    terminal -->|No| step_loop
    terminal -->|Yes| stats
    stats --> evaluate
    evaluate --> checkpoint
    checkpoint --> check_stop
    check_stop -->|Continue| episode_loop
    check_stop -->|Stop| cleanup
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb](), [notebooks/chapter_11/chapter-11.ipynb](), [notebooks/chapter_12/chapter-12.ipynb]()

---

## Train Method Signature

All agent classes implement a `train()` method with a consistent signature:

```python
def train(self, make_env_fn, make_env_kargs, seed, gamma, 
          max_minutes, max_episodes, goal_mean_100_reward)
```

**Parameters:**
- `make_env_fn`: Environment factory function
- `make_env_kargs`: Keyword arguments for environment creation
- `seed`: Random seed for reproducibility
- `gamma`: Discount factor
- `max_minutes`: Maximum wall-clock training time
- `max_episodes`: Maximum number of episodes
- `goal_mean_100_reward`: Target performance for early stopping

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:672-677](), [notebooks/chapter_11/chapter-11.ipynb:432-433](), [notebooks/chapter_12/chapter-12.ipynb:627-628]()

---

## Initialization Phase

The `train()` method begins by initializing all necessary components:

```mermaid
graph LR
    start["train() called"]
    timing["training_start = time.time()<br/>last_debug_time = float('-inf')"]
    checkpoint_dir["checkpoint_dir = tempfile.mkdtemp()"]
    store_args["Store training arguments<br/>• make_env_fn<br/>• seed<br/>• gamma"]
    create_env["env = make_env_fn(**make_env_kargs, seed=seed)"]
    set_seeds["torch.manual_seed(seed)<br/>np.random.seed(seed)<br/>random.seed(seed)"]
    extract_dims["nS = env.observation_space.shape[0]<br/>nA = env.action_space.n or shape[0]"]
    init_metrics["Initialize metric lists<br/>• episode_timestep<br/>• episode_reward<br/>• episode_seconds<br/>• evaluation_scores<br/>• episode_exploration"]
    create_models["Create neural networks<br/>• online_model<br/>• target_model (if applicable)<br/>• policy_model (actor-critic)<br/>• value_model (actor-critic)"]
    create_opts["Create optimizers<br/>• value_optimizer<br/>• policy_optimizer (if applicable)"]
    create_buffer["replay_buffer = replay_buffer_fn()<br/>(off-policy only)"]
    create_strat["training_strategy = training_strategy_fn()<br/>evaluation_strategy = evaluation_strategy_fn()"]
    result_array["result = np.empty((max_episodes, 5))<br/>result[:] = np.nan"]
    
    start --> timing
    timing --> checkpoint_dir
    checkpoint_dir --> store_args
    store_args --> create_env
    create_env --> set_seeds
    set_seeds --> extract_dims
    extract_dims --> init_metrics
    init_metrics --> create_models
    create_models --> create_opts
    create_opts --> create_buffer
    create_buffer --> create_strat
    create_strat --> result_array
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:678-705](), [notebooks/chapter_11/chapter-11.ipynb:434-458](), [notebooks/chapter_12/chapter-12.ipynb:629-664]()

---

## Episode Loop Structure

Each episode follows a standardized pattern:

```mermaid
graph TB
    episode_start["Episode Loop Iteration<br/>episode_start = time.time()"]
    reset["state = env.reset()<br/>is_terminal = False"]
    init_metrics["episode_reward.append(0.0)<br/>episode_timestep.append(0.0)<br/>episode_exploration.append(0.0)"]
    step_loop["Step Loop<br/>for step in count()"]
    interaction["state, is_terminal = interaction_step(state, env)"]
    warmup_check{"len(replay_buffer) ><br/>batch_size * n_warmup_batches?"}
    sample_opt["experiences = replay_buffer.sample()<br/>experiences = model.load(experiences)<br/>optimize_model(experiences)"]
    target_check{"np.sum(episode_timestep) %<br/>update_target_every_steps == 0?"}
    update_net["update_network() or<br/>update_networks()"]
    term_check{"is_terminal?"}
    gc_collect["gc.collect()"]
    calc_elapsed["episode_elapsed = time.time() - episode_start<br/>training_time += episode_elapsed"]
    eval_agent["evaluation_score, _ = evaluate(model, env)"]
    save_ckpt["save_checkpoint(episode-1, model)"]
    calc_stats["Calculate statistics<br/>• mean_10_reward<br/>• mean_100_reward<br/>• mean_100_eval_score<br/>• mean_100_exp_rat"]
    debug_print["Print debug message<br/>(every LEAVE_PRINT_EVERY_N_SECS)"]
    check_stop{"Training complete?<br/>• reached_max_minutes<br/>• reached_max_episodes<br/>• reached_goal_mean_reward"}
    
    episode_start --> reset
    reset --> init_metrics
    init_metrics --> step_loop
    step_loop --> interaction
    interaction --> warmup_check
    warmup_check -->|Yes| sample_opt
    warmup_check -->|No| target_check
    sample_opt --> target_check
    target_check -->|Yes| update_net
    target_check -->|No| term_check
    update_net --> term_check
    term_check -->|No| step_loop
    term_check -->|Yes| gc_collect
    gc_collect --> calc_elapsed
    calc_elapsed --> eval_agent
    eval_agent --> save_ckpt
    save_ckpt --> calc_stats
    calc_stats --> debug_print
    debug_print --> check_stop
    check_stop -->|Continue| episode_start
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:706-751](), [notebooks/chapter_11/chapter-11.ipynb:459-528](), [notebooks/chapter_12/chapter-12.ipynb:665-716]()

---

## Interaction Step Pattern

The `interaction_step()` method encapsulates a single agent-environment interaction:

```mermaid
graph LR
    start["interaction_step(state, env)"]
    warmup{"len(replay_buffer) <<br/>batch_size * n_warmup_batches?"}
    select_action["action = training_strategy.select_action()<br/>• model: online_model or policy_model<br/>• state: current state<br/>• max_exploration: warmup flag (DDPG)"]
    env_step["new_state, reward, is_terminal, info = env.step(action)"]
    check_truncate["is_truncated = 'TimeLimit.truncated' in info<br/>is_failure = is_terminal and not is_truncated"]
    create_exp["experience = (state, action, reward, new_state, float(is_failure))"]
    store["replay_buffer.store(experience)"]
    update_metrics["episode_reward[-1] += reward<br/>episode_timestep[-1] += 1<br/>episode_exploration[-1] += exploration_metric"]
    return_state["return new_state, is_terminal"]
    
    start --> select_action
    select_action --> env_step
    env_step --> check_truncate
    check_truncate --> create_exp
    create_exp --> store
    store --> update_metrics
    update_metrics --> return_state
```

**Key Implementation Details:**

| Algorithm Type | Action Selection | Experience Storage | Exploration Metric |
|----------------|------------------|--------------------|--------------------|
| **Off-Policy (DQN variants)** | `training_strategy.select_action(online_model, state)` | Store in `replay_buffer` | `int(training_strategy.exploratory_action_taken)` |
| **Off-Policy (DDPG)** | `training_strategy.select_action(online_policy_model, state, max_exploration)` | Store in `replay_buffer` | `training_strategy.ratio_noise_injected` |
| **On-Policy (REINFORCE)** | `policy_model.full_pass(state)` returns `action, is_exploratory, logpa, entropy` | Append to episode lists (`logpas`, `rewards`) | `int(is_exploratory)` |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:657-669](), [notebooks/chapter_11/chapter-11.ipynb:419-430](), [notebooks/chapter_12/chapter-12.ipynb:596-609]()

---

## Model Optimization Patterns

### Off-Policy Optimization (DQN, DDQN, DDPG)

```mermaid
graph TB
    start["optimize_model(experiences)"]
    unpack["states, actions, rewards, next_states, is_terminals = experiences"]
    batch_size["batch_size = len(is_terminals)"]
    
    subgraph "Value-Based (DQN/DDQN)"
        dqn_target["argmax_a_q_sp = online_model(next_states).max(1)[1]<br/>max_a_q_sp = target_model(next_states)[arange, argmax_a_q_sp]"]
        dqn_compute["target_q_sa = rewards + gamma * max_a_q_sp * (1 - is_terminals)<br/>q_sa = online_model(states).gather(1, actions)"]
        dqn_loss["td_error = q_sa - target_q_sa.detach()<br/>value_loss = td_error.pow(2).mul(0.5).mean()"]
    end
    
    subgraph "Actor-Critic (DDPG)"
        ddpg_value["argmax_a_q_sp = target_policy_model(next_states)<br/>max_a_q_sp = target_value_model(next_states, argmax_a_q_sp)<br/>target_q_sa = rewards + gamma * max_a_q_sp * (1 - is_terminals)<br/>q_sa = online_value_model(states, actions)"]
        ddpg_value_loss["td_error = q_sa - target_q_sa.detach()<br/>value_loss = td_error.pow(2).mul(0.5).mean()"]
        ddpg_value_opt["value_optimizer.zero_grad()<br/>value_loss.backward()<br/>clip_grad_norm_(online_value_model, max_grad_norm)<br/>value_optimizer.step()"]
        ddpg_policy["argmax_a_q_s = online_policy_model(states)<br/>max_a_q_s = online_value_model(states, argmax_a_q_s)<br/>policy_loss = -max_a_q_s.mean()"]
        ddpg_policy_opt["policy_optimizer.zero_grad()<br/>policy_loss.backward()<br/>clip_grad_norm_(online_policy_model, max_grad_norm)<br/>policy_optimizer.step()"]
    end
    
    backprop["optimizer.zero_grad()<br/>loss.backward()<br/>torch.nn.utils.clip_grad_norm_(model.parameters(), max_gradient_norm)<br/>optimizer.step()"]
    
    start --> unpack
    unpack --> batch_size
    batch_size --> dqn_target
    dqn_target --> dqn_compute
    dqn_compute --> dqn_loss
    dqn_loss --> backprop
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:638-656](), [notebooks/chapter_10/chapter-10.ipynb:638-656](), [notebooks/chapter_12/chapter-12.ipynb:571-594]()

### On-Policy Optimization (REINFORCE)

```mermaid
graph TB
    start["optimize_model()<br/>(called after episode completes)"]
    calc_returns["T = len(rewards)<br/>discounts = logspace(0, T, num=T, base=gamma)<br/>returns = [sum(discounts[:T-t] * rewards[t:]) for t in range(T)]"]
    to_tensor["discounts = FloatTensor(discounts).unsqueeze(1)<br/>returns = FloatTensor(returns).unsqueeze(1)<br/>logpas = torch.cat(logpas)"]
    policy_loss["policy_loss = -(discounts * returns * logpas).mean()"]
    optimize["policy_optimizer.zero_grad()<br/>policy_loss.backward()<br/>policy_optimizer.step()"]
    
    start --> calc_returns
    calc_returns --> to_tensor
    to_tensor --> policy_loss
    policy_loss --> optimize
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:405-417]()

---

## Target Network Updates

Algorithms with target networks periodically synchronize them with the online networks:

### Soft Update (DDPG, SAC)

Used in continuous control algorithms, updated every step or every few steps:

```python
def update_networks(self, tau=None):
    tau = self.tau if tau is None else tau
    for target, online in zip(self.target_value_model.parameters(), 
                              self.online_value_model.parameters()):
        target_ratio = (1.0 - tau) * target.data
        online_ratio = tau * online.data
        mixed_weights = target_ratio + online_ratio
        target.data.copy_(mixed_weights)
    # Repeat for policy model
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:611-625]()

### Periodic Update (DQN, DDQN)

Used in value-based algorithms, updated every `update_target_every_steps`:

```python
def update_network(self, tau=None):
    tau = self.tau if tau is None else tau
    for target, online in zip(self.target_model.parameters(), 
                              self.online_model.parameters()):
        target_ratio = (1.0 - tau) * target.data
        online_ratio = tau * online.data
        mixed_weights = target_ratio + online_ratio
        target.data.copy_(mixed_weights)
```

The update is triggered by:
```python
if np.sum(self.episode_timestep) % self.update_target_every_steps == 0:
    self.update_network()
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:669-678](), [notebooks/chapter_10/chapter-10.ipynb:669-676]()

---

## Episode Statistics and Monitoring

The training loop tracks and displays multiple metrics:

```mermaid
graph LR
    calc["Calculate Statistics"]
    total["total_step = int(np.sum(episode_timestep))"]
    recent["mean_10_reward = np.mean(episode_reward[-10:])<br/>std_10_reward = np.std(episode_reward[-10:])"]
    rolling["mean_100_reward = np.mean(episode_reward[-100:])<br/>std_100_reward = np.std(episode_reward[-100:])"]
    eval_stat["mean_100_eval_score = np.mean(evaluation_scores[-100:])<br/>std_100_eval_score = np.std(evaluation_scores[-100:])"]
    explore["lst_100_exp_rat = episode_exploration[-100:] / episode_timestep[-100:]<br/>mean_100_exp_rat = np.mean(lst_100_exp_rat)"]
    store["result[episode-1] = [total_step, mean_100_reward,<br/>                        mean_100_eval_score, training_time,<br/>                        wallclock_elapsed]"]
    format_msg["debug_message = 'el {elapsed}, ep {episode:04}, ts {total_step:06},<br/>                ar 10 {mean_10}±{std_10}, 100 {mean_100}±{std_100},<br/>                ex 100 {mean_exp}±{std_exp}, ev {eval}±{eval_std}'"]
    print_msg["print(debug_message)<br/>(every LEAVE_PRINT_EVERY_N_SECS or at episode end)"]
    
    calc --> total
    total --> recent
    recent --> rolling
    rolling --> eval_stat
    eval_stat --> explore
    explore --> store
    store --> format_msg
    format_msg --> print_msg
```

**Tracked Metrics:**

| Metric | Description | Storage |
|--------|-------------|---------|
| `episode_reward` | Cumulative reward per episode | List, updated in `interaction_step()` |
| `episode_timestep` | Steps per episode | List, updated in `interaction_step()` |
| `episode_seconds` | Wall-clock time per episode | List, updated after episode ends |
| `evaluation_scores` | Greedy evaluation results | List, updated via `evaluate()` |
| `episode_exploration` | Exploration rate per episode | List, updated in `interaction_step()` |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:752-779](), [notebooks/chapter_11/chapter-11.ipynb:484-520]()

---

## Early Stopping Conditions

Training terminates when any of three conditions are met:

```python
reached_debug_time = time.time() - last_debug_time >= LEAVE_PRINT_EVERY_N_SECS
reached_max_minutes = wallclock_elapsed >= max_minutes * 60
reached_max_episodes = episode >= max_episodes
reached_goal_mean_reward = mean_100_eval_score >= goal_mean_100_reward

training_is_over = reached_max_minutes or \
                   reached_max_episodes or \
                   reached_goal_mean_reward

if training_is_over:
    if reached_max_minutes: print(u'--> reached_max_minutes ✕')
    if reached_max_episodes: print(u'--> reached_max_episodes ✕')
    if reached_goal_mean_reward: print(u'--> reached_goal_mean_reward ✓')
    break
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:780-790](), [notebooks/chapter_11/chapter-11.ipynb:502-528]()

---

## Algorithm-Specific Variations

While the core structure remains consistent, different algorithm families have variations:

### Value-Based (DQN, DDQN, Dueling DDQN)

- Single model update per step
- Experience replay buffer required
- Epsilon-greedy or SoftMax exploration strategy
- Target network updated periodically

**Sources:** [notebooks/chapter_09/chapter-09.ipynb](), [notebooks/chapter_10/chapter-10.ipynb]()

### Policy Gradient (REINFORCE, VPG)

- Model updated once per episode
- No replay buffer (on-policy)
- Stochastic policy for exploration
- No target network

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:399-609]()

### Actor-Critic (DDPG, TD3, SAC)

- Two model updates per step (policy and value)
- Experience replay buffer required
- Noise-based exploration (Normal or Ornstein-Uhlenbeck)
- Target networks for both policy and value, updated every step

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:536-723]()

---

## Post-Training Cleanup

After the training loop completes:

```python
final_eval_score, score_std = self.evaluate(self.policy_model, env, n_episodes=100)
wallclock_time = time.time() - training_start
print('Training complete.')
print('Final evaluation score {:.2f}±{:.2f} in {:.2f}s training time, '
      '{:.2f}s wall-clock time.\n'.format(
          final_eval_score, score_std, training_time, wallclock_time))
env.close()
del env
self.get_cleaned_checkpoints()
return result, final_eval_score, training_time, wallclock_time
```

The `get_cleaned_checkpoints()` method retains only `n_checkpoints` (typically 5) evenly spaced checkpoints and deletes the rest to save disk space.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:792-799](), [notebooks/chapter_11/chapter-11.ipynb:530-538](), [notebooks/chapter_12/chapter-12.ipynb:718-726]()

---

# Page: Model Checkpointing and Evaluation

# Model Checkpointing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the model persistence, evaluation, and visualization mechanisms used throughout the deep RL implementations in chapters 9-12. These utilities enable training interruption/resumption, performance monitoring, and visual demonstration of learned policies. For information about the overall training loop structure, see [Training Loop Structure](#7.1). For network update mechanics, see [Network Update Strategies](#7.3).

---

## Checkpoint Management Architecture

The checkpoint system provides fault tolerance and enables analysis of learning progression by periodically saving model weights during training.

### Storage Pattern

```mermaid
graph TB
    subgraph "Training Loop"
        TrainEpisode["Train Episode<br/>(episode n)"]
        EvaluateModel["evaluate()<br/>Performance Check"]
        SaveCheck["save_checkpoint()<br/>episode_idx=n"]
    end
    
    subgraph "Temporary Directory"
        TempDir["tempfile.mkdtemp()<br/>checkpoint_dir/"]
        Ckpt1["model.0.tar"]
        Ckpt2["model.50.tar"]
        Ckpt3["model.100.tar"]
        CkptN["model.{n}.tar"]
    end
    
    subgraph "Cleanup Phase"
        GetCleaned["get_cleaned_checkpoints()<br/>n_checkpoints=5"]
        SelectIdx["np.linspace()<br/>Select representative<br/>episode indices"]
        DeleteExtra["os.unlink()<br/>Remove excess files"]
    end
    
    subgraph "Retained Checkpoints"
        FinalCkpts["checkpoint_paths<br/>{idx: path}"]
    end
    
    TrainEpisode --> EvaluateModel
    EvaluateModel --> SaveCheck
    SaveCheck --> TempDir
    TempDir --> Ckpt1
    TempDir --> Ckpt2
    TempDir --> Ckpt3
    TempDir --> CkptN
    
    CkptN -.->|"After training"| GetCleaned
    GetCleaned --> SelectIdx
    SelectIdx --> DeleteExtra
    DeleteExtra --> FinalCkpts
    
    style TempDir fill:#f9f9f9
    style FinalCkpts fill:#f9f9f9
```

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:436-537](), [notebooks/chapter_09/chapter-09.ipynb](), [notebooks/chapter_10/chapter-10.ipynb](), [notebooks/chapter_12/chapter-12.ipynb]()

---

## save_checkpoint Method

Persists model state dictionaries to disk at the end of each training episode. This method is called within the training loop after evaluation completes.

### Method Signature

| Class | Method | Parameters | Location |
|-------|--------|------------|----------|
| `REINFORCE` | `save_checkpoint` | `episode_idx`, `model` | [notebooks/chapter_11/chapter-11.ipynb:606-608]() |
| `DQN` | `save_checkpoint` | `episode_idx`, `model` | [notebooks/chapter_09/chapter-09.ipynb]() |
| `DuelingDDQN` | `save_checkpoint` | `episode_idx`, `model` | [notebooks/chapter_10/chapter-10.ipynb]() |
| `DDPG` | `save_checkpoint` | `episode_idx`, `model` | [notebooks/chapter_12/chapter-12.ipynb]() |

### Implementation Pattern

The implementation follows a consistent pattern across all agent classes:

```python
def save_checkpoint(self, episode_idx, model):
    torch.save(model.state_dict(), 
               os.path.join(self.checkpoint_dir, 'model.{}.tar'.format(episode_idx)))
```

**Key characteristics:**
- Uses PyTorch's `torch.save()` with `state_dict()` for model serialization
- Checkpoint directory (`self.checkpoint_dir`) is created during training initialization using `tempfile.mkdtemp()`
- Filename format: `model.{episode_idx}.tar` where episode_idx is zero-indexed
- State dictionary includes all learnable parameters but not optimizer state

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:606-608](), [notebooks/chapter_09/chapter-09.ipynb](), [notebooks/chapter_10/chapter-10.ipynb]()

---

## get_cleaned_checkpoints Method

Reduces storage overhead by selectively retaining only a representative subset of checkpoints after training completes. This method is called at the end of the `train()` method.

### Checkpoint Selection Strategy

```mermaid
graph LR
    subgraph "All Checkpoints"
        AllFiles["glob.glob()<br/>checkpoint_dir/*.tar"]
        ParseIdx["Extract episode indices<br/>from filenames"]
        MaxEp["last_ep = max(indices)"]
    end
    
    subgraph "Selection Algorithm"
        LinSpace["np.linspace(1, last_ep+1,<br/>n_checkpoints,<br/>endpoint=True,<br/>dtype=np.int) - 1"]
        SelectIdxs["checkpoint_idxs<br/>[0, 170, 341, 511, 681]"]
    end
    
    subgraph "Cleanup"
        Iterate["for idx, path<br/>in paths_dic.items()"]
        Decision{"idx in<br/>checkpoint_idxs?"}
        Keep["checkpoint_paths[idx] = path"]
        Delete["os.unlink(path)"]
    end
    
    AllFiles --> ParseIdx
    ParseIdx --> MaxEp
    MaxEp --> LinSpace
    LinSpace --> SelectIdxs
    SelectIdxs --> Iterate
    Iterate --> Decision
    Decision -->|Yes| Keep
    Decision -->|No| Delete
    
    style SelectIdxs fill:#f9f9f9
    style Keep fill:#f9f9f9
```

### Method Details

| Aspect | Details |
|--------|---------|
| **Default checkpoints retained** | 5 (configurable via `n_checkpoints` parameter) |
| **Selection method** | `np.linspace()` with linear spacing across episode range |
| **Caching** | Returns cached `self.checkpoint_paths` on subsequent calls |
| **Return type** | `dict` mapping episode indices to file paths |

### Implementation Reference

The method implementation at [notebooks/chapter_11/chapter-11.ipynb:555-573]() demonstrates:

1. **Cache check**: Returns `self.checkpoint_paths` if already computed
2. **File discovery**: Uses `glob.glob()` to find all `.tar` files in checkpoint directory
3. **Index extraction**: Parses episode numbers from filenames using split operation
4. **Linear spacing**: Calculates evenly-spaced indices using `np.linspace()`
5. **Selective deletion**: Iterates through all checkpoints, keeping selected ones and unlinking others

**Alternative commented approach**: Line 564 shows a geometric spacing option using `np.geomspace()` which was considered but not used in the final implementation.

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:555-573](), [notebooks/chapter_09/chapter-09.ipynb]()

---

## evaluate Method

Executes policy evaluation episodes without exploration to measure true policy performance. This method is distinct from training interaction steps and uses greedy or purely stochastic action selection.

### Evaluation Flow

```mermaid
graph TB
    subgraph "evaluate() Parameters"
        PolicyModel["eval_policy_model"]
        EvalEnv["eval_env"]
        NumEps["n_episodes (default=1)"]
        GreedyFlag["greedy (default=True)"]
    end
    
    subgraph "Episode Loop"
        Reset["s, d = eval_env.reset(), False"]
        InitReturn["rs.append(0)"]
        
        StepLoop["for _ in count()"]
        ActionSelect{"greedy?"}
        GreedyAct["a = model.select_greedy_action(s)"]
        StochAct["a = model.select_action(s)"]
        
        EnvStep["s, r, d, _ = eval_env.step(a)"]
        AccumReward["rs[-1] += r"]
        CheckDone{"d?"}
    end
    
    subgraph "Statistics"
        MeanReturn["np.mean(rs)"]
        StdReturn["np.std(rs)"]
        ReturnTuple["return mean, std"]
    end
    
    PolicyModel --> StepLoop
    EvalEnv --> Reset
    NumEps --> Reset
    Reset --> InitReturn
    InitReturn --> StepLoop
    
    StepLoop --> ActionSelect
    ActionSelect -->|"True"| GreedyAct
    ActionSelect -->|"False"| StochAct
    GreedyAct --> EnvStep
    StochAct --> EnvStep
    EnvStep --> AccumReward
    AccumReward --> CheckDone
    CheckDone -->|"True"| MeanReturn
    CheckDone -->|"False"| StepLoop
    
    MeanReturn --> StdReturn
    StdReturn --> ReturnTuple
    
    style GreedyAct fill:#f9f9f9
    style ReturnTuple fill:#f9f9f9
```

### Action Selection Modes

| Mode | Method Called | Use Case | Exploration |
|------|---------------|----------|-------------|
| Greedy | `model.select_greedy_action(s)` | Standard evaluation | None (deterministic argmax) |
| Stochastic | `model.select_action(s)` | Policy gradient methods | Natural policy sampling |

### Integration with Training

The `evaluate()` method is called at two points during training:

1. **Per-episode evaluation** ([notebooks/chapter_11/chapter-11.ipynb:481]()):
   - Called after each training episode completes
   - Uses `n_episodes=1` for efficiency
   - Results stored in `self.evaluation_scores` list
   - Used for monitoring convergence and early stopping

2. **Final evaluation** ([notebooks/chapter_11/chapter-11.ipynb:530]()):
   - Called after training loop exits
   - Uses `n_episodes=100` for statistical reliability
   - Reports final performance with mean ± standard deviation

### Return Value Format

```python
(mean_score, std_score)  # tuple of floats
```

The evaluation score represents the undiscounted cumulative reward over full episodes.

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:540-553](), [notebooks/chapter_11/chapter-11.ipynb:481](), [notebooks/chapter_11/chapter-11.ipynb:530]()

---

## Demonstration Methods

Visualization utilities that generate video recordings of trained agent behavior. These methods create Gym Monitor wrappers to capture episode frames and convert them to embeddable formats.

### Method Comparison

| Method | Purpose | Episodes | Checkpoint Used | Output |
|--------|---------|----------|-----------------|--------|
| `demo_last` | Show fully-trained performance | 3 (configurable) | Last checkpoint only | HTML with GIFs |
| `demo_progression` | Show learning trajectory | 1 per checkpoint | All cleaned checkpoints | HTML with GIFs |

---

## demo_last Method

Generates demonstration videos using the final trained policy. This method is typically called in analysis notebooks to showcase the best learned behavior.

### Execution Flow

```mermaid
graph TB
    subgraph "Setup"
        CreateEnv["make_env_fn()<br/>monitor_mode='evaluation'<br/>render=True<br/>record=True"]
        GetCkpts["get_cleaned_checkpoints()"]
        FindLast["last_ep = max(checkpoint_paths.keys())"]
        LoadModel["policy_model.load_state_dict(<br/>torch.load(checkpoint_paths[last_ep]))"]
    end
    
    subgraph "Evaluation"
        RunEval["evaluate(policy_model, env,<br/>n_episodes=n_episodes)"]
        RecordVideos["Monitor wrapper<br/>captures frames"]
    end
    
    subgraph "Conversion"
        CloseEnv["env.close()"]
        GetGif["get_gif_html(env.videos,<br/>title, max_n_videos)"]
        ReturnHTML["return HTML(data=data)"]
    end
    
    CreateEnv --> GetCkpts
    GetCkpts --> FindLast
    FindLast --> LoadModel
    LoadModel --> RunEval
    RunEval --> RecordVideos
    RecordVideos --> CloseEnv
    CloseEnv --> GetGif
    GetGif --> ReturnHTML
    
    style LoadModel fill:#f9f9f9
    style GetGif fill:#f9f9f9
```

### Parameters

```python
def demo_last(self, 
              title='Fully-trained {} Agent',  # format string with class name
              n_episodes=3,                     # number of episodes to record
              max_n_videos=3):                  # max videos in HTML output
```

### Environment Configuration

The method creates a special evaluation environment with:
- `monitor_mode='evaluation'`: Activates Gym's Monitor wrapper
- `render=True`: Enables rendering (may trigger specific env render modes)
- `record=True`: Ensures video recording via `video_callable` lambda

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:575-588](), [notebooks/chapter_11/chapter-11.ipynb:576-577]()

---

## demo_progression Method

Creates a visualization showing how the agent's behavior evolves across training by sampling checkpoints from different training stages.

### Progressive Checkpoint Sampling

```mermaid
graph TB
    subgraph "Checkpoint Selection"
        GetAllCkpts["get_cleaned_checkpoints()<br/>Returns {idx: path} dict"]
        SortIndices["sorted(checkpoint_paths.keys())<br/>[0, 170, 341, 511, 681]"]
    end
    
    subgraph "Sequential Loading"
        IterLoop["for i in sorted(keys)"]
        LoadCkpt["policy_model.load_state_dict(<br/>torch.load(checkpoint_paths[i]))"]
        RunEpisode["evaluate(policy_model, env,<br/>n_episodes=1)"]
        RecordOne["Monitor records<br/>single episode"]
    end
    
    subgraph "Video Processing"
        AllRecordings["env.videos<br/>list of (video_path, meta_path)"]
        ConvertGifs["get_gif_html(env.videos,<br/>title,<br/>subtitle_eps=sorted(keys),<br/>max_n_videos)"]
        HTMLOutput["HTML display object"]
    end
    
    GetAllCkpts --> SortIndices
    SortIndices --> IterLoop
    IterLoop --> LoadCkpt
    LoadCkpt --> RunEpisode
    RunEpisode --> RecordOne
    RecordOne --> AllRecordings
    AllRecordings --> ConvertGifs
    ConvertGifs --> HTMLOutput
    
    style SortIndices fill:#f9f9f9
    style ConvertGifs fill:#f9f9f9
```

### Subtitle Generation

The `subtitle_eps` parameter maps video indices to episode numbers:
- Monitor assigns sequential video IDs (0, 1, 2, ...)
- `subtitle_eps` provides the actual training episode numbers
- Enables captions like "Episode 0", "Episode 170", "Episode 341", etc.

### Implementation Details

Key characteristics at [notebooks/chapter_11/chapter-11.ipynb:590-604]():

1. **Single episode per checkpoint**: Uses `n_episodes=1` to keep video count manageable
2. **Sorted iteration**: Processes checkpoints in chronological order
3. **Cumulative recording**: All episodes recorded to same Monitor instance
4. **Episode label mapping**: `subtitle_eps` argument passed to `get_gif_html()` for proper labeling

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:590-604](), [notebooks/chapter_11/chapter-11.ipynb:221-272]()

---

## Video Conversion Utilities

The demonstration methods rely on helper functions for video processing. These utilities are defined at the notebook level and shared across agent classes.

### get_gif_html Function

Located at [notebooks/chapter_11/chapter-11.ipynb:221-272](), this function:

1. **Selects videos**: Uses `np.linspace()` to sample representative videos
2. **Converts format**: Invokes `ffmpeg` and ImageMagick's `convert` to create GIFs
3. **Encodes output**: Base64-encodes GIFs for inline HTML embedding
4. **Generates HTML**: Constructs HTML string with `<img>` tags

### Conversion Pipeline

```mermaid
graph LR
    subgraph "Input"
        MP4["episode.mp4<br/>(from Monitor)"]
        MetaJSON["episode.meta.json"]
    end
    
    subgraph "Processing"
        FFmpeg["ffmpeg<br/>-r 7 -vf scale=512:-1<br/>Extract frames as PPM"]
        Convert["ImageMagick convert<br/>-delay 7 -loop 0<br/>-fuzz 2% +dither<br/>-layers Optimize"]
    end
    
    subgraph "Output"
        GIF["episode.gif<br/>(optimized)"]
        Base64["base64.b64encode(gif)"]
        HTMLImg["<img src='data:image/gif;base64,...'>"]
    end
    
    MP4 --> FFmpeg
    FFmpeg --> Convert
    Convert --> GIF
    GIF --> Base64
    Base64 --> HTMLImg
    MetaJSON -.->|"Episode ID"| HTMLImg
    
    style GIF fill:#f9f9f9
    style HTMLImg fill:#f9f9f9
```

**Command-line tools used:**
- **ffmpeg**: Decodes MP4, adjusts frame rate, scales resolution
- **convert** (ImageMagick): Creates optimized animated GIFs with dithering and layer optimization

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:221-272](), [notebooks/chapter_09/chapter-09.ipynb:216-267]()

---

## Checkpoint Management Workflow

Complete lifecycle of model checkpoints from creation through demonstration.

```mermaid
graph TB
    subgraph "Training Phase"
        InitDir["tempfile.mkdtemp()<br/>Create checkpoint_dir"]
        TrainLoop["Training Loop<br/>(max_episodes)"]
        SaveEvery["save_checkpoint()<br/>after each episode"]
        AccumFiles["Accumulate .tar files<br/>model.0.tar ... model.N.tar"]
    end
    
    subgraph "Cleanup Phase"
        EndTrain["Training completes"]
        CleanCall["get_cleaned_checkpoints()<br/>n_checkpoints=5"]
        SelectKeep["Select evenly-spaced<br/>checkpoint indices"]
        DeleteRest["os.unlink() extra files"]
        CachePaths["Store checkpoint_paths dict"]
    end
    
    subgraph "Analysis Phase"
        LoadFinal["demo_last()<br/>Load last checkpoint"]
        LoadProgression["demo_progression()<br/>Load all retained checkpoints"]
        GenerateVids["Record evaluation episodes"]
        CreateHTML["Convert to GIF + HTML"]
    end
    
    InitDir --> TrainLoop
    TrainLoop --> SaveEvery
    SaveEvery --> AccumFiles
    AccumFiles --> EndTrain
    
    EndTrain --> CleanCall
    CleanCall --> SelectKeep
    SelectKeep --> DeleteRest
    DeleteRest --> CachePaths
    
    CachePaths --> LoadFinal
    CachePaths --> LoadProgression
    LoadFinal --> GenerateVids
    LoadProgression --> GenerateVids
    GenerateVids --> CreateHTML
    
    style CachePaths fill:#f9f9f9
    style CreateHTML fill:#f9f9f9
```

**Storage considerations:**
- Each checkpoint contains full model `state_dict()` (typically 100KB - 10MB depending on architecture)
- Training may produce hundreds of checkpoints (e.g., 1000 episodes = 1000 files)
- Cleanup phase reduces this to 5 representative checkpoints by default
- Temporary directory automatically cleaned by OS when process exits

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:432-538](), [notebooks/chapter_11/chapter-11.ipynb:555-604]()

---

## Training Integration Example

How these methods connect within the agent's `train()` method:

| Training Step | Method Called | Purpose | Frequency |
|---------------|---------------|---------|-----------|
| Initialization | `tempfile.mkdtemp()` | Create checkpoint directory | Once at start |
| End of episode | `evaluate()` | Measure policy performance | Every episode |
| End of episode | `save_checkpoint()` | Persist model state | Every episode |
| Training complete | `evaluate(n_episodes=100)` | Final performance measurement | Once at end |
| Training complete | `get_cleaned_checkpoints()` | Reduce storage footprint | Once at end |

### Code References by Agent Type

**REINFORCE** ([notebooks/chapter_11/chapter-11.ipynb]()):
- Checkpoint dir creation: line 436
- Per-episode evaluation: line 481
- Per-episode checkpoint: line 482
- Final evaluation: line 530
- Checkpoint cleanup: line 537

**DQN/DDQN** ([notebooks/chapter_09/chapter-09.ipynb]()):
- Similar pattern with value-based action selection

**DDPG** ([notebooks/chapter_12/chapter-12.ipynb]()):
- Similar pattern adapted for continuous action spaces

**Sources:** [notebooks/chapter_11/chapter-11.ipynb:432-538](), [notebooks/chapter_09/chapter-09.ipynb](), [notebooks/chapter_12/chapter-12.ipynb]()

---

# Page: Network Update Strategies

# Network Update Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)
- [notebooks/chapter_11/chapter-11.ipynb](notebooks/chapter_11/chapter-11.ipynb)
- [notebooks/chapter_12/chapter-12.ipynb](notebooks/chapter_12/chapter-12.ipynb)

</details>



## Purpose and Scope

This page documents the strategies used to synchronize neural network parameters in deep reinforcement learning algorithms, specifically focusing on target network updates. Target networks are a key stabilization mechanism in value-based and actor-critic methods, and their update strategy significantly impacts learning stability and convergence speed.

For general training loop patterns, see [Training Loop Structure](#7.1). For model persistence, see [Model Checkpointing and Evaluation](#7.2).

---

## Target Networks Overview

In deep RL algorithms like DQN, DDQN, DDPG, and their variants, two copies of neural networks are maintained:

| Network Type | Purpose | Update Frequency |
|-------------|---------|------------------|
| **Online Network** | Updated every training step; actively learns from experiences | Every optimization step |
| **Target Network** | Provides stable targets for temporal difference updates | Periodic (hard) or continuous (soft) |

The target network prevents the "moving target" problem where both the prediction and the target in the Bellman equation change simultaneously during training, which can cause instability and divergence.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb](), [notebooks/chapter_10/chapter-10.ipynb](), [notebooks/chapter_12/chapter-12.ipynb]()

---

## Update Mechanisms

### Hard Updates

**Hard updates** completely copy the online network's parameters to the target network at fixed intervals.

```mermaid
graph LR
    subgraph "Episode Timeline"
        T0["t=0<br/>Initialize"] --> T1["t=1-999<br/>Train Online<br/>Target Unchanged"]
        T1 --> T2["t=1000<br/>Hard Copy<br/>θ_target ← θ_online"]
        T2 --> T3["t=1001-1999<br/>Train Online<br/>Target Unchanged"]
        T3 --> T4["t=2000<br/>Hard Copy<br/>θ_target ← θ_online"]
    end
```

**Implementation:** Initialization with `tau=1.0` performs a complete parameter copy.

In [notebooks/chapter_10/chapter-10.ipynb:700]():
```python
self.update_network(tau=1.0)
```

**Characteristics:**
- Target remains constant between updates
- Discrete jumps in target network behavior
- Simpler to implement
- Used in original DQN

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:669-676]()

---

### Soft Updates (Polyak Averaging)

**Soft updates** gradually blend online network parameters into the target network using a small update coefficient `tau` (τ).

**Update Formula:**
```
θ_target ← (1 - τ) * θ_target + τ * θ_online
```

Where `0 < τ << 1` (typically 0.001 to 0.01).

```mermaid
graph TB
    subgraph "Soft Update Process"
        Online["Online Network<br/>θ_online"] 
        Target["Target Network<br/>θ_target"]
        
        Online -->|"τ * θ_online"| Mix["Weighted Combination"]
        Target -->|"(1-τ) * θ_target"| Mix
        Mix -->|"Copy mixed weights"| Target
    end
    
    Note["Small τ = slow tracking<br/>Large τ = fast tracking<br/>τ=1.0 = hard update"]
```

**Implementation Pattern:** The generic soft update iterates through parameter pairs.

In [notebooks/chapter_12/chapter-12.ipynb:611-625]():
```python
def update_networks(self, tau=None):
    tau = self.tau if tau is None else tau
    for target, online in zip(self.target_value_model.parameters(), 
                              self.online_value_model.parameters()):
        target_ratio = (1.0 - tau) * target.data
        online_ratio = tau * online.data
        mixed_weights = target_ratio + online_ratio
        target.data.copy_(mixed_weights)
```

**Characteristics:**
- Smooth, continuous tracking of online network
- More stable learning dynamics
- Requires tuning `tau` hyperparameter
- Preferred in modern algorithms (DDPG, TD3, SAC)

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:611-625](), [notebooks/chapter_10/chapter-10.ipynb:669-676]()

---

## Algorithm-Specific Update Patterns

### Single Network Updates (Value-Based Methods)

**Algorithms:** DQN, DDQN, Dueling DQN, PER

These algorithms maintain one online-target network pair for the Q-function.

```mermaid
graph LR
    subgraph "DQN/DDQN Pattern"
        OM["online_model<br/>(Q-network)"]
        TM["target_model<br/>(Q-network)"]
        
        OM -->|"update_network(tau)"| TM
    end
    
    Trigger["Every update_target_every_steps"] -.->|"triggers"| OM
```

**Implementation:** [notebooks/chapter_10/chapter-10.ipynb:669-676]()

```python
def update_network(self, tau=None):
    tau = self.tau if tau is None else tau
    for target, online in zip(self.target_model.parameters(), 
                              self.online_model.parameters()):
        target_ratio = (1.0 - tau) * target.data
        online_ratio = tau * online.data
        mixed_weights = target_ratio + online_ratio
        target.data.copy_(mixed_weights)
```

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:615-677]()

---

### Dual Network Updates (Actor-Critic Methods)

**Algorithms:** DDPG, TD3, SAC

Actor-critic methods maintain separate online-target pairs for both policy (actor) and value (critic) networks, requiring synchronized updates.

```mermaid
graph TB
    subgraph "DDPG Update Pattern"
        subgraph "Value Networks"
            OV["online_value_model<br/>(Critic)"]
            TV["target_value_model<br/>(Critic)"]
        end
        
        subgraph "Policy Networks"
            OP["online_policy_model<br/>(Actor)"]
            TP["target_policy_model<br/>(Actor)"]
        end
        
        OV -->|"Soft update<br/>τ_critic"| TV
        OP -->|"Soft update<br/>τ_actor"| TP
    end
    
    Trigger["Every update_target_every_steps"] -.->|"triggers both"| OV
```

**Implementation:** [notebooks/chapter_12/chapter-12.ipynb:611-625]()

```python
def update_networks(self, tau=None):
    tau = self.tau if tau is None else tau
    # Update value/critic network
    for target, online in zip(self.target_value_model.parameters(), 
                              self.online_value_model.parameters()):
        target_ratio = (1.0 - tau) * target.data
        online_ratio = tau * online.data
        mixed_weights = target_ratio + online_ratio
        target.data.copy_(mixed_weights)

    # Update policy/actor network
    for target, online in zip(self.target_policy_model.parameters(), 
                              self.online_policy_model.parameters()):
        target_ratio = (1.0 - tau) * target.data
        online_ratio = tau * online.data
        mixed_weights = target_ratio + online_ratio
        target.data.copy_(mixed_weights)
```

**Key Point:** Both networks are updated with the same `tau` value to maintain consistency.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:536-625]()

---

## Update Timing and Frequency

### Periodic Updates

Updates occur every `update_target_every_steps` timesteps during training.

```mermaid
graph LR
    subgraph "Training Loop Flow"
        Step["interaction_step()"]
        Opt["optimize_model()"]
        Check{"timestep %<br/>update_target_every_steps<br/>== 0?"}
        Update["update_network(s)()"]
        
        Step --> Opt
        Opt --> Check
        Check -->|"Yes"| Update
        Check -->|"No"| Step
        Update --> Step
    end
```

**Implementation in DDPG:** [notebooks/chapter_12/chapter-12.ipynb:682-683]()

```python
if np.sum(self.episode_timestep) % self.update_target_every_steps == 0:
    self.update_networks()
```

**Implementation in Dueling DDQN:** [notebooks/chapter_10/chapter-10.ipynb:729-730]()

```python
if np.sum(self.episode_timestep) % self.update_target_every_steps == 0:
    self.update_network()
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:673-687](), [notebooks/chapter_10/chapter-10.ipynb:720-734]()

---

### Initialization

Target networks are initialized as exact copies of online networks using a hard update (`tau=1.0`).

**Pattern in DuelingDDQN:** [notebooks/chapter_10/chapter-10.ipynb:698-700]()

```python
self.target_model = self.value_model_fn(nS, nA)
self.online_model = self.value_model_fn(nS, nA)
self.update_network(tau=1.0)
```

**Pattern in DDPG:** [notebooks/chapter_12/chapter-12.ipynb:648-652]()

```python
self.target_value_model = self.value_model_fn(nS, nA)
self.online_value_model = self.value_model_fn(nS, nA)
self.target_policy_model = self.policy_model_fn(nS, action_bounds)
self.online_policy_model = self.policy_model_fn(nS, action_bounds)
self.update_networks(tau=1.0)
```

**Sources:** [notebooks/chapter_10/chapter-10.ipynb:698-700](), [notebooks/chapter_12/chapter-12.ipynb:648-652]()

---

## Hyperparameter Configuration

### Common Tau Values by Algorithm

| Algorithm | Typical τ | Update Frequency | Rationale |
|-----------|-----------|------------------|-----------|
| DQN | 1.0 (hard) | Every 10,000 steps | Original paper used hard updates |
| DDQN | 1.0 or 0.001 | Every 1,000-10,000 steps | Variant dependent |
| DDPG | 0.001 - 0.005 | Every step or few steps | Continuous control needs stability |
| TD3 | 0.005 | Every step | More aggressive than DDPG |
| SAC | 0.005 | Every step | Entropy regularization allows higher τ |

### Configuration Pattern

Update parameters are passed during agent initialization:

```mermaid
graph TB
    subgraph "Agent Initialization"
        Init["DDPG.__init__()"]
        
        Params["update_target_every_steps<br/>tau"]
        
        Init --> Store["Store as<br/>self.update_target_every_steps<br/>self.tau"]
        Params -.->|"hyperparameters"| Init
    end
    
    subgraph "Training Usage"
        Train["train()"]
        Check["Timestep check"]
        Update["update_networks(tau)"]
        
        Train --> Check
        Check --> Update
        Store -.->|"used in"| Check
        Store -.->|"used in"| Update
    end
```

**Example from DDPG:** [notebooks/chapter_12/chapter-12.ipynb:536-570]()

```python
def __init__(self, 
             replay_buffer_fn,
             policy_model_fn, 
             # ... other parameters ...
             update_target_every_steps,
             tau):
    # ... other assignments ...
    self.update_target_every_steps = update_target_every_steps
    self.tau = tau
```

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:536-570](), [notebooks/chapter_10/chapter-10.ipynb:615-636]()

---

## Parameter Update Mechanics

### PyTorch Implementation Details

The update mechanism directly manipulates PyTorch parameter tensors using `.data` and `.copy_()`:

```mermaid
graph LR
    subgraph "Parameter Iteration"
        ZipParams["zip(target.parameters(),<br/>online.parameters())"]
        
        TargetParam["target.data<br/>(tensor)"]
        OnlineParam["online.data<br/>(tensor)"]
        
        Calc["Calculate:<br/>mixed = (1-τ)*target + τ*online"]
        Copy["target.data.copy_(mixed)"]
        
        ZipParams --> TargetParam
        ZipParams --> OnlineParam
        TargetParam --> Calc
        OnlineParam --> Calc
        Calc --> Copy
    end
```

**Key Implementation Details:**

1. **`.parameters()`**: Returns an iterator over module parameters
2. **`zip()`**: Pairs corresponding parameters from target and online networks
3. **`.data`**: Access parameter tensor without gradients
4. **`.copy_()`**: In-place copy operation (no gradient tracking)

**Rationale:** Using `.data` and `.copy_()` ensures the update doesn't create computation graph nodes, which would interfere with backpropagation.

**Sources:** [notebooks/chapter_12/chapter-12.ipynb:611-625](), [notebooks/chapter_10/chapter-10.ipynb:669-676]()

---

## Algorithm Comparison Table

| Feature | DQN/DDQN | Dueling DDQN | DDPG | TD3/SAC |
|---------|----------|--------------|------|---------|
| **Network Pairs** | 1 (Q-network) | 1 (Q-network) | 2 (Actor + Critic) | 2 (Actor + Critic) |
| **Default Update** | Hard (τ=1.0) | Soft or Hard | Soft (τ≈0.001) | Soft (τ≈0.005) |
| **Update Method** | `update_network()` | `update_network()` | `update_networks()` | `update_networks()` |
| **Frequency** | ~10k steps | ~1k-10k steps | Every step | Every step |
| **Action Space** | Discrete | Discrete | Continuous | Continuous |

**Sources:** [notebooks/chapter_09/chapter-09.ipynb](), [notebooks/chapter_10/chapter-10.ipynb](), [notebooks/chapter_12/chapter-12.ipynb]()

---

## Summary

Network update strategies balance **learning stability** (slow updates) with **adaptation speed** (fast updates):

- **Hard updates** with low frequency provide maximum stability but slower adaptation
- **Soft updates** with high frequency provide smooth tracking and modern stability
- **Dual network updates** in actor-critic methods require synchronized parameter copying
- The `tau` hyperparameter controls the trade-off between stability and plasticity

All implementations follow the same pattern: iterate through parameter pairs, compute weighted combination, and copy in-place without gradient tracking.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb](), [notebooks/chapter_10/chapter-10.ipynb:615-730](), [notebooks/chapter_12/chapter-12.ipynb:536-687]()