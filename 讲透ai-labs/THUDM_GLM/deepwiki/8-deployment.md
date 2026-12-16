<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/GLM · page 8 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [config_tasks/model_blocklm_10B.sh](config_tasks/model_blocklm_10B.sh)
- [config_tasks/model_blocklm_10B_chinese.sh](config_tasks/model_blocklm_10B_chinese.sh)
- [config_tasks/model_blocklm_2B.sh](config_tasks/model_blocklm_2B.sh)
- [config_tasks/model_blocklm_large_chinese.sh](config_tasks/model_blocklm_large_chinese.sh)
- [docker/cuda102.dockerfile](docker/cuda102.dockerfile)
- [docker/cuda112.dockerfile](docker/cuda112.dockerfile)
- [pretrain_glm.py](pretrain_glm.py)
- [requirements.txt](requirements.txt)
- [scripts/convert_glm_checkpoint_to_transformers.py](scripts/convert_glm_checkpoint_to_transformers.py)

</details>



This page explains how to deploy GLM (General Language Model) models in various environments. It covers Docker-based deployment, manual installation procedures, model parallelism configuration, and serving options. For information about training and fine-tuning GLM models, see [Training System](#4).

## System Requirements

Before deploying GLM, ensure your system meets the following requirements:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| GPU | NVIDIA GPU with CUDA support | NVIDIA V100/A100 with 16GB+ VRAM |
| CPU | 8 cores | 16+ cores |
| RAM | 16GB | 32GB+ (increases with model size) |
| Storage | 20GB for code and small models | 100GB+ for larger models |
| CUDA | 10.2 or 11.2 | 11.2+ |
| Python | 3.8 | 3.8 |

For larger models like GLM-10B, multi-GPU setups may be necessary due to memory requirements.

Sources: [requirements.txt](), [README.md:147-149]()

## Docker-based Deployment

The GLM repository provides Docker images with all dependencies pre-installed, which is the recommended deployment method.

```mermaid
flowchart TD
    A["Choose Docker Image"] --> B1["CUDA 10.2 Image"]
    A --> B2["CUDA 11.2 Image"]
    
    B1 --> C1["Pull Pre-built Image"]
    B1 --> D1["Build Custom Image"]
    
    B2 --> C2["Pull Pre-built Image"]
    B2 --> D2["Build Custom Image"]
    
    C1 --> E["Run Docker Container"]
    C2 --> E
    D1 --> E
    D2 --> E
    
    E --> F["Mount Volumes for Models/Data"]
    F --> G["Run GLM Code"]
```

### Available Docker Images

Two pre-built Docker images are available on Docker Hub:

1. `zxdu20/glm-cuda102` - Based on CUDA 10.2
2. `zxdu20/glm-cuda112` - Based on CUDA 11.2

### Using Pre-built Images

To pull and run a pre-built image:

```bash
docker run --gpus all --rm -it --ipc=host zxdu20/glm-cuda102
```

Replace `glm-cuda102` with `glm-cuda112` if you prefer the CUDA 11.2 version. The `--gpus all` flag enables access to all available GPUs.

### Building Custom Images

If you need a customized environment, you can build the Docker image yourself:

```bash
docker build -f docker/cuda102.dockerfile . -t glm-cuda102
```

### Docker Image Contents

The Docker images include:

- CUDA drivers and libraries
- PyTorch 1.8.1
- Apex for mixed precision training
- DeepSpeed for distributed training
- NCCL and OpenMPI for communications
- Python 3.8 with required dependencies
- SSH server for distributed training

Sources: [README.md:128-145](), [docker/cuda102.dockerfile](), [docker/cuda112.dockerfile]()

## Manual Installation

If you prefer not to use Docker, you can install GLM manually.

### Step 1: Install PyTorch and Apex

```bash
# Install PyTorch 1.7.0 (or compatible version)
pip install torch==1.7.0

# Install Apex for mixed precision training
git clone https://github.com/NVIDIA/apex
cd apex
pip install -v --no-cache-dir --global-option="--cpp_ext" --global-option="--cuda_ext" ./
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Clone the Repository

```bash
git clone https://github.com/THUDM/GLM
cd GLM
```

Sources: [README.md:146-156](), [requirements.txt]()

## Model Parallelism

For large models (e.g., GLM-10B), you may need to split the model across multiple GPUs using model parallelism.

```mermaid
flowchart TD
    A["Large GLM Model"] --> B["Model Parallelism"]
    B --> C["Split Checkpoint"]
    C --> D["Update Configuration"]
    
    C -- "using change_mp.py" --> E["python change_mp.py path_to_checkpoint N"]
    D -- "Set MP_SIZE in script" --> F["MP_SIZE=N in bash script"]
    
    E --> G["Run with Multiple GPUs"]
    F --> G
```

### Setting Up Model Parallelism

1. Divide the checkpoint using the `change_mp.py` script:

```bash
python change_mp.py path_to_the_checkpoint 2
```

This splits the model into 2 parts for 2-way model parallelism.

2. Update the checkpoint path in the model configuration file (e.g., `config_tasks/model_blocklm_10B.sh`)

3. Change `MP_SIZE` in the training/inference script (e.g., `scripts/ds_finetune_superglue.sh`) to match the number of partitions.

Sources: [README.md:158-171](), [pretrain_glm.py:476-498]()

## Serving Models with Hugging Face

GLM models can be served through the Hugging Face Transformers library, which provides an easy-to-use API.

```mermaid
flowchart TD
    A["GLM Checkpoint"] --> B["Convert to HF Format"]
    B -- "convert_glm_checkpoint_to_transformers.py" --> C["HF-compatible Checkpoint"]
    
    C --> D1["Local Serving"]
    C --> D2["Push to HF Hub"]
    
    D1 --> E1["Generation"]
    D1 --> E2["Classification"]
    
    D2 --> F["Serve via HF Inference API"]
```

### Converting Checkpoints

To convert a GLM checkpoint to the Hugging Face format:

```bash
python scripts/convert_glm_checkpoint_to_transformers.py CHECKPOINT_PATH MODEL_NAME
```

Where:
- `CHECKPOINT_PATH` is the path to the `mp_rank_00_model_states.pt` file
- `MODEL_NAME` is one of the supported model types: "glm-large", "glm-roberta-large", "glm-large-chinese", "glm-515m", "glm-2b", "glm-10b", "glm-10b-chinese"

### Using Models for Generation

```python
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/glm-10b", trust_remote_code=True)
model = AutoModelForSeq2SeqLM.from_pretrained("THUDM/glm-10b", trust_remote_code=True)
model = model.half().cuda()
model.eval()

# Inference
inputs = tokenizer("Tsinghua University is located in [MASK].", return_tensors="pt")
inputs = tokenizer.build_inputs_for_generation(inputs, max_gen_length=512)
inputs = inputs.to('cuda')
outputs = model.generate(**inputs, max_length=512, eos_token_id=tokenizer.eop_token_id)
result = tokenizer.decode(outputs[0].tolist())
```

### Using Models for Classification

```python
from transformers import AutoTokenizer, AutoModelForMultipleChoice

tokenizer = AutoTokenizer.from_pretrained("THUDM/glm-10b", trust_remote_code=True)
model = AutoModelForMultipleChoice.from_pretrained("THUDM/glm-10b", trust_remote_code=True)
model = model.half().cuda()
model.eval()

inputs = tokenizer(["Question with [MASK]."], return_tensors="pt", padding=True)
choices = [["Option A", "Option B"]]
inputs = tokenizer.build_inputs_for_multiple_choice(inputs, choices)
inputs = inputs.to('cuda')
outputs = model(**inputs)
logits = outputs.logits
```

Sources: [README.md:81-127](), [scripts/convert_glm_checkpoint_to_transformers.py]()

## Distributed Training Environment

For training large models or utilizing multiple compute nodes, GLM supports distributed training through DeepSpeed and PyTorch Distributed.

```mermaid
flowchart TD
    A["Distributed Training Setup"] --> B["Machine Configuration"]
    A --> C["Network Configuration"]
    
    B --> D["Multiple Nodes"]
    B --> E["Multiple GPUs per Node"]
    
    C --> F["SSH Configuration"]
    C --> G["NCCL/MPI Setup"]
    
    F --> H["SSH Key Exchange"]
    G --> I["initialize_distributed()"]
    
    H --> J["Launch Training"]
    I --> J
    
    J --> K["DeepSpeed Launcher"]
```

### Setup Instructions

1. Configure SSH for passwordless authentication between nodes:

```bash
# On master node
ssh-keygen -t rsa
# Copy public key to all worker nodes
ssh-copy-id user@worker1
ssh-copy-id user@worker2
```

2. Create a host file for MPI:

```
master slots=8
worker1 slots=8
worker2 slots=8
```

3. Configure environment variables:

```bash
export MASTER_ADDR=master_ip_address
export MASTER_PORT=6000
```

4. Launch training with DeepSpeed:

```bash
deepspeed --hostfile=hostfile --include=master,worker1,worker2 pretrain_glm.py [args]
```

The initialization of distributed training is handled in the `initialize_distributed` function in [pretrain_glm.py:476-503]().

Sources: [pretrain_glm.py:476-503](), [docker/cuda102.dockerfile:192-214](), [docker/cuda112.dockerfile:192-214]()

## Example Deployment Architectures

### Single-Server Deployment

```mermaid
flowchart TD
    A["User Request"] --> B["Application Server"]
    B --> C["GLM Model Server"]
    C --> D["GPU Server"]
    D --> E1["GPU 0"]
    D --> E2["GPU 1"]
    C --> F["Model Checkpoint Storage"]
```

### Multi-Server Distributed Deployment

```mermaid
flowchart TD
    A["Load Balancer"] --> B1["API Server 1"]
    A --> B2["API Server 2"]
    
    B1 --> C1["Model Server 1"]
    B2 --> C1
    B1 --> C2["Model Server 2"]
    B2 --> C2
    
    C1 --> D1["Node 1 (DeepSpeed)"]
    C2 --> D2["Node 2 (DeepSpeed)"]
    
    D1 --> E1["GPUs with Model Partition 1"]
    D2 --> E2["GPUs with Model Partition 2"]
    
    subgraph "NCCL/MPI Communication"
        E1 <--> E2
    end
```

Sources: [pretrain_glm.py:476-503](), [README.md:158-171]()

---

