<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 6 Distributed Training · fetched 2026-11-24 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/learning/eval_lib.py](circuit_training/learning/eval_lib.py)
- [circuit_training/learning/ppo_collect_lib.py](circuit_training/learning/ppo_collect_lib.py)
- [docs/ARIANE.md](docs/ARIANE.md)
- [tools/README.md](tools/README.md)
- [tools/e2e_smoke_test.sh](tools/e2e_smoke_test.sh)

</details>



This document explains how to scale Circuit Training using distributed reinforcement learning. It covers the architecture of the distributed training system, the roles of different components, and how to configure and run training at scale. For information about the training pipeline itself and PPO algorithm details, see [Training Pipeline](#4).

## System Architecture

The Circuit Training distributed system follows a standard reinforcement learning architecture pattern with specialized components for chip placement. It uses TF-Agents' distributed training capabilities, with Reverb for experience replay and policy/value network distribution.

### Key Components

The distributed training system consists of the following key components:

```mermaid
graph TD
    subgraph "Distributed Circuit Training System"
        RB["Reverb Server\nExperience Replay Buffer"]
        VC["Variable Container\nPolicy Distribution"]
        
        subgraph "Training"
            Learner["CircuittrainingPPOLearner\nPolicy Optimization"]
        end
        
        subgraph "Data Collection"
            C1["ppo_collect\nExperience Generation"]
            C2["ppo_collect\nExperience Generation"]
            C3["ppo_collect\n..."]
        end
        
        Eval["eval\nPolicy Evaluation"]
    end
    
    C1 -->|"Episodes"| RB
    C2 -->|"Episodes"| RB
    C3 -->|"Episodes"| RB
    
    RB -->|"Experiences"| Learner
    
    Learner -->|"Updated Policy"| VC
    
    VC -->|"Latest Policy"| C1
    VC -->|"Latest Policy"| C2
    VC -->|"Latest Policy"| C3
    VC -->|"Latest Policy"| Eval
    
    Logs["TensorBoard\nLogs"] --- Learner
    Logs --- Eval
    Logs --- C1
```

Sources:
- [circuit_training/learning/eval_lib.py:162-270]()
- [circuit_training/learning/ppo_collect_lib.py:42-158]()
- [docs/ARIANE.md:23-41]()

### Data Flow and Component Interactions

The following diagram shows how data flows through the system during training:

```mermaid
sequenceDiagram
    participant Collect as "Collect Jobs"
    participant ReverbServer as "Reverb Server"
    participant Trainer as "PPO Trainer"
    participant VarContainer as "Variable Container"
    participant Eval as "Evaluation Job"
    
    Note over Collect,Eval: System initialization
    Trainer->>VarContainer: Initialize policy parameters
    VarContainer->>Collect: Distribute initial policy
    VarContainer->>Eval: Distribute initial policy
    
    loop Training iterations
        Note over Collect: Multiple collect jobs in parallel
        Collect->>Collect: Generate experiences using current policy
        Collect->>ReverbServer: Send episodes to replay buffer
        ReverbServer->>Trainer: Provide batches of experiences
        Trainer->>Trainer: Update policy using PPO
        Trainer->>VarContainer: Update policy weights
        VarContainer->>Collect: Distribute updated policy
        VarContainer->>Eval: Distribute updated policy
        Eval->>Eval: Evaluate current policy
    end
```

Sources:
- [circuit_training/learning/ppo_collect_lib.py:134-157]()
- [docs/ARIANE.md:33-41]()

## Setting Up Distributed Training

Setting up distributed training requires several machines with appropriate resources. The exact configuration depends on your specific needs, but here's a reference setup based on the Ariane RISC-V example.

### Reference Infrastructure

For production-scale training, a typical setup includes:

| Server Type | Recommended Specs | Purpose | Number |
|-------------|-------------------|---------|--------|
| Reverb/Eval Server | 32+ vCPUs | Hosts replay buffer and evaluation job | 1 |
| Collect Servers | 96+ vCPUs | Run collect jobs to generate experiences | 10-20 |
| Training Server | 8+ GPUs (V100/A100) | Run training job to update policy | 1 |

Sources:
- [docs/ARIANE.md:23-41]()

### Important Configuration Parameters

The distributed training system needs several key parameters to coordinate components:

- `--root_dir`: Base directory for logs and checkpoints (can be a GCS path)
- `--replay_buffer_server_address`: Address of the Reverb server
- `--variable_container_server_address`: Address for policy distribution
- `--netlist_file`: Circuit netlist to optimize
- `--init_placement`: Initial placement file

Sources:
- [docs/ARIANE.md:154-180]()
- [tools/e2e_smoke_test.sh:30-41]()

## Running Distributed Training

The following sections describe how to start each component of the distributed training system.

### 1. Start the Reverb Server

First, start the Reverb server which will host both the replay buffer and the variable container:

```bash
python3.9 -m circuit_training.learning.ppo_reverb_server \
  --root_dir=${ROOT_DIR} \
  --port=${REVERB_PORT}
```

The server will wait for the training job to initialize the policy before accepting collect data.

Sources:
- [docs/ARIANE.md:229-243]()
- [tools/e2e_smoke_test.sh:151-153]()

### 2. Start Collect Jobs

Next, start multiple collect jobs across your collect servers. Each collect job:
- Fetches the latest policy from the variable container
- Collects circuit placement episodes
- Sends them to the replay buffer

```bash
python3.9 -m circuit_training.learning.ppo_collect \
  --root_dir=${ROOT_DIR} \
  --std_cell_placer_mode=dreamplace \
  --replay_buffer_server_address=${REVERB_SERVER} \
  --variable_container_server_address=${REVERB_SERVER} \
  --task_id=${TASK_ID} \
  --netlist_file=${NETLIST_FILE} \
  --init_placement=${INIT_PLACEMENT}
```

For large-scale training, you might need hundreds of collect jobs to keep your GPUs busy during training.

Sources:
- [docs/ARIANE.md:286-308]()
- [circuit_training/learning/ppo_collect_lib.py:42-158]()
- [tools/e2e_smoke_test.sh:156-168]()

### 3. Start the Training Job

The training job updates the policy using the Proximal Policy Optimization (PPO) algorithm:

```bash
python3.9 -m circuit_training.learning.train_ppo \
  --root_dir=${ROOT_DIR} \
  --std_cell_placer_mode=dreamplace \
  --replay_buffer_server_address=${REVERB_SERVER} \
  --variable_container_server_address=${REVERB_SERVER} \
  --sequence_length=134 \
  --gin_bindings='train.num_iterations=200' \
  --netlist_file=${NETLIST_FILE} \
  --init_placement=${INIT_PLACEMENT} \
  --use_gpu
```

The training process alternates between:
1. Waiting for collect jobs to fill the replay buffer
2. Performing gradient updates based on collected experiences
3. Publishing the updated policy through the variable container
4. Clearing the replay buffer for the next iteration (due to PPO being on-policy)

Sources:
- [docs/ARIANE.md:246-283]()
- [tools/e2e_smoke_test.sh:170-182]()

### 4. Start the Evaluation Job

Finally, start the evaluation job to continuously evaluate the latest policy:

```bash
python3.9 -m circuit_training.learning.eval \
  --root_dir=${ROOT_DIR} \
  --std_cell_placer_mode=dreamplace \
  --variable_container_server_address=${REVERB_SERVER} \
  --netlist_file=${NETLIST_FILE} \
  --init_placement=${INIT_PLACEMENT} \
  --output_placement_save_dir=./
```

The evaluation job:
- Fetches the latest policy from the variable container
- Runs full circuit placement episodes with the greedy policy
- Reports metrics including wirelength, congestion, and density
- Saves optimal placements for later analysis

Sources:
- [docs/ARIANE.md:317-330]()
- [circuit_training/learning/eval_lib.py:162-270]()

## Scaling Considerations

### Component Relationships

The following diagram shows how the number of collect jobs affects training throughput:

```mermaid
graph TD
    subgraph "System Components"
        PL["Policy Learning\nRate"]
        NC["Number of\nCollect Jobs"]
        TS["Training\nSpeed"]
        CP["Compute\nPower"]
        TQ["Training\nQuality"]
    end
    
    NC -->|"More jobs fill\nreplay buffer faster"| TS
    CP -->|"More GPUs increase\ngradient update speed"| TS
    PL -->|"Affects how fast policy\nconverges"| TQ
    TS -->|"More iterations in\nsame time"| TQ
```

Sources:
- [docs/ARIANE.md:33-41]()

### Resource Requirements

For an Ariane RISC-V experiment, the following configuration was effective:

- **500 collect jobs** across 20 servers (25 per server) feeding 8 V100 GPUs
- Each iteration of training clears the replay buffer, requiring it to be refilled
- The number of collect jobs directly impacts the training throughput 
- Having fewer collect jobs will slow training but won't impact final quality

Performance parameters that affect quality:
- `per_replica_batch_size`: Larger values generally improve stability
- `num_episodes_per_iteration`: More episodes per iteration improves quality
- `sequence_length`: Must be set appropriate to the netlist complexity

Sources:
- [docs/ARIANE.md:33-41]()
- [docs/ARIANE.md:430-456]()

### Monitoring Training

Monitor your distributed training with TensorBoard:

```bash
tensorboard dev upload --logdir $ROOT_DIR
```

Key metrics to track include:
- Proxy wirelength
- Proxy congestion
- Proxy density
- Rewards per episode
- Policy loss and entropy

Sources:
- [docs/ARIANE.md:332-339]()
- [circuit_training/learning/eval_lib.py:118-159]()

## Practical Example: Docker-Based Deployment

For production training, using Docker containers is recommended for consistent environments. The following diagram shows a Docker-based deployment:

```mermaid
graph TD
    subgraph "Docker-based Deployment"
        DockerCore["circuit_training:core\nDocker Image"]
        
        subgraph "Container Instances"
            CR["Reverb Server\nContainer"]
            CT["Training\nContainer"]
            CC1["Collect\nContainer 1...N"]
            CE["Eval\nContainer"]
        end
        
        GCS["Google Cloud Storage\nor other Storage"]
    end
    
    DockerCore --> CR
    DockerCore --> CT
    DockerCore --> CC1
    DockerCore --> CE
    
    GCS -->|"Load netlist\nand initial placement"| CR
    GCS -->|"Load netlist\nand initial placement"| CT
    GCS -->|"Load netlist\nand initial placement"| CC1
    GCS -->|"Load netlist\nand initial placement"| CE
    
    CT -->|"Save checkpoints\nand logs"| GCS
    CE -->|"Save optimized\nplacements"| GCS
```

Docker image build command:
```bash
docker build --pull --no-cache --tag circuit_training:core \
  --build-arg tf_agents_version="${TF_AGENTS_PIP_VERSION}" \
  --build-arg dreamplace_version="${DREAMPLACE_PATTERN}" \
  --build-arg placement_cost_binary="plc_wrapper_main_${CT_VERSION}" \
  -f "${REPO_ROOT}"/tools/docker/ubuntu_circuit_training ${REPO_ROOT}/tools/docker/
```

For GPU support, use a CUDA-enabled base image:
```bash
docker build --pull --no-cache --tag circuit_training:core \
  --build-arg base_image=nvidia/cuda:11.8.0-cudnn8-devel-ubuntu22.04 \
  --build-arg tf_agents_version="${TF_AGENTS_PIP_VERSION}" \
  --build-arg dreamplace_version="${DREAMPLACE_PATTERN}" \
  --build-arg placement_cost_binary="plc_wrapper_main_${CT_VERSION}" \
  -f "${REPO_ROOT}"/tools/docker/ubuntu_circuit_training ${REPO_ROOT}/tools/docker/
```

Sources:
- [tools/README.md:28-80]()
- [docs/ARIANE.md:190-205]()

---

