<!-- source: DeepWiki mcp.deepwiki.com · repo rlresearch/dr-tulu · page 5 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/dr_agent/dataset_utils/data_types.py](agent/dr_agent/dataset_utils/data_types.py)
- [agent/dr_agent/workflow.py](agent/dr_agent/workflow.py)
- [rl/open-instruct/train_dr_tulu.sh](rl/open-instruct/train_dr_tulu.sh)

</details>



This document covers advanced usage patterns, customization options, and extension points for developers working with the DR-Tulu system. It assumes familiarity with the basic architecture and workflows described in pages [1](#1), [2](#2), and [3](#3).

For initial setup and basic usage, see [Getting Started](#4). For specific subsystems, refer to [Agent Library](#2) and [RL Training System](#3).

---

## Extension Architecture Overview

The DR-Tulu system provides several extension points for customization:

| Extension Point | Location | Primary Classes | Use Cases |
|----------------|----------|----------------|-----------|
| Custom Agents | `agent/dr_agent/core/` | `BaseAgent`, `BaseWorkflow` | Implementing specialized agent behaviors |
| Tool Integration | `agent/dr_agent/tools/` | `BaseTool`, `MCPTool` | Adding new external APIs and services |
| Reward Functions | `rl/open-instruct/open_instruct/` | Reward calculation modules | Custom training objectives |
| Training Policies | `rl/open-instruct/open_instruct/` | `PolicyTrainerRayProcess` | Custom RL algorithms |

**Extension Points in System Architecture**

```mermaid
graph TB
    subgraph "Agent Extension Points"
        BaseAgent["BaseAgent<br/>agent/dr_agent/core/base_agent.py"]
        BaseWorkflow["BaseWorkflow<br/>agent/dr_agent/core/workflow.py"]
        CustomPrompts["Custom Prompts<br/>agent/dr_agent/shared_prompts/"]
    end
    
    subgraph "Tool Extension Points"
        BaseTool["BaseTool<br/>agent/dr_agent/tools/base_tool.py"]
        MCPTool["MCPTool<br/>agent/dr_agent/tools/mcp_tool.py"]
        ToolParser["ToolCallParser<br/>agent/dr_agent/tools/tool_parsing.py"]
    end
    
    subgraph "Training Extension Points"
        RewardModule["Reward Calculators<br/>open_instruct/reward_modeling.py"]
        PolicyTrainer["PolicyTrainerRayProcess<br/>open_instruct/policy_trainer.py"]
        DataMixer["Dataset Mixer<br/>open_instruct/dataset_utils.py"]
    end
    
    subgraph "Infrastructure Extension Points"
        RayConfig["Ray Configuration<br/>Scripts and environment"]
        DeepSpeedConfig["DeepSpeed ZeRO Config<br/>Training scripts"]
        vLLMConfig["vLLM Engine Config<br/>Inference setup"]
    end
    
    BaseAgent --> CustomPrompts
    BaseWorkflow --> BaseAgent
    
    BaseTool --> MCPTool
    MCPTool --> ToolParser
    
    RewardModule --> PolicyTrainer
    DataMixer --> PolicyTrainer
    
    RayConfig --> PolicyTrainer
    DeepSpeedConfig --> PolicyTrainer
    vLLMConfig --> PolicyTrainer
```

Sources: [agent/dr_agent/core/](), [agent/dr_agent/tools/](), [rl/open-instruct/open_instruct/]()

---

## Customizing Agents and Workflows

### Creating Custom Agents

Custom agents extend the `BaseAgent` class and implement specific behaviors. The agent system follows a composition pattern where agents can be combined with tools, workflows, and custom prompting strategies.

**Agent Class Hierarchy**

```mermaid
classDiagram
    class BaseAgent {
        +name: str
        +llm_client: LLMToolClient
        +tools: List[BaseTool]
        +run(query: str) Dict
        +async_run(query: str) Dict
        #format_prompt(query: str) str
        #parse_response(response: str) Dict
    }
    
    class LLMToolClient {
        +model_name: str
        +base_url: str
        +generate(prompt: str) str
        +generate_with_tools(prompt: str, tools: List) str
        +parse_tool_calls(response: str) List[ToolCall]
    }
    
    class BaseWorkflow {
        +agents: List[BaseAgent]
        +execute(input: Dict) Dict
        +add_agent(agent: BaseAgent)
        +get_agent(name: str) BaseAgent
    }
    
    class AgentAsTool {
        +wrapped_agent: BaseAgent
        +call(params: Dict) str
        +to_schema() Dict
    }
    
    BaseAgent --> LLMToolClient
    BaseAgent --> BaseWorkflow
    AgentAsTool --> BaseAgent
```

Sources: [agent/dr_agent/core/base_agent.py](), [agent/dr_agent/core/llm_tool_client.py](), [agent/dr_agent/core/workflow.py](), [agent/dr_agent/tools/agent_as_tool.py]()

### Custom Prompting Strategies

The agent library supports custom prompting through template files and programmatic prompt construction. Prompts are typically stored in `agent/dr_agent/shared_prompts/` as YAML or text files.

**Key Prompt Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| System Prompts | `shared_prompts/*.yaml` | Define agent behavior and persona |
| Tool Descriptions | Generated from `BaseTool.to_schema()` | Provide tool usage instructions |
| Format Instructions | Embedded in prompts | Guide output structure (XML, JSON) |
| Few-Shot Examples | Template variables | Demonstrate expected behavior |

**Custom Prompt Flow:**

```mermaid
graph LR
    PromptTemplate["Prompt Template<br/>shared_prompts/*.yaml"]
    Variables["Template Variables<br/>query, history, tools"]
    Formatter["BaseAgent.format_prompt()<br/>core/base_agent.py"]
    Rendered["Rendered Prompt<br/>str"]
    LLMClient["LLMToolClient.generate()<br/>core/llm_tool_client.py"]
    
    PromptTemplate --> Formatter
    Variables --> Formatter
    Formatter --> Rendered
    Rendered --> LLMClient
```

Sources: [agent/dr_agent/shared_prompts/](), [agent/dr_agent/core/base_agent.py]()

### Workflow Composition

Workflows enable multi-agent collaboration where agents can be chained, parallelized, or orchestrated hierarchically.

**Example Workflow Patterns:**

```mermaid
graph TB
    subgraph "Sequential Workflow"
        A1["Search Agent"] --> A2["Analysis Agent"]
        A2 --> A3["Writing Agent"]
    end
    
    subgraph "Parallel Workflow"
        B0["Router"] --> B1["Search Agent 1"]
        B0 --> B2["Search Agent 2"]
        B0 --> B3["Search Agent 3"]
        B1 --> B4["Aggregator"]
        B2 --> B4
        B3 --> B4
    end
    
    subgraph "Hierarchical Workflow"
        C1["Manager Agent"] --> C2["Worker Agent 1"]
        C1 --> C3["Worker Agent 2"]
        C2 --> C4["Validator Agent"]
        C3 --> C4
    end
```

Sources: [agent/dr_agent/core/workflow.py]()

### Implementation Guidelines

**Extending BaseAgent:**

To create a custom agent:

1. Subclass `BaseAgent` from [agent/dr_agent/core/base_agent.py]()
2. Override `format_prompt()` to customize prompt construction
3. Override `parse_response()` to handle custom output formats
4. Register custom tools via `self.tools` list
5. Implement domain-specific methods as needed

**Key Methods to Override:**

| Method | Purpose | Default Behavior |
|--------|---------|-----------------|
| `format_prompt(query, history)` | Construct LLM input | Concatenates system prompt + query |
| `parse_response(response)` | Extract structured output | Returns raw response |
| `run(query, **kwargs)` | Synchronous execution | Calls generate() on LLM client |
| `async_run(query, **kwargs)` | Asynchronous execution | Async wrapper around run() |

**Custom Workflow Implementation:**

To create a custom workflow:

1. Subclass `BaseWorkflow` from [agent/dr_agent/core/workflow.py]()
2. Override `execute(input)` to define agent orchestration logic
3. Use `self.get_agent(name)` to retrieve registered agents
4. Handle inter-agent communication and state management

Sources: [agent/dr_agent/core/base_agent.py](), [agent/dr_agent/core/workflow.py]()

---

## Extending the Tool System

### Tool Integration Architecture

The tool system provides a plugin architecture for integrating external APIs and services. Tools can be implemented as local Python functions or remote services accessed via the MCP backend.

**Tool System Components:**

```mermaid
graph TB
    subgraph "Tool Definition Layer"
        BaseTool["BaseTool<br/>tools/base_tool.py"]
        MCPTool["MCPTool<br/>tools/mcp_tool.py"]
        DirectTool["Direct Python Tool<br/>Custom implementation"]
    end
    
    subgraph "Tool Registry"
        ToolRegistry["Tool Registry<br/>Dict[str, BaseTool]"]
        ToolSchema["Tool Schemas<br/>JSON Schema format"]
    end
    
    subgraph "Tool Execution Layer"
        LocalExecution["Local Execution<br/>Direct function call"]
        MCPServer["MCP Backend Server<br/>mcp_backend/main.py"]
        ExternalAPI["External APIs<br/>Semantic Scholar, Serper, etc"]
    end
    
    subgraph "Tool Parsing Layer"
        ToolCallParser["ToolCallParser<br/>tools/tool_parsing.py"]
        XMLParser["XML Parser<br/>Native LLM format"]
        JSONParser["JSON Parser<br/>OpenAI format"]
    end
    
    BaseTool --> ToolRegistry
    MCPTool --> ToolRegistry
    DirectTool --> ToolRegistry
    
    ToolRegistry --> ToolSchema
    
    BaseTool --> LocalExecution
    MCPTool --> MCPServer
    MCPServer --> ExternalAPI
    
    LLMResponse["LLM Response"] --> ToolCallParser
    ToolCallParser --> XMLParser
    ToolCallParser --> JSONParser
    XMLParser --> ToolRegistry
    JSONParser --> ToolRegistry
```

Sources: [agent/dr_agent/tools/base_tool.py](), [agent/dr_agent/tools/mcp_tool.py](), [agent/dr_agent/tools/tool_parsing.py](), [agent/dr_agent/mcp_backend/main.py]()

### Implementing Custom Tools

#### Local Python Tools

Local tools execute directly in the agent process without network calls.

**BaseTool Interface:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `call()` | `async def call(self, **kwargs) -> str` | Execute tool logic |
| `to_schema()` | `def to_schema(self) -> Dict` | Generate JSON Schema |
| `name` | Property | Tool identifier |
| `description` | Property | Human-readable description |

**Example Tool Structure:**

A custom tool implementation should:

1. Inherit from `BaseTool` in [agent/dr_agent/tools/base_tool.py]()
2. Implement `async call(**kwargs)` method with tool logic
3. Define `name` and `description` properties
4. Implement `to_schema()` to generate JSON Schema for LLM
5. Handle errors gracefully and return string results

Sources: [agent/dr_agent/tools/base_tool.py]()

#### MCP Backend Tools

MCP tools route calls through the MCP backend server, enabling caching, rate limiting, and centralized API management.

**MCP Tool Flow:**

```mermaid
sequenceDiagram
    participant Agent
    participant MCPTool
    participant HTTPClient
    participant MCPServer
    participant Cache
    participant ExternalAPI
    
    Agent->>MCPTool: call(params)
    MCPTool->>HTTPClient: POST /tools/execute
    HTTPClient->>MCPServer: HTTP Request
    MCPServer->>Cache: Check cache
    
    alt Cache Hit
        Cache-->>MCPServer: Cached result
        MCPServer-->>HTTPClient: Return cached
    else Cache Miss
        MCPServer->>ExternalAPI: API call
        ExternalAPI-->>MCPServer: API response
        MCPServer->>Cache: Store result
        MCPServer-->>HTTPClient: Return result
    end
    
    HTTPClient-->>MCPTool: Response
    MCPTool-->>Agent: Tool result
```

Sources: [agent/dr_agent/tools/mcp_tool.py](), [agent/dr_agent/mcp_backend/main.py]()

**MCP Backend Server Configuration:**

The MCP backend runs as a FastAPI server defined in [agent/dr_agent/mcp_backend/main.py](). Key configuration parameters:

| Parameter | Environment Variable | Default | Purpose |
|-----------|---------------------|---------|---------|
| Server Port | `MCP_SERVER_PORT` | 8000 | HTTP listen port |
| Max Concurrency | `MCP_MAX_CONCURRENT` | 512 | Max parallel tool calls |
| Cache TTL | `MCP_CACHE_TTL` | 86400 | Cache expiration (seconds) |
| Cache Path | `MCP_CACHE_PATH` | `.mcp_cache/` | Disk cache location |

Sources: [agent/dr_agent/mcp_backend/main.py]()

### Custom Tool Parsers

Tool call parsing extracts structured tool invocations from LLM responses. The system supports multiple formats.

**Tool Call Formats:**

```mermaid
graph LR
    subgraph "XML Format"
        XML["&lt;tool_call&gt;<br/>&lt;tool_name&gt;search&lt;/tool_name&gt;<br/>&lt;parameters&gt;...&lt;/parameters&gt;<br/>&lt;/tool_call&gt;"]
    end
    
    subgraph "Native Format"
        Native["Tool calls in LLM-specific format<br/>e.g., function_call object"]
    end
    
    subgraph "JSON Format"
        JSON["{<br/>'name': 'search',<br/>'parameters': {...}<br/>}"]
    end
    
    XML --> Parser["ToolCallParser<br/>tool_parsing.py"]
    Native --> Parser
    JSON --> Parser
    
    Parser --> ToolCall["ToolCallInfo<br/>Dataclass"]
```

Sources: [agent/dr_agent/tools/tool_parsing.py]()

**ToolCallParser Configuration:**

The parser in [agent/dr_agent/tools/tool_parsing.py]() can be extended to support custom formats:

1. Add format detection logic to identify the format
2. Implement parsing logic to extract `tool_name` and `parameters`
3. Return list of `ToolCallInfo` objects
4. Handle malformed tool calls gracefully

Sources: [agent/dr_agent/tools/tool_parsing.py]()

### Tool Chaining and Composition

Tools can be composed to create higher-order capabilities:

**Tool Composition Patterns:**

| Pattern | Implementation | Use Case |
|---------|---------------|----------|
| Sequential | Chain tool outputs as inputs | Multi-step search and analysis |
| Parallel | Execute tools concurrently | Gathering diverse information |
| Hierarchical | Tools that invoke other tools | Complex problem decomposition |
| Agent-as-Tool | Wrap agents as tools | Delegation to specialized agents |

**AgentAsTool Wrapper:**

The `AgentAsTool` class in [agent/dr_agent/tools/agent_as_tool.py]() wraps agents as callable tools, enabling hierarchical agent architectures.

Sources: [agent/dr_agent/tools/agent_as_tool.py]()

---

## Training Configuration

### Hyperparameter Configuration

Training configuration is managed through command-line arguments and configuration files in the RL training system.

**Core Training Parameters:**

```mermaid
graph TB
    subgraph "Model Configuration"
        ModelName["--model_name_or_path<br/>Base model identifier"]
        TokenizerName["--tokenizer_name<br/>Tokenizer identifier"]
        MaxSeqLen["--max_seq_length<br/>Context window"]
    end
    
    subgraph "Training Parameters"
        LR["--learning_rate<br/>Optimizer learning rate"]
        BatchSize["--per_device_train_batch_size<br/>Batch size per GPU"]
        GradAccum["--gradient_accumulation_steps<br/>Gradient accumulation"]
        Warmup["--warmup_ratio<br/>LR warmup proportion"]
    end
    
    subgraph "RL Parameters"
        PPOEpochs["--ppo_epochs<br/>PPO update epochs"]
        ClipRange["--clip_range<br/>PPO clip epsilon"]
        KLCoeff["--kl_coef<br/>KL penalty coefficient"]
        ValueCoeff["--vf_coef<br/>Value function coefficient"]
    end
    
    subgraph "Reward Configuration"
        RewardModel["--reward_model_path<br/>Reward model or API"]
        AdaptiveRubric["--use_adaptive_rubric<br/>Enable rubric adaptation"]
        RubricBuffer["--rubric_buffer_size<br/>Rubric history size"]
        FormatReward["--format_reward_weight<br/>Format reward weight"]
    end
    
    ModelName --> Training["Training Script<br/>grpo_fast.py / ppo_fast.py"]
    TokenizerName --> Training
    MaxSeqLen --> Training
    
    LR --> Training
    BatchSize --> Training
    GradAccum --> Training
    Warmup --> Training
    
    PPOEpochs --> Training
    ClipRange --> Training
    KLCoeff --> Training
    ValueCoeff --> Training
    
    RewardModel --> Training
    AdaptiveRubric --> Training
    RubricBuffer --> Training
    FormatReward --> Training
```

Sources: [rl/open-instruct/open_instruct/grpo_fast.py](), [rl/open-instruct/open_instruct/ppo_fast.py](), [rl/open-instruct/open_instruct/grpo_fast_rubric.py]()

### Learning Rate Schedules

The training system supports multiple learning rate schedules:

| Schedule | Configuration | Behavior |
|----------|--------------|----------|
| Linear | `--lr_scheduler_type linear` | Linear decay to 0 |
| Cosine | `--lr_scheduler_type cosine` | Cosine decay |
| Constant | `--lr_scheduler_type constant` | Fixed learning rate |
| Constant with Warmup | `--lr_scheduler_type constant_with_warmup` | Warmup then constant |

**Learning Rate Schedule Parameters:**

- `--learning_rate`: Peak learning rate (e.g., 5e-7 for GRPO)
- `--warmup_ratio`: Proportion of steps for warmup (e.g., 0.03)
- `--lr_scheduler_type`: Schedule type from transformers library

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:200-250](), [rl/open-instruct/open_instruct/ppo_fast.py:200-250]()

### Reward System Configuration

The reward system combines multiple reward signals with configurable weights:

**Reward Components:**

```mermaid
graph TB
    subgraph "Verifiable Rewards"
        GroundTruth["Ground Truth Match<br/>Binary or semantic similarity"]
        ExactMatch["Exact Match<br/>String comparison"]
        ContainsMatch["Contains Match<br/>Substring check"]
    end
    
    subgraph "Format Rewards"
        XMLFormat["XML Format<br/>Tool call structure"]
        R1Format["R1-Style Format<br/>Thinking + answer tags"]
        RLRAGFormat["RL-RAG Format<br/>Research workflow"]
    end
    
    subgraph "Adaptive Rubric Rewards"
        RubricEval["GPT-4.1-mini Evaluation<br/>Multi-criterion scoring"]
        RubricBuffer["Rubric Buffer<br/>History of evaluations"]
        RubricAdaptation["Rubric Adaptation<br/>Dynamic criterion weights"]
    end
    
    subgraph "Combined Reward"
        WeightedSum["Weighted Sum<br/>r = w1*r1 + w2*r2 + w3*r3"]
        Normalization["Reward Normalization<br/>Mean/std normalization"]
    end
    
    GroundTruth --> WeightedSum
    ExactMatch --> WeightedSum
    ContainsMatch --> WeightedSum
    
    XMLFormat --> WeightedSum
    R1Format --> WeightedSum
    RLRAGFormat --> WeightedSum
    
    RubricEval --> WeightedSum
    RubricBuffer --> RubricAdaptation
    RubricAdaptation --> RubricEval
    
    WeightedSum --> Normalization
    Normalization --> FinalReward["Final Reward<br/>Used in policy update"]
```

Sources: [rl/open-instruct/open_instruct/reward_modeling.py](), [rl/open-instruct/open_instruct/grpo_fast_rubric.py]()

**Reward Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--use_verifiable_reward` | True | Enable ground truth rewards |
| `--use_format_reward` | True | Enable format checking |
| `--use_adaptive_rubric` | False | Enable rubric-based rewards |
| `--reward_model_path` | None | Path to reward model or API endpoint |
| `--rubric_buffer_size` | 100 | Number of past rubrics to store |
| `--format_reward_weight` | 0.1 | Weight for format rewards |

Sources: [rl/open-instruct/open_instruct/grpo_fast_rubric.py:300-400]()

### Custom Reward Functions

To implement custom reward functions:

1. Create reward calculation function in [rl/open-instruct/open_instruct/reward_modeling.py]()
2. Accept `responses`, `prompts`, and `metadata` as inputs
3. Return tensor of reward values (one per response)
4. Integrate into training loop via `--reward_model_path` or direct modification

**Reward Function Interface:**

Expected signature:
```python
def custom_reward_fn(
    responses: List[str],
    prompts: List[str],
    metadata: Dict
) -> torch.Tensor:
    # Shape: (num_responses,)
    pass
```

Sources: [rl/open-instruct/open_instruct/reward_modeling.py]()

### Gradient Accumulation and Mixed Precision

**Optimization Configuration:**

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `--gradient_accumulation_steps` | Accumulate gradients over N steps | 1-8 |
| `--per_device_train_batch_size` | Batch size per GPU | 1-4 |
| `--gradient_checkpointing` | Enable activation checkpointing | True |
| `--bf16` | Use bfloat16 precision | True |
| `--fp16` | Use float16 precision | False |

Global batch size = `per_device_train_batch_size` × `gradient_accumulation_steps` × `num_gpus` × `num_nodes`

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:150-200]()

---

## Distributed Training and Scaling

### Ray Cluster Architecture

The training system uses Ray for distributed orchestration across multiple nodes and GPUs.

**Ray Cluster Components:**

```mermaid
graph TB
    subgraph "Head Node"
        RayHead["Ray Head Process<br/>ray start --head"]
        Scheduler["Ray Scheduler<br/>Task assignment"]
        ObjectStore["Ray Object Store<br/>Shared memory"]
    end
    
    subgraph "Worker Node 1"
        RayWorker1["Ray Worker Process<br/>ray start --address"]
        PolicyTrainer1["PolicyTrainerRayProcess<br/>8 GPU workers"]
        vLLMEngine1["vLLM Engine<br/>Inference workers"]
    end
    
    subgraph "Worker Node 2"
        RayWorker2["Ray Worker Process<br/>ray start --address"]
        PolicyTrainer2["PolicyTrainerRayProcess<br/>8 GPU workers"]
        vLLMEngine2["vLLM Engine<br/>Inference workers"]
    end
    
    RayHead --> Scheduler
    RayHead --> ObjectStore
    
    Scheduler --> RayWorker1
    Scheduler --> RayWorker2
    
    RayWorker1 --> PolicyTrainer1
    RayWorker1 --> vLLMEngine1
    
    RayWorker2 --> PolicyTrainer2
    RayWorker2 --> vLLMEngine2
    
    ObjectStore -.->|Shared weights| PolicyTrainer1
    ObjectStore -.->|Shared weights| PolicyTrainer2
    ObjectStore -.->|Shared weights| vLLMEngine1
    ObjectStore -.->|Shared weights| vLLMEngine2
```

Sources: [rl/open-instruct/scripts/train_dr_tulu.sh](), [rl/open-instruct/open_instruct/policy_trainer.py]()

### Ray Cluster Setup

**Manual Ray Cluster Initialization:**

On head node:
```bash
ray start --head --port=6379 --dashboard-host=0.0.0.0
```

On worker nodes:
```bash
ray start --address=<head-node-ip>:6379
```

**Ray Configuration in Training Scripts:**

The training scripts in [rl/open-instruct/scripts/]() automatically initialize Ray if not already running:

```python
# From training script
ray.init(
    address="auto",  # Connect to existing cluster
    num_gpus=8,      # GPUs per node
    num_cpus=32,     # CPUs per node
)
```

Sources: [rl/open-instruct/scripts/train_dr_tulu.sh:1-50]()

### DeepSpeed ZeRO Configuration

DeepSpeed ZeRO-3 enables training large models by partitioning optimizer states, gradients, and parameters across GPUs.

**DeepSpeed ZeRO Stages:**

| Stage | Partitioned | Memory Savings | Communication Overhead |
|-------|-------------|----------------|----------------------|
| ZeRO-1 | Optimizer states | ~4x | Low |
| ZeRO-2 | Optimizer + Gradients | ~8x | Medium |
| ZeRO-3 | Optimizer + Gradients + Parameters | ~Nx (N=num GPUs) | High |

**ZeRO-3 Configuration:**

The training system uses ZeRO-3 configured in [rl/open-instruct/open_instruct/policy_trainer.py]():

Key configuration parameters:
- `stage3_prefetch_bucket_size`: Prefetch buffer size
- `stage3_param_persistence_threshold`: Parameter offloading threshold
- `stage3_max_live_parameters`: Max parameters in GPU memory
- `stage3_gather_16bit_weights_on_model_save`: Save full precision weights

Sources: [rl/open-instruct/open_instruct/policy_trainer.py:100-200]()

**DeepSpeed Configuration Object:**

```mermaid
graph TB
    DSConfig["DeepSpeed Config Dict"]
    
    DSConfig --> ZeRO["zero_optimization"]
    DSConfig --> Train["train_batch_size"]
    DSConfig --> Grad["gradient_accumulation_steps"]
    DSConfig --> BF16["bf16"]
    
    ZeRO --> Stage["stage: 3"]
    ZeRO --> Offload["offload_optimizer<br/>offload_param"]
    ZeRO --> Overlap["overlap_comm"]
    ZeRO --> Contiguous["contiguous_gradients"]
    
    Offload --> OffloadDevice["device: cpu/nvme"]
    Offload --> PinMemory["pin_memory: true"]
```

Sources: [rl/open-instruct/open_instruct/policy_trainer.py:150-250]()

### Multi-Node Training Coordination

**Training Process Architecture:**

```mermaid
graph TB
    subgraph "Main Process"
        MainScript["train_dr_tulu.sh<br/>Orchestration script"]
        DataLoader["Dataset Mixer<br/>Sample prompts"]
        EvalLoop["Evaluation Loop<br/>Periodic evaluation"]
    end
    
    subgraph "vLLM Generation Thread"
        vLLMCoordinator["vLLM Coordinator<br/>Distribute prompts"]
        vLLMEngine1["vLLM Engine 1<br/>GPU 0-3"]
        vLLMEngine2["vLLM Engine 2<br/>GPU 4-7"]
        vLLMEngine3["vLLM Engine 3<br/>Node 2 GPU 0-3"]
        vLLMEngine4["vLLM Engine 4<br/>Node 2 GPU 4-7"]
    end
    
    subgraph "Data Preparation Thread"
        DataPrep["Data Preparation<br/>Calculate rewards"]
        RewardCalc["Reward Calculator<br/>Multi-component"]
        AdvantageCalc["Advantage Calculation<br/>GAE or normalized"]
    end
    
    subgraph "Policy Training Thread"
        PolicyCoordinator["Policy Coordinator<br/>Distribute batches"]
        PolicyTrainer1["Policy Trainer 1<br/>Node 1 GPUs"]
        PolicyTrainer2["Policy Trainer 2<br/>Node 2 GPUs"]
        DeepSpeedEngine["DeepSpeed Engine<br/>ZeRO-3"]
    end
    
    MainScript --> DataLoader
    DataLoader --> vLLMCoordinator
    
    vLLMCoordinator --> vLLMEngine1
    vLLMCoordinator --> vLLMEngine2
    vLLMCoordinator --> vLLMEngine3
    vLLMCoordinator --> vLLMEngine4
    
    vLLMEngine1 --> DataPrep
    vLLMEngine2 --> DataPrep
    vLLMEngine3 --> DataPrep
    vLLMEngine4 --> DataPrep
    
    DataPrep --> RewardCalc
    RewardCalc --> AdvantageCalc
    AdvantageCalc --> PolicyCoordinator
    
    PolicyCoordinator --> PolicyTrainer1
    PolicyCoordinator --> PolicyTrainer2
    
    PolicyTrainer1 --> DeepSpeedEngine
    PolicyTrainer2 --> DeepSpeedEngine
    
    DeepSpeedEngine --> WeightBroadcast["Weight Broadcast<br/>To vLLM engines"]
    WeightBroadcast --> vLLMEngine1
    WeightBroadcast --> vLLMEngine2
    WeightBroadcast --> vLLMEngine3
    WeightBroadcast --> vLLMEngine4
    
    DeepSpeedEngine --> Checkpoints["Checkpoint Saving<br/>Every N steps"]
    
    MainScript --> EvalLoop
    EvalLoop --> PolicyCoordinator
```

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:500-800](), [rl/open-instruct/open_instruct/ppo_fast.py:500-800]()

### Resource Allocation and Optimization

**GPU Resource Allocation:**

| Component | GPUs per Node | Memory Usage | Purpose |
|-----------|--------------|--------------|---------|
| Policy Training | 8 (all) | 40-80GB per GPU | Model parameter updates |
| vLLM Inference | 4-8 | 20-40GB per GPU | Response generation |
| Reward Calculation | 0 (CPU) | N/A | Compute rewards |

**Memory Optimization Strategies:**

1. **Gradient Checkpointing**: Recompute activations during backward pass
   - Configuration: `--gradient_checkpointing`
   - Memory savings: 30-50%
   - Training time overhead: 20-30%

2. **Sequence Packing**: Pack multiple sequences into single batch
   - Implementation: Custom collator in data preparation
   - Memory efficiency: 2-3x improvement
   - Requires careful attention masking

3. **Parameter Offloading**: Offload parameters to CPU/NVMe
   - Configuration: `offload_param` in DeepSpeed config
   - Memory savings: Variable, depends on offload strategy
   - Performance impact: Depends on I/O bandwidth

Sources: [rl/open-instruct/open_instruct/policy_trainer.py](), [rl/open-instruct/open_instruct/grpo_fast.py:100-200]()

### vLLM Engine Configuration

vLLM engines provide high-throughput inference for policy rollouts.

**vLLM Engine Parameters:**

```mermaid
graph LR
    subgraph "vLLM Configuration"
        Model["--model<br/>Model path"]
        TensorParallel["--tensor-parallel-size<br/>GPUs per engine"]
        MaxTokens["--max-model-len<br/>Context length"]
        BlockSize["--block-size<br/>PagedAttention block"]
    end
    
    subgraph "Sampling Configuration"
        Temp["--temperature<br/>Sampling temperature"]
        TopP["--top-p<br/>Nucleus sampling"]
        MaxGen["--max-tokens<br/>Max generation length"]
    end
    
    subgraph "Performance Tuning"
        GPUMemUtil["--gpu-memory-utilization<br/>GPU memory fraction"]
        SwapSpace["--swap-space<br/>CPU swap buffer"]
        MaxBatch["--max-num-seqs<br/>Batch size"]
    end
    
    Model --> vLLMEngine["vLLM Engine<br/>LLM inference"]
    TensorParallel --> vLLMEngine
    MaxTokens --> vLLMEngine
    BlockSize --> vLLMEngine
    
    Temp --> vLLMEngine
    TopP --> vLLMEngine
    MaxGen --> vLLMEngine
    
    GPUMemUtil --> vLLMEngine
    SwapSpace --> vLLMEngine
    MaxBatch --> vLLMEngine
```

Sources: [rl/open-instruct/open_instruct/vllm_utils.py](), [rl/open-instruct/scripts/train_dr_tulu.sh:50-100]()

**vLLM Engine Launch:**

The training system launches vLLM engines as Ray actors:

```python
# From vllm_utils.py
vllm_engine = vllm.LLM(
    model=model_name,
    tensor_parallel_size=tensor_parallel_size,
    gpu_memory_utilization=0.9,
    max_model_len=max_seq_length,
    trust_remote_code=True,
)
```

**Key vLLM Parameters:**

| Parameter | Typical Value | Impact |
|-----------|--------------|--------|
| `tensor_parallel_size` | 4-8 | Distributes model across GPUs |
| `gpu_memory_utilization` | 0.85-0.95 | Higher = larger batch, risk OOM |
| `max_num_seqs` | 256-512 | Max concurrent sequences |
| `swap_space` | 4-16 GB | CPU memory for offloading |

Sources: [rl/open-instruct/open_instruct/vllm_utils.py:1-100]()

### Fault Tolerance and Checkpointing

**Checkpoint Strategy:**

The training system saves checkpoints at configurable intervals:

| Checkpoint Type | Frequency | Contents | Purpose |
|----------------|-----------|----------|---------|
| Training State | Every N steps | Optimizer, scheduler, step count | Resume training |
| Model Weights | Every N steps | Model parameters only | Inference/evaluation |
| Best Model | On improvement | Best performing model | Deployment |

**Checkpoint Configuration:**

- `--save_steps`: Steps between checkpoints
- `--output_dir`: Checkpoint directory
- `--save_total_limit`: Maximum checkpoints to keep

Checkpoints are saved using Hugging Face `save_pretrained()` and DeepSpeed's checkpoint utilities.

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:900-1000](), [rl/open-instruct/open_instruct/ppo_fast.py:900-1000]()

**Automatic Restart and Recovery:**

On failure:
1. Training script detects checkpoint existence
2. Loads latest checkpoint via `--resume_from_checkpoint`
3. Restores optimizer state, learning rate, and training step
4. Continues training from last saved state

Sources: [rl/open-instruct/open_instruct/policy_trainer.py:400-500]()

### Monitoring and Profiling

**Metrics Tracking:**

The training system logs metrics to WandB and TensorBoard:

| Metric Category | Examples | Logging Frequency |
|----------------|----------|------------------|
| Training Loss | Policy loss, value loss, entropy | Every step |
| Rewards | Mean reward, reward std, reward components | Every step |
| Performance | Throughput, GPU utilization | Every step |
| Evaluation | Eval loss, eval metrics | Every eval interval |

**Logging Configuration:**

- `--report_to`: Logging backend (wandb, tensorboard, both)
- `--logging_steps`: Steps between metric logs
- `--eval_steps`: Steps between evaluations
- `--wandb_project`: WandB project name

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:1000-1100]()

**Performance Profiling:**

For detailed profiling:
1. Enable PyTorch profiler via `--profile`
2. Monitor GPU utilization with `nvitop` or `nvidia-smi`
3. Analyze Ray dashboard for task distribution
4. Check DeepSpeed logs for communication overhead

Sources: [rl/open-instruct/open_instruct/policy_trainer.py:1-50]()

---

## Best Practices and Troubleshooting

### Common Configuration Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Out of Memory (OOM) | CUDA OOM errors | Reduce batch size, enable gradient checkpointing, increase `gradient_accumulation_steps` |
| Ray Connection Timeout | Ray actors fail to start | Check network connectivity, verify Ray cluster is running, increase timeout |
| DeepSpeed Hangs | Training freezes after initialization | Check NCCL configuration, verify all GPUs are accessible, reduce `stage3_max_live_parameters` |
| vLLM OOM | vLLM engine initialization fails | Reduce `gpu_memory_utilization`, decrease `max_num_seqs`, use fewer GPUs per engine |
| Slow Training | Low throughput | Increase batch size, reduce sequence length, optimize data pipeline, check GPU utilization |

### Performance Tuning Guidelines

**Training Throughput Optimization:**

1. **Batch Size**: Maximize batch size within memory constraints
2. **Sequence Length**: Use variable-length sequences with padding
3. **Data Pipeline**: Prefetch data asynchronously
4. **Mixed Precision**: Use bfloat16 for faster computation
5. **Gradient Accumulation**: Simulate larger batches without memory overhead

**Memory vs. Speed Trade-offs:**

- Gradient checkpointing: -50% memory, +20% time
- Sequence packing: -30% memory, +10% time
- Parameter offloading: -60% memory, +50% time
- ZeRO-3: -70% memory per GPU, +30% communication

Sources: [rl/open-instruct/open_instruct/policy_trainer.py](), [rl/open-instruct/open_instruct/grpo_fast.py]()

### Debugging Strategies

**Enable Debug Logging:**

Set environment variables:
```bash
export NCCL_DEBUG=INFO          # NCCL communication
export RAY_DEBUG=1              # Ray task scheduling
export CUDA_LAUNCH_BLOCKING=1   # Synchronous CUDA ops
```

**Common Debug Flags:**

- `--debug`: Enable debug mode in training scripts
- `--local_rank`: Manually specify local rank for debugging
- `--no_cuda`: Test on CPU (not recommended for full training)

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:1-100]()

---

