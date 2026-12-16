<!-- source: DeepWiki mcp.deepwiki.com · repo rllm-org/rllm · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [examples/geo3k/train_geo3k.sh](examples/geo3k/train_geo3k.sh)
- [examples/solver_judge/solver_judge_flow_colab.ipynb](examples/solver_judge/solver_judge_flow_colab.ipynb)
- [pyproject.toml](pyproject.toml)
- [rllm/agents/frozenlake_agent.py](rllm/agents/frozenlake_agent.py)
- [rllm/engine/agent_execution_engine.py](rllm/engine/agent_execution_engine.py)
- [rllm/environments/browsergym/browsergym.py](rllm/environments/browsergym/browsergym.py)
- [rllm/environments/frozenlake/frozenlake.py](rllm/environments/frozenlake/frozenlake.py)
- [rllm/trainer/agent_trainer.py](rllm/trainer/agent_trainer.py)
- [rllm/trainer/verl/ray_runtime_env.py](rllm/trainer/verl/ray_runtime_env.py)
- [tests/trainer/verl/test_ray_runtime_env.py](tests/trainer/verl/test_ray_runtime_env.py)

</details>



## Purpose and Scope

This document describes the fundamental architectural design of the rLLM framework, including the core abstractions for agent-environment interaction, trajectory generation, and training pipeline orchestration. It covers the main system components and their interactions at a conceptual level.

For specific implementation details of individual components, see:
- System data flow: [System Design and Data Flow](#2.1)
- Agent execution implementation: [Agent Execution Engine](#2.2)
- Multi-agent workflows: [Workflow Engine](#2.3)
- Function-based workflows: [SDK Engine](#2.4)
- Backend-specific training details: [Training Backends](#3)
- Agent and environment implementations: [Agents and Environments](#4)

---

## Layered System Architecture

rLLM is organized into seven distinct layers that separate concerns and enable flexible deployment:

```mermaid
graph TB
    subgraph Layer1["User Interface Layer"]
        CLI["CLI Entry Points<br/>train()"]
        Config["Configuration<br/>OmegaConf/Hydra"]
    end
    
    subgraph Layer2["Training Orchestration Layer"]
        AgentTrainer["AgentTrainer<br/>Backend dispatcher"]
        VerlBackend["VERL Backend<br/>Distributed training"]
        TinkerBackend["Tinker Backend<br/>Service-based training"]
        FireworksBackend["Fireworks Backend<br/>API-based training"]
    end
    
    subgraph Layer3["Execution Layer"]
        AgentExec["AgentExecutionEngine<br/>Direct agent-env"]
        WorkflowExec["AgentWorkflowEngine<br/>Multi-agent workflows"]
        SdkExec["AgentSdkEngine<br/>Function-based"]
    end
    
    subgraph Layer4["LLM Inference Layer"]
        VerlEngine["VerlEngine<br/>vLLM/SGLang"]
        OpenAIEngine["OpenAIEngine<br/>External APIs"]
        TinkerEngine["TinkerEngine<br/>Tinker service"]
    end
    
    subgraph Layer5["Domain Layer"]
        BaseAgent["BaseAgent<br/>update_from_env()<br/>update_from_model()"]
        BaseEnv["BaseEnv<br/>reset()<br/>step()"]
        Workflow["Workflow<br/>run()"]
    end
    
    CLI --> Config
    CLI --> AgentTrainer
    Config --> AgentTrainer
    
    AgentTrainer --> VerlBackend
    AgentTrainer --> TinkerBackend
    AgentTrainer --> FireworksBackend
    
    VerlBackend --> AgentExec
    VerlBackend --> WorkflowExec
    VerlBackend --> SdkExec
    TinkerBackend --> AgentExec
    TinkerBackend --> WorkflowExec
    FireworksBackend --> WorkflowExec
    
    AgentExec --> VerlEngine
    AgentExec --> OpenAIEngine
    AgentExec --> TinkerEngine
    WorkflowExec --> VerlEngine
    WorkflowExec --> OpenAIEngine
    WorkflowExec --> TinkerEngine
    SdkExec --> VerlEngine
    SdkExec --> OpenAIEngine
    SdkExec --> TinkerEngine
    
    AgentExec --> BaseAgent
    AgentExec --> BaseEnv
    WorkflowExec --> Workflow
    SdkExec --> Workflow
    
    BaseAgent --> BaseEnv
```

**System Layers:**

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| User Interface | Entry points and configuration | CLI scripts, Hydra configs |
| Training Orchestration | Backend selection and dispatch | `AgentTrainer` |
| Execution | Trajectory generation strategies | `AgentExecutionEngine`, `AgentWorkflowEngine`, `AgentSdkEngine` |
| LLM Inference | Model serving abstraction | `VerlEngine`, `OpenAIEngine`, `TinkerEngine` |
| Domain | Task-specific implementations | `BaseAgent`, `BaseEnv`, `Workflow` |
| Reward | Performance evaluation | Reward functions (see [Reward System](#5)) |
| Data | Dataset management | DataLoader, parquet files (see [Data Management](#6)) |

**Sources:** [README.md:1-131](), [rllm/trainer/agent_trainer.py:1-179](), [rllm/engine/agent_execution_engine.py:1-623]()

---

## Agent-Environment Interaction Model

The fundamental abstraction in rLLM is the agent-environment interaction loop, where agents perceive observations, select actions, and receive rewards:

```mermaid
graph LR
    Agent["BaseAgent<br/>FrozenLakeAgent<br/>SWEAgent<br/>WebArenaAgent"]
    Env["BaseEnv<br/>FrozenLakeEnv<br/>SWEEnv<br/>BrowserGymEnv"]
    
    Agent -->|"action = update_from_model(response)"| Env
    Env -->|"observation, reward, done, info = step(action)"| Agent
    Agent -->|"update_from_env(observation, reward, done, info)"| Agent
    
    Trajectory["Trajectory<br/>List[Step]"]
    Agent -.->|"Accumulates"| Trajectory
    
    Step["Step<br/>chat_completions<br/>thought<br/>action<br/>reward<br/>done"]
    Trajectory -.->|"Contains"| Step
```

**Core Abstractions:**

| Class | Methods | Purpose |
|-------|---------|---------|
| `BaseAgent` | `update_from_env()`, `update_from_model()`, `reset()` | Maintains conversation state, parses actions |
| `BaseEnv` | `reset()`, `step()`, `close()` | Provides observations, computes rewards |
| `Trajectory` | `steps: List[Step]` | Records complete interaction history |
| `Step` | `chat_completions`, `action`, `reward`, `done` | Single interaction turn |
| `Action` | `action` | Parsed agent output |

**Agent Update Cycle:**

1. **Environment to Agent**: `agent.update_from_env(observation, reward, done, info)` updates internal state and appends environment messages to conversation history
2. **Model Response**: External LLM generates response based on `agent.chat_completions`
3. **Agent Parsing**: `agent.update_from_model(response)` parses the response, extracts action, creates `Step` object
4. **Environment Step**: `env.step(action)` executes action and returns new observation and reward

**Sources:** [rllm/agents/frozenlake_agent.py:1-236](), [rllm/environments/frozenlake/frozenlake.py:1-296]()

---

## Execution Engine Architecture

rLLM provides three execution engine types for different interaction paradigms:

```mermaid
graph TB
    subgraph AgentExecutionEngine["AgentExecutionEngine"]
        direction TB
        AAE_Init["__init__()<br/>agent_class, env_class<br/>rollout_engine<br/>max_steps, gamma"]
        AAE_Traj["run_agent_trajectory_async()<br/>Single trajectory generation"]
        AAE_Gen["trajectory_generator()<br/>Batch trajectory generation"]
        AAE_Exec["execute_tasks()<br/>Task queue processing"]
        
        AAE_Init --> AAE_Traj
        AAE_Traj --> AAE_Gen
        AAE_Gen --> AAE_Exec
    end
    
    subgraph WorkflowEngine["AgentWorkflowEngine"]
        direction TB
        AWE_Init["__init__()<br/>workflow_class<br/>workflow_args<br/>n_parallel_tasks"]
        AWE_Run["run_workflow()<br/>Execute workflow.run()"]
        AWE_Pool["WorkflowPool<br/>Parallel workflow execution"]
        
        AWE_Init --> AWE_Run
        AWE_Run --> AWE_Pool
    end
    
    subgraph SdkEngine["AgentSdkEngine"]
        direction TB
        ASE_Init["__init__()<br/>agent_run_func<br/>VerlProxyManager"]
        ASE_Trace["Trace collection<br/>OpenTelemetry sessions"]
        ASE_Store["SqliteTraceStore<br/>Persist LLM calls"]
        
        ASE_Init --> ASE_Trace
        ASE_Trace --> ASE_Store
    end
    
    RolloutEngine["RolloutEngine<br/>get_model_response()"]
    
    AAE_Traj --> RolloutEngine
    AWE_Run --> RolloutEngine
    ASE_Trace --> RolloutEngine
```

**Execution Engine Comparison:**

| Engine | Use Case | Key Features | Input Format |
|--------|----------|--------------|--------------|
| `AgentExecutionEngine` | Direct agent-environment | Multi-step trajectories, async execution, retry logic | `agent_class`, `env_class` |
| `AgentWorkflowEngine` | Multi-agent workflows | Parallel task execution, workflow pools, episode assembly | `workflow_class` |
| `AgentSdkEngine` | Function-based workflows | Trace collection, arbitrary Python code, OpenTelemetry | `agent_run_func` |

**AgentExecutionEngine Key Methods:**

- `run_agent_trajectory_async(idx, application_id, seed, mode)`: Executes a single agent-environment interaction loop for up to `max_steps` iterations. Returns `Trajectory`, token-level data, or conversation format depending on `mode` parameter.
- `trajectory_generator(reset_seed, timing_raw, mode)`: Generates trajectories for all environments in batch using asyncio semaphore for concurrency control.
- `execute_tasks(tasks)`: Processes a queue of tasks by dynamically creating agents and environments, managing a pool of worker indices.

**Sources:** [rllm/engine/agent_execution_engine.py:26-623]()

---

## Training Pipeline Data Flow

The training pipeline transforms raw task data into model parameter updates through several stages:

```mermaid
graph LR
    subgraph Input["Input"]
        Tasks["Task dict<br/>question, ground_truth<br/>data_source"]
    end
    
    subgraph Generation["Episode Generation"]
        ExecEngine["Execution Engine<br/>AgentExecutionEngine<br/>AgentWorkflowEngine<br/>AgentSdkEngine"]
        Trajectories["Trajectories<br/>List[Step]<br/>chat_completions<br/>rewards"]
    end
    
    subgraph Processing["Data Processing"]
        Episodes["Episode Assembly<br/>Group by task"]
        Tokenization["Tokenization<br/>ChatTemplateParser<br/>convert_messages_to_tokens_and_masks"]
        DataProto["DataProto<br/>prompt_ids<br/>response_ids<br/>response_masks"]
        Filtering["Filtering<br/>rejection_sample<br/>compact_filtering"]
    end
    
    subgraph Training["Model Updates"]
        Advantages["Advantage Computation<br/>GRPO/REINFORCE/GAE<br/>stepwise_advantage"]
        PPOUpdate["PPO Updates<br/>Actor, Critic"]
    end
    
    Tasks --> ExecEngine
    ExecEngine --> Trajectories
    Trajectories --> Episodes
    Episodes --> Tokenization
    Tokenization --> DataProto
    DataProto --> Filtering
    Filtering --> Advantages
    Advantages --> PPOUpdate
```

**Data Flow Stages:**

1. **Task Loading**: Parquet files loaded via `DataLoader`, each row contains task metadata (question, ground_truth, data_source)

2. **Episode Generation**: 
   - Execution engines create agent-environment interactions
   - Each task produces one or more trajectories
   - Trajectories contain step-by-step conversation history and rewards

3. **Tokenization**:
   - `ChatTemplateParser` converts messages to token IDs using model-specific formats
   - `convert_messages_to_tokens_and_masks()` generates prompt tokens and response masks
   - Response masks indicate which tokens contribute to loss (typically only assistant tokens)

4. **Episode Assembly**:
   - Multiple trajectories grouped into `Episode` objects
   - For workflows: multiple parallel trajectories per task
   - For multi-step agents: single trajectory with multiple steps

5. **Filtering**:
   - Rejection sampling: removes tasks where all/none trajectories succeed
   - Compact filtering: masks out invalid samples (truncation, timeout, max_steps)
   - See [Rejection Sampling and Filtering](#8.2) for details

6. **Advantage Computation**:
   - Computes how much better each action is than baseline
   - Supports GRPO, REINFORCE, GAE algorithms
   - Stepwise advantage: broadcasts terminal reward to intermediate steps
   - See [Stepwise Advantage](#7.3) for details

7. **Model Updates**:
   - PPO clipped objective updates actor policy
   - Critic network learns value function
   - KL penalty prevents large policy changes

**Sources:** [rllm/engine/agent_execution_engine.py:180-430](), [rllm/agents/utils.py:1-100]() (inferred)

---

## Agent Trainer: Unified Training Interface

`AgentTrainer` provides a unified API for training agents across different backends:

```mermaid
graph TB
    User["User Code<br/>trainer = AgentTrainer(...)"]
    
    AgentTrainer["AgentTrainer<br/>__init__(workflow_class, agent_class, env_class, config, backend)"]
    
    Train["train()<br/>Dispatches to backend"]
    
    VerlPath["_train_verl()<br/>TaskRunner.remote()<br/>Ray distributed"]
    TinkerPath["_train_tinker()<br/>TinkerAgentTrainer<br/>TinkerWorkflowTrainer<br/>No Ray"]
    FireworksPath["_train_fireworks()<br/>PipelineTaskRunner.remote()<br/>Ray + Fireworks API"]
    
    User --> AgentTrainer
    AgentTrainer --> Train
    Train --> VerlPath
    Train --> TinkerPath
    Train --> FireworksPath
    
    VerlPath --> VerlComponents["Ray Init<br/>Worker Groups<br/>FSDP"]
    TinkerPath --> TinkerComponents["ServiceClient<br/>TinkerPolicyTrainer<br/>Local execution"]
    FireworksPath --> FireworksComponents["Ray Init<br/>Fireworks API<br/>Workflow only"]
```

**AgentTrainer Constructor Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `workflow_class` | `type` | Workflow class for multi-agent scenarios |
| `workflow_args` | `dict` | Arguments passed to workflow constructor |
| `agent_class` | `type` | Agent class for direct agent-env interaction |
| `env_class` | `type` | Environment class |
| `agent_args` | `dict` | Agent constructor arguments |
| `env_args` | `dict` | Environment constructor arguments |
| `config` | `dict` or `list[str]` | Configuration overrides |
| `train_dataset` | `Dataset` | Training data |
| `val_dataset` | `Dataset` | Validation data |
| `backend` | `Literal["verl", "fireworks", "tinker"]` | Training backend |
| `agent_run_func` | `Callable` | Function-based workflow (for SDK engine) |

**Backend Selection Logic:**

- **VERL**: Default backend for distributed GPU training with vLLM/SGLang inference
- **Tinker**: Service-based training for single-machine or remote inference
- **Fireworks**: API-based training for users without local GPU resources (workflow-only)

**Backend Validation Rules:**

1. Fireworks backend requires `workflow_class` (rejects `agent_class`/`env_class`)
2. When `workflow_class` is used with VERL/Tinker, `agent_class`/`env_class` must be passed via `workflow_args`
3. Cannot mix workflow and agent/env parameters at top level

**Sources:** [rllm/trainer/agent_trainer.py:9-179]()

---

## Rollout Engine Abstraction

`RolloutEngine` abstracts LLM inference across different serving backends:

```mermaid
graph TB
    Interface["RolloutEngine Interface<br/>get_model_response(messages, **kwargs)"]
    
    VerlEngine["VerlEngine<br/>AsyncRolloutManager<br/>vLLM HTTP servers"]
    OpenAIEngine["OpenAIEngine<br/>OpenAI-compatible APIs<br/>Retry logic"]
    TinkerEngine["TinkerEngine<br/>Tinker service<br/>HTTP/gRPC"]
    
    Interface --> VerlEngine
    Interface --> OpenAIEngine
    Interface --> TinkerEngine
    
    VerlEngine --> VerlDetails["vllm.AsyncLLMEngine<br/>Instrumented endpoints<br/>Log prob extraction"]
    OpenAIEngine --> OpenAIDetails["openai.AsyncOpenAI<br/>Rate limiting<br/>API retry"]
    TinkerEngine --> TinkerDetails["ServiceClient<br/>Forward/backward pass<br/>LoRA support"]
    
    ModelOutput["ModelOutput<br/>text, content, reasoning<br/>prompt_ids, completion_ids<br/>logprobs"]
    
    VerlDetails --> ModelOutput
    OpenAIDetails --> ModelOutput
    TinkerDetails --> ModelOutput
```

**RolloutEngine Interface:**

```python
async def get_model_response(
    messages: list[dict],
    application_id: str,
    **kwargs
) -> ModelOutput
```

**ModelOutput Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `text` | `str` | Generated text (thinking removed) |
| `content` | `str` | Full generated text |
| `reasoning` | `str` | Thinking tokens if available |
| `prompt_ids` | `list[int]` | Tokenized prompt |
| `completion_ids` | `list[int]` | Tokenized completion |
| `logprobs` | `list[float]` | Token log probabilities |

**Engine-Specific Features:**

- **VerlEngine**: 
  - Uses `AsyncRolloutManager` for high-throughput sampling
  - Supports vLLM or SGLang backends
  - Extracts logprobs for training
  - Handles validation vs. training sampling parameters

- **OpenAIEngine**:
  - Compatible with OpenAI, Together, Fireworks, etc.
  - Implements retry logic with exponential backoff
  - Tokenizes responses using provided tokenizer
  - Enforces max prompt/response lengths

- **TinkerEngine**:
  - Communicates with remote Tinker service
  - Supports forward and backward passes for training
  - LoRA adapter management
  - Streaming minibatch processing

**Sources:** [rllm/engine/agent_execution_engine.py:99-164]() for engine selection, [rllm/engine/rollout/]() (inferred) for implementations

---

## Chat Template Parsers

`ChatTemplateParser` handles model-specific conversation formatting:

```mermaid
graph TB
    Base["ChatTemplateParser<br/>get_parser(tokenizer, disable_thinking)"]
    
    Qwen["QwenChatTemplateParser<br/>&lt;|im_start|&gt;system<br/>&lt;|im_start|&gt;user<br/>&lt;|im_start|&gt;assistant"]
    DeepSeek["DeepseekQwenChatTemplateParser<br/>&lt;think&gt;...&lt;/think&gt;<br/>Thinking token extraction"]
    Llama["LlamaChatTemplateParser<br/>&lt;|begin_of_text|&gt;<br/>&lt;|start_header_id|&gt;"]
    
    Base --> Qwen
    Base --> DeepSeek
    Base --> Llama
    
    ParseMethod["parse(messages, add_generation_prompt)<br/>Returns formatted string"]
    TokenizeMethod["tokenize(messages)<br/>Returns token IDs"]
    
    Qwen --> ParseMethod
    DeepSeek --> ParseMethod
    Llama --> ParseMethod
    
    ParseMethod --> TokenizeMethod
```

**Parser Selection Logic:**

The `get_parser()` class method automatically selects the appropriate parser based on tokenizer type:

```python
@classmethod
def get_parser(cls, tokenizer, disable_thinking=False):
    if "qwen" in tokenizer.name_or_path.lower():
        if "deepseek" in tokenizer.name_or_path.lower():
            return DeepseekQwenChatTemplateParser(tokenizer, disable_thinking)
        return QwenChatTemplateParser(tokenizer, disable_thinking)
    elif "llama" in tokenizer.name_or_path.lower():
        return LlamaChatTemplateParser(tokenizer, disable_thinking)
    # ... other model families
```

**Key Methods:**

| Method | Purpose | Parameters |
|--------|---------|------------|
| `parse()` | Convert messages to formatted string | `messages`, `add_generation_prompt`, `is_first_msg` |
| `tokenize()` | Convert messages to token IDs | `messages` |
| `extract_thinking()` | Extract reasoning tokens | `response` |
| `remove_thinking()` | Remove reasoning from response | `response` |

**Thinking Token Handling:**

For models like DeepSeek that support reasoning:
- `` tags enclose reasoning
- `disable_thinking=True` removes thinking from responses
- Thinking extracted separately for reward computation

**Sources:** [rllm/engine/agent_execution_engine.py:90-93]() for parser initialization, [rllm/parser/]() (inferred) for implementations

---

## Multi-Step Agent Execution

`AgentExecutionEngine` supports multi-step agent trajectories where agents take multiple actions per episode:

```mermaid
graph TB
    Reset["env.reset()<br/>agent.reset()"]
    
    StepLoop["for step in range(max_steps)"]
    
    GetPrompt["prompt = agent.chat_completions"]
    ModelCall["response = get_model_response(prompt)"]
    UpdateAgent["action = agent.update_from_model(response)"]
    EnvStep["obs, reward, done, info = env.step(action)"]
    UpdateAgentEnv["agent.update_from_env(obs, reward, done, info)"]
    
    CheckDone{"done or<br/>max_steps or<br/>truncation?"}
    
    FinalReward["env.compute_final_reward()<br/>if available"]
    ComputeMC["compute_mc_return(trajectory, gamma)"]
    
    Reset --> StepLoop
    StepLoop --> GetPrompt
    GetPrompt --> ModelCall
    ModelCall --> UpdateAgent
    UpdateAgent --> EnvStep
    EnvStep --> UpdateAgentEnv
    UpdateAgentEnv --> CheckDone
    CheckDone -->|No| StepLoop
    CheckDone -->|Yes| FinalReward
    FinalReward --> ComputeMC
```

**Termination Reasons:**

| Reason | Trigger | Reward Handling |
|--------|---------|-----------------|
| `ENV_DONE` | Environment signals completion | Use environment reward |
| `MAX_STEPS` | Reached step limit | Optional final reward computation |
| `TRUNCATION` | Response length exceeded | Mask response if overlong_filter=True |
| `TIMEOUT` | Trajectory timeout exceeded | Zero reward, mask if overlong_filter=True |
| `ENV_TIMEOUT` | Single step timeout | Zero reward for step |
| `PROMPT_TRUNCATION` | Prompt too long (enforce_max_prompt_length) | Mask response |

**Token Assembly for Multi-Step:**

For `mode="Token"`, the engine assembles cumulative token sequences:
1. Initial prompt tokens from first step
2. For each subsequent step:
   - Verify prompt is cumulative (current_prompt starts with previous accumulated sequence)
   - Append new environment tokens (masked as non-loss)
   - Append completion tokens (masked as loss)
3. If non-cumulative detected, set all masks to 0 (filtered out by `filter_token_mismatch`)

**Sources:** [rllm/engine/agent_execution_engine.py:180-430](), [rllm/engine/agent_execution_engine.py:431-492]()

---

## Asynchronous Trajectory Generation

`AgentExecutionEngine` uses asyncio for efficient parallel trajectory generation:

```mermaid
graph TB
    Generator["trajectory_generator(reset_seed, mode)"]
    
    Semaphore["asyncio.Semaphore(n_parallel_agents)<br/>Limits concurrency"]
    
    TaskLaunch["launch_one_trajectory_task(env_idx)<br/>async with semaphore"]
    
    Retry["run_agent_trajectory_with_retry(idx)<br/>retry_limit attempts"]
    
    Actual["run_agent_trajectory_async(idx, application_id)<br/>Single trajectory execution"]
    
    Executor["ThreadPoolExecutor(max_workers)<br/>For env operations<br/>reset(), step(), close()"]
    
    Completed["asyncio.as_completed(tasks)<br/>Yield results as completed"]
    
    Generator --> Semaphore
    Semaphore --> TaskLaunch
    TaskLaunch --> Retry
    Retry --> Actual
    Actual --> Executor
    TaskLaunch --> Completed
```

**Concurrency Control:**

- **Semaphore**: Limits maximum concurrent trajectories to `n_parallel_agents`
- **ThreadPoolExecutor**: Handles blocking environment operations (reset, step, close) in separate threads
- **Timeout Management**: Each trajectory has `trajectory_timeout` limit, individual steps have `env_timeout`

**Task Queue Processing:**

For `execute_tasks()` method with dynamic task queue:

```python
task_queue = list(enumerate(tasks))
index_queue = asyncio.Queue(maxsize=max_concurrent)
# Pre-populate with available worker indices
for i in range(max_concurrent):
    index_queue.put_nowait(i)

async def sem_wrapper(task_id, task):
    async with semaphore:
        index = await index_queue.get()  # Get available worker slot
        try:
            self.envs[index] = env_class.from_dict(task)
            self.agents[index] = agent_class(**agent_args)
            result = await run_agent_trajectory_async(index, task_id)
            return task_id, result
        finally:
            await index_queue.put(index)  # Release worker slot
```

**Multithread Safety:**

Environments must implement `is_multithread_safe()` returning `True` for use with async engine. Examples:
- `FrozenLakeEnv`: Thread-safe (pure computation)
- `BrowserGymEnv`: Thread-safe (uses multiprocessing isolation)
- `SWEEnv`: Thread-safe with proper Docker container isolation

**Sources:** [rllm/engine/agent_execution_engine.py:505-612](), [rllm/environments/frozenlake/frozenlake.py:293-296](), [rllm/environments/browsergym/browsergym.py:88-91]()

---

## Configuration and Runtime Environment

rLLM uses Hydra for hierarchical configuration management:

```mermaid
graph TB
    subgraph ConfigSources["Configuration Sources"]
        YAML["YAML Files<br/>agent_ppo_trainer.yaml<br/>tinker_rl_trainer.yaml"]
        CLI["CLI Overrides<br/>data.train_batch_size=32"]
        Code["Code Overrides<br/>OmegaConf.create()"]
    end
    
    subgraph Hydra["Hydra Framework"]
        InitConfig["initialize_config_module()<br/>version_base, config_module"]
        Compose["compose(config_name)"]
        Merge["OmegaConf.merge()"]
    end
    
    subgraph ConfigSections["Configuration Structure"]
        DataConfig["data.*<br/>train_batch_size<br/>max_prompt_length<br/>max_response_length"]
        ModelConfig["model.*<br/>path, lora_rank<br/>enable_gradient_checkpointing"]
        AlgoConfig["algorithm.*<br/>adv_estimator, kl_coef"]
        TrainerConfig["trainer.*<br/>total_epochs, logger"]
        RLLMConfig["rllm.*<br/>workflow, stepwise_advantage<br/>compact_filtering"]
    end
    
    YAML --> Hydra
    CLI --> Hydra
    Code --> Hydra
    
    Hydra --> ConfigSections
    
    ConfigSections --> AgentTrainer["AgentTrainer(config=...)"]
```

**Configuration Override Syntax:**

```python
# Dictionary format with dot notation
config_overrides = {
    "data.train_batch_size": 32,
    "actor_rollout_ref.model.path": "Qwen/Qwen3-0.6B"
}

# List of string overrides
config_overrides = [
    "data.train_batch_size=32",
    "actor_rollout_ref.model.path=Qwen/Qwen3-0.6B"
]
```

**Key Configuration Sections:**

| Section | Key Parameters | Example Values |
|---------|----------------|----------------|
| `data.*` | `train_batch_size`, `max_prompt_length`, `max_response_length` | 32, 1024, 8192 |
| `model.*` | `path`, `lora_rank`, `enable_gradient_checkpointing` | "Qwen/Qwen3-0.6B", 0, True |
| `algorithm.*` | `adv_estimator`, `kl_coef` | "grpo", 0.001 |
| `actor_rollout_ref.actor.*` | `optim.lr`, `ppo_mini_batch_size`, `use_kl_loss` | 1e-6, 16, False |
| `actor_rollout_ref.rollout.*` | `name`, `mode`, `temperature`, `n` | "vllm", "async", 0.6, 8 |
| `rllm.workflow.*` | `use_workflow`, `n_parallel_tasks`, `retry_limit` | True, 128, 3 |
| `rllm.stepwise_advantage.*` | `enable`, `mode` | True, "per_step" |

**Ray Runtime Environment:**

For VERL backend, environment variables are forwarded to Ray workers:

```python
FORWARD_PREFIXES = [
    "VLLM_", "SGL_", "SGLANG_", "HF_", "TOKENIZERS_",
    "DATASETS_", "TORCH_", "PYTORCH_", "DEEPSPEED_",
    "MEGATRON_", "NCCL_", "CUDA_", "CUBLAS_", "CUDNN_",
    "NV_", "NVIDIA_"
]
```

Exclusion via `RLLM_EXCLUDE` environment variable:
```bash
# Exclude specific variables
export RLLM_EXCLUDE="VLLM_DEBUG,CUDA_VISIBLE_DEVICES"

# Exclude all variables with prefix
export RLLM_EXCLUDE="VLLM*,CUDA*"
```

**Sources:** [examples/solver_judge/solver_judge_flow_colab.ipynb:481-635](), [rllm/trainer/verl/ray_runtime_env.py:1-78](), [tests/trainer/verl/test_ray_runtime_env.py:1-240]()

---

