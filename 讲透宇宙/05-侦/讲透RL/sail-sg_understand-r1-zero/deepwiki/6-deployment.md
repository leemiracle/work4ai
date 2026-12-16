<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/understand-r1-zero · page 6 Deployment · fetched 2026-11-13 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy_dpsk/serving.sh](deploy_dpsk/serving.sh)
- [understand-r1-zero.pdf](understand-r1-zero.pdf)

</details>



This document outlines the process for deploying trained models from the understand-r1-zero project, specifically focusing on serving DeepSeek models on Kubernetes clusters using SGLang. For information about training these models, see [Training System Architecture](#2).

## Deployment Architecture

The deployment system is designed to efficiently serve large language models, particularly DeepSeek models, using a distributed setup with tensor parallelism across multiple nodes.

```mermaid
flowchart TD
    subgraph "Deployment Infrastructure"
        SS["serving.sh"]
        KUB["Kubernetes Cluster"]
        SGL["SGLang Docker Image<br>lmsysorg/sglang:v0.4.3.post2-cu125"]
    end
    
    subgraph "Model Loading"
        DSK["DeepSeek Models<br>(DeepSeek-V3-Base or<br>DeepSeek-R1-Zero)"]
    end
    
    subgraph "Distributed Configuration"
        TP["Tensor Parallelism<br>(8 GPUs per node)"]
        DIST["Distributed Init<br>(MASTER_ADDR/PORT)"]
    end
    
    SGL -->|"Loads"| DSK
    SS -->|"Configures"| TP
    SS -->|"Configures"| DIST
    SS -->|"Launches on"| KUB
    KUB -->|"Runs"| SGL
    TP -->|"Applied to"| SGL
    DIST -->|"Connects"| SGL
```

The deployment architecture uses a shell script (`serving.sh`) to launch a distributed model serving setup across multiple nodes in a Kubernetes cluster. Each node runs the SGLang server with tensor parallelism to efficiently serve the model.

Sources: [deploy_dpsk/serving.sh](), [README.md:188-198]()

## Hardware and Software Requirements

### Hardware Requirements

The deployment system has specific hardware requirements depending on the desired precision:

| Precision | Hardware Configuration |
|-----------|------------------------|
| FP8       | 2 × 8 × H100/800/20    |
| BF16      | 4 × 8 × A100/A800      |

### Software Requirements

- Kubernetes cluster with proper configuration
- SGLang Docker image: `lmsysorg/sglang:v0.4.3.post2-cu125`
- Environment variables `MASTER_ADDR` and `MASTER_PORT` must be set

Sources: [README.md:217-219]()

## Deployment Process

The deployment process utilizes a shell script that configures and launches the SGLang server across multiple nodes.

```mermaid
sequenceDiagram
    participant User
    participant SS as "serving.sh"
    participant Node0 as "Node 0 (Master)"
    participant NodeN as "Other Nodes"
    participant SGL as "SGLang Server"
    
    User->>SS: "bash serving.sh <model_name> <num_nodes>"
    SS->>SS: "Calculate tensor parallelism (tp = 8 * num_nodes)"
    SS->>Node0: "Launch server with --node-rank 0"
    SS->>NodeN: "Launch workers with --node-rank 1...N"
    Node0->>SGL: "Initialize master server"
    NodeN->>SGL: "Initialize worker servers"
    SGL-->>User: "Server ready at http://{MASTER_ADDR}:30000/v1"
```

### Using the Serving Script

The `serving.sh` script is the primary tool for deploying models. It accepts two parameters:

1. `model_name`: Path to the model to be deployed
2. `num_nodes`: Number of nodes to use in the Kubernetes cluster

Example usage:

```bash
bash deploy_dpsk/serving.sh DeepSeek-V3-Base 2
```

This command deploys the DeepSeek-V3-Base model across 2 nodes, resulting in a tensor parallelism of 16 (8 GPUs per node × 2 nodes).

Sources: [deploy_dpsk/serving.sh:15-22](), [README.md:196-197]()

## Server Configuration Details

The `serving.sh` script configures the SGLang server differently based on whether the current node is the master (rank 0) or a worker.

### Master Node Configuration

```
python3 -m sglang.launch_server \
    --model-path $model_name \
    --tp $tp \
    --dist-init-addr $MASTER_ADDR:$MASTER_PORT \
    --nnodes $nnodes \
    --node-rank 0 \
    --trust-remote-code \
    --host 0.0.0.0 \
    --port 30000
```

### Worker Node Configuration

```
python3 -m sglang.launch_server \
    --model-path $model_name \
    --tp $tp \
    --dist-init-addr $MASTER_ADDR:$MASTER_PORT \
    --nnodes $nnodes \
    --trust-remote-code \
    --node-rank $rank_id
```

Key parameters include:
- `--model-path`: Path to the model weights
- `--tp`: Total tensor parallelism degree (8 × number of nodes)
- `--nnodes`: Total number of nodes
- `--node-rank`: Rank of the current node (0 for master)
- `--port`: The port on which the server listens (only on master)

Sources: [deploy_dpsk/serving.sh:26-44]()

## Interacting with the Deployed Model

Once deployed, the model can be accessed through an OpenAI-compatible API endpoint.

```mermaid
flowchart LR
    Client["Client Application"]
    API["OpenAI-compatible API<br>http://{MASTER_ADDR}:30000/v1"]
    SGL["SGLang Server"]
    DSK["DeepSeek Model"]

    Client -->|"API Requests"| API
    API -->|"Forwards to"| SGL
    SGL -->|"Inference"| DSK
    DSK -->|"Response"| SGL
    SGL -->|"Returns"| API
    API -->|"JSON Response"| Client
```

### Example API Usage

```python
from openai import OpenAI

# MASTER_ADDR is the environment variable set by the k8s job
api_base = "http://{MASTER_ADDR}:30000/v1"
api_key = "EMPTY"

client = OpenAI(
    api_key=api_key,
    base_url=api_base,
)

# Example completion request
response = client.chat.completions.create(
    model="DeepSeek-V3-Base",  # This can be any identifier, the actual model is determined by what's loaded
    messages=[
        {"role": "user", "content": "Solve this math problem: What is the area of a circle with radius 5?"}
    ],
    temperature=0
)
```

Sources: [README.md:200-214]()

## Troubleshooting

When deploying models, you may encounter the following issues:

1. **Connection errors**: Ensure that the `MASTER_ADDR` and `MASTER_PORT` environment variables are correctly set in the Kubernetes container.

2. **Out of memory errors**: If you encounter OOM errors, you may need:
   - More nodes to increase tensor parallelism
   - To use FP8 precision instead of BF16 (requires appropriate hardware)

3. **Model loading errors**: Verify the model path is correct and accessible to all nodes

For more complex deployment scenarios and additional configuration options, refer to the [SGLang official documentation](https://docs.sglang.ai/references/deepseek.html).

Sources: [README.md:216-219]()

## Advanced Topics

### Distributed Configuration

The system uses a distributed setup where:
- Node 0 serves as the master and exposes the API endpoint
- Worker nodes (rank ≥ 1) assist with model computation
- Communication happens via the distributed initialization address (`$MASTER_ADDR:$MASTER_PORT`)

### Tensor Parallelism

The deployment uses tensor parallelism to distribute the model across GPUs:
- Each node is expected to have 8 GPUs
- Total parallelism degree is calculated as `8 × number of nodes`
- This allows serving models that would be too large for a single GPU

Sources: [deploy_dpsk/serving.sh:23](), [README.md:217-218]()

---

