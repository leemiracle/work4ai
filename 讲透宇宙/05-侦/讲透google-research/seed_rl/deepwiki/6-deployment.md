<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/seed_rl · page 6 Deployment · fetched 2026-11-24 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/push.sh](docker/push.sh)
- [docker/run.sh](docker/run.sh)
- [docs/architecture.gif](docs/architecture.gif)
- [gcp/run.py](gcp/run.py)
- [gcp/train_mujoco.sh](gcp/train_mujoco.sh)
- [run_local.sh](run_local.sh)

</details>



This document explains how to deploy and run training for SEED RL (Scalable, Efficient, and Effective Deep Reinforcement Learning). It covers both local machine deployment using Docker and distributed training on Google Cloud Platform (GCP). For information about the architecture and core components of SEED RL, see [SEED RL Overview](#1) and [Core Components](#2).

## Overview of Deployment Options

SEED RL provides two primary deployment paths:

1. **Local Training** - Run everything on a single machine using Docker
2. **Cloud Training** - Run distributed training using Google Cloud Platform's AI Platform

Both options use Docker containers to ensure consistent environments across deployments.

```mermaid
flowchart TD
    Start["SEED RL Repository"] --> DeploymentChoice{"Deployment Choice"}
    DeploymentChoice -->|"Local Training"| Local["Docker Container\n(Single Machine)"]
    DeploymentChoice -->|"Cloud Training"| Cloud["GCP AI Platform\n(Distributed)"]
    
    Local --> LocalComponents["Multiple Components in Docker Container\n- 1 Learner\n- N Actors\n- TensorBoard"]
    Cloud --> CloudComponents["Distributed Components\n- Master Node (Learner)\n- Worker Nodes (Actors)"]
```

Sources: [README.md:85-113](), [README.md:114-154]()

## Prerequisites

Before deploying SEED RL, you need to set up the following:

### For Local Training
- Docker (version 19.03 or later for GPU support)
- Docker must be configured to work as a non-root user
- Git
- GPU with CUDA support (recommended but not required)

### For Cloud Training
- Google Cloud SDK
- A Google Cloud project with billing enabled
- AI Platform ("Cloud Machine Learning Engine") and Compute Engine APIs enabled
- Appropriate access rights to GCP services

Sources: [README.md:60-83](), [README.md:119-133]()

## Local Machine Training

The local training option runs both the learner and actors on a single machine inside a Docker container. It uses tmux to manage multiple processes.

### Local Deployment Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        tmux["tmux Session"] --> MainWindow["Main Window\n(Instructions)"]
        tmux --> LearnerWindow["Learner Window\n(Training Process)"]
        tmux --> ActorWindows["Actor Windows\n(Environment Interaction)"]
        tmux --> TBWindow["TensorBoard Window\n(Monitoring)"]
        
        LearnerProcess["learner_loop()"] <-->|"gRPC"| ActorProcess["actor_loop()"]
        LearnerProcess --> Logs["/tmp/agent/\n(TensorBoard Logs)"]
        ActorProcess -->|"Interacts with"| BatchedEnv["BatchedEnvironment"]
    end
    
    User["User"] -->|"http://localhost:6006"| TBWindow
```

Sources: [docker/run.sh:37-69](), [run_local.sh:43-49]()

### Running Local Training

To start local training, use the `run_local.sh` script with the following arguments:

```bash
./run_local.sh [environment] [agent] [number of actors] [environments per actor] [additional flags]
```

Where:
- `environment` - One of: `atari`, `football`, `dmlab`, or `mujoco`
- `agent` - One of: `r2d2`, `vtrace`, `sac`, or `ppo`
- `number of actors` - Number of actor processes to run
- `environments per actor` - Number of environments each actor will manage in parallel

Example commands:

```bash
./run_local.sh atari r2d2 4 4
./run_local.sh football vtrace 4 1
./run_local.sh dmlab vtrace 4 4
./run_local.sh mujoco ppo 4 32 --gin_config=/seed_rl/mujoco/gin/ppo.gin
```

Sources: [run_local.sh:16-49](), [README.md:85-97]()

### Local Training Process

When you run the `run_local.sh` script, the following happens:

1. A Docker image is built specifically for the requested environment
2. A Docker container is started with appropriate port mappings for TensorBoard
3. Inside the container, a tmux session is created with separate windows for:
   - Main window with instructions
   - Learner process
   - Actor processes (one window per actor)
   - TensorBoard monitoring
4. The learner and actor binaries are executed with the specified parameters
5. TensorBoard is started and bound to all interfaces on port 6006

You can navigate between tmux windows with `CTRL+b` followed by the window number. Training progress can be monitored in real-time through TensorBoard at `http://localhost:6006`.

```mermaid
sequenceDiagram
    participant User
    participant RunLocalSh as run_local.sh
    participant Docker
    participant DockerRunSh as docker/run.sh
    participant Tmux
    participant Components as "Learner/Actors/TensorBoard"

    User->>RunLocalSh: ./run_local.sh [args]
    RunLocalSh->>Docker: Build image
    RunLocalSh->>Docker: Run container
    Docker->>DockerRunSh: Execute docker/run.sh
    DockerRunSh->>Tmux: Create tmux session
    DockerRunSh->>Tmux: Create windows
    DockerRunSh->>Components: Start learner
    DockerRunSh->>Components: Start actors
    DockerRunSh->>Components: Start TensorBoard
    DockerRunSh->>Tmux: Attach session
    Tmux->>User: Interactive session
```

Sources: [run_local.sh:16-49](), [docker/run.sh:16-69]()

### Example Configuration for MuJoCo

SEED RL also provides an example script for running MuJoCo training with optimized hyperparameters:

```bash
./mujoco/local_baseline_HalfCheetah-v2.sh
```

This script runs training with 8 actors and 32 environments per actor (256 parallel environments total), which speeds up training at the cost of increased resource usage.

Sources: [README.md:106-113]()

## Distributed Training on Google Cloud Platform

For training at scale, SEED RL supports distributed deployment on Google Cloud Platform using AI Platform. This setup consists of a master node running the learner and multiple worker nodes running the actors.

### Cloud Deployment Architecture

```mermaid
graph TD
    subgraph "Google Cloud Platform"
        subgraph "Master Node"
            LearnerProcess["learner_loop()\n(With GPU)"]
            TensorBoard["TensorBoard"]
            LearnerProcess -->|"Writes logs"| GCS["Google Cloud Storage"]
            TensorBoard -->|"Reads logs"| GCS
        end
        
        subgraph "Worker Node 1"
            Actor1["actor_loop()"]
            Actor1 -->|"Batch of environments"| Envs1["Environment Batch"]
        end
        
        subgraph "Worker Node 2"
            Actor2["actor_loop()"]
            Actor2 -->|"Batch of environments"| Envs2["Environment Batch"]
        end
        
        subgraph "Worker Node N"
            ActorN["actor_loop()"]
            ActorN -->|"Batch of environments"| EnvsN["Environment Batch"]
        end
        
        LearnerProcess <-->|"gRPC"| Actor1
        LearnerProcess <-->|"gRPC"| Actor2
        LearnerProcess <-->|"gRPC"| ActorN
    end
    
    User["User"] -->|"View training progress"| TensorBoard
```

Sources: [gcp/run.py:15-93](), [README.md:116-144]()

### Setting Up GCP for Training

Before running distributed training, you need to configure your GCP environment:

1. Install the Google Cloud SDK and authenticate:
   ```bash
   gcloud auth login
   gcloud config set project [YOUR_PROJECT]
   ```

2. Enable the required APIs in your GCP project:
   - AI Platform ("Cloud Machine Learning Engine")
   - Compute Engine API

3. Grant appropriate access to AI Platform service accounts for accessing Cloud Storage.

Sources: [README.md:119-132]()

### Running Cloud Training

SEED RL provides scripts in the `gcp/` directory to start training on GCP. Each script is configured for a specific environment:

```bash
# Start training for a specific environment
gcp/train_atari.sh
gcp/train_dmlab.sh
gcp/train_football.sh
gcp/train_mujoco.sh
```

These scripts perform the following steps:

1. Build a Docker image for the specified environment
2. Push the image to Google Container Registry
3. Generate a configuration file for AI Platform
4. Submit a training job to AI Platform

Sources: [README.md:134-143](), [gcp/train_mujoco.sh:16-109]()

### Cloud Training Configuration

The cloud training configuration is specified through a YAML file. Here's an example configuration for MuJoCo:

```yaml
trainingInput:
  scaleTier: CUSTOM
  masterType: standard_p100
  masterConfig:
    imageUri: ${IMAGE_URI}:${CONFIG}
  workerCount: ${WORKERS}
  workerType: standard
  workerConfig:
    imageUri: ${IMAGE_URI}:${CONFIG}
  parameterServerCount: 0
  hyperparameters:
    goal: MAXIMIZE
    hyperparameterMetricTag: episode_return
    maxTrials: 1
    maxParallelTrials: 1
    # ... additional hyperparameters ...
```

Key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `masterType` | VM type for the learner (e.g., `standard_p100` for GPU) |
| `workerCount` | Number of worker VMs to run actors |
| `workerType` | VM type for the actors |
| `imageUri` | Docker image to use for both master and workers |
| `hyperparameters` | Training hyperparameters and environment settings |

Sources: [gcp/train_mujoco.sh:27-107]()

### How Cloud Deployment Works

The distributed deployment is orchestrated through the following components:

1. **Master Node** (Learner):
   - Runs the learner process with GPU support
   - Hosts the gRPC server for actor communication
   - Updates policy networks and handles inference

2. **Worker Nodes** (Actors):
   - Run multiple actor processes
   - Each actor handles a batch of environments
   - Send experience data to the learner
   - Receive updated policies from the learner

The `gcp/run.py` script determines whether to run as a learner or actor based on the `TF_CONFIG` environment variable injected by AI Platform.

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "gcp/train_*.sh"
    participant GCP as "Google Cloud Platform"
    participant RunPy as "gcp/run.py"
    participant Master as "Master Node"
    participant Worker as "Worker Nodes"

    User->>TrainScript: Execute train script
    TrainScript->>TrainScript: Build and push Docker image
    TrainScript->>TrainScript: Create config.yaml
    TrainScript->>GCP: Submit training job
    GCP->>Master: Create master VM
    GCP->>Worker: Create worker VMs
    GCP->>Master: Set TF_CONFIG=master
    GCP->>Worker: Set TF_CONFIG=worker
    
    Master->>RunPy: Execute with master config
    Worker->>RunPy: Execute with worker config
    RunPy->>Master: Start learner process
    RunPy->>Worker: Start actor processes
    
    Worker->>Master: Connect via gRPC
    Master->>Worker: Send policy updates
    Worker->>Master: Send experience data
```

Sources: [gcp/run.py:40-68](), [gcp/train_mujoco.sh:16-109]()

## Advanced Deployment Topics

### Environment-Specific Optimizations

#### DeepMind Lab Level Cache

For DeepMind Lab environments, you can enable level caching to reduce CPU usage:

1. For local training, set the `level_cache_dir` flag in `dmlab/config.py`
2. For cloud training, add `--level_cache_dir=gs://${BUCKET_NAME}/dmlab_cache` to the parameters

This significantly improves performance by avoiding repeatedly generating the same levels.

Sources: [README.md:145-155]()

### Monitoring Training Progress

#### Local Training

For local training, TensorBoard is automatically started and accessible at `http://localhost:6006`.

#### Cloud Training

For cloud training, logs and TensorBoard events are stored in Google Cloud Storage. You can:

1. Monitor job status in the GCP Console: `https://console.cloud.google.com/ml/jobs`
2. Connect to TensorBoard by pointing it to your GCS bucket path

Sources: [docker/run.sh:66-67](), [README.md:141-143]()

## Troubleshooting Deployment

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Docker permission errors | Ensure Docker is configured to run as non-root user |
| GCP authentication errors | Run `gcloud auth login` and check project configuration |
| Insufficient resources | Reduce the number of actors or environments per actor |
| GPU not detected | Check Docker version (19.03+ needed for `--gpus all` flag) |
| tmux navigation issues | Use `CTRL+b` followed by tab number to switch windows |

Sources: [README.md:67-70](), [docker/run.sh:37-44]()

## Conclusion

SEED RL provides flexible deployment options for both local experimentation and large-scale distributed training. Local training is suitable for testing and smaller experiments, while cloud deployment enables scaling to many actors for faster training on complex environments.

When deciding which deployment option to use, consider:
1. The computational requirements of your environment
2. The number of parallel actors needed
3. Cost considerations (local vs. cloud)
4. Training time requirements

For most research and development purposes, local training is sufficient. For production-scale training or when using large neural network architectures, cloud deployment offers better scaling capabilities.

Sources: [README.md:85-155]()

---

