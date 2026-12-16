<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/atropos · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SLURM.md](SLURM.md)
- [atroposlib/api/README.md](atroposlib/api/README.md)
- [atroposlib/api/server.py](atroposlib/api/server.py)
- [atroposlib/envs/base.py](atroposlib/envs/base.py)
- [atroposlib/envs/server_handling/openai_server.py](atroposlib/envs/server_handling/openai_server.py)
- [atroposlib/envs/server_handling/server_baseline.py](atroposlib/envs/server_handling/server_baseline.py)
- [atroposlib/envs/server_handling/server_harness.py](atroposlib/envs/server_handling/server_harness.py)
- [atroposlib/envs/server_handling/server_manager.py](atroposlib/envs/server_handling/server_manager.py)
- [atroposlib/envs/server_handling/sglang_server.py](atroposlib/envs/server_handling/sglang_server.py)
- [atroposlib/envs/server_handling/trl_vllm_server.py](atroposlib/envs/server_handling/trl_vllm_server.py)
- [atroposlib/envs/server_handling/vllm_server.py](atroposlib/envs/server_handling/vllm_server.py)
- [atroposlib/tests/test_api_compression.py](atroposlib/tests/test_api_compression.py)
- [atroposlib/tests/test_managed_server.py](atroposlib/tests/test_managed_server.py)
- [atroposlib/tests/test_reasoning_models.py](atroposlib/tests/test_reasoning_models.py)
- [atroposlib/utils/display.py](atroposlib/utils/display.py)
- [environments/configs/example.yaml](environments/configs/example.yaml)
- [environments/gsm8k_server.py](environments/gsm8k_server.py)
- [environments/gsm8k_server_axolotl.py](environments/gsm8k_server_axolotl.py)
- [environments/math_server_zero.py](environments/math_server_zero.py)

</details>



This document describes the fundamental components and systems that constitute the Atropos distributed reinforcement learning framework. It covers the three-layer architecture (coordination, environment, and inference), core data structures, and the configuration system. For details on specific environment implementations, see [Environment Types](#3). For practical usage guides, see [Using Atropos](#4).

## System Overview

Atropos is built on a three-layer architecture that decouples trajectory generation, model inference, and policy training:

```mermaid
graph TB
    subgraph Coordination["Central Coordination Layer"]
        APIServer["APIServer<br/>(FastAPI app)<br/>atroposlib/api/server.py"]
        Queue["In-Memory Queue<br/>app.state.queue"]
        EnvRegistry["Environment Registry<br/>app.state.envs"]
        Buffer["Mixed-Size Group Buffer<br/>app.state.buffer"]
    end
    
    subgraph Environment["Environment Layer (Data Producers)"]
        BaseEnv["BaseEnv<br/>atroposlib/envs/base.py:209"]
        
        Envs["Concrete Environments<br/>GSM8kEnv, MathEnv, etc."]
        
        BaseEnv --> Envs
    end
    
    subgraph Inference["Inference Layer (Model Serving)"]
        ServerManager["ServerManager<br/>atroposlib/envs/server_handling/server_manager.py:46"]
        
        ManagedServer["ManagedServer<br/>managed_server.py"]
        
        APIServerImpl["APIServer implementations:<br/>OpenAIServer, VLLMServer,<br/>SGLangServer, TrlVllmServer"]
        
        ServerManager --> ManagedServer
        ServerManager --> APIServerImpl
    end
    
    subgraph Training["Training Layer (Data Consumers)"]
        Trainer["Trainer Process<br/>example: GRPO"]
    end
    
    Envs -->|"POST /scored_data<br/>ScoredDataGroup"| APIServer
    Envs -.->|"inference requests"| ServerManager
    
    APIServer --> Queue
    APIServer --> EnvRegistry
    APIServer --> Buffer
    
    Queue -->|"GET /batch"| Trainer
    
    Trainer -->|"POST /register<br/>batch_size, max_token_len"| APIServer
    Envs -->|"POST /register-env<br/>weight, group_size"| APIServer
```

Sources: [atroposlib/envs/base.py:209-463](), [atroposlib/api/server.py:1-581](), [atroposlib/envs/server_handling/server_manager.py:46-451]()

The three layers operate asynchronously and can run on different machines, enabling heterogeneous multi-modal training across distributed environments.

## Central Coordination Layer

The coordination layer, implemented in `atroposlib/api/server.py`, manages data aggregation and batch formation for training.

### APIServer

The `APIServer` is a FastAPI application that maintains global state:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `app.state.queue` | `List[Dict]` | Main queue of `ScoredDataGroup` objects |
| `app.state.envs` | `List[Dict]` | Registry of connected environments |
| `app.state.buffer` | `Dict[int, List[Dict]]` | Per-environment buffer for mixed-size groups |
| `app.state.batchsize` | `int` | Configured batch size from trainer |
| `app.state.max_token_len` | `int` | Maximum token length for sequences |
| `app.state.status_dict` | `Dict` | Training step counter |

**Key Endpoints:**

```mermaid
graph LR
    Trainer["Trainer"] -->|"POST /register"| Register["register()<br/>server.py:248"]
    Trainer -->|"GET /batch"| GetBatch["get_batch()<br/>server.py:345"]
    Trainer -->|"GET /status"| GetStatus["get_status()<br/>server.py:442"]
    
    Env["Environment"] -->|"POST /register-env"| RegisterEnv["register_env_url()<br/>server.py:274"]
    Env -->|"POST /scored_data"| ScoredData["scored_data()<br/>server.py:410"]
    Env -->|"POST /scored_data_list"| ScoredDataList["scored_data_list()<br/>server.py:415"]
    Env -->|"GET /status-env"| GetStatusEnv["get_status_env()<br/>server.py:452"]
```

Sources: [atroposlib/api/server.py:248-581]()

### Batch Formation

The API server supports two batching strategies:

1. **Standard Heterogeneous Batching** - Uses `grab_exact_from_heterogeneous_queue()` to fill batches from multiple environments proportionally by weight.

2. **Minimum Allocation Batching** - Uses `grab_batch_with_minimum_allocations()` to guarantee each environment gets a minimum proportion of each batch (configured via `min_batch_allocation` in `RegisterEnv`).

```python
# From server.py:355-377
has_min_allocations = any(
    env.get("min_batch_allocation") is not None
    for env in app.state.envs
)

if has_min_allocations:
    batch, app.state.queue = grab_batch_with_minimum_allocations(
        app.state.queue, app.state.batchsize, app.state.envs
    )
else:
    batch, app.state.queue = grab_exact_from_heterogeneous_queue(
        app.state.queue, app.state.batchsize
    )
```

Sources: [atroposlib/api/server.py:345-389](), [atroposlib/api/utils.py]()

### Mixed-Size Group Buffering

When environments submit groups smaller than their registered `group_size`, the API buffers them and combines groups to reach the expected size using `find_groups_summing_to_target()`:

```mermaid
graph LR
    Env["Environment<br/>group_size=8"] -->|"Submit 4 sequences"| Buffer["app.state.buffer[env_id]"]
    Buffer -->|"Group 1: 4 seqs"| Buffer
    Env -->|"Submit 4 sequences"| Buffer
    Buffer -->|"Group 2: 4 seqs"| Combine["find_groups_summing_to_target()"]
    Combine -->|"Combined: 8 seqs"| Queue["app.state.queue"]
```

Sources: [atroposlib/api/server.py:188-228]()

## Environment Layer

The environment layer generates training trajectories by interacting with tasks and scoring model responses.

### BaseEnv Abstract Class

`BaseEnv` in [atroposlib/envs/base.py:209-1020]() defines the core interface all environments must implement:

**Abstract Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `async def setup()` | Load datasets and initialize state | `None` |
| `async def get_next_item()` | Get next task to solve | `Item` |
| `async def collect_trajectory(item)` | Generate and score single response | `Tuple[ScoredDataItem, List[Item]]` |
| `async def evaluate()` | Run periodic evaluation | `None` |

**Default Implementations:**

| Method | Purpose |
|--------|---------|
| `async def collect_trajectories(item)` | Generate `group_size` responses by calling `collect_trajectory()` |
| `async def postprocess_histories(trajectories)` | Optional post-processing hook |
| `async def handle_env(item_uuid)` | Orchestrate trajectory collection and sending to API |
| `async def serve()` | Main event loop managing workers and evaluation |

Sources: [atroposlib/envs/base.py:209-1020]()

### Environment Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialize: "__init__()"
    Initialize --> Setup: "setup()"
    Setup --> RegisterEnv: "register_env()"
    RegisterEnv --> SetupWandB: "setup_wandb()"
    SetupWandB --> GetServerInfo: "get_server_info()"
    GetServerInfo --> MainLoop: "serve()"
    
    MainLoop --> GetNext: "get_next_item()"
    GetNext --> CollectTraj: "collect_trajectories()"
    CollectTraj --> PostProcess: "postprocess_histories()"
    PostProcess --> SendAPI: "handle_send_to_api()"
    SendAPI --> CheckEval: "Check steps_per_eval"
    CheckEval --> Evaluate: "if time for eval"
    CheckEval --> MainLoop: "else continue"
    Evaluate --> MainLoop
    
    MainLoop --> [*]: "total_steps reached"
```

Sources: [atroposlib/envs/base.py:939-1020]()

### Worker Management

`BaseEnv.serve()` maintains a pool of async workers controlled by `max_num_workers`:

```python
# From base.py:955-997
while len(self.workers) < self.max_num_workers:
    item = await self.get_next_item()
    item_uuid = str(uuid.uuid4())
    self.running_items[item_uuid] = {"item": item, "start_time": time.time()}
    
    worker = asyncio.create_task(self.handle_env(item_uuid))
    self.workers.add(worker)
    worker.add_done_callback(self.workers.discard)
```

During evaluation, worker count can be limited via `eval_handling` configuration:
- `EvalHandlingEnum.STOP_TRAIN` - Pause all training workers
- `EvalHandlingEnum.LIMIT_TRAIN` - Reduce workers by `eval_limit_ratio`
- `EvalHandlingEnum.NONE` - Continue training at full capacity

Sources: [atroposlib/envs/base.py:939-1020]()

## Inference Layer

The inference layer abstracts multiple LLM serving backends behind a unified interface.

### ServerManager

`ServerManager` in [atroposlib/envs/server_handling/server_manager.py:46-451]() orchestrates multiple server instances:

**Initialization:**

```python
class ServerManager:
    def __init__(
        self,
        configs: Union[ServerBaseline, List[APIServerConfig]],
        server_class: APIServer = APIServer,
        slurm=False,
        testing=False,
        max_n_completions=8,
        reasoning_config: Optional[ReasoningConfig] = None,
    ):
```

**Key Responsibilities:**

1. **Server Discovery** - When `slurm=True`, reads `SLURM_JOB_NODELIST` and `NUM_TRAINING_NODES` to automatically discover inference servers on allocated nodes.

2. **Load Balancing** - Routes requests to the most available server based on semaphore values.

3. **Request Splitting** - Splits requests with `n > max_n_completions` into multiple parallel calls.

4. **Type Resolution** - Automatically selects the correct `APIServer` subclass based on `server_type` field.

```mermaid
graph TD
    SM["ServerManager"]
    
    SM -->|"manages"| S1["OpenAIServer"]
    SM -->|"manages"| S2["VLLMServer"]
    SM -->|"manages"| S3["SGLangServer"]
    SM -->|"manages"| S4["TrlVllmServer"]
    
    S1 -->|"wraps"| OAI["openai.AsyncClient"]
    S2 -->|"HTTP /generate"| VLLM["vLLM Server"]
    S3 -->|"HTTP /generate"| SG["SGLang Server"]
    S4 -->|"HTTP /generate"| TRL["TRL vLLM Server"]
    
    SM -.->|"provides"| MS["ManagedServer<br/>Context Manager"]
    MS -.->|"tracks"| SN["SequenceNode objects<br/>tokens + logprobs"]
```

Sources: [atroposlib/envs/server_handling/server_manager.py:46-451]()

### APIServer Hierarchy

The `APIServer` abstract base class in [atroposlib/envs/server_handling/server_baseline.py:274-641]() defines the interface:

**Abstract Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `async def _chat_completion_wrapper()` | Low-level chat completion | `ChatCompletion` |
| `async def _completion_wrapper()` | Low-level text completion | `Completion` |
| `async def _tokens_and_logprobs_completion_wrapper()` | Low-level token extraction | `Tuple[list, list, list, list]` |
| `async def check_server_status_task()` | Health check loop | `None` |

**Concrete Implementations:**

| Class | File | Backend |
|-------|------|---------|
| `OpenAIServer` | openai_server.py:18-154 | OpenAI-compatible API |
| `VLLMServer` | vllm_server.py:22-233 | vLLM native `/generate` endpoint |
| `SGLangServer` | sglang_server.py:19-243 | SGLang native `/generate` endpoint |
| `TrlVllmServer` | trl_vllm_server.py:26-141 | TRL's vLLM wrapper |

Sources: [atroposlib/envs/server_handling/server_baseline.py:274-641](), [atroposlib/envs/server_handling/openai_server.py:18-154](), [atroposlib/envs/server_handling/vllm_server.py:22-233](), [atroposlib/envs/server_handling/sglang_server.py:19-243]()

### Concurrency Control

Each `APIServer` uses `AsyncSemWithAdaptiveWeight` for concurrency control:

```python
# From server_baseline.py:154-225
class AsyncSemWithAdaptiveWeight(asyncio.Semaphore):
    def __init__(self, value: int):
        super().__init__(value=value)
        self.max_val = value
        self.weight = 1.0
    
    def min_val(self):
        return self.max_val * (1.0 - self.weight)
```

The semaphore reserves capacity based on `weight`, allowing dynamic priority adjustment between training and evaluation requests.

Sources: [atroposlib/envs/server_handling/server_baseline.py:154-225]()

### Request Routing

`ServerManager.wait_for_sem()` implements the load balancing logic:

```python
# From server_manager.py:184-214
async def wait_for_sem(self, is_training: bool):
    def get_available_slots():
        if is_training:
            # Training requests see slots minus reserved eval capacity
            eval_vals = [
                (max(0, server.eval_sem._value - server.eval_sem.min_val())
                 if server.eval_sem._value != server.eval_sem.max_val
                 else 0)
                for server in self.servers
            ]
            return [
                max(0, (server.sem._value - server.sem.min_val()) - eval_val)
                for server, eval_val in zip(self.servers, eval_vals)
            ]
        else:
            # Eval requests only check eval semaphore
            return [
                max(0, server.eval_sem._value - server.eval_sem.min_val())
                for server in self.servers
            ]
```

Sources: [atroposlib/envs/server_handling/server_manager.py:184-257]()

### ManagedServer Context Manager

`ManagedServer` provides automatic token and logprob tracking. For details, see [ManagedServer and Token Tracking](#2.4).

```python
# Usage pattern from environments/gsm8k_server.py:235-245
async with self.server.managed_server(tokenizer=self.tokenizer) as managed:
    chat_completions = await managed.chat_completion(
        messages=[...],
        n=self.config.group_size,
        max_tokens=self.config.max_token_length,
    )
    
    state = managed.get_state()
    nodes = state["nodes"]
    # nodes[i] contains tokens, masked_tokens, logprobs
```

Sources: [atroposlib/envs/server_handling/server_manager.py:365-451](), [environments/gsm8k_server.py:235-266]()

## Core Data Structures

### ScoredDataGroup

The primary data structure for training batches, defined in [atroposlib/envs/base.py:57-69]():

```python
class ScoredDataGroup(TypedDict):
    tokens: List[List[int]]              # Full token sequences
    masks: List[List[int]]               # Training masks (-100 for prompt, token for completion)
    scores: List[float]                  # Scalar rewards per sequence
    advantages: Optional[List[List[float]]]      # Token-level advantages
    ref_logprobs: Optional[List[List[float]]]    # Reference policy logprobs
    messages: Optional[List[List[Message]]]      # Original messages
    generation_params: Optional[Dict[str, Any]]  # Generation settings
    inference_logprobs: Optional[List[List[float]]]  # Inference policy logprobs
    group_overrides: Optional[Dict]              # Group-level training overrides
    overrides: Optional[List[Dict]]              # Per-item training overrides
    images: Optional[Any]                        # Vision data
```

**Masking Convention:**
- `tokens[i]`: Full sequence including prompt and completion
- `masks[i]`: `-100` for prompt positions (masked), actual token IDs for completion positions
- `inference_logprobs[i]`: `1.0` for prompt positions (invalid probability), actual logprobs for completion

Sources: [atroposlib/envs/base.py:57-69]()

### ScoredDataItem

Single-sequence variant of `ScoredDataGroup` used in `collect_trajectory()`:

```python
class ScoredDataItem(TypedDict):
    tokens: List[int]
    masks: List[int]
    scores: float
    advantages: Optional[List[float]]
    ref_logprobs: Optional[List[float]]
    messages: Optional[List[Message]]
    group_overrides: Optional[Dict]
    overrides: Optional[Dict]
    images: Optional[Any]
```

Sources: [atroposlib/envs/base.py:71-81]()

### SequenceNode

Produced by `ManagedServer`, tracks aligned tokens and logprobs:

```python
# From managed_server.py
class SequenceNode:
    full_text: str                    # Complete text (prompt + completion)
    tokens: List[int]                 # All tokens
    masked_tokens: List[int]          # -100 for prompt, tokens for completion
    logprobs: List[float]             # 1.0 for prompt, actual logprobs for completion
    parent: Optional[SequenceNode]    # Previous turn in conversation
```

Sources: Referenced in [atroposlib/envs/server_handling/managed_server.py]()

### Item

Generic task container used by `get_next_item()`:

```python
# From atroposlib/type_definitions.py
Item = Dict[str, Any]
```

Typically contains fields like `question`, `answer`, `problem`, etc. depending on the environment.

Sources: [atroposlib/type_definitions.py]()

### Data Flow Diagram

```mermaid
graph TB
    GNI["get_next_item()<br/>Returns Item"]
    CT["collect_trajectory(item)<br/>Returns ScoredDataItem"]
    CTS["collect_trajectories(item)<br/>Gathers group_size items"]
    SDG["ScoredDataGroup<br/>tokens, masks, scores"]
    PH["postprocess_histories()<br/>Optional transformation"]
    HSA["handle_send_to_api()<br/>Validation & logging"]
    API["POST /scored_data<br/>APIServer"]
    Queue["app.state.queue"]
    Batch["GET /batch<br/>Returns List[ScoredDataGroup]"]
    Trainer["Trainer Process"]
    
    GNI --> CT
    CT --> CTS
    CTS --> SDG
    SDG --> PH
    PH --> HSA
    HSA --> API
    API --> Queue
    Queue --> Batch
    Batch --> Trainer
```

Sources: [atroposlib/envs/base.py:321-938]()

## Configuration System

Atropos uses a three-tier configuration hierarchy to provide flexibility and composability.

### Configuration Classes

```mermaid
graph TB
    subgraph Environment["Environment Configuration"]
        BEC["BaseEnvConfig<br/>base.py:93-207"]
        
        BEC -->|"Fields"| Fields1["group_size<br/>max_num_workers<br/>steps_per_eval<br/>max_token_length<br/>thinking_mode<br/>reasoning_effort<br/>max_reasoning_tokens"]
    end
    
    subgraph Server["Server Configuration"]
        SB["ServerBaseline<br/>server_baseline.py:227-257"]
        ASC["APIServerConfig<br/>server_baseline.py:259-272"]
        
        SB -->|"Extends"| ASC
        ASC -->|"Fields"| Fields2["base_url<br/>api_key<br/>model_name<br/>timeout<br/>num_max_requests_at_once<br/>server_type"]
    end
    
    subgraph Reasoning["Reasoning Configuration"]
        RC["ReasoningConfig<br/>server_baseline.py:19-152"]
        
        RC -->|"Fields"| Fields3["enabled<br/>effort<br/>max_tokens"]
    end
    
    BEC -.->|"Creates"| RC
    RC -.->|"Used by"| SM["ServerManager"]
    ASC -.->|"Used by"| SM
```

Sources: [atroposlib/envs/base.py:93-207](), [atroposlib/envs/server_handling/server_baseline.py:19-272]()

### BaseEnvConfig

Core environment configuration with common parameters:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `group_size` | `int` | 4 | Number of responses per group |
| `max_num_workers` | `int` | -1 | Max concurrent workers (-1 = auto) |
| `max_token_length` | `int` | 2048 | Maximum generation length |
| `steps_per_eval` | `int` | 100 | Steps between evaluations |
| `tokenizer_name` | `str` | DeepHermes-3 | HuggingFace tokenizer |
| `rollout_server_url` | `str` | localhost:8000 | APIServer URL |
| `min_batch_allocation` | `Optional[float]` | None | Minimum batch proportion (0.0-1.0) |

**Reasoning Fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `thinking_mode` | `bool` | False | Enable reasoning mode |
| `reasoning_effort` | `Optional[str]` | None | Effort level (none/minimal/low/medium/high/xhigh) |
| `max_reasoning_tokens` | `Optional[int]` | None | Max reasoning tokens (1024-32000) |

Sources: [atroposlib/envs/base.py:93-207]()

### APIServerConfig

Server connection configuration:

```python
class APIServerConfig(ServerBaseline):
    api_key: Optional[str] = ""
    base_url: Optional[str] = ""
    n_kwarg_is_ignored: bool = False
    health_check: bool = True
```

Sources: [atroposlib/envs/server_handling/server_baseline.py:259-272]()

### ReasoningConfig

Configuration for reasoning-capable models (Claude Extended Thinking, DeepSeek, Hermes, etc.):

```python
@dataclass
class ReasoningConfig:
    enabled: bool = False
    effort: Optional[str] = None  # none, minimal, low, medium, high, xhigh
    max_tokens: Optional[int] = None
```

**Provider-Specific Extra Body:**

```python
# From server_baseline.py:78-120
def build_extra_body(self, base_url: Optional[str] = None) -> Optional[Dict]:
    if not self.is_reasoning_kwargs_active():
        return None
    
    is_openai_official = base_url and "api.openai.com" in base_url
    
    if is_openai_official:
        # OpenAI: {"reasoning_effort": "high"}
        effort = self.effort if self.effort else "medium"
        return {"reasoning_effort": effort}
    else:
        # OpenRouter/Nebius/etc: {"reasoning": {"enabled": True, "effort": "high"}}
        reasoning = {"enabled": True}
        if self.effort is not None:
            reasoning["effort"] = self.effort
        elif self.max_tokens is not None:
            reasoning["max_tokens"] = self.max_tokens
        return {"reasoning": reasoning}
```

Sources: [atroposlib/envs/server_handling/server_baseline.py:19-152]()

### Configuration Resolution

Environments can load configuration from multiple sources with precedence:

1. **Default** - `env_config_cls()` class method
2. **YAML file** - `--config path/to/config.yaml`
3. **CLI arguments** - `--env.group_size 8 --openai.base_url http://...`

```python
# From base.py:313-319
@classmethod
def config_init(cls) -> Tuple[BaseEnvConfig, Union[ServerBaseline, List[APIServerConfig]]]:
    return cls.env_config_cls(), ServerBaseline()
```

Sources: [atroposlib/envs/base.py:312-319](), [environments/configs/example.yaml:1-22]()

## System Integration

### Complete Request Flow

```mermaid
sequenceDiagram
    participant E as Environment<br/>(BaseEnv)
    participant SM as ServerManager
    participant IS as Inference Server<br/>(vLLM/SGLang)
    participant API as APIServer<br/>(FastAPI)
    participant T as Trainer

    Note over T,API: 1. Initialization
    T->>API: POST /register<br/>{batch_size, max_token_len}
    API-->>T: {uuid}
    
    E->>API: POST /register-env<br/>{weight, group_size, min_batch_allocation}
    API-->>E: {env_id, wandb_name, checkpoint_dir}
    
    Note over E,IS: 2. Trajectory Generation
    E->>E: get_next_item() → Item
    E->>SM: chat_completion(messages, n=group_size)
    SM->>IS: POST /generate<br/>{input_ids, logprobs: true}
    IS-->>SM: {output_ids, logprobs}
    SM-->>E: SequenceNode[]<br/>(tokens, masked_tokens, logprobs)
    
    E->>E: score(nodes) → ScoredDataGroup
    E->>API: POST /scored_data<br/>{tokens, masks, scores, advantages}
    API->>API: validate & enqueue
    API-->>E: {status: "received"}
    
    Note over T,API: 3. Batch Formation
    T->>API: GET /batch
    API->>API: grab_batch_with_minimum_allocations()
    API-->>T: {batch: [ScoredDataGroup, ...]}
    
    Note over T: 4. Training
    T->>T: compute_loss(batch)
    T->>T: update_model_weights()
    T->>IS: save_checkpoint()
```

Sources: [atroposlib/envs/base.py:939-1020](), [atroposlib/api/server.py:248-389](), [atroposlib/envs/server_handling/server_manager.py:216-297]()

### Key Abstractions

The architecture achieves flexibility through three key abstractions:

1. **Environment Abstraction** - `BaseEnv` decouples task logic from inference and training, allowing heterogeneous task types to contribute to the same policy.

2. **Server Abstraction** - `APIServer` and `ServerManager` decouple inference backend from environment logic, supporting multiple serving frameworks (vLLM, SGLang, OpenAI).

3. **Trajectory Abstraction** - `ScoredDataGroup` provides a unified representation for diverse RL data (token-level advantages, scalar rewards, reference logprobs), enabling multiple training algorithms (GRPO, DPO, RLHF).

Sources: [atroposlib/envs/base.py:209-1020](), [atroposlib/envs/server_handling/server_baseline.py:274-641](), [atroposlib/envs/server_handling/server_manager.py:46-451]()

---

