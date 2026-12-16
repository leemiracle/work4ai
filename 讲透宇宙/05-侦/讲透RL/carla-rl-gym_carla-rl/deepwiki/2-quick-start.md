<!-- source: DeepWiki mcp.deepwiki.com · repo carla-rl-gym/carla-rl · page 2 Quick Start · fetched 2026-12-07 -->

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/Dockerfile](client/Dockerfile)
- [client/arguments.py](client/arguments.py)

</details>



This guide provides step-by-step instructions for setting up the CARLA RL environment and running your first reinforcement learning experiment. It covers Docker container setup, server configuration, and executing the training pipeline.

For detailed information about the system architecture, see [System Architecture](#3). For in-depth agent configuration and hyperparameter tuning, see [Configuration Management](#7).

## Prerequisites

The CARLA RL framework requires the following components:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| GPU | NVIDIA GPU with Docker support | CARLA simulation and neural network training |
| nvidia-docker | Container runtime | GPU access within Docker containers |
| Docker | Container platform | Isolated environments for server and client |
| Python 3 | Programming environment | Client-side training code execution |

## Docker Environment Setup

The framework uses a dual-container architecture with separate server and client Docker images. The server runs the CARLA simulator, while the client executes the reinforcement learning training code.

### Server Container Setup

```mermaid
flowchart TD
    pullBase["docker pull carlasim/carla:0.8.2"]
    buildCustom["docker build server -t carla-server"]
    runContainer["nvidia-docker run --rm -it -p 2000-2002:2000-2002"]
    startServer["./CarlaUE4.sh /Game/Maps/Town01 -carla-server -benchmark -fps=15"]
    
    pullBase --> buildCustom
    buildCustom --> runContainer
    runContainer --> startServer
    
    pullBase -.- baseImage["carlasim/carla:0.8.2<br/>Base CARLA Image"]
    buildCustom -.- customImage["carla-server<br/>Custom Server Image"]
    runContainer -.- container["Server Container<br/>Ports 2000-2002"]
    startServer -.- simulation["CARLA Simulation<br/>Town01 Map"]
```

**CARLA Server Docker Setup Flow**

Sources: [README.md:6-21]()

#### Single Server Setup

1. Pull the base CARLA Docker image:
   ```bash
   docker pull carlasim/carla:0.8.2
   ```

2. Build the custom server image with modified timeout settings:
   ```bash
   docker build server -t carla-server
   ```

3. Run the server container:
   ```bash
   nvidia-docker run --rm -it -p 2000-2002:2000-2002 carlasim/carla:0.8.2 /bin/bash
   ```

4. Start the CARLA server inside the container:
   ```bash
   ./CarlaUE4.sh /Game/Maps/Town01 -carla-server -benchmark -fps=15 -windowed -ResX=800 -ResY=600
   ```

#### Multi-Server Setup

For parallel training or experiments, use the automated server management script:

```bash
python server/run_servers.py --num-servers N
```

This script manages multiple server instances with output logging to the `server_output` folder.

Sources: [README.md:19-21]()

### Client Container Setup

The client container includes all dependencies for training: PyTorch, OpenAI Gym, and OpenAI Baselines.

1. Build the client Docker image:
   ```bash
   docker build client -t carla-client
   ```

2. Run the client container with host networking:
   ```bash
   nvidia-docker run -it --network=host -v $PWD:/app carla-client /bin/bash
   ```

The `--network=host` flag enables communication with the CARLA server containers.

Sources: [README.md:23-35](), [client/Dockerfile:1-16]()

## Running Your First Experiment

### Training Execution Flow

```mermaid
sequenceDiagram
    participant User as "User Terminal"
    participant TrainScript as "train.py"
    participant ArgsParser as "arguments.py"
    participant ConfigFile as "YAML Config"
    participant CarlaServer as "CARLA Server"
    
    User->>TrainScript: "python client/train.py --config client/config/base.yaml"
    TrainScript->>ArgsParser: "get_args()"
    ArgsParser-->>TrainScript: "parsed arguments"
    TrainScript->>ConfigFile: "load configuration"
    ConfigFile-->>TrainScript: "model parameters"
    TrainScript->>CarlaServer: "connect to port 2000"
    CarlaServer-->>TrainScript: "episode data"
    
    loop "Training Episodes"
        TrainScript->>CarlaServer: "request new episode"
        CarlaServer-->>TrainScript: "sensor data + measurements"
        TrainScript->>TrainScript: "agent.act() + agent.update()"
        TrainScript->>CarlaServer: "vehicle control commands"
    end
```

**Training Script Execution Sequence**

Sources: [README.md:35-36](), [client/arguments.py:5-26]()

### Basic Training Command

Execute a training run using the base configuration:

```bash
python client/train.py --config client/config/base.yaml
```

### Algorithm-Specific Training

| Algorithm | Command | Configuration |
|-----------|---------|---------------|
| A2C | `python client/train.py --config client/config/a2c.yaml` | Advantage Actor-Critic |
| PPO | `python client/train.py --config client/config/ppo.yaml` | Proximal Policy Optimization |
| ACKTR | `python client/train.py --config client/config/acktr.yaml` | Actor-Critic using Kronecker-Factored Trust Region |

Sources: [README.md:47-56]()

## Command-Line Interface

The training script accepts configuration through both YAML files and command-line arguments. The argument system separates model-specific parameters (in YAML) from execution parameters (in CLI arguments).

### Key Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--config` | string | None | Path to YAML configuration file |
| `--experiment-name` | string | 'debug' | Experiment identifier for logging |
| `--starting-port` | int | 2000 | CARLA server port |
| `--save-dir` | string | './outputs' | Directory for models, logs, videos |
| `--log-interval` | int | 10 | Logging frequency (updates) |
| `--video-interval` | int | 100 | Video creation frequency (episodes) |
| `--save-interval` | int | 1000 | Model checkpoint frequency (updates) |

### Example with Custom Parameters

```bash
python client/train.py \
    --config client/config/a2c.yaml \
    --experiment-name my_experiment \
    --starting-port 2000 \
    --save-dir ./my_outputs \
    --log-interval 20
```

Sources: [client/arguments.py:6-26](), [README.md:37-38]()

## Configuration Architecture

The framework uses a two-tier configuration system that separates concerns between reproducible model parameters and execution environment settings.

### Configuration Flow

```mermaid
graph LR
    YAMLConfig["YAML Config Files<br/>client/config/*.yaml"]
    CLIArgs["Command Line Arguments<br/>arguments.py"]
    TrainScript["train.py<br/>Main Training Script"]
    
    YAMLConfig --> TrainScript
    CLIArgs --> TrainScript
    
    YAMLConfig -.- ModelParams["Model Parameters<br/>• Agent type<br/>• Network architecture<br/>• Hyperparameters<br/>• Learning rates"]
    CLIArgs -.- ExecParams["Execution Parameters<br/>• Logging intervals<br/>• Save directories<br/>• Video recording<br/>• Port numbers"]
```

**Configuration System Architecture**

Sources: [README.md:37-38](), [client/arguments.py:5-26]()

## Next Steps

After successfully running your first experiment:

1. **Monitor Training Progress**: Check the `./outputs` directory for model checkpoints, logs, and training videos
2. **Experiment with Algorithms**: Try different RL algorithms using their respective configuration files
3. **Customize Parameters**: Modify YAML configurations or use the hyperparameter tuning script
4. **Run Benchmarks**: Use the benchmarking system to evaluate trained agents

For advanced configuration options, see [Configuration Management](#7). For understanding the agent implementations, see [Reinforcement Learning Agents](#4). For benchmarking trained models, see [Benchmarking System](#6).

Sources: [README.md:41-42]()

---

