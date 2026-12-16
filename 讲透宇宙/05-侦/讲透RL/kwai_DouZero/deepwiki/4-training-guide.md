<!-- source: DeepWiki mcp.deepwiki.com · repo kwai/DouZero · page 4 Training Guide · fetched 2026-11-13 -->

# Training Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [douzero/dmc/arguments.py](douzero/dmc/arguments.py)
- [douzero/dmc/dmc.py](douzero/dmc/dmc.py)

</details>



This guide provides comprehensive instructions for training DouZero agents using the Deep Monte Carlo (DMC) reinforcement learning framework. It covers setup requirements, basic and advanced training commands, and monitoring options. For information about evaluating trained models, see [Evaluation Guide](#5).

## 1. Training System Overview

DouZero uses a distributed Deep Monte Carlo (DMC) architecture for training agents. The system employs multiple actor processes for game simulation and experience collection, with a central learner that updates the model parameters based on the collected experience.

```mermaid
flowchart TD
    subgraph "Training System Architecture"
        train["train.py"]
        dmc["DMC Core (train function)"]
        actors["Actor Processes (act function)"]
        learner["Learner Threads (learn function)"]
        buffers["Shared Memory Buffers"]
        env["Game Environment"]
        models["Neural Network Models"]
        checkpoint["Checkpoint System"]
    end

    train -->|"initializes and configures"| dmc
    dmc -->|"spawns"| actors
    dmc -->|"spawns"| learner
    dmc -->|"creates"| buffers
    actors -->|"interact with"| env
    actors -->|"fill"| buffers
    buffers -->|"provide data to"| learner
    learner -->|"updates"| models
    models -->|"parameters synchronized to"| actors
    dmc -->|"periodically calls"| checkpoint
```

Sources: [douzero/dmc/dmc.py:61-253](), [README.md:98-125]()

## 2. Hardware Requirements

DouZero was designed to be trained on GPUs, though CPU-only training is also supported. GPU training is significantly faster and recommended for practical results.

| Configuration | Hardware | Notes |
|--------------|----------|-------|
| Recommended | 1+ NVIDIA GPUs | For multiple GPUs, training will be distributed |
| Minimum | Modern multi-core CPU | Significantly slower than GPU training |

Note: Windows users can only use CPU as actors due to limitations with CUDA tensor operations in multiprocessing on Windows.

Sources: [README.md:72-97](), [README.md:207-208]()

## 3. Basic Training Commands

### 3.1 Training with GPU

To start training with a single GPU, run:

```bash
python3 train.py
```

This command uses default settings: the first available GPU for both simulation and training, with 5 actor processes.

Sources: [README.md:98-102]()

### 3.2 Training with Multiple GPUs

To leverage multiple GPUs, use the following command structure:

```bash
python3 train.py --gpu_devices 0,1,2,3 --num_actor_devices 3 --num_actors 15 --training_device 3
```

This example:
- Makes GPUs 0-3 available to the system
- Uses the first 3 GPUs (0, 1, 2) for running simulation actors
- Runs 15 actor processes on each of those GPUs
- Uses GPU 3 exclusively for the training process

Sources: [README.md:103-112]()

### 3.3 Training with CPU

For CPU-only training:

```bash
python3 train.py --actor_device_cpu --training_device cpu
```

To use CPU for actors but GPU for training:

```bash
python3 train.py --actor_device_cpu
```

Sources: [README.md:113-124]()

## 4. Data Flow in Training Process

The following diagram illustrates how data flows through the DouZero training system:

```mermaid
flowchart TD
    subgraph "Actor Processes"
        act["act Function"]
        env["Environment Interaction"]
        actModel["Actor Model"]
        expBuf["Experience Buffer"]
    end

    subgraph "Shared Memory"
        freeBuf["Free Queue"]
        fullBuf["Full Queue"]
        memBuf["Shared Memory Buffers"]
    end

    subgraph "Learner Process"
        getBatch["get_batch Function"]
        learn["learn Function"]
        optimize["Optimizer"]
        model["Neural Network"]
    end

    act -->|"interacts with"| env
    env -->|"generates observations"| act
    act -->|"uses"| actModel
    act -->|"stores experiences in"| expBuf
    act -->|"gets buffer indices from"| freeBuf
    expBuf -->|"transfers data to"| memBuf
    act -->|"signals data availability via"| fullBuf

    fullBuf -->|"notifies data ready"| getBatch
    getBatch -->|"retrieves batch from"| memBuf
    getBatch -->|"returns indices to"| freeBuf
    getBatch -->|"provides batch to"| learn

    learn -->|"computes loss on"| model
    learn -->|"updates via"| optimize
    model -->|"parameters synchronized to"| actModel
```

Sources: [douzero/dmc/dmc.py:23-59](), [douzero/dmc/dmc.py:154-170]()

## 5. Advanced Training Configuration

DouZero provides numerous configuration options through command-line arguments.

### 5.1 General Settings

| Argument | Default | Description |
|----------|---------|-------------|
| `--xpid` | "douzero" | Experiment identifier, affects output directory names |
| `--save_interval` | 30 | Time interval (in minutes) between saving checkpoints |
| `--objective` | "adp" | Reward objective: "adp" (Average Difference Points), "wp" (Winning Percentage), or "logadp" |

Sources: [douzero/dmc/arguments.py:6-11]()

### 5.2 Training Settings

| Argument | Default | Description |
|----------|---------|-------------|
| `--actor_device_cpu` | False | Use CPU for actor processes (required for Windows) |
| `--gpu_devices` | "0" | Comma-separated list of GPU device IDs to use |
| `--num_actor_devices` | 1 | Number of devices used for running actor processes |
| `--num_actors` | 5 | Number of actor processes per device |
| `--training_device` | "0" | Device ID used for training (or "cpu") |
| `--load_model` | False | Load model and continue training from checkpoint |
| `--disable_checkpoint` | False | Disable automatic checkpoint saving |
| `--savedir` | "douzero_checkpoints" | Root directory for saving experiment data |

Sources: [douzero/dmc/arguments.py:14-29]()

### 5.3 Hyperparameters

| Argument | Default | Description |
|----------|---------|-------------|
| `--total_frames` | 100000000000 | Total environment frames to train for |
| `--exp_epsilon` | 0.01 | Probability for exploration |
| `--batch_size` | 32 | Batch size for learner updates |
| `--unroll_length` | 100 | Time dimension for experience unrolling |
| `--num_buffers` | 50 | Number of shared-memory buffers |
| `--num_threads` | 4 | Number of learner threads |
| `--max_grad_norm` | 40.0 | Maximum gradient norm for clipping |

Sources: [douzero/dmc/arguments.py:32-45]()

### 5.4 Optimizer Settings

| Argument | Default | Description |
|----------|---------|-------------|
| `--learning_rate` | 0.0001 | Learning rate for RMSProp optimizer |
| `--alpha` | 0.99 | RMSProp smoothing constant |
| `--momentum` | 0 | RMSProp momentum |
| `--epsilon` | 1e-5 | RMSProp epsilon |

Sources: [douzero/dmc/arguments.py:48-55]()

## 6. Training Process Architecture

The following diagram shows how the training components interact with each other:

```mermaid
classDiagram
    class train_script {
        Parses arguments
        Initializes training
        Calls DMC train function
    }
    
    class DMC {
        +train(flags)
        -initialize_models()
        -create_buffers()
        -start_actor_processes()
        -create_optimizers()
        -checkpoint()
    }
    
    class Actor {
        +act(buffer, model, env)
        -generate_experiences()
        -store_in_buffer()
    }
    
    class Learner {
        +learn(model, batch, optimizer)
        -compute_loss()
        -update_model()
        -sync_actor_models()
    }
    
    class Model {
        +get_model(position)
        +share_memory()
        -forward()
    }
    
    class Buffer {
        Shared memory structure
        Experience storage
    }
    
    train_script --> DMC: initializes
    DMC --> Actor: spawns multiple
    DMC --> Learner: spawns multiple threads
    DMC --> Model: creates and manages
    DMC --> Buffer: creates
    Actor --> Buffer: writes to
    Buffer --> Learner: reads from
    Learner --> Model: updates
    Model --> Actor: parameters synced to
```

Sources: [douzero/dmc/dmc.py:61-116](), [douzero/dmc/dmc.py:144-153]()

## 7. Monitoring Training Progress

DouZero logs training statistics to the console and saves them to files in the experiment directory. The most important metrics to monitor are:

1. Mean episode return for each position (landlord, landlord_up, landlord_down)
2. Loss values for each position
3. Frame rate (FPS) showing training speed

Example console output:
```
After 10000 (L:3315 U:3342 D:3343) frames: @ 122.3 fps (avg@ 120.7 fps) (L:40.6 U:40.9 D:40.8) Stats:
{'loss_landlord': 0.537,
 'loss_landlord_down': 0.591,
 'loss_landlord_up': 0.604,
 'mean_episode_return_landlord': -32.14,
 'mean_episode_return_landlord_down': 18.63,
 'mean_episode_return_landlord_up': 13.51}
```

Sources: [douzero/dmc/dmc.py:214-243]()

## 8. Checkpoints and Model Saving

DouZero automatically saves checkpoints at regular intervals as specified by the `--save_interval` argument (default: 30 minutes).

### 8.1 Checkpoint Contents

Each checkpoint contains:
- Model state dictionaries for all three positions
- Optimizer state dictionaries
- Current training statistics
- Command-line flags used for training
- Current frame count

Sources: [douzero/dmc/dmc.py:191-209]()

### 8.2 Finding the Most Recent Checkpoint

A convenience script is provided to identify the most recent checkpoint:

```bash
sh get_most_recent.sh douzero_checkpoints/douzero/
```

This will create a symlink called `most_recent_model` pointing to the latest checkpoint.

Sources: [README.md:200-204]()

### 8.3 Resuming Training

To resume training from a checkpoint, use the `--load_model` flag:

```bash
python3 train.py --load_model
```

This will load the model, optimizer state, and training statistics from the checkpoint file.

Sources: [douzero/dmc/dmc.py:130-142]()

## 9. Training Time Considerations

Training time depends on hardware configuration, but here are some guidelines:

| Hardware | Approximate Training Time |
|----------|---------------------------|
| Single GPU (NVIDIA RTX 3090) | 2-3 days for strong performance |
| Multi-GPU (4x NVIDIA RTX 3090) | 12-18 hours for strong performance |
| CPU only | 1-2 weeks for comparable results |

Performance continues to improve over longer training periods, but with diminishing returns.

Sources: [README.md:98-125]()

## 10. Troubleshooting

### 10.1 CUDA Issues

If you encounter CUDA errors:
- Ensure CUDA is properly installed
- Verify GPU drivers are up to date
- Check that requested GPU IDs exist on your system
- Try reducing the number of actors per device

### 10.2 Windows-Specific Issues

Windows users may encounter "operation not supported" errors when trying to use GPUs as actors. This is because Windows does not support multiprocessing on CUDA tensors. Use the following command to train on Windows:

```bash
python3 train.py --actor_device_cpu
```

Sources: [README.md:207-208]()

### 10.3 Out of Memory Errors

If you encounter out of memory errors:
- Reduce the batch size (`--batch_size`)
- Reduce the unroll length (`--unroll_length`)
- Reduce the number of actors (`--num_actors`)
- Reduce the number of shared-memory buffers (`--num_buffers`)

Sources: [douzero/dmc/arguments.py:32-45]()

---

