<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Evaluation and Benchmarking · fetched 2026-11-19 -->

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [11-evaluation/bigcode-evaluation-harness/SKILL.md](11-evaluation/bigcode-evaluation-harness/SKILL.md)
- [11-evaluation/bigcode-evaluation-harness/references/benchmarks.md](11-evaluation/bigcode-evaluation-harness/references/benchmarks.md)
- [11-evaluation/bigcode-evaluation-harness/references/custom-tasks.md](11-evaluation/bigcode-evaluation-harness/references/custom-tasks.md)
- [11-evaluation/bigcode-evaluation-harness/references/issues.md](11-evaluation/bigcode-evaluation-harness/references/issues.md)
- [11-evaluation/nemo-evaluator/SKILL.md](11-evaluation/nemo-evaluator/SKILL.md)
- [11-evaluation/nemo-evaluator/references/adapter-system.md](11-evaluation/nemo-evaluator/references/adapter-system.md)
- [11-evaluation/nemo-evaluator/references/configuration.md](11-evaluation/nemo-evaluator/references/configuration.md)
- [11-evaluation/nemo-evaluator/references/custom-benchmarks.md](11-evaluation/nemo-evaluator/references/custom-benchmarks.md)
- [11-evaluation/nemo-evaluator/references/execution-backends.md](11-evaluation/nemo-evaluator/references/execution-backends.md)

</details>



## Purpose and Scope

This page documents the **NeMo Evaluator SDK** skill, which provides comprehensive LLM benchmarking across 100+ evaluation tasks from 18+ harnesses. NeMo Evaluator is featured (⭐) as the primary evaluation tool in the AI Research Skills library due to its enterprise-grade capabilities, multi-backend execution support, and containerized reproducibility.

This page also covers two other prominent evaluation harnesses:
- **lm-evaluation-harness**: A widely used framework for evaluating generative language models on a broad range of tasks.
- **bigcode-evaluation-harness**: Specialized for benchmarking code generation models, including metrics like pass@k.

For other evaluation alternatives in the skills library, see [Featured Skills](#5.3) for LM Eval Harness and Lighteval comparisons.

## System Overview

NeMo Evaluator is NVIDIA's containerized evaluation platform that executes benchmarks on local Docker, Slurm HPC clusters, or cloud platforms. It distinguishes itself from alternatives through:

- **Multi-backend execution**: Single configuration runs on Docker, Slurm, or Lepton
- **Harness aggregation**: Unifies 18+ evaluation frameworks (lm-evaluation-harness, bigcode-evaluation-harness, HELM, safety-harness, etc.)
- **Container-first architecture**: Reproducible evaluation via NGC containers
- **Adapter system**: Modular request/response processing with interceptors
- **Enterprise integration**: Export results to MLflow, Weights & Biases, or local storage

The system is installed via `pip install nemo-evaluator-launcher` and accessed through the `nemo-evaluator-launcher` CLI tool.

**Key Statistics**:
- 100+ benchmarks across academic (MMLU, GSM8K, HumanEval), safety (Aegis, WildGuard), and vision-language (OCRBench, ChartQA) domains
- 18+ supported harnesses
- 3 execution backends (Local, Slurm, Lepton)
- 10+ built-in interceptors for request/response processing

Sources: [11-evaluation/nemo-evaluator/SKILL.md:1-20]()

## Architecture and Core Components

```mermaid
graph TB
    subgraph "CLI Layer"
        Launcher["nemo-evaluator-launcher CLI<br/>(Python CLI tool)"]
    end
    
    subgraph "Configuration Layer"
        HydraConfig["Hydra Configuration System<br/>config.yaml files"]
        MappingToml["mapping.toml<br/>(Task Registry)"]
    end
    
    subgraph "Execution Layer"
        LocalExec["LocalExecutor<br/>(Docker subprocess)"]
        SlurmExec["SlurmExecutor<br/>(SSH + sbatch)"]
        LeptonExec["LeptonExecutor<br/>(Cloud API)"]
        ExecDB["ExecutionDB<br/>(SQLite tracking)"]
    end
    
    subgraph "Adapter Layer"
        AdapterConfig["AdapterConfig<br/>(Interceptor chain)"]
        SystemMsg["system_message interceptor"]
        Caching["caching interceptor"]
        Endpoint["endpoint interceptor"]
        Reasoning["reasoning interceptor"]
        Logging["request_logging/response_logging"]
    end
    
    subgraph "Container Layer"
        NGC["NGC Container Registry<br/>nvcr.io/nvidia/eval-factory/"]
        Containers["Evaluation Containers<br/>(lm-eval-harness, bigcode, etc.)"]
    end
    
    subgraph "Target Layer"
        ApiEndpoint["API Endpoint<br/>(OpenAI-compatible)"]
        vLLM["vLLM Server"]
        TRT["TensorRT-LLM"]
        NIM["NVIDIA NIM"]
        NVBuild["NVIDIA Build API"]
    end
    
    Launcher --> HydraConfig
    Launcher --> MappingToml
    Launcher --> LocalExec
    Launcher --> SlurmExec
    Launcher --> LeptonExec
    
    LocalExec --> ExecDB
    SlurmExec --> ExecDB
    LeptonExec --> ExecDB
    
    HydraConfig --> AdapterConfig
    AdapterConfig --> SystemMsg
    AdapterConfig --> Caching
    AdapterConfig --> Endpoint
    AdapterConfig --> Reasoning
    AdapterConfig --> Logging
    
    LocalExec --> Containers
    SlurmExec --> Containers
    LeptonExec --> Containers
    
    Containers --> NGC
    
    Endpoint --> ApiEndpoint
    ApiEndpoint --> vLLM
    ApiEndpoint --> TRT
    ApiEndpoint --> NIM
    ApiEndpoint --> NVBuild
```

**Architecture Diagram: NeMo Evaluator Component Stack**

The architecture consists of five layers:

1. **CLI Layer**: `nemo-evaluator-launcher` command-line tool provides all user-facing commands (`run`, `status`, `ls`, `export`, `info`, `kill`)
2. **Configuration Layer**: Hydra manages YAML configurations and `mapping.toml` registers task-to-container mappings
3. **Execution Layer**: Three executor implementations share the `ExecutionDB` SQLite database for tracking invocations
4. **Adapter Layer**: `AdapterConfig` manages the interceptor chain for request/response processing
5. **Container Layer**: NGC-hosted evaluation containers execute benchmarks

Sources: [11-evaluation/nemo-evaluator/SKILL.md:11-55](), [11-evaluation/nemo-evaluator/references/execution-backends.md:1-24]()

## Execution Backends

### Backend Architecture

```mermaid
graph LR
    subgraph "User Machine"
        CLI["nemo-evaluator-launcher CLI"]
        Config["config.yaml"]
    end
    
    subgraph "Local Backend"
        DockerEngine["Docker Engine"]
        LocalContainer["Evaluation Container<br/>(docker run)"]
        LocalResults["./results/<invocation_id>/"]
    end
    
    subgraph "Slurm Backend"
        SSH["SSH Connection<br/>(paramiko)"]
        HeadNode["Cluster Head Node"]
        Sbatch["sbatch submission"]
        ComputeNode["Compute Node"]
        SlurmContainer["Evaluation Container<br/>(via Slurm job)"]
        SharedFS["Shared Filesystem<br/>/shared/results/"]
    end
    
    subgraph "Lepton Backend"
        LeptonAPI["Lepton AI API<br/>leptonai Python SDK"]
        LeptonJob["Cloud Job"]
        LeptonResults["Cloud Storage"]
    end
    
    subgraph "State Tracking"
        ExecDB["ExecutionDB<br/>(SQLite ~/.nemo-evaluator/runs.db)"]
        StageFiles["Stage Files<br/>(stage.pre-start, stage.running, stage.exit)"]
    end
    
    CLI --> Config
    CLI --> ExecDB
    
    Config -->|execution: local| DockerEngine
    DockerEngine --> LocalContainer
    LocalContainer --> LocalResults
    LocalContainer --> StageFiles
    
    Config -->|execution: slurm| SSH
    SSH --> HeadNode
    HeadNode --> Sbatch
    Sbatch --> ComputeNode
    ComputeNode --> SlurmContainer
    SlurmContainer --> SharedFS
    
    Config -->|execution: lepton| LeptonAPI
    LeptonAPI --> LeptonJob
    LeptonJob --> LeptonResults
    
    LocalResults --> ExecDB
    SharedFS --> ExecDB
    LeptonResults --> ExecDB
```

**Execution Backend Flow Diagram**

### LocalExecutor

The `LocalExecutor` runs evaluation containers on the local machine using Docker:

1. Reads `mapping.toml` to find container image for task
2. Creates run configuration with volume mounts
3. Executes `docker run` via subprocess
4. Monitors stage files in output directory for status tracking
5. Collects results from mounted volumes

**Status tracking files**:
| File | State |
|------|-------|
| `stage.pre-start` | Container starting |
| `stage.running` | Evaluation in progress |
| `stage.exit` | Evaluation complete |

**Configuration example**:
```yaml
defaults:
  - execution: local

execution:
  output_dir: ./results
  docker_args:
    - "--gpus=all"
    - "--shm-size=16g"
  memory_limit: "64g"
  cpus: 8
```

Sources: [11-evaluation/nemo-evaluator/references/execution-backends.md:25-89]()

### SlurmExecutor

The `SlurmExecutor` submits jobs to HPC clusters via SSH:

1. Establishes SSH connection to cluster head node
2. Generates Slurm batch script with resource specifications
3. Submits via `sbatch` command
4. Queries job status using `sacct`
5. Retrieves results from shared filesystem

**Job state mapping**:
| Slurm State | ExecutionState |
|------------|----------------|
| PENDING | pending |
| RUNNING | running |
| COMPLETED | completed |
| FAILED | failed |
| CANCELLED | cancelled |

**Configuration example**:
```yaml
defaults:
  - execution: slurm

execution:
  hostname: cluster.example.com
  account: my_account
  partition: gpu
  nodes: 1
  gpus_per_node: 8
  walltime: "04:00:00"
  output_dir: /shared/nfs/results
```

Sources: [11-evaluation/nemo-evaluator/references/execution-backends.md:91-223]()

### LeptonExecutor

The `LeptonExecutor` runs evaluations on Lepton AI's cloud platform:

1. Creates Lepton job specification
2. Submits job via Lepton API
3. Polls job status via API
4. Retrieves results when complete

**Configuration example**:
```yaml
defaults:
  - execution: lepton

execution:
  resource_shape: gpu.a100-80g
  num_replicas: 1
  env_vars:
    NGC_API_KEY: NGC_API_KEY
```

Sources: [11-evaluation/nemo-evaluator/references/execution-backends.md:225-273]()

### ExecutionDB State Tracking

All backends share an SQLite database at `~/.nemo-evaluator/runs.db` for tracking invocations:

```mermaid
erDiagram
    EXECUTION_DB {
        string invocation_id PK
        string job_id
        string status
        string backend
        timestamp created_at
        string config_path
        string output_dir
    }
```

**Database Schema: ExecutionDB**

Query via CLI:
```bash
nemo-evaluator-launcher ls runs
nemo-evaluator-launcher info <invocation_id>
nemo-evaluator-launcher status <invocation_id>
```

Sources: [11-evaluation/nemo-evaluator/references/execution-backends.md:286-309]()

## Adapter and Interceptor System

### Interceptor Pipeline

```mermaid
graph TB
    subgraph "Request Phase (Forward Order)"
        Request["Evaluation Request"]
        SystemMsgReq["system_message<br/>(inject system prompt)"]
        ReqLog["request_logging<br/>(log outbound request)"]
        Cache["caching<br/>(check cache)"]
        EndpointReq["endpoint<br/>(HTTP call)"]
    end
    
    subgraph "API Communication"
        HTTP["HTTP POST to API endpoint"]
        Model["Model Inference<br/>(vLLM/TRT-LLM/NIM)"]
    end
    
    subgraph "Response Phase (Reverse Order)"
        EndpointResp["endpoint<br/>(receive response)"]
        ReasoningResp["reasoning<br/>(extract think tokens)"]
        RespLog["response_logging<br/>(log response)"]
        Response["Parsed Response"]
    end
    
    Request --> SystemMsgReq
    SystemMsgReq --> ReqLog
    ReqLog --> Cache
    Cache -->|cache miss| EndpointReq
    Cache -->|cache hit| Response
    EndpointReq --> HTTP
    HTTP --> Model
    Model --> HTTP
    HTTP --> EndpointResp
    EndpointResp --> ReasoningResp
    ReasoningResp --> RespLog
    RespLog --> Response
```

**Adapter Interceptor Pipeline Architecture**

The adapter system processes requests and responses through a chain of interceptors defined in `AdapterConfig`. Interceptors execute in order for requests and reverse order for responses.

Sources: [11-evaluation/nemo-evaluator/references/adapter-system.md:1-27]()

### Built-in Interceptors

| Interceptor | Phase | Purpose | Configuration |
|------------|-------|---------|---------------|
| `system_message` | Request | Inject system prompt into chat messages | `system_message: str` |
| `request_logging` | Request | Log outbound API requests | `max_requests: int` |
| `caching` | Request | Cache responses to avoid repeated calls | `cache_dir: str`, `reuse_cached_responses: bool` |
| `endpoint` | Both | Perform HTTP communication (auto-added) | None |
| `reasoning` | Response | Extract and remove thinking tokens | `start_reasoning_token: str`, `end_reasoning_token: str` |
| `response_logging` | Response | Log API responses | `max_responses: int` |
| `progress_tracking` | Both | Report progress to external URL | `progress_tracking_url: str`, `progress_tracking_interval: int` |

**Configuration example**:
```yaml
target:
  api_endpoint:
    adapter_config:
      interceptors:
        - name: system_message
          config:
            system_message: "You are a helpful assistant."
        - name: caching
          config:
            cache_dir: "./cache"
            reuse_cached_responses: true
        - name: endpoint
        - name: reasoning
          config:
            start_reasoning_token: ""
```

Sources: [11-evaluation/nemo-evaluator/references/adapter-system.md:54-173]()

### Python API Usage

Programmatic adapter configuration:

```python
from nemo_evaluator.adapters.adapter_config import AdapterConfig, InterceptorConfig

adapter_config = AdapterConfig(
    interceptors=[
        InterceptorConfig(
            name="system_message",
            config={"system_message": "You are a helpful assistant."}
        ),
        InterceptorConfig(name="endpoint"),
        InterceptorConfig(
            name="reasoning",
            config={
                "start_reasoning_token": ""
            }
        )
    ]
)
```

Sources: [11-evaluation/nemo-evaluator/references/adapter-system.md:174-212]()

### Endpoint Types

NeMo Evaluator supports multiple OpenAI-compatible endpoint types:

| Type | Use Case | URL Pattern |
|------|----------|-------------|
| `chat` | Chat completions (default) | `/v1/chat/completions` |
| `completions` | Text completions | `/v1/completions` |
| `vlm` | Vision-language models | `/v1/chat/completions` with image support |
| `embedding` | Embedding generation | `/v1/embeddings` |

**Configuration**:
```yaml
target:
  api_endpoint:
    type: chat  # or completions, vlm, embedding
    url: http://localhost:8000/v1/chat/completions
```

Sources: [11-evaluation/nemo-evaluator/references/adapter-system.md:215-244]()

## Task Registry and Harness Integration

### Task Registry Structure

```mermaid
graph TB
    subgraph "Task Discovery"
        MappingToml["mapping.toml<br/>(Task Registry)"]
        LSCommand["nemo-evaluator-launcher ls tasks"]
    end
    
    subgraph "Harness Definitions"
        LMEval["[lm-evaluation-harness]<br/>container = nvcr.io/.../lm-eval"]
        BigCode["[bigcode-evaluation-harness]<br/>container = nvcr.io/.../bigcode"]
        Safety["[safety-harness]<br/>container = nvcr.io/.../safety"]
        VLM["[vlmevalkit]<br/>container = nvcr.io/.../vlm"]
    end
    
    subgraph "Task Definitions"
        TaskMMLP["[lm-evaluation-harness.tasks.chat.mmlu_pro]<br/>required_env_vars = [HF_TOKEN]"]
        TaskHuman["[bigcode-evaluation-harness.tasks.chat.humaneval]<br/>required_env_vars = []"]
        TaskAegis["[safety-harness.tasks.chat.aegis]<br/>required_env_vars = []"]
        TaskOCR["[vlmevalkit.tasks.vlm.ocrbench]<br/>required_env_vars = []"]
    end
    
    subgraph "Runtime Resolution"
        ConfigTasks["evaluation.tasks:<br/>- name: mmlu_pro"]
        ContainerPull["docker pull nvcr.io/.../lm-eval"]
        ContainerRun["docker run with task config"]
    end
    
    MappingToml --> LMEval
    MappingToml --> BigCode
    MappingToml --> Safety
    MappingToml --> VLM
    
    LMEval --> TaskMMLP
    BigCode --> TaskHuman
    Safety --> TaskAegis
    VLM --> TaskOCR
    
    LSCommand --> MappingToml
    
    ConfigTasks --> MappingToml
    MappingToml --> ContainerPull
    ContainerPull --> ContainerRun
```

**Task Registry and Container Resolution Flow**

The `mapping.toml` file maps task names to NGC container images and metadata. Structure:

```toml
[lm-evaluation-harness]
container = "nvcr.io/nvidia/eval-factory/lm-eval-harness:0.4.4"

[lm-evaluation-harness.tasks.chat.mmlu_pro]
required_env_vars = ["HF_TOKEN"]

[lm-evaluation-harness.tasks.chat.gsm8k_cot_instruct]
required_env_vars = []

[bigcode-evaluation-harness]
container = "nvcr.io/nvidia/eval-factory/bigcode:2.0.0"

[bigcode-evaluation-harness.tasks.chat.humaneval]
required_env_vars = []
```

Sources: [11-evaluation/nemo-evaluator/SKILL.md:337-352]()

### Supported Harnesses

| Harness | Task Count | Categories | Container |
|---------|-----------|------------|-----------|
| `lm-evaluation-harness` | 60+ | MMLU, GSM8K, HellaSwag, ARC | lm-eval-harness:0.4.4 |
| `simple-evals` | 20+ | GPQA, MATH, AIME | simple-evals:latest |
| `bigcode-evaluation-harness` | 25+ | HumanEval, MBPP, MultiPL-E | bigcode:2.0.0 |
| `safety-harness` | 3 | Aegis, WildGuard | safety-harness:latest |
| `garak` | 1 | Security probing | garak:latest |
| `vlmevalkit` | 6+ | OCRBench, ChartQA, MMMU | vlm-eval:latest |
| `bfcl` | 6 | Function calling v2/v3 | bfcl:latest |
| `mtbench` | 2 | Multi-turn conversation | mtbench:latest |
| `livecodebench` | 10+ | Live coding evaluation | livecodebench:latest |
| `helm` | 15 | Medical domain | helm:latest |
| `nemo-skills` | 8 | Math, science, agentic | nemo-skills:latest |

Each harness is packaged as a separate NGC container with the `nemo-evaluator` core library pre-installed.

Sources: [11-evaluation/nemo-evaluator/SKILL.md:337-352]()

### Task Configuration

Tasks are configured in the `evaluation.tasks` section:

```yaml
evaluation:
  tasks:
    # Simple task (no env vars)
    - name: ifeval
    
    # Task requiring HuggingFace token
    - name: gpqa_diamond
      env_vars:
        HF_TOKEN: HF_TOKEN  # Maps to $HF_TOKEN
    
    # Task with overrides
    - name: humaneval
      nemo_evaluator_config:
        config:
          params:
            temperature: 0.8
            n_samples: 200
```

Common required environment variables:
| Task | Required Env Vars |
|------|------------------|
| `gpqa_diamond` | `HF_TOKEN` |
| `mmlu` | `HF_TOKEN` |
| `math_test_500_nemo` | `JUDGE_API_KEY` |
| `aime` | `JUDGE_API_KEY` |
| `slidevqa` | `OPENAI_CLIENT_ID`, `OPENAI_CLIENT_SECRET` |

Sources: [11-evaluation/nemo-evaluator/SKILL.md:99-111](), [11-evaluation/nemo-evaluator/references/configuration.md:242-262]()

## Configuration System

### Hydra Configuration Hierarchy

```mermaid
graph TB
    subgraph "Configuration Sources (Highest to Lowest Priority)"
        CLI["CLI Overrides<br/>-o key=value"]
        TaskConfig["Task-Specific Config<br/>tasks[].nemo_evaluator_config"]
        GlobalConfig["Global Evaluation Config<br/>evaluation.nemo_evaluator_config"]
        FrameworkDefaults["Framework Defaults<br/>(in container FDF)"]
        SystemDefaults["System Defaults"]
    end
    
    subgraph "Configuration Sections"
        Defaults["defaults:<br/>- execution: local<br/>- deployment: none"]
        Execution["execution:<br/>output_dir, backend-specific"]
        Target["target:<br/>api_endpoint, adapter_config"]
        Evaluation["evaluation:<br/>nemo_evaluator_config, tasks"]
    end
    
    subgraph "Resolution"
        HydraResolver["Hydra Resolver"]
        FinalConfig["Final Configuration"]
    end
    
    CLI --> HydraResolver
    TaskConfig --> HydraResolver
    GlobalConfig --> HydraResolver
    FrameworkDefaults --> HydraResolver
    SystemDefaults --> HydraResolver
    
    Defaults --> HydraResolver
    Execution --> HydraResolver
    Target --> HydraResolver
    Evaluation --> HydraResolver
    
    HydraResolver --> FinalConfig
```

**Configuration Resolution Hierarchy**

### Core Configuration Structure

```yaml
# config.yaml
defaults:
  - execution: local      # Backend: local, slurm, lepton
  - deployment: none      # Deployment: none, vllm, sglang, nim
  - _self_

execution:
  output_dir: ./results
  mode: sequential

target:
  api_endpoint:
    model_id: meta/llama-3.1-8b-instruct
    url: https://integrate.api.nvidia.com/v1/chat/completions
    api_key_name: NGC_API_KEY
    type: chat
    adapter_config:
      interceptors: []

evaluation:
  nemo_evaluator_config:
    config:
      params:
        temperature: 0.0
        max_new_tokens: 512
        parallelism: 4
        limit_samples: null
        num_fewshot: 5
  
  tasks:
    - name: ifeval
    - name: gpqa_diamond
      env_vars:
        HF_TOKEN: HF_TOKEN
```

Sources: [11-evaluation/nemo-evaluator/references/configuration.md:1-42]()

### Evaluation Parameters

Global parameters applied to all tasks unless overridden:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `temperature` | Sampling temperature | 0.0 |
| `max_new_tokens` | Max generation length | 512 |
| `parallelism` | Concurrent API requests | 4 |
| `limit_samples` | Limit samples (null = all) | null |
| `num_fewshot` | Few-shot examples | 5 |
| `random_seed` | Random seed for determinism | 42 |
| `request_timeout` | API timeout in seconds | 300 |

**Global configuration**:
```yaml
evaluation:
  nemo_evaluator_config:
    config:
      params:
        temperature: 0.0
        max_new_tokens: 1024
        parallelism: 8
```

**Task-specific override**:
```yaml
evaluation:
  tasks:
    - name: humaneval
      nemo_evaluator_config:
        config:
          params:
            temperature: 0.8
            n_samples: 200
```

Sources: [11-evaluation/nemo-evaluator/references/configuration.md:134-162]()

### CLI Override Syntax

```bash
# Basic overrides
nemo-evaluator-launcher run \
  --config-dir . \
  --config-name config \
  -o execution.output_dir=/custom/path \
  -o target.api_endpoint.model_id=my-model

# Add new values (+ prefix)
nemo-evaluator-launcher run \
  --config-dir . \
  --config-name config \
  -o +evaluation.nemo_evaluator_config.config.params.limit_samples=10 \
  -o +evaluation.nemo_evaluator_config.config.params.parallelism=8

# Complex values (quoted)
nemo-evaluator-launcher run \
  --config-dir . \
  --config-name config \
  -o 'evaluation.tasks=[{name: ifeval}, {name: gsm8k}]'
```

Sources: [11-evaluation/nemo-evaluator/references/configuration.md:165-219]()

## Custom Benchmark Integration

### Framework Definition Files (FDFs)

Custom benchmarks are added through FDFs that define evaluation tasks, commands, and output parsing:

```yaml
# framework_def.yaml
framework:
  name: my-custom-framework
  package_name: my_custom_eval

defaults:
  command: "python -m my_custom_eval.run --model-id {model_id} --task {task} --output-dir {output_dir}"

evaluations:
  - name: custom_task_1
    defaults:
      temperature: 0.0
      max_new_tokens: 512
      extra:
        custom_param: value
  
  - name: custom_task_2
    defaults:
      temperature: 0.7
      max_new_tokens: 1024
```

**Output parser implementation**:
```python
# my_custom_eval/parser.py
def parse_output(output_dir: str) -> dict:
    """Parse evaluation results into NeMo Evaluator schema."""
    results_file = Path(output_dir) / "results.json"
    with open(results_file) as f:
        raw_results = json.load(f)
    
    return {
        "metrics": {
            "accuracy": raw_results["score"],
            "total_samples": raw_results["num_samples"]
        }
    }
```

Sources: [11-evaluation/nemo-evaluator/references/custom-benchmarks.md:1-81]()

### Custom Container Creation

```dockerfile
# Dockerfile
FROM python:3.10-slim

# Install nemo-evaluator core
RUN pip install nemo-evaluator

# Install custom framework
COPY my_custom_eval/ /opt/my_custom_eval/
RUN pip install /opt/my_custom_eval/

# Copy framework definition
COPY framework_def.yaml /opt/framework_def.yaml

WORKDIR /opt
ENTRYPOINT ["python", "-m", "nemo_evaluator"]
```

**Build and register**:
```bash
docker build -t my-registry/custom-eval:1.0 .
docker push my-registry/custom-eval:1.0
```

**Add to mapping.toml**:
```toml
[my-custom-framework]
container = "my-registry/custom-eval:1.0"

[my-custom-framework.tasks.chat.custom_task_1]
required_env_vars = []

[my-custom-framework.tasks.chat.custom_task_2]
required_env_vars = ["CUSTOM_API_KEY"]
```

Sources: [11-evaluation/nemo-evaluator/references/custom-benchmarks.md:83-130]()

### Dataset Mounting

Mount proprietary datasets at runtime:

```yaml
evaluation:
  tasks:
    - name: custom_task_1
      dataset_dir: /path/to/local/data
      dataset_mount_path: /data  # Mounted in container
      env_vars:
        DATA_PATH: /data/custom.jsonl
```

The launcher sets `NEMO_EVALUATOR_DATASET_DIR` environment variable inside the container.

Sources: [11-evaluation/nemo-evaluator/references/custom-benchmarks.md:132-172]()

## CLI Command Reference

### Command Overview

| Command | Description | Example |
|---------|-------------|---------|
| `run` | Execute evaluation with config | `nemo-evaluator-launcher run --config-dir . --config-name config` |
| `status <id>` | Check job status | `nemo-evaluator-launcher status inv_abc123` |
| `info <id>` | View detailed job info | `nemo-evaluator-launcher info inv_abc123` |
| `ls tasks` | List available benchmarks | `nemo-evaluator-launcher ls tasks` |
| `ls runs` | List all invocations | `nemo-evaluator-launcher ls runs` |
| `export <id>` | Export results | `nemo-evaluator-launcher export inv_abc123 --dest mlflow` |
| `kill <id>` | Terminate running job | `nemo-evaluator-launcher kill inv_abc123` |

Sources: [11-evaluation/nemo-evaluator/SKILL.md:403-413]()

### Result Export

Export results to external platforms:

```bash
# Export to MLflow
nemo-evaluator-launcher export <invocation_id> --dest mlflow

# Export to Weights & Biases
nemo-evaluator-launcher export <invocation_id> --dest wandb

# Export to local JSON
nemo-evaluator-launcher export <invocation_id> --dest local --format json
```

Sources: [11-evaluation/nemo-evaluator/SKILL.md:269-281]()

### Status Monitoring

```bash
# Check status (queries backend)
nemo-evaluator-launcher status <invocation_id>

# View detailed info
nemo-evaluator-launcher info <invocation_id>

# List all runs
nemo-evaluator-launcher ls runs

# View results
cat results/<invocation_id>/<task>/artifacts/results.yml
```

For Slurm jobs, status queries `sacct` to map Slurm states to `ExecutionState` values.

Sources: [11-evaluation/nemo-evaluator/SKILL.md:134-145](), [11-evaluation/nemo-evaluator/references/execution-backends.md:189-203]()

## BigCode Evaluation Harness

The BigCode Evaluation Harness is a specialized tool for benchmarking code generation models. It focuses on functional correctness and supports a wide array of programming languages and tasks.

### Key Features

-   **Code Generation with Unit Tests**: Evaluates models by executing generated code against unit tests, reporting `pass@k` metrics.
-   **Multi-Language Support**: Benchmarks like MultiPL-E extend HumanEval and MBPP to 18 programming languages.
-   **Instruction-Tuned Model Evaluation**: Provides specific tasks and configurations for evaluating instruction-following code models.
-   **Memory Optimization**: Includes options for 4-bit/8-bit quantization, reduced batch sizes, and half-precision to manage GPU memory.
-   **Safe Code Execution**: Recommends using Docker for executing generated code to ensure isolation and prevent system compromise.

Sources: [11-evaluation/bigcode-evaluation-harness/SKILL.md:1-15](), [11-evaluation/bigcode-evaluation-harness/references/benchmarks.md:6-8](), [11-evaluation/bigcode-evaluation-harness/references/issues.md:60-98]()

### Benchmarks

The harness supports various benchmarks, categorized by their evaluation method.

#### Code Generation with Unit Tests

These benchmarks test functional correctness by executing generated code against provided unit tests. The primary metric is `pass@k`.

| Benchmark | Description | Dataset | Key Features | Usage Example |
|---|---|---|---|---|
| **HumanEval** | 164 Python programming problems from OpenAI. | `openai_humaneval` | Function completion with docstrings. | `accelerate launch main.py --model bigcode/starcoder2-7b --tasks humaneval --allow_code_execution` |
| **HumanEval+** | Extended HumanEval with 80x more test cases. | `evalplus/humanevalplus` | Catches edge cases; longer execution. | `accelerate launch main.py --model bigcode/starcoder2-7b --tasks humanevalplus --allow_code_execution` |
| **MBPP** | 1,000 crowd-sourced Python problems for entry-level programmers. | `mbpp` | Task description, 3 automated test cases. | `accelerate launch main.py --model bigcode/starcoder2-7b --tasks mbpp --allow_code_execution` |
| **MBPP+** | 399 curated MBPP problems with 35x more test cases. | `evalplus/mbppplus` | Stricter evaluation than original MBPP. | `accelerate launch main.py --model bigcode/starcoder2-7b --tasks mbppplus --allow_code_execution` |
| **MultiPL-E** | HumanEval and MBPP translated to 18 languages. | N/A | Supports Python, Java, C++, Go, Rust, etc. Requires Docker for safe execution. | `accelerate launch main.py --tasks multiple-js --generation_only` then `docker run ...` |
| **APPS** | 10,000 Python problems across introductory, interview, and competition difficulties. | N/A | Diverse problem set for various skill levels. | `accelerate launch main.py --tasks apps-introductory --allow_code_execution` |
| **DS-1000** | 1,000 data science problems across 7 Python libraries. | N/A | Requires specific Python 3.7.10 and PyTorch 1.12.1. | `accelerate launch main.py --tasks ds1000-all-completion --allow_code_execution` |
| **Mercury** | 1,889 tasks for evaluating computational efficiency. | N/A | Uses "Beyond@k" metric. | `accelerate launch main.py --tasks mercury --allow_code_execution` |

Sources: [11-evaluation/bigcode-evaluation-harness/references/benchmarks.md:9-202]()

#### Code Generation Without Unit Tests

These benchmarks use text-based metrics like BLEU or Exact Match.

| Benchmark | Description | Metric | Use Case | Usage Example |
|---|---|---|---|---|
| **SantaCoder-FIM** | 4,792 fill-in-the-middle tasks for Python, JS, Java. | Exact Match | Evaluating FIM/infilling capabilities. | `accelerate launch main.py --tasks santacoder_fim` |
| **CoNaLa** | Natural language to Python code generation. | BLEU score | Code generation from natural language. | `accelerate launch main.py --tasks conala --do_sample False` |
| **Concode** | Natural language to Java code generation. | BLEU score | Code generation from natural language. | `accelerate launch main.py --tasks concode --do_sample False` |

Sources: [11-evaluation/bigcode-evaluation-harness/references/benchmarks.md:204-257]()

### Custom Task Implementation

To add a custom evaluation task, you need to create a Python class that inherits from `bigcode_eval.base.Task` and implement several methods:

```mermaid
classDiagram
    class Task {
        +DATASET_PATH: str
        +DATASET_NAME: str
        +__init__(stop_words, requires_execution)
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }

    class MyCustomTask {
        +DATASET_PATH = "username/dataset-name"
        +DATASET_NAME = None
        +__init__()
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }

    Task <|-- MyCustomTask : inherits
```

**Class Diagram: Custom Task Implementation**

**Key methods**:
-   `DATASET_PATH`, `DATASET_NAME`: Specify the HuggingFace dataset.
-   `__init__`: Initializes with `stop_words` (for post-processing) and `requires_execution` (boolean).
-   `get_dataset`: Loads the evaluation dataset.
-   `get_prompt`: Formats a document into a model prompt.
-   `get_reference`: Extracts the reference solution or test cases.
-   `postprocess_generation`: Cleans up model output (e.g., removes extra text).
-   `process_results`: Executes tests and computes metrics (e.g., `code_eval` for `pass@k`, `bleu` for BLEU score).

After implementing the task, it must be registered in `bigcode_eval/tasks/__init__.py` by adding it to the `TASK_REGISTRY` dictionary.

Sources: [11-evaluation/bigcode-evaluation-harness/references/custom-tasks.md:1-113]()

### Common Issues and Troubleshooting

| Issue | Symptom | Solution |
|---|---|---|
| **PyTorch Version Conflicts** | Import errors, CUDA incompatibility. | Install PyTorch separately *before* the harness, matching your CUDA version. |
| **DS-1000 Requirements** | Errors when running DS-1000. | Use Python 3.7.10 and specific `pip install -e ".[ds1000]"` and PyTorch 1.12.1. |
| **HuggingFace Authentication** | `401 Unauthorized` for gated models/datasets. | Run `huggingface-cli login` and use `--use_auth_token` flag. |
| **CUDA Out of Memory** | `torch.cuda.OutOfMemoryError`. | Use `--load_in_8bit` or `--load_in_4bit`, reduce `--batch_size`, use `--precision fp16/bf16`. |
| **Code Execution Not Allowed** | Error about disabled code execution. | Add `--allow_code_execution` flag. |
| **Execution Timeout/Hang** | Evaluation hangs or times out. | Use Docker for isolation (generate first, then evaluate in Docker), or `--limit` samples for debugging. |
| **Results Don't Match Paper** | `pass@k` scores differ from reported values. | Verify `--n_samples` (>=200 for accurate `pass@k`), `--temperature` (0.2 for `pass@1`, 0.8 for `pass@10/100`), exact task names, and prompting differences (`--instruction_tokens`, `--prompt`). |
| **Inconsistent Results** | Different scores across runs. | Use `--do_sample False` and `--temperature 0.0` for deterministic results, or high `--n_samples` to reduce noise. |

Sources: [11-evaluation/bigcode-evaluation-harness/references/issues.md:1-228]()

## Integration with Skill Ecosystem

NeMo Evaluator integrates with other featured skills in the AI Research Skills library:

**Pre-evaluation pipeline**:
1. **Train models**: Use VERL, GRPO, or TRL skills (see [Post-Training and Alignment](#5.3.1))
2. **Deploy for serving**: Use vLLM skill for inference endpoints (see [Inference and Serving](#5.3.2))
3. **Evaluate**: Run NeMo Evaluator against the deployed endpoint

**Configuration for vLLM endpoint**:
```yaml
target:
  api_endpoint:
    model_id: my-fine-tuned-model
    url: http://localhost:8000/v1/chat/completions  # vLLM server
    api_key_name: ""  # No key needed for local
```

**Post-evaluation**:
- Export results to MLflow (see [Monitoring](#12-monitoring) skills)
- Document results in papers (see [ML Paper Writing](#5.3.6))

Sources: [11-evaluation/nemo-evaluator/SKILL.md:90-97]()

## Common Issues and Troubleshooting

### Container Pull Failures

```bash
# Configure NGC credentials
docker login nvcr.io -u '$oauthtoken' -p $NGC_API_KEY
```

### Task Environment Variables

Some tasks require specific environment variables:
```yaml
evaluation:
  tasks:
    - name: gpqa_diamond
      env_vars:
        HF_TOKEN: HF_TOKEN  # Maps to $HF_TOKEN from host
```

### Evaluation Timeouts

Increase parallelism or reduce samples:
```bash
-o +evaluation.nemo_evaluator_config.config.params.parallelism=8
-o +evaluation.nemo_evaluator_config.config.params.limit_samples=100
```

### Slurm Job Issues

Check account and partition:
```yaml
execution:
  account: correct_account
  partition: gpu
  qos: normal
```

### Result Reproducibility

Ensure deterministic configuration:
```yaml
evaluation:
  nemo_evaluator_config:
    config:
      params:
        temperature: 0.0  # Deterministic sampling
        random_seed: 42
        num_fewshot: 5    # Match paper's fewshot count
```

Sources: [11-evaluation/nemo-evaluator/SKILL.md:353-401]()

## Requirements and Resources

**Python**: 3.10-3.13  
**Docker**: Required for local execution  
**NGC API Key**: For pulling containers and using NVIDIA Build  
**HF_TOKEN**: Required for some benchmarks (GPQA, MMLU)

**Resources**:
- GitHub: https://github.com/NVIDIA-NeMo/Evaluator
- NGC Containers: nvcr.io/nvidia/eval-factory/
- NVIDIA Build: https://build.nvidia.com (free hosted models)

Sources: [11-evaluation/nemo-evaluator/SKILL.md:482-494]()

---

