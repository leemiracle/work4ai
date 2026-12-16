# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/evaluation/README.md](agent/evaluation/README.md)
- [assets/dr-tulu.png](assets/dr-tulu.png)

</details>



This document provides a high-level introduction to the DR-Tulu system architecture, its two main components, and how they work together to enable training and deployment of deep research models. For detailed information about the agent library, see [Agent Library](#2). For training system details, see [RL Training System](#3). For practical setup instructions, see [Getting Started](#4).

## What is DR-Tulu?

DR-Tulu is a system for training and deploying deep research (DR) models using reinforcement learning with evolving rubrics. The system is built on a three-pillar architecture:

1. **Agent Library** (`agent/dr-agent-lib`): Infrastructure for building research agents with MCP-based tool integration, async request management, and flexible prompting interfaces. Includes evaluation scripts for benchmarking agents across multiple datasets.

2. **Supervised Fine-Tuning** (`sft/llama-factory`): SFT training pipeline based on LLaMA-Factory for creating initial model checkpoints from high-quality demonstration data. Produces the `DR-Tulu-SFT-8B` checkpoint.

3. **Reinforcement Learning** (`rl/open-instruct`): RL training pipeline implementing GRPO (Group Relative Policy Optimization) with adaptive rubric-based rewards. Uses the SFT checkpoint (optional) as initialization and produces the final `DR-Tulu-8B` model.

The resulting **DR-Tulu-8B** model is the first open deep research model trained for long-form research tasks, matching OpenAI's deep research capabilities on standard benchmarks including HealthBench, Deep Research Bench, and ResearchQA.

**Sources:** [README.md:1-28](), [README.md:23-31]()

## System Architecture

The DR-Tulu system consists of three main pillars that work together to produce and deploy deep research models. The agent library provides runtime infrastructure, the SFT system creates initial checkpoints from demonstrations, and the RL system refines models through policy optimization.

### Three-Pillar Architecture

```mermaid
graph TB
    subgraph AgentLib["agent/ - Agent Library"]
        Workflows["auto_search_sft.py<br/>AutoReasonSearchWorkflow"]
        Agents["SearchAgent<br/>BrowseAgent<br/>AnswerAgent"]
        MCPBackend["mcp_backend/main.py<br/>FastAPI Server :8000"]
        Tools["BaseTool<br/>MCPMixin<br/>ToolProxy"]
        EvalScripts["scripts/evaluate.py<br/>dataset_loading.py"]
    end
    
    subgraph SFT["sft/ - Supervised Fine-Tuning"]
        SFTConfig["LLaMA-Factory configs"]
        SFTTrain["train.sh<br/>Supervised Training"]
        SFTCheckpoint["DR-Tulu-SFT-8B<br/>Initial Checkpoint"]
    end
    
    subgraph RL["rl/ - Reinforcement Learning"]
        RLScript["train_dr_tulu.sh<br/>Training Script"]
        GRPOAlg["grpo_fast.py<br/>grpo_fast_rubric.py"]
        Rewards["AdaptiveRubric<br/>calculate_verifiable_reward<br/>format_reward"]
        PolicyTrainer["PolicyTrainerRayProcess<br/>DeepSpeed ZeRO-3"]
        RLCheckpoint["DR-Tulu-8B<br/>Final Model"]
    end
    
    subgraph Serving["Serving Infrastructure"]
        VLLMServers["vllm serve<br/>:30001, :30002"]
        MCPServer["MCP Server<br/>:8000"]
        APIs["SERPER_API<br/>S2_API<br/>JINA_API"]
    end
    
    subgraph Eval["Evaluation Framework"]
        Benchmarks["HealthBench<br/>Deep Research Bench<br/>ResearchQA<br/>SimpleQA"]
        Metrics["RACE, FACT<br/>F1, Exact Match<br/>Coverage"]
    end
    
    SFTConfig --> SFTTrain
    SFTTrain --> SFTCheckpoint
    SFTCheckpoint -.->|"Optional Init"| RLScript
    
    RLScript --> GRPOAlg
    GRPOAlg --> Rewards
    GRPOAlg --> PolicyTrainer
    PolicyTrainer --> RLCheckpoint
    
    Workflows --> VLLMServers
    Workflows --> MCPServer
    MCPBackend --> MCPServer
    MCPServer --> Tools
    Tools --> APIs
    
    GRPOAlg --> VLLMServers
    GRPOAlg --> MCPServer
    
    RLCheckpoint --> VLLMServers
    VLLMServers --> Benchmarks
    Benchmarks --> Metrics
    EvalScripts --> Metrics
```

The three pillars operate as follows:

1. **Agent Library** (`agent/`): Provides `auto_search_sft.py` workflow with `SearchAgent`, `BrowseAgent`, and `AnswerAgent`. MCP backend server runs on port 8000 and provides tool access through `BaseTool` and `MCPMixin` classes.

2. **SFT Training** (`sft/`): Uses LLaMA-Factory to train on demonstration data, producing `DR-Tulu-SFT-8B` checkpoint that can optionally initialize RL training.

3. **RL Training** (`rl/`): `train_dr_tulu.sh` launches `grpo_fast.py` which coordinates `PolicyTrainerRayProcess` (DeepSpeed training), reward calculation (`AdaptiveRubric`, `calculate_verifiable_reward`), and vLLM generation engines.

All three pillars share the serving infrastructure: vLLM servers for inference (:30001, :30002) and MCP server for tool access (:8000).

**Sources:** [README.md:21-31](), [README.md:66-97]()

## Repository Structure

The repository is organized into three main directories corresponding to the three-pillar architecture:

### Directory-to-Component Mapping

```mermaid
graph LR
    subgraph Root["Repository Root"]
        AgentDir["agent/"]
        SFTDir["sft/"]
        RLDir["rl/"]
        AssetsDir["assets/"]
    end
    
    subgraph AgentLib["Agent Library"]
        DrAgentPkg["dr_agent/"]
        WorkflowsDir["workflows/"]
        ScriptsDir["scripts/"]
        EvalDir["evaluation/"]
    end
    
    subgraph SFT["Supervised Fine-Tuning"]
        LlamaFactory["llama-factory/"]
        SFTScripts["train.sh"]
        SFTData["data/"]
    end
    
    subgraph RL["Reinforcement Learning"]
        OpenInstruct["open-instruct/"]
        TrainScript["train_dr_tulu.sh"]
        RLData["data/"]
    end
    
    AgentDir --> DrAgentPkg
    AgentDir --> WorkflowsDir
    AgentDir --> ScriptsDir
    AgentDir --> EvalDir
    
    SFTDir --> LlamaFactory
    SFTDir --> SFTScripts
    SFTDir --> SFTData
    
    RLDir --> OpenInstruct
    RLDir --> TrainScript
    RLDir --> RLData
    
    DrAgentPkg -.->|"Used by"| OpenInstruct
```

| Directory | Component | Key Contents | Purpose |
|-----------|-----------|--------------|---------|
| `agent/` | Agent Library | `dr_agent/` package, `workflows/`, `evaluation/` | Agent development and evaluation |
| `agent/dr_agent/` | Core Package | `base_agent.py`, `llm_tool_client.py`, `tools/` | Core agent abstractions |
| `agent/dr_agent/mcp_backend/` | MCP Backend | `main.py`, `mcp_tool.py`, `cache.py` | Tool integration server on port 8000 |
| `agent/workflows/` | Workflows | `auto_search_sft.py`, `auto_search_sft.yaml` | Research workflow implementations |
| `agent/scripts/` | Utilities | `launch_chat.py`, `evaluate.py` | Interactive demo and evaluation |
| `agent/evaluation/` | Benchmarks | `sqa_eval/`, benchmark conversion scripts | Evaluation infrastructure |
| `sft/` | SFT Training | `llama-factory/`, training configs | Supervised fine-tuning pipeline |
| `sft/llama-factory/` | LLaMA-Factory | Training scripts, data configs | SFT framework integration |
| `rl/` | RL Training | `open-instruct/`, training scripts | RL training pipeline |
| `rl/open-instruct/open_instruct/` | Training Core | `grpo_fast.py`, `reward_utils.py` | GRPO algorithm and rewards |

**Sources:** [README.md:23-31]()

## Agent Library Component

The agent library (`agent/` directory) provides a complete framework for building research agents with tool integration capabilities. It is structured as an installable Python package (`dr-agent-lib`) with the following key modules:

### Agent Library Architecture

```mermaid
graph TB
    subgraph Workflows["workflows/"]
        AutoSearch["auto_search_sft.py<br/>AutoReasonSearchWorkflow"]
        WorkflowConfig["auto_search_sft.yaml<br/>Configuration"]
    end
    
    subgraph AgentPackage["dr_agent/ Package"]
        BaseAgent["base_agent.py<br/>BaseAgent class"]
        LLMClient["llm_tool_client.py<br/>LLMToolClient class"]
        
        subgraph ToolsModule["tools/ Module"]
            BaseTool["base_tool.py<br/>BaseTool class"]
            MCPMixin["mcp_mixin.py<br/>MCPMixin class"]
            ToolProxy["tool_proxy.py<br/>ToolProxy"]
            ToolParsers["tool_call_parser.py<br/>parse_tool_calls()"]
            SpecificTools["semantic_scholar_tool.py<br/>serper_tool.py<br/>jina_tool.py"]
        end
        
        subgraph MCPBackendModule["mcp_backend/ Module"]
            MCPMain["main.py<br/>FastAPI :8000"]
            MCPToolImpl["mcp_tool.py<br/>MCPTool"]
            CacheImpl["cache.py<br/>GLOBAL_CACHE"]
        end
        
        subgraph EvalModule["eval/ Module"]
            DataTypes["data_types.py<br/>DataPoint, EvalOutput"]
            DatasetLoad["dataset_loading.py<br/>load_dataset()"]
        end
    end
    
    subgraph Scripts["scripts/"]
        LaunchChat["launch_chat.py<br/>Interactive Demo"]
        Evaluate["evaluate.py<br/>Metric Computation"]
    end
    
    AutoSearch --> BaseAgent
    BaseAgent --> LLMClient
    LLMClient --> ToolParsers
    LLMClient --> ToolProxy
    ToolProxy --> MCPMain
    BaseTool --> MCPMixin
    MCPMixin --> MCPMain
    SpecificTools --> MCPMixin
    MCPMain --> CacheImpl
    
    AutoSearch --> DatasetLoad
    LaunchChat --> AutoSearch
    Evaluate --> DataTypes
```

The agent library's core components include:

- **`auto_search_sft.py`**: Main workflow implementing `AutoReasonSearchWorkflow` with `SearchAgent`, `BrowseAgent`, and `AnswerAgent`
- **`BaseAgent`**: Abstract base class defining the agent interface with `run()` method
- **`LLMToolClient`**: Handles LLM communication via OpenAI-compatible API, tool call parsing with `parse_tool_calls()`, and execution via `ToolProxy`
- **`BaseTool`/`MCPMixin`**: Plugin system for tools; `MCPMixin` routes calls to MCP backend
- **`mcp_backend/main.py`**: FastAPI server on port 8000 providing HTTP interface to tools with `GLOBAL_CACHE` for request deduplication
- **`dataset_loading.py`**: Supports 11+ benchmarks (HealthBench, Deep Research Bench, SimpleQA, etc.) with unified `load_dataset()` interface
- **`launch_chat.py`**: Interactive demo that auto-launches vLLM and MCP servers
- **`evaluate.py`**: Computes metrics (RACE, FACT, F1, exact match) for generated outputs

For detailed documentation, see [Workflows and Agents](#2.2), [MCP Backend and Tool System](#2.3), and [Evaluation Framework](#2.5).

**Sources:** [README.md:23-27](), [README.md:37-62](), [README.md:66-97]()

## Supervised Fine-Tuning Component

The SFT system (`sft/` directory) provides supervised fine-tuning using LLaMA-Factory to create initial model checkpoints from high-quality demonstration data:

### SFT Architecture

```mermaid
graph TB
    subgraph Data["Training Data"]
        DemoData["dr-tulu-rl-data<br/>Demonstration prompts"]
        RaRMedicine["RaR-Medicine-20k<br/>Medical QA"]
        RaRScience["RaR-Science-20k<br/>Scientific QA"]
    end
    
    subgraph SFTSystem["sft/llama-factory/"]
        Config["dataset_info.json<br/>Data configuration"]
        TrainScript["train.sh<br/>Training launcher"]
        LlamaFactory["LLaMA-Factory<br/>Training framework"]
    end
    
    subgraph Output["Model Output"]
        SFTCheckpoint["DR-Tulu-SFT-8B<br/>Initial checkpoint"]
    end
    
    DemoData --> Config
    RaRMedicine --> Config
    RaRScience --> Config
    Config --> LlamaFactory
    TrainScript --> LlamaFactory
    LlamaFactory --> SFTCheckpoint
```

The SFT component includes:

- **LLaMA-Factory Integration**: Uses LLaMA-Factory framework for efficient supervised fine-tuning on demonstration data
- **Dataset Configuration**: `dataset_info.json` specifies training data sources including dr-tulu-rl-data, RaR-Medicine-20k, and RaR-Science-20k
- **Training Scripts**: `train.sh` launches SFT training with appropriate hyperparameters
- **Output**: Produces `DR-Tulu-SFT-8B` checkpoint that can initialize RL training or be used directly for inference

The SFT checkpoint serves as a strong starting point for RL training, providing the model with basic research capabilities learned from high-quality demonstrations.

For detailed documentation, see the SFT-specific pages (not yet in this overview).

**Sources:** [README.md:25](), [README.md:107-116]()

## Reinforcement Learning Component

The RL training system (`rl/` directory) implements reinforcement learning algorithms for training deep research models. Built on Open-Instruct, it extends the base pipeline with adaptive rubrics and tool integration:

### RL Training Architecture

```mermaid
graph TB
    subgraph TrainingData["Training Data"]
        RLData["dr-tulu-rl-data<br/>Training prompts"]
        RaRMed["RaR-Medicine-20k"]
        RaRSci["RaR-Science-20k"]
    end
    
    subgraph RLSystem["rl/open-instruct/"]
        TrainScript["train_dr_tulu.sh<br/>Launch script"]
        
        subgraph Algorithm["Training Algorithm"]
            GRPO["grpo_fast.py<br/>main()"]
            GRPORubric["grpo_fast_rubric.py<br/>Adaptive rubrics"]
        end
        
        subgraph Rewards["Reward Calculation"]
            AdaptiveRubric["AdaptiveRubric<br/>LLM judge"]
            VerifiableReward["calculate_verifiable_reward()<br/>Ground truth"]
            FormatReward["format_reward()<br/>R1/RL-RAG style"]
            RubricBuffer["RubricBuffer<br/>Active/Inactive/Persistent"]
        end
        
        subgraph Training["Distributed Training"]
            PolicyTrainer["PolicyTrainerRayProcess<br/>DeepSpeed ZeRO-3"]
            vLLMEngines["vLLMGenerator<br/>8 engines"]
            DataMixer["DatasetMixer<br/>Multi-dataset"]
        end
    end
    
    subgraph Output["Model Output"]
        RLCheckpoint["DR-Tulu-8B<br/>Final model"]
    end
    
    RLData --> DataMixer
    RaRMed --> DataMixer
    RaRSci --> DataMixer
    
    TrainScript --> GRPO
    GRPO --> PolicyTrainer
    GRPO --> vLLMEngines
    GRPO --> DataMixer
    
    GRPO --> AdaptiveRubric
    GRPO --> VerifiableReward
    GRPO --> FormatReward
    AdaptiveRubric --> RubricBuffer
    
    PolicyTrainer -.->|"Weight broadcast"| vLLMEngines
    PolicyTrainer --> RLCheckpoint
```

The RL system's key components include:

- **`train_dr_tulu.sh`**: Main training script that launches Ray cluster and coordinates distributed training
- **`grpo_fast.py`**: Implements GRPO algorithm with async generation pipeline, coordinating `PolicyTrainerRayProcess` (DeepSpeed), `vLLMGenerator` (inference), and reward calculation
- **`AdaptiveRubric`**: Dynamically generates evaluation criteria based on response quality, stored in `RubricBuffer` with active/inactive/persistent pools
- **`calculate_verifiable_reward()`**: Computes rewards by comparing generated answers to ground truth
- **`format_reward()`**: Rewards for following desired formats (R1-style reasoning, RL-RAG citations)
- **`PolicyTrainerRayProcess`**: Manages DeepSpeed ZeRO-3 training across GPUs with gradient accumulation
- **`vLLMGenerator`**: Runs 4-8 vLLM engines for parallel response generation with tool calls via MCP
- **`DatasetMixer`**: Samples from multiple datasets with configurable mixing weights

The training loop coordinates three async threads: generation (vLLM), data preparation (rewards), and training (DeepSpeed). Updated weights are broadcast from trainers to vLLM engines for the next generation step.

For detailed documentation, see [Training Pipeline and GRPO Algorithm](#3.2), [Reward Systems](#3.3), and [Distributed Training Architecture](#3.5).

**Sources:** [README.md:25](), [README.md:118-127]()

## Evaluation Framework

The evaluation framework spans the agent library and provides comprehensive benchmarking across multiple datasets with specialized metrics:

### Evaluation Architecture

```mermaid
graph TB
    subgraph Entry["Entry Points"]
        AutoSearchSh["auto_search.sh<br/>Batch evaluation"]
        LaunchChat["launch_chat.py<br/>Interactive demo"]
        EvaluatePy["evaluate.py<br/>Metric computation"]
    end
    
    subgraph Workflow["Workflow Execution"]
        AutoSearchPy["auto_search_sft.py<br/>generate-dataset command"]
        WorkflowConfig["auto_search_sft.yaml<br/>Configuration"]
    end
    
    subgraph Benchmarks["Supported Benchmarks"]
        LongForm["Long-Form<br/>deep_research_bench<br/>research_qa<br/>healthbench<br/>sqa_cs_v2<br/>genetic_diseases"]
        ShortForm["Short-Form<br/>simpleqa<br/>2wiki<br/>webwalker<br/>dsqa"]
    end
    
    subgraph Metrics["Evaluation Metrics"]
        CitationMetrics["Citation Quality<br/>RACE (rubric)<br/>FACT (accuracy)"]
        AccuracyMetrics["Factual Accuracy<br/>F1 score<br/>Exact match"]
        SpecialMetrics["Benchmark-Specific<br/>Coverage (ResearchQA)<br/>LLM judge (HealthBench)"]
    end
    
    subgraph Output["Output Format"]
        JSONL["JSONL files<br/>example_id, final_response<br/>full_traces"]
        Converters["Format converters<br/>convert_to_asta_format.py<br/>convert_to_drb_format.py"]
    end
    
    AutoSearchSh --> AutoSearchPy
    LaunchChat --> AutoSearchPy
    WorkflowConfig --> AutoSearchPy
    
    AutoSearchPy --> LongForm
    AutoSearchPy --> ShortForm
    
    LongForm --> JSONL
    ShortForm --> JSONL
    
    JSONL --> Converters
    Converters --> EvaluatePy
    
    EvaluatePy --> CitationMetrics
    EvaluatePy --> AccuracyMetrics
    EvaluatePy --> SpecialMetrics
```

The evaluation framework includes:

**Benchmarks**:
- **Long-Form**: `deep_research_bench`, `research_qa`, `healthbench`, `sqa_cs_v2`, `genetic_diseases` - require detailed responses with citations
- **Short-Form**: `simpleqa`, `2wiki`, `webwalker`, `dsqa` - require concise factual answers

**Entry Points**:
- **`auto_search.sh`**: Batch evaluation script for running across all benchmarks
- **`launch_chat.py`**: Interactive demo with auto-service-launch for user testing
- **`evaluate.py`**: Post-processing script computing metrics from generated JSONL outputs

**Metrics**:
- **RACE**: Rubric-based citation evaluation for long-form responses
- **FACT**: Citation accuracy checking using LLM judges
- **F1/Exact Match**: Factual accuracy for short-form QA
- **Coverage**: Specialized metric for ResearchQA measuring information comprehensiveness

**Data Flow**:
1. `auto_search_sft.py generate-dataset <benchmark>` runs workflow on examples
2. Output saved to JSONL with `example_id`, `final_response`, `full_traces`
3. Format converters transform outputs for benchmark-specific evaluations (e.g., `convert_to_asta_format.py` for SQA-CS-V2)
4. `evaluate.py` computes metrics and aggregates results

For detailed documentation, see [Running Evaluations](#2.5.1) and [Evaluation Metrics and Benchmarks](#2.5.2).

**Sources:** [README.md:66-101](), [agent/evaluation/README.md:1-129]()

## Component Integration

The three pillars integrate through shared infrastructure and standardized interfaces:

### Integration Architecture

```mermaid
graph TB
    subgraph SFT["sft/llama-factory/"]
        SFTTrain["Supervised Training"]
        SFTOut["DR-Tulu-SFT-8B"]
    end
    
    subgraph RL["rl/open-instruct/"]
        GRPOTrain["grpo_fast.py"]
        RLOut["DR-Tulu-8B"]
    end
    
    subgraph AgentLib["agent/dr_agent/"]
        BaseAgent["BaseAgent<br/>LLMToolClient"]
        MCPBackend["mcp_backend/main.py"]
    end
    
    subgraph Serving["Shared Infrastructure"]
        vLLM["vllm serve<br/>:30001, :30002"]
        MCPServer["MCP Server :8000"]
        Ray["Ray Cluster"]
    end
    
    SFTOut -.->|"Optional init"| GRPOTrain
    
    BaseAgent -.->|"Import"| GRPOTrain
    MCPBackend -.->|"Provides"| MCPServer
    
    GRPOTrain --> vLLM
    GRPOTrain --> MCPServer
    GRPOTrain --> Ray
    
    RLOut --> vLLM
```

**Training Pipeline Integration**:
1. **SFT → RL**: `DR-Tulu-SFT-8B` checkpoint can optionally initialize RL training via `--model` flag in `train_dr_tulu.sh`
2. **Agent Library → RL**: RL training imports `BaseAgent` and `LLMToolClient` classes for agent functionality during generation
3. **MCP Backend**: Both training (via `vLLMGenerator`) and inference use MCP server on port 8000 for tool calls

**Inference Integration**:
1. **Model Deployment**: Trained models (`DR-Tulu-SFT-8B` or `DR-Tulu-8B`) deployed on vLLM servers
2. **Tool Access**: `auto_search_sft.py` workflow calls MCP server for search/browse/code tools
3. **Evaluation**: Same infrastructure used for training evaluation and benchmark testing

**Shared Services**:
- **vLLM Servers**: Used by RL training (generation), evaluation (inference), and interactive demo
- **MCP Server**: Provides unified tool access to all components
- **Ray Cluster**: Coordinates distributed training; not needed for inference

This architecture allows independent development of each pillar while maintaining compatibility through well-defined interfaces.

**Sources:** [README.md:1-127]()

## Key Technologies

The DR-Tulu system builds on several key technologies that enable its functionality:

| Technology | Purpose | Used By | Key Features |
|------------|---------|---------|--------------|
| **vLLM** | High-throughput LLM inference | Training & Inference | Paged attention, continuous batching, tensor parallelism |
| **Ray** | Distributed computing framework | Training system | Multi-node coordination, resource management |
| **DeepSpeed** | Distributed training optimization | Policy training | ZeRO-3 memory optimization, gradient accumulation |
| **FastAPI** | HTTP API framework | MCP backend | Async request handling, automatic OpenAPI docs |
| **MCP Protocol** | Tool integration standard | Agent library | Unified tool interface, standardized communication |
| **OpenAI/Anthropic APIs** | LLM inference and judging | Training & evaluation | GPT-4.1-mini for rubric evaluation |
| **Crawl4AI** | Web browsing and extraction | Tool backend | URL crawling, content extraction |
| **Semantic Scholar API** | Academic search | Tool backend | Paper search, citation data |

These technologies are integrated through well-defined interfaces, allowing components to be swapped or upgraded independently.

**Sources:** [README.md:1-54]()

## Data Flow Overview

The complete data flow through the DR-Tulu system during training follows this sequence:

```mermaid
graph TD
    Datasets["Training Datasets<br/>dr-tulu-rl-data<br/>RaR-Medicine<br/>RaR-Science"]
    
    DataMixer["DatasetMixer<br/>Sample prompts"]
    
    vLLMGen["vLLM Generation<br/>8 engines × 8 samples"]
    
    ToolCalls["Tool Execution<br/>MCP Backend"]
    
    Responses["Generated Responses<br/>256 samples/rollout"]
    
    RewardCalc["Reward Calculation<br/>Adaptive + Verifiable + Format"]
    
    AdvCalc["Advantage Calculation<br/>GAE + normalization"]
    
    PolicyUpdate["Policy Training<br/>DeepSpeed ZeRO-3"]
    
    WeightSync["Weight Sync<br/>Training → vLLM"]
    
    Checkpoint["Checkpoint Save<br/>Model weights + state"]
    
    Datasets --> DataMixer
    DataMixer --> vLLMGen
    vLLMGen --> ToolCalls
    ToolCalls --> Responses
    Responses --> RewardCalc
    RewardCalc --> AdvCalc
    AdvCalc --> PolicyUpdate
    PolicyUpdate --> WeightSync
    WeightSync --> vLLMGen
    PolicyUpdate --> Checkpoint
```

**Training Loop Steps:**

1. **Dataset Mixing**: Sample prompts from multiple datasets with configurable weights
2. **Generation**: vLLM engines generate multiple responses per prompt (8 samples × 32 prompts = 256 samples)
3. **Tool Execution**: Responses containing tool calls are executed via MCP backend
4. **Reward Calculation**: Multiple reward signals are computed (adaptive rubrics, verifiable rewards, format rewards)
5. **Advantage Calculation**: Advantages are computed using Generalized Advantage Estimation (GAE)
6. **Policy Update**: Model weights are updated using GRPO or PPO algorithms with DeepSpeed
7. **Weight Synchronization**: Updated weights are broadcast from training processes to vLLM engines
8. **Checkpointing**: Periodic saves of model weights and training state for resumption

This asynchronous pipeline allows generation, reward calculation, and training to proceed concurrently, maximizing GPU utilization.

**Sources:** [README.md:1-54]()

## The DR-Tulu-8B Model

The DR-Tulu-8B model is the final output of the training pipeline, produced by applying GRPO with adaptive rubrics to the SFT checkpoint:

### Model Characteristics

| Aspect | Details |
|--------|---------|
| **Base Model** | Llama-3.1-8B-Instruct or similar 8B parameter model |
| **Training Stages** | (1) SFT on demonstrations → `DR-Tulu-SFT-8B`<br/>(2) RL with GRPO + adaptive rubrics → `DR-Tulu-8B` |
| **Tool Integration** | Native support for search (SERPER), academic search (S2), browse (Jina), code execution |
| **Context Length** | 40,960 tokens (configurable via `--max-model-len`) |
| **Serving** | Deployed via vLLM on ports 30001/30002 |
| **Capabilities** | Long-form research reports, citation-backed answers, multi-step reasoning |

**Training Process**:
1. **SFT Phase** (`sft/llama-factory/`): Train on high-quality demonstrations from dr-tulu-rl-data, RaR-Medicine-20k, RaR-Science-20k
2. **RL Phase** (`rl/open-instruct/`): Apply GRPO with adaptive rubrics, verifiable rewards, and format rewards over multiple iterations
3. **Weight Management**: Training uses DeepSpeed ZeRO-3 for memory efficiency; final weights saved in HuggingFace format

**Model Deployment**:
```bash
# Deploy DR-Tulu-8B for inference
CUDA_VISIBLE_DEVICES=0 vllm serve rl-research/DR-Tulu-8B \
    --dtype auto \
    --port 30001 \
    --max-model-len 40960
```

The model achieves competitive performance with OpenAI's deep research system on benchmarks like HealthBench, Deep Research Bench, and ResearchQA while being fully open-source and deployable on 1-2 GPUs.

**Sources:** [README.md:1-16](), [README.md:37-62](), [README.md:66-97]()

## Usage Scenarios

The DR-Tulu system supports three primary usage scenarios:

### 1. Interactive Research Demo

Use the `launch_chat.py` script for interactive research queries:

```bash
cd agent/
uv run --extra vllm python scripts/launch_chat.py --model rl-research/DR-Tulu-8B
```

This auto-launches vLLM and MCP servers, then provides a chat interface where users can ask research questions and watch DR-Tulu search and synthesize answers in real-time.

See [Interactive Demo](#4.3) for details.

### 2. Benchmark Evaluation

Run comprehensive evaluations across multiple benchmarks:

```bash
# Launch servers (2 GPUs)
CUDA_VISIBLE_DEVICES=0 vllm serve rl-research/DR-Tulu-8B --dtype auto --port 30001 --max-model-len 40960
CUDA_VISIBLE_DEVICES=1 vllm serve Qwen/Qwen3-8B --dtype auto --port 30002 --max-model-len 40960
python -m dr_agent.mcp_backend.main --port 8000

# Run evaluation
python workflows/auto_search_sft.py generate-dataset healthbench --num-examples final_run
python scripts/evaluate.py healthbench eval_output/auto_search_sft/healthbench.jsonl
```

See [Running Evaluations](#2.5.1) for complete evaluation workflows.

### 3. Model Training

Train new models using the three-pillar pipeline:

```bash
# Step 1: SFT training (optional)
cd sft/llama-factory/
./train.sh

# Step 2: RL training
cd rl/open-instruct/
./train_dr_tulu.sh
```

Training requires Ray cluster with GPU resources (typically 2 nodes × 8 GPUs) and produces checkpoints saved to HuggingFace Hub or local storage.

See [Setting Up Training](#4.4) and [Training Configuration and Hyperparameters](#5.3) for details.

**Sources:** [README.md:37-127]()

## Next Steps

For detailed information about specific components:

- **Agent Library Details**: See [Agent Library](#2) for complete documentation of the agent infrastructure
- **Training System Details**: See [RL Training System](#3) for RL algorithms and training pipeline
- **Getting Started**: See [Getting Started](#4) for installation and basic usage instructions
- **Advanced Topics**: See [Advanced Topics](#5) for customization and extension patterns

---

# Page: Agent Library (dr-agent-lib)

# Agent Library (dr-agent-lib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/README.md](agent/README.md)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/scripts/auto_search.sh](agent/scripts/auto_search.sh)
- [agent/workflows/auto_search_sft-oai.yaml](agent/workflows/auto_search_sft-oai.yaml)

</details>



## Purpose and Scope

The Agent Library (`dr-agent-lib`) is a Python framework for building and evaluating deep research agents that perform complex information retrieval tasks using tool-calling capabilities. It provides the inference infrastructure for the DR-Tulu system, enabling models to interact with external tools (web search, browsing, code execution) through a unified MCP (Model Context Protocol) backend.

This page provides an architectural overview of the agent library's components and their interactions. For detailed information on specific subsystems, see:
- Installation and setup procedures: [Installation and Configuration](#2.1)
- Workflow and agent implementation details: [Workflows and Agents](#2.2)
- Tool system architecture: [MCP Backend and Tool System](#2.3)
- Dataset loading and management: [Dataset Management](#2.4)
- Evaluation procedures and metrics: [Evaluation Framework](#2.5)

The agent library serves three primary use cases:
1. **Development**: Building and testing new agent workflows and tool integrations
2. **Evaluation**: Running systematic benchmarks across multiple datasets
3. **Deployment**: Serving interactive research agents in production

**Sources:** [agent/README.md:1-9]()

## System Architecture

The agent library follows a multi-layer architecture with clear separation between infrastructure services, workflow orchestration, and agent execution.

```mermaid
graph TB
    subgraph "Infrastructure Layer"
        VLLM["vLLM Servers<br/>(Ports 30001-30003)"]
        MCP["MCP Server<br/>(Port 8000)<br/>dr_agent.mcp_backend.main"]
        Cache["Disk Cache<br/>(.cache-hostname/)"]
    end
    
    subgraph "Configuration Layer"
        YAML["YAML Config Files<br/>(workflows/*.yaml)"]
        ENV["Environment Variables<br/>(API Keys)"]
        CLI["CLI Arguments<br/>(--config-overrides)"]
    end
    
    subgraph "Workflow Layer"
        BaseWorkflow["BaseWorkflow<br/>(dr_agent.workflows.base)"]
        AutoSearch["auto_search_sft.py<br/>AutoReasonSearchWorkflow"]
        LaunchChat["launch_chat.py<br/>Interactive Interface"]
    end
    
    subgraph "Agent Layer"
        SearchAgent["SearchAgent<br/>Query Generation"]
        BrowseAgent["BrowseAgent<br/>Content Extraction"]
        AnswerAgent["AnswerAgent<br/>Response Synthesis"]
    end
    
    subgraph "Tool Layer"
        ToolProxy["ToolProxy<br/>(dr_agent.tools.proxy)"]
        SearchTool["SearchTool<br/>(serper/semantic_scholar)"]
        BrowseTool["BrowseTool<br/>(jina/crawl4ai)"]
        SnippetTool["SnippetTool<br/>(Content Extraction)"]
    end
    
    subgraph "Dataset Layer"
        LoadDataset["load_dataset.py<br/>Unified Interface"]
        Benchmarks["11+ Benchmark Datasets<br/>(HuggingFace/Local)"]
    end
    
    subgraph "Evaluation Layer"
        EvaluatePy["evaluate.py<br/>Metric Computation"]
        Metrics["RACE/FACT/F1/EM/Coverage"]
    end
    
    YAML --> BaseWorkflow
    ENV --> BaseWorkflow
    CLI --> BaseWorkflow
    
    BaseWorkflow --> AutoSearch
    BaseWorkflow --> LaunchChat
    
    AutoSearch --> SearchAgent
    AutoSearch --> BrowseAgent
    AutoSearch --> AnswerAgent
    
    SearchAgent --> ToolProxy
    BrowseAgent --> ToolProxy
    
    ToolProxy --> MCP
    MCP --> SearchTool
    MCP --> BrowseTool
    MCP --> SnippetTool
    
    SearchTool --> Cache
    BrowseTool --> Cache
    
    SearchAgent --> VLLM
    BrowseAgent --> VLLM
    AnswerAgent --> VLLM
    
    LoadDataset --> Benchmarks
    LoadDataset --> AutoSearch
    
    AutoSearch --> EvaluatePy
    EvaluatePy --> Metrics
```

**Key architectural principles:**

1. **Service-Oriented**: Infrastructure services (vLLM, MCP) run independently and are shared across workflows
2. **Configuration-Driven**: YAML files define workflow behavior with runtime overrides via CLI/environment
3. **Modular Agent Design**: Specialized agents (Search, Browse, Answer) compose to solve complex tasks
4. **Unified Tool Interface**: MCP server provides consistent API for all external tool calls
5. **Extensible Evaluation**: Standardized dataset loading and metric computation enable easy benchmark addition

**Sources:** [agent/README.md:3-9](), [agent/README.md:36-62](), [agent/scripts/auto_search.sh:1-9]()

## Core Components

### Infrastructure Services

The agent library depends on two critical services that must be running before workflow execution:

| Service | Component | Default Port | Purpose |
|---------|-----------|--------------|---------|
| MCP Server | `dr_agent.mcp_backend.main` | 8000 | Unified tool backend for search, browse, and snippet operations |
| vLLM Server (Search) | `vllm serve` | 30001 | Inference server for search agent (e.g., DR-Tulu-8B) |
| vLLM Server (Browse) | `vllm serve` | 30002-30003 | Optional inference server for browse agent (e.g., Qwen3-8B) |

The MCP server is launched with:
```bash
MCP_CACHE_DIR=".cache-$(hostname)" python -m dr_agent.mcp_backend.main --port 8000
```

This creates a hostname-specific cache directory to avoid conflicts in shared environments. The cache stores tool call results using `diskcache` for efficient reuse across runs.

vLLM servers are launched with model-specific configurations:
```bash
CUDA_VISIBLE_DEVICES=0 vllm serve rl-research/DR-Tulu-8B --dtype auto --port 30001 --max-model-len 40960
```

The `launch_chat.py` script includes automatic service discovery and launching capabilities, checking for service availability and starting them if needed.

**Sources:** [agent/README.md:36-50](), [agent/README.md:64-111]()

### Workflow System

The workflow system provides the orchestration layer for agent execution, handling configuration management, dataset loading, parallel execution, and result serialization.

```mermaid
graph TB
    subgraph "Workflow Execution Flow"
        Entry["Entry Point<br/>(auto_search_sft.py<br/>generate-dataset)"]
        Config["Configuration Merge<br/>BaseWorkflow.__init__"]
        Dataset["Dataset Loading<br/>load_dataset()"]
        Parallel["Parallel Execution<br/>BaseWorkflow.map()"]
        Process["Process Single Example<br/>AutoReasonSearchWorkflow.run()"]
        Output["Output Serialization<br/>EvalOutput → JSONL"]
    end
    
    subgraph "Agent Orchestration"
        SearchPhase["Search Phase<br/>SearchAgent.run()"]
        BrowsePhase["Browse Phase<br/>BrowseAgent.run()"]
        AnswerPhase["Answer Phase<br/>AnswerAgent.run()"]
    end
    
    Entry --> Config
    Config --> Dataset
    Dataset --> Parallel
    Parallel --> Process
    
    Process --> SearchPhase
    SearchPhase --> BrowsePhase
    BrowsePhase --> AnswerPhase
    AnswerPhase --> Output
    
    Output -.->|Next Example| Parallel
```

**BaseWorkflow** (`dr_agent.workflows.base`):
- Abstract base class providing common functionality for all workflows
- Configuration merging: YAML defaults → CLI overrides → environment variables
- Parallel execution with semaphore-based concurrency control
- Dataset sharding for multi-worker distributed evaluation
- Automatic result merging from multiple workers

**AutoReasonSearchWorkflow** (`workflows/auto_search_sft.py`):
- Concrete implementation for search-based research tasks
- Orchestrates SearchAgent, BrowseAgent, and AnswerAgent in sequence
- Processes tool call history into structured citations
- Generates bibliography from search results and browsed pages

The workflow can be invoked via command-line:
```bash
python workflows/auto_search_sft.py \
    generate-dataset healthbench \
    --num-examples final_run \
    --max-concurrent 20 \
    --config workflows/auto_search_sft.yaml \
    --config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10"
```

**Sources:** [agent/scripts/auto_search.sh:20-33]()

### Agent Types

The library defines three specialized agent types, each responsible for a distinct phase of the research process:

| Agent | Model | Max Tool Calls | Primary Function |
|-------|-------|----------------|------------------|
| **SearchAgent** | DR-Tulu-8B (configurable) | 10 (default) | Generate search queries and reason over results |
| **BrowseAgent** | Qwen3-8B (configurable) | 5-10 | Fetch and summarize web page content |
| **AnswerAgent** | DR-Tulu-8B (configurable) | 0 | Synthesize final response from search history |

**SearchAgent workflow:**
1. Receives research question as initial prompt
2. Generates tool calls (search queries) using the configured LLM
3. Executes tool calls via MCP server's `ToolProxy`
4. Processes tool results and continues reasoning
5. Repeats until max tool calls reached or agent signals completion
6. Returns search history and preliminary answer

**BrowseAgent workflow:**
1. Receives URLs from SearchAgent's results
2. Issues browse tool calls to MCP server
3. Receives cleaned, formatted webpage content
4. Summarizes content using LLM
5. Returns summarized information to SearchAgent

**AnswerAgent workflow:**
1. Receives complete search history with tool results
2. Synthesizes final answer without additional tool calls
3. Formats response according to task requirements
4. Returns structured output with citations

Each agent uses a tool-calling format defined by `tool_parser` (e.g., `v20250824`) that specifies how the LLM should structure tool call requests and how results are formatted back into the conversation.

**Sources:** [agent/workflows/auto_search_sft-oai.yaml:1-25]()

## Configuration System

The agent library uses a three-tier configuration hierarchy, allowing flexible override of defaults:

```mermaid
graph LR
    YAML["YAML Base Config<br/>workflows/*.yaml<br/>(Lowest Priority)"]
    CLI["CLI Overrides<br/>--config-overrides<br/>(Medium Priority)"]
    ENV["Environment Variables<br/>OPENAI_API_KEY, etc.<br/>(Highest Priority)"]
    
    Final["Final Configuration<br/>BaseWorkflow"]
    
    YAML --> Final
    CLI --> Final
    ENV --> Final
```

### Configuration Files

YAML configuration files define default parameters for workflow execution. Example structure from `workflows/auto_search_sft-oai.yaml`:

```yaml
tool_parser: "v20250824"

# Search Agent Configuration
search_agent_model_name: "gpt-4.1-2025-04-14"
search_agent_api_key: ${oc.env:OPENAI_API_KEY}
search_agent_max_tokens: 32000
search_agent_temperature: 1
search_agent_max_tool_calls: 5

# Browse Agent Configuration
use_browse_agent: false
browse_agent_model_name: "gpt-4.1-2025-04-14"
browse_agent_max_tokens: 32000

# Tool Configuration
number_documents_to_search: 10
search_timeout: 60
browse_tool_name: "jina"
browse_timeout: 60
browse_max_pages_to_fetch: 10
browse_context_char_length: 6000
```

### CLI Override Syntax

Parameters can be overridden at runtime using the `--config-overrides` flag:
```bash
--config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10,browse_tool_name=jina"
```

### Environment Variables

Sensitive credentials are injected via environment variables:
- `S2_API_KEY`: Semantic Scholar API key
- `SERPER_API_KEY`: SERPER search API key
- `JINA_API_KEY`: JINA reader API key
- `OPENAI_API_KEY`: OpenAI API key (if using OpenAI models)

The configuration system uses OmegaConf for variable interpolation, allowing YAML files to reference environment variables with `${oc.env:VAR_NAME}` syntax.

**Sources:** [agent/README.md:23-32](), [agent/workflows/auto_search_sft-oai.yaml:1-25]()

## Tool System Architecture

The tool system provides a unified interface for agent-environment interactions through the MCP backend.

```mermaid
graph TB
    subgraph "Agent Space"
        Agent["Agent<br/>(SearchAgent/BrowseAgent)"]
        ToolCall["Tool Call Request<br/>(JSON format)"]
    end
    
    subgraph "Proxy Layer"
        ToolProxy["ToolProxy<br/>dr_agent.tools.proxy"]
        RequestQueue["Async Request Queue"]
    end
    
    subgraph "MCP Server (Port 8000)"
        MCPMain["FastMCP Server<br/>dr_agent.mcp_backend.main"]
        ToolRegistry["Tool Registry<br/>(@mcp.tool decorators)"]
        CacheLayer["Disk Cache<br/>(diskcache)"]
    end
    
    subgraph "Tool Implementations"
        SerperSearch["serper_search<br/>(Google Search)"]
        S2Search["semantic_scholar_search<br/>(Academic Papers)"]
        JinaBrowse["jina_browse<br/>(Web Page Reader)"]
        Crawl4AI["crawl4ai_browse<br/>(Local Crawler)"]
        GetSnippet["get_snippet_from_url<br/>(Content Extraction)"]
    end
    
    subgraph "External APIs"
        SERPER["SERPER API<br/>(serper.dev)"]
        S2API["Semantic Scholar API<br/>(semanticscholar.org)"]
        JINAAPI["JINA Reader API<br/>(jina.ai/reader)"]
    end
    
    Agent --> ToolCall
    ToolCall --> ToolProxy
    ToolProxy --> RequestQueue
    RequestQueue --> MCPMain
    
    MCPMain --> ToolRegistry
    ToolRegistry --> CacheLayer
    CacheLayer --> SerperSearch
    CacheLayer --> S2Search
    CacheLayer --> JinaBrowse
    CacheLayer --> Crawl4AI
    CacheLayer --> GetSnippet
    
    SerperSearch --> SERPER
    S2Search --> S2API
    JinaBrowse --> JINAAPI
    
    SERPER -.->|Results| CacheLayer
    S2API -.->|Results| CacheLayer
    JINAAPI -.->|Results| CacheLayer
    
    CacheLayer -.->|Formatted Results| ToolProxy
    ToolProxy -.->|Tool Response| Agent
```

### Tool Categories

**Search Tools:**
- `serper_search`: Google search via SERPER API, returns titles, URLs, snippets
- `semantic_scholar_search`: Academic paper search, returns papers with abstracts and citations

**Browse Tools:**
- `jina_browse`: Cloud-based webpage reader, converts HTML to clean markdown
- `crawl4ai_browse`: Local webpage crawler using Playwright, more control but requires setup

**Snippet Tools:**
- `get_snippet_from_url`: Extract specific content sections from URLs without full page fetch

### Caching Strategy

All tool calls are cached using `diskcache` with the following key structure:
- Search calls: Hashed query + search parameters
- Browse calls: URL + tool name + configuration
- Cache invalidation: Manual via cache directory deletion

Cache hits avoid API calls and reduce latency, critical for RL training where the same prompts may be sampled multiple times.

**Sources:** [agent/README.md:5-7](), [agent/pyproject.toml:30-55]()

## Dataset Management

The agent library provides a unified interface for loading and processing diverse benchmark datasets.

### Supported Datasets

| Dataset | Type | Examples | Metric | Source |
|---------|------|----------|--------|--------|
| **healthbench** | Long-form QA | ~100 | RACE, FACT | HuggingFace |
| **researchqa** | Long-form QA | 150 | Coverage, RACE | HuggingFace |
| **genetic_diseases_qa** | Domain-specific | ~50 | RACE, FACT | Local |
| **sqav2** (SQA-CS-V2) | Long-form QA | ~200 | RACE | HuggingFace |
| **deep_research_bench** | Long-form QA | ~200 | RACE | HuggingFace |
| **simpleqa** | Short-form QA | 4,326 | Exact Match, F1 | HuggingFace |
| **2wiki** | Multi-hop QA | ~13k | F1, Exact Match | HuggingFace |
| **webwalker** | Web navigation | Variable | Task completion | Custom |
| **dsqa** | Short-form QA | Variable | F1 | Custom |

### Loading Interface

The `load_dataset.py` module provides a standardized interface:

```python
from dr_agent.evaluation.data.load_dataset import load_dataset, DatasetConfig

config = DatasetConfig(
    name="healthbench",
    num_examples="final_run",  # or specific integer
    subset="default"
)

dataset = load_dataset(config)
# Returns list of dicts with keys: 'example_id', 'question', 'context', etc.
```

### Dataset Sharding

For multi-worker evaluation, datasets are automatically sharded:
- Worker ID and total workers specified via CLI
- `_shard_dataset_for_worker()` distributes examples evenly
- `_try_merge_worker_results()` combines JSONL outputs from all workers

**Sources:** [agent/README.md:130-136]()

## Execution Model

### Batch Evaluation

Batch evaluation processes entire datasets using the workflow system:

```bash
bash scripts/auto_search.sh
```

This script:
1. Launches MCP server (if not running)
2. Launches vLLM servers (if not running)
3. Iterates over benchmark datasets
4. Invokes `auto_search_sft.py generate-dataset` for each
5. Runs `evaluate.py` to compute metrics
6. Saves results to `eval_output/`

The workflow supports:
- **Concurrency control**: `--max-concurrent` limits parallel execution
- **Caching**: `--use-cache` enables result reuse
- **Resumption**: JSONL output allows interrupted runs to resume
- **Multi-worker**: `--worker-id` and `--num-workers` for distributed processing

### Interactive Execution

The `launch_chat.py` script provides an interactive chat interface:

```bash
uv run --extra vllm python scripts/launch_chat.py --model rl-research/DR-Tulu-8B
```

Features:
- **Auto-service launching**: Automatically checks and starts MCP/vLLM servers
- **Verbose mode**: `--verbose` shows detailed tool call information
- **GPU selection**: `--gpu-id` specifies which GPU to use
- **Custom configs**: `--config` specifies alternative YAML files

The interactive mode uses a slightly different prompt optimized for conversational use (stored in `dr_agent/shared_prompts/unified_tool_calling_cli.yaml`).

**Sources:** [agent/README.md:64-127](), [agent/scripts/auto_search.sh:1-34]()

## Output Format

### EvalOutput Structure

All workflow executions produce standardized JSONL output:

```python
@dataclass
class EvalOutput:
    example_id: str              # Unique identifier from dataset
    final_response: str          # Agent's answer
    full_traces: List[dict]      # Complete tool call history
    metadata: dict               # Additional info (timestamps, model, etc.)
```

### JSONL Schema

Each line in the output file contains:
```json
{
  "example_id": "healthbench_001",
  "final_response": "Based on the search results...",
  "full_traces": [
    {
      "role": "user",
      "content": "What are the symptoms of..."
    },
    {
      "role": "assistant",
      "tool_calls": [
        {
          "name": "serper_search",
          "arguments": {"query": "..."}
        }
      ]
    },
    {
      "role": "tool",
      "content": "Search results: ..."
    }
  ],
  "metadata": {
    "model": "DR-Tulu-8B",
    "timestamp": "2025-01-15T10:30:00",
    "num_tool_calls": 5
  }
}
```

This format enables:
- **Incremental saving**: Results written immediately after each example
- **Easy parsing**: Standard JSONL for downstream processing
- **Debugging**: Full trace information preserved for analysis
- **Metric computation**: `evaluate.py` reads JSONL and computes benchmark-specific metrics

**Sources:** [agent/scripts/auto_search.sh:20-33]()

## Dependencies

The agent library is distributed as a Python package with the following key dependencies:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Core** | `pydantic`, `omegaconf`, `pyyaml` | Configuration management and validation |
| **MCP** | `fastmcp` | Tool server implementation |
| **Caching** | `diskcache`, `tinydb` | Result caching and persistence |
| **HTTP** | `requests`, `aiohttp` | Synchronous and async HTTP requests |
| **LLM** | `litellm`, `cohere`, `transformers` | Multi-provider LLM client support |
| **Parsing** | `beautifulsoup4`, `lxml`, `pdfplumber` | Content extraction and cleaning |
| **Crawling** | `crawl4ai` | Local web page crawling |
| **ML** | `datasets`, `blobfile` | HuggingFace dataset loading |
| **Optional** | `vllm` | Local model serving (install with `--extra vllm`) |

Installation:
```bash
# Basic installation
uv pip install -e .

# With vLLM support
uv pip install -e ".[vllm]"

# From PyPI
uv pip install dr-agent
```

**Sources:** [agent/pyproject.toml:30-69](), [agent/README.md:14-19]()

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/README.md](agent/README.md)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/scripts/auto_search.sh](agent/scripts/auto_search.sh)
- [agent/workflows/auto_search_sft-oai.yaml](agent/workflows/auto_search_sft-oai.yaml)

</details>



## Purpose and Scope

This page covers the installation, dependency management, environment configuration, and project structure of the `dr-agent-lib` component. It provides detailed instructions for setting up the agent library for local development and deployment.

For setting up the RL training system, see [Environment Setup and Configuration](#3.1). For a quickstart guide covering both systems, see [Installation](#4.1).

---

## Prerequisites

The `dr-agent-lib` requires the following base prerequisites:

| Requirement | Version | Notes |
|------------|---------|-------|
| Python | ≥3.10 | Python 3.10, 3.11, or 3.12 supported |
| CUDA | Compatible with PyTorch | Required for GPU inference with VLLM |
| Operating System | Linux/macOS | Windows not officially supported |

**Sources:** [agent/pyproject.toml:15](), [agent/README.md:14-19]()

---

## Installation Methods

### Installation Flow

```mermaid
graph TB
    Start["Start Installation"]
    
    subgraph "Environment Setup"
        Conda["conda create -n dr_agent<br/>python=3.10"]
        Activate["conda activate dr_agent"]
    end
    
    subgraph "Package Installation"
        ChooseMethod{"Installation<br/>Method?"}
        UVDev["uv pip install -e ."]
        UVProd["uv pip install dr_agent"]
        
        ChooseMethod -->|"Development"| UVDev
        ChooseMethod -->|"PyPI Release"| UVProd
    end
    
    subgraph "Optional Dependencies"
        VLLMCheck{"Need local<br/>VLLM?"}
        VLLMInstall["uv pip install -e .[vllm]"]
        
        CrawlCheck{"Need local<br/>web scraping?"}
        Playwright["playwright install<br/>+ dependencies"]
    end
    
    subgraph "Configuration"
        APIKeys["Configure API keys<br/>in .env file"]
        Verify["Verify installation"]
    end
    
    Start --> Conda
    Conda --> Activate
    Activate --> ChooseMethod
    
    UVDev --> VLLMCheck
    UVProd --> VLLMCheck
    
    VLLMCheck -->|"Yes"| VLLMInstall
    VLLMCheck -->|"No"| CrawlCheck
    VLLMInstall --> CrawlCheck
    
    CrawlCheck -->|"Yes"| Playwright
    CrawlCheck -->|"No"| APIKeys
    Playwright --> APIKeys
    
    APIKeys --> Verify
```

**Sources:** [agent/README.md:14-28]()

### Using uv (Recommended)

The recommended installation method uses `uv` for fast dependency resolution:

```bash
# Create and activate conda environment
conda create -n dr_agent python=3.10 -y && conda activate dr_agent

# Install development version (editable)
uv pip install -e .

# Or install from PyPI
uv pip install dr_agent
```

**Sources:** [agent/README.md:14-19]()

### Optional Dependencies

The package defines several optional dependency groups in [agent/pyproject.toml:57-69]():

| Group | Installation | Purpose |
|-------|-------------|---------|
| `dev` | `uv pip install -e .[dev]` | Development tools (pytest, build tools) |
| `vllm` | `uv pip install -e .[vllm]` | Local VLLM inference server |
| `all` | `uv pip install -e .[all]` | All optional dependencies |

For local web scraping with `crawl4ai`, install Playwright dependencies:

```bash
playwright install
playwright install-deps
```

**Sources:** [agent/README.md:21](), [agent/pyproject.toml:57-69]()

---

## Core Dependencies

The package dependencies are defined in [agent/pyproject.toml:30-55](). Key dependencies include:

### Communication and Tool Framework
| Package | Purpose |
|---------|---------|
| `fastmcp==2.11.3` | MCP (Model Context Protocol) server framework |
| `aiohttp` | Async HTTP client for tool calls |
| `requests` | Synchronous HTTP operations |

### LLM Integration
| Package | Purpose |
|---------|---------|
| `litellm` | Unified LLM API client |
| `transformers` | Tokenizer and model utilities |
| `vllm` (optional) | High-performance inference server |

### Data Management
| Package | Purpose |
|---------|---------|
| `datasets` | HuggingFace dataset loading |
| `diskcache` | Response caching system |
| `tinydb` | Lightweight database for metadata |
| `pydantic` | Data validation and configuration |

### Web Content Processing
| Package | Purpose |
|---------|---------|
| `crawl4ai` | Web page scraping and cleaning |
| `beautifulsoup4` | HTML parsing |
| `pdfplumber` | PDF text extraction |
| `nltk` | Text processing utilities |

**Sources:** [agent/pyproject.toml:30-55]()

---

## Environment Configuration

### API Keys and Services

The agent library requires API keys for external search and content services. These should be configured via a `.env` file or environment variables.

#### Required API Keys

Create a `.env` file in the `agent/` directory:

```bash
S2_API_KEY=xxx
SERPER_API_KEY=xxx
JINA_API_KEY=xxx
```

| Key | Service | URL | Purpose |
|-----|---------|-----|---------|
| `S2_API_KEY` | Semantic Scholar | https://api.semanticscholar.org/ | Academic paper search |
| `SERPER_API_KEY` | Serper.dev | https://serper.dev/ | Web search API |
| `JINA_API_KEY` | Jina AI Reader | https://jina.ai/reader/ | Web content extraction |

**Sources:** [agent/README.md:23-32]()

#### Optional API Keys

For using OpenAI models instead of local VLLM:

```bash
OPENAI_API_KEY=xxx
```

**Sources:** [agent/README.md:58-62](), [agent/workflows/auto_search_sft-oai.yaml:5]()

### Runtime Environment Variables

Additional environment variables control runtime behavior:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MCP_CACHE_DIR` | `.cache-$(hostname)` | MCP server cache directory |
| `CUDA_VISIBLE_DEVICES` | Not set | GPU selection for VLLM servers |

Example MCP server launch with custom cache:

```bash
MCP_CACHE_DIR=".cache-$(hostname)" python -m dr_agent.mcp_backend.main --port 8000
```

**Sources:** [agent/README.md:39]()

---

## Project Structure

```mermaid
graph TB
    subgraph "agent/ - Root Directory"
        direction TB
        
        subgraph "dr_agent/ - Main Package"
            direction TB
            MCPBackend["mcp_backend/<br/>MCP server implementation"]
            SharedPrompts["shared_prompts/<br/>Prompt templates (YAML/TXT)"]
            Agents["agents/<br/>SearchAgent, BrowseAgent"]
            LLMClients["llm_clients/<br/>VLLM, OpenAI clients"]
            DatasetUtils["dataset/<br/>load_dataset.py"]
        end
        
        subgraph "workflows/ - Workflow Configurations"
            AutoSearchYAML["auto_search_sft.yaml<br/>Main config"]
            AutoSearchPy["auto_search_sft.py<br/>Workflow script"]
            OAIConfig["auto_search_sft-oai.yaml<br/>OpenAI variant"]
        end
        
        subgraph "scripts/ - Utility Scripts"
            AutoSearchSh["auto_search.sh<br/>Batch evaluation"]
            LaunchChat["launch_chat.py<br/>Interactive CLI"]
            Evaluate["evaluate.py<br/>Metric computation"]
        end
        
        subgraph "evaluation/ - Evaluation Framework"
            EvalREADME["README.md<br/>Evaluation guide"]
            Benchmarks["benchmarks/<br/>Dataset-specific evaluators"]
        end
        
        PyProject["pyproject.toml<br/>Package metadata"]
        README["README.md<br/>Setup instructions"]
        DotEnv[".env<br/>API keys"]
    end
    
    MCPBackend -.->|"Uses"| SharedPrompts
    AutoSearchPy -.->|"Loads"| AutoSearchYAML
    LaunchChat -.->|"Launches"| MCPBackend
    AutoSearchSh -.->|"Runs"| AutoSearchPy
    Evaluate -.->|"Processes"| Benchmarks
```

**Sources:** [agent/README.md:1-137](), [agent/pyproject.toml:72-76]()

### Key Directories

| Path | Purpose | Key Files |
|------|---------|-----------|
| `dr_agent/` | Main Python package | All core modules |
| `dr_agent/mcp_backend/` | MCP server implementation | `main.py`, tool definitions |
| `dr_agent/shared_prompts/` | Prompt templates | YAML and TXT files (packaged data) |
| `workflows/` | Workflow scripts and configs | `auto_search_sft.py`, `*.yaml` configs |
| `scripts/` | Utility and launch scripts | `launch_chat.py`, `evaluate.py` |
| `evaluation/` | Benchmark evaluators | Dataset-specific metrics |

**Sources:** [agent/pyproject.toml:72-76]()

---

## Configuration System

The agent library uses a hierarchical configuration system that merges settings from multiple sources.

### Configuration Hierarchy

```mermaid
graph LR
    subgraph "Configuration Sources (Precedence Order)"
        direction TB
        Base["Base YAML Config<br/>workflows/*.yaml"]
        CLI["CLI Overrides<br/>--config-overrides"]
        ENV["Environment Variables<br/>API keys, paths"]
    end
    
    subgraph "Configuration Processing"
        OmegaConf["OmegaConf<br/>Merge & Interpolation"]
        WorkflowConfig["Final Workflow Config"]
    end
    
    subgraph "Configuration Consumers"
        SearchAgent["SearchAgent<br/>Model, max_tokens, etc."]
        BrowseAgent["BrowseAgent<br/>Model, timeouts"]
        ToolConfig["Tool Config<br/>Search, browse settings"]
        DatasetConfig["DatasetConfig<br/>Dataset selection"]
    end
    
    Base -->|"Lowest priority"| OmegaConf
    CLI -->|"Medium priority"| OmegaConf
    ENV -->|"Highest priority"| OmegaConf
    
    OmegaConf --> WorkflowConfig
    
    WorkflowConfig --> SearchAgent
    WorkflowConfig --> BrowseAgent
    WorkflowConfig --> ToolConfig
    WorkflowConfig --> DatasetConfig
```

**Sources:** [agent/README.md:82-127](), [agent/workflows/auto_search_sft-oai.yaml:1-25]()

### YAML Configuration Files

Workflow configurations are stored as YAML files in the `workflows/` directory. The primary configuration file is `workflows/auto_search_sft.yaml`.

Example configuration structure from [agent/workflows/auto_search_sft-oai.yaml:1-25]():

```yaml
tool_parser: "v20250824"

# Search Agent (primary model)
search_agent_model_name: "gpt-4.1-2025-04-14"
search_agent_api_key: ${oc.env:OPENAI_API_KEY}  # Environment variable interpolation
search_agent_max_tokens: 32000
search_agent_temperature: 1
search_agent_max_tool_calls: 5

# Browse Agent (content summarization)
use_browse_agent: false
browse_agent_model_name: "gpt-4.1-2025-04-14"
browse_agent_max_tokens: 32000

# Tool configurations
number_documents_to_search: 10
search_timeout: 60
browse_tool_name: "jina"
browse_timeout: 60
browse_max_pages_to_fetch: 10
browse_context_char_length: 6000
```

**Key Configuration Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `tool_parser` | string | Tool calling format version |
| `search_agent_model_name` | string | Model for SearchAgent |
| `search_agent_max_tool_calls` | int | Max tool calls per query |
| `use_browse_agent` | bool | Enable BrowseAgent |
| `browse_tool_name` | string | Browse tool backend (jina/crawl4ai) |
| `number_documents_to_search` | int | Search result limit |

**Sources:** [agent/workflows/auto_search_sft-oai.yaml:1-25](), [agent/README.md:82-127]()

### CLI Configuration Overrides

Configuration parameters can be overridden via command-line arguments using the `--config-overrides` flag:

```bash
python workflows/auto_search_sft.py \
    --config workflows/auto_search_sft.yaml \
    --config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10,browse_tool_name=jina"
```

**Sources:** [agent/scripts/auto_search.sh:29](), [agent/README.md:100]()

### Environment Variable Interpolation

YAML configurations support OmegaConf environment variable interpolation using the syntax `${oc.env:VARIABLE_NAME}`:

```yaml
search_agent_api_key: ${oc.env:OPENAI_API_KEY}
browse_agent_api_key: ${oc.env:OPENAI_API_KEY}
```

This allows sensitive credentials to be stored in environment variables rather than committed to version control.

**Sources:** [agent/workflows/auto_search_sft-oai.yaml:5]()

---

## Service Configuration

The agent library depends on several running services that must be launched before workflow execution.

### Service Dependencies

```mermaid
graph TB
    subgraph "Required Services"
        MCP["MCP Server<br/>Port: 8000<br/>Module: dr_agent.mcp_backend.main"]
        
        VLLMSearch["VLLM Search Agent<br/>Port: 30001<br/>GPU: 0<br/>Model: DR-Tulu-8B"]
        
        VLLMBrowse["VLLM Browse Agent<br/>Port: 30002<br/>GPU: 1<br/>Model: Qwen3-8B"]
    end
    
    subgraph "External Services"
        SERPER["SERPER API<br/>serper.dev"]
        S2["Semantic Scholar<br/>api.semanticscholar.org"]
        JINA["Jina AI Reader<br/>jina.ai/reader"]
    end
    
    subgraph "Workflow Execution"
        Workflow["auto_search_sft.py<br/>Workflow Script"]
    end
    
    Workflow -->|"Tool calls"| MCP
    Workflow -->|"LLM inference"| VLLMSearch
    Workflow -->|"Browse summarization"| VLLMBrowse
    
    MCP -->|"Search queries"| SERPER
    MCP -->|"Paper lookup"| S2
    MCP -->|"Content extraction"| JINA
    
    style MCP fill:#f9f9f9
    style VLLMSearch fill:#f9f9f9
    style VLLMBrowse fill:#f9f9f9
```

**Sources:** [agent/scripts/auto_search.sh:3-8](), [agent/README.md:36-56]()

### Launching Services

#### MCP Server

```bash
MCP_CACHE_DIR=".cache-$(hostname)" python -m dr_agent.mcp_backend.main --port 8000
```

**Sources:** [agent/README.md:39](), [agent/scripts/auto_search.sh:8]()

#### VLLM Servers

```bash
# Search agent (GPU 0)
CUDA_VISIBLE_DEVICES=0 vllm serve rl-research/DR-Tulu-8B \
    --dtype auto \
    --port 30001 \
    --max-model-len 40960

# Browse agent (GPU 1)  
CUDA_VISIBLE_DEVICES=1 vllm serve Qwen/Qwen3-8B \
    --dtype auto \
    --port 30002 \
    --max-model-len 40960
```

**Sources:** [agent/README.md:46-50](), [agent/scripts/auto_search.sh:4-5]()

### Automatic Service Launching

The `launch_chat.py` script provides automatic service checking and launching:

```bash
uv run --extra vllm python scripts/launch_chat.py --model rl-research/DR-Tulu-8B
```

This script will automatically:
1. Check if MCP server is running on port 8000
2. Check if VLLM servers are running on configured ports
3. Launch missing services with appropriate configurations
4. Start the interactive chat interface

**Sources:** [agent/README.md:64-127]()

---

## Verification

After installation and configuration, verify the setup:

### Check Package Installation

```bash
python -c "import dr_agent; print(dr_agent.__file__)"
```

### Verify API Keys

```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('S2:', bool(os.getenv('S2_API_KEY')), 'SERPER:', bool(os.getenv('SERPER_API_KEY')), 'JINA:', bool(os.getenv('JINA_API_KEY')))"
```

### Test MCP Server

```bash
# Launch MCP server
MCP_CACHE_DIR=".cache-test" python -m dr_agent.mcp_backend.main --port 8000 &

# Check if running
curl http://localhost:8000/health || echo "Server not responding"

# Cleanup
pkill -f "dr_agent.mcp_backend.main"
```

### Run Interactive Demo

The simplest verification is to run the interactive chat:

```bash
export SERPER_API_KEY="your-key"
export S2_API_KEY="your-key"
export JINA_API_KEY="your-key"

uv run --extra vllm python scripts/launch_chat.py --model rl-research/DR-Tulu-8B
```

This will verify all components are working together correctly.

**Sources:** [agent/README.md:64-127]()

---

## Common Configuration Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing API keys | `KeyError` or authentication errors | Set API keys in `.env` or environment |
| MCP server not running | Connection refused on port 8000 | Launch MCP server first |
| VLLM server not running | Connection refused on model ports | Launch VLLM servers with correct model names |
| Port conflicts | Address already in use | Change ports via `--port` flag or kill existing processes |
| CUDA out of memory | OOM error during inference | Reduce `max_model_len` or use smaller models |
| Playwright not installed | Browser launch errors | Run `playwright install` |

**Sources:** [agent/README.md:1-137]()

---

## Next Steps

After completing installation and configuration:

- **Learn about workflows**: See [Workflows and Agents](#2.2) for detailed workflow documentation
- **Understand the tool system**: See [MCP Backend and Tool System](#2.3) for MCP architecture
- **Run evaluations**: See [Running Evaluations](#2.5.1) for evaluation procedures
- **Interactive usage**: See [Interactive Demo](#4.3) for chat interface usage
- **Advanced customization**: See [Customizing Workflows](#5.1) for extending the system

**Sources:** [agent/README.md:1-137]()

---

# Page: Workflows and Agents

# Workflows and Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/dr_agent/dataset_utils/data_types.py](agent/dr_agent/dataset_utils/data_types.py)
- [agent/dr_agent/workflow.py](agent/dr_agent/workflow.py)
- [agent/workflows/auto_search_sft.py](agent/workflows/auto_search_sft.py)
- [agent/workflows/auto_search_sft.yaml](agent/workflows/auto_search_sft.yaml)

</details>



This page documents the workflow and agent system that orchestrates DR-Tulu's research capabilities. It covers the `BaseWorkflow` abstraction, the `AutoReasonSearchWorkflow` implementation, and the three core agent types: `SearchAgent`, `BrowseAgent`, and `AnswerAgent`.

For information about the MCP backend and tool system used by these workflows, see [MCP Backend and Tool System](#2.3). For dataset management and loading, see [Dataset Management](#2.4). For running evaluations using these workflows, see [Running Evaluations](#2.5.1).

---

## BaseWorkflow Architecture

The `BaseWorkflow` class provides a foundation for all workflows in DR-Tulu, offering configuration management, parallel execution, and dataset generation capabilities.

### Class Structure

```mermaid
classDiagram
    class BaseWorkflow {
        <<abstract>>
        +Configuration: Type[BaseWorkflowConfiguration]
        +configuration: BaseWorkflowConfiguration
        +_default_configuration_path: str
        +__init__(configuration, **overrides)
        +setup_components()* 
        +__call__(*args, **kwargs)*
        +map(items, max_concurrent_tasks, **kwargs)
        +generate_dataset(dataset_config, **kwargs)
        +generate_dataset_batch(dataset_config, **kwargs)
        +config(configuration, **overrides)
        +save_configuration(path)
    }
    
    class BaseWorkflowConfiguration {
        <<pydantic.BaseModel>>
    }
    
    class AutoReasonSearchWorkflow {
        +Configuration: AutoReasonSearchWorkflow.Configuration
        +search_tool: BaseTool
        +browse_tool: BaseTool
        +search_agent: SearchAgent
        +answer_agent: AnswerAgent
        +setup_components()
        +__call__(problem, dataset_name, **kwargs)
    }
    
    class Configuration {
        +tool_parser: str
        +search_tool_name: str
        +search_agent_base_url: str
        +search_agent_model_name: str
        +use_browse_agent: bool
        +browse_tool_name: str
        +mcp_port: int
    }
    
    BaseWorkflow <|-- AutoReasonSearchWorkflow
    BaseWorkflowConfiguration <|-- Configuration
    AutoReasonSearchWorkflow *-- Configuration
```

**Sources:** [agent/dr_agent/workflow.py:138-371](), [agent/workflows/auto_search_sft.py:245-248]()

### Configuration Management

`BaseWorkflow` implements a three-tier configuration system that merges settings from multiple sources:

| Priority | Source | Format | Description |
|----------|--------|--------|-------------|
| 1 (Lowest) | YAML file | `load_config(path)` | Default configuration from file |
| 2 | Constructor dict | `BaseWorkflow(configuration={...})` | Runtime overrides |
| 3 (Highest) | Keyword args | `BaseWorkflow(**overrides)` | Explicit parameter overrides |

The configuration system supports environment variable interpolation using OmegaConf syntax: `${oc.env:VAR_NAME,default_value}`.

**Configuration Loading Flow:**

```mermaid
flowchart LR
    YAML["YAML File<br/>(auto_search.yaml)"]
    Dict["Dict/Pydantic<br/>Configuration"]
    Overrides["Keyword<br/>Overrides"]
    
    Merge["Merge Configuration<br/>(_build_configuration)"]
    Validate["Pydantic<br/>Validation"]
    Config["Configuration<br/>Instance"]
    
    YAML --> Merge
    Dict --> Merge
    Overrides --> Merge
    Merge --> Validate
    Validate --> Config
```

**Sources:** [agent/dr_agent/workflow.py:168-227](), [agent/dr_agent/workflow.py:98-113]()

### Parallel Execution

The `map()` method enables parallel execution of workflows across multiple inputs using asyncio semaphores:

**Parallel Execution Flow:**

```mermaid
flowchart TB
    Input["Input Items<br/>(List[T])"]
    Semaphore["Semaphore<br/>(max_concurrent_tasks)"]
    
    subgraph Sequential["Sequential Mode<br/>(max_concurrent_tasks=1)"]
        ForLoop["For loop with<br/>tqdm progress"]
    end
    
    subgraph Parallel["Parallel Mode<br/>(max_concurrent_tasks>1)"]
        CreateTasks["Create async tasks<br/>for each item"]
        GatherTasks["await tqdm_async.gather()"]
    end
    
    Input --> Check{max_concurrent_tasks<br/>== 1?}
    Check -->|Yes| Sequential
    Check -->|No| Parallel
    
    Parallel --> Semaphore
    Semaphore --> CreateTasks
    CreateTasks --> GatherTasks
    
    Sequential --> Results["Results<br/>(List[R])"]
    GatherTasks --> Results
```

**Key Parameters:**
- `max_concurrent_tasks`: Maximum number of concurrent executions (default: 1)
- `progress_desc`: Description for progress bar
- `return_exceptions`: Whether to return exceptions instead of raising them

**Sources:** [agent/dr_agent/workflow.py:314-358]()

### Dataset Generation

`BaseWorkflow` provides two methods for generating responses on evaluation datasets:

| Method | Use Case | Features |
|--------|----------|----------|
| `generate_dataset()` | Small datasets, in-memory processing | Simple, all results in memory |
| `generate_dataset_batch()` | Large datasets, resumable processing | JSONL output, batch writing, resumption support |

**Multi-Worker Sharding:**

Both methods support distributed processing across multiple workers via dataset sharding:

```python
# Worker-specific parameters
--num_total_workers 4    # Total number of workers
--worker_index 0         # This worker's index (0-3)
```

The `_shard_dataset_for_worker()` method splits the dataset evenly across workers, handling remainders appropriately.

**Sources:** [agent/dr_agent/workflow.py:373-404](), [agent/dr_agent/workflow.py:406-494](), [agent/dr_agent/workflow.py:496-659]()

---

## AutoReasonSearchWorkflow

`AutoReasonSearchWorkflow` is the primary workflow implementation that orchestrates multi-agent search and research tasks.

### Configuration Schema

The workflow configuration extends `BaseWorkflowConfiguration` with specific settings for agents, tools, and execution parameters:

```mermaid
graph TB
    subgraph Configuration["AutoReasonSearchWorkflow.Configuration"]
        ToolParser["tool_parser: str<br/>(v20250824)"]
        
        subgraph SearchAgent["Search Agent Config"]
            SA_URL["search_agent_base_url: str<br/>(http://localhost:30001/v1)"]
            SA_Model["search_agent_model_name: str<br/>(DR-Tulu-8B)"]
            SA_Temp["search_agent_temperature: float<br/>(0.7)"]
            SA_MaxTools["search_agent_max_tool_calls: int<br/>(10)"]
        end
        
        subgraph BrowseAgent["Browse Agent Config"]
            BA_Use["use_browse_agent: bool<br/>(false)"]
            BA_URL["browse_agent_base_url: str"]
            BA_Model["browse_agent_model_name: str<br/>(Qwen3-8B)"]
        end
        
        subgraph Tools["Tool Config"]
            SearchTool["search_tool_name: str<br/>(serper/s2/s2-only)"]
            BrowseTool["browse_tool_name: str<br/>(crawl4ai/serper/jina)"]
            MCP_Port["mcp_port: int<br/>(8000)"]
        end
        
        subgraph Timeouts["Timeout Config"]
            SearchTimeout["search_timeout: int<br/>(60)"]
            BrowseTimeout["browse_timeout: int<br/>(60)"]
        end
    end
```

**Configuration File Example:**

The default configuration is defined in [agent/workflows/auto_search.yaml:1-30]():

```yaml
tool_parser: "v20250824"

# Search Agent (DR-Tulu-8B)
search_agent_base_url: "http://localhost:30001/v1"
search_agent_model_name: "rl-research/DR-Tulu-8B"
search_agent_max_tool_calls: 10

# Browse Agent (Qwen3-8B)
use_browse_agent: false
browse_agent_base_url: "http://localhost:30002/v1"
browse_agent_model_name: "Qwen/Qwen3-8B"

# Tool Configuration
search_tool_name: "serper"
browse_tool_name: "jina"
mcp_port: 8000
```

**Sources:** [agent/workflows/auto_search_sft.py:250-292](), [agent/workflows/auto_search_sft.yaml:1-30]()

### Component Setup

The `setup_components()` method initializes all workflow components based on configuration:

**Component Initialization Flow:**

```mermaid
flowchart TD
    Start["setup_components()"]
    
    SearchToolChoice{search_tool_name}
    SearchToolChoice -->|serper| SerperSearch["SerperSearchTool<br/>(snippet_search)"]
    SearchToolChoice -->|s2| S2Search["SemanticScholarSnippetSearchTool"]
    SearchToolChoice -->|s2-only| S2Only["S2 for both tools"]
    
    SerperSearch --> SearchTool2["SerperSearchTool<br/>(google_search)"]
    S2Search --> SearchTool2
    
    BrowseToolChoice{browse_tool_name}
    BrowseToolChoice -->|crawl4ai| Crawl4AI["Crawl4AIBrowseTool"]
    BrowseToolChoice -->|serper| SerperBrowse["SerperBrowseTool"]
    BrowseToolChoice -->|jina| JinaBrowse["JinaBrowseTool"]
    BrowseToolChoice -->|null| NoBrowse["NoBrowseTool"]
    
    UseBrowseAgent{use_browse_agent}
    UseBrowseAgent -->|true| CreateChained["ChainedTool<br/>(browse + reader)"]
    UseBrowseAgent -->|false| DirectBrowse["Use browse tool directly"]
    
    CreateChained --> ComposedBrowse["composed_browse_tool"]
    DirectBrowse --> ComposedBrowse
    
    ClientSetup["LLMToolClient<br/>(DR-Tulu-8B)"]
    
    ComposedBrowse --> SearchAgentInit["SearchAgent<br/>with tools"]
    ClientSetup --> SearchAgentInit
    ClientSetup --> AnswerAgentInit["AnswerAgent"]
    
    SearchAgentInit --> End["Components Ready"]
    AnswerAgentInit --> End
```

**Tool Options:**

| Tool Type | Options | Description |
|-----------|---------|-------------|
| Search Tool | `serper` | Serper API for web search |
| | `s2` | Semantic Scholar for academic search |
| | `s2-only` | Only Semantic Scholar |
| Browse Tool | `crawl4ai` | Crawl4AI for webpage extraction |
| | `serper` | Serper API for webpage content |
| | `jina` | Jina Reader API |
| | `null` | No browsing capability |

**Sources:** [agent/workflows/auto_search_sft.py:294-451]()

### Workflow Execution

The `__call__()` method implements the main workflow execution logic:

**Execution Sequence:**

```mermaid
sequenceDiagram
    participant Workflow as "AutoReasonSearchWorkflow"
    participant SearchAgent as "SearchAgent"
    participant Tools as "MCP Tools"
    participant AnswerAgent as "AnswerAgent"
    
    Workflow->>Workflow: "Set browse_tool.bm25_query"
    Workflow->>Workflow: "Set browse_agent.question"
    
    Workflow->>SearchAgent: "search_agent(problem,<br/>max_tool_calls=10)"
    
    loop "Up to max_tool_calls"
        SearchAgent->>Tools: "Tool call<br/>(search/browse)"
        Tools-->>SearchAgent: "Tool results"
        SearchAgent->>SearchAgent: "Continue reasoning"
    end
    
    SearchAgent-->>Workflow: "results with tool_calls"
    
    Workflow->>Workflow: "Extract browsed_links<br/>and searched_links"
    
    alt "Contains <answer> tag"
        Workflow->>Workflow: "postprocess_output(results)"
        Workflow-->>Workflow: "Return final response"
    else "No <answer> tag"
        Workflow->>AnswerAgent: "answer_agent(problem,<br/>history=results.text)"
        AnswerAgent-->>Workflow: "answer with synthesis"
        Workflow->>Workflow: "postprocess_output(answer)"
        Workflow-->>Workflow: "Return final response"
    end
```

**Output Structure:**

The workflow returns a dictionary with the following keys:

```python
{
    "final_response": str,           # Post-processed answer
    "full_traces": AgentResult,      # Complete execution trace
    "browsed_links": List[str],      # URLs browsed
    "searched_links": List[str],     # URLs from search results
    "total_tool_calls": int,         # Number of tool invocations
    "total_failed_tool_calls": int,  # Number of failed calls
    "failed_tool_call_errors": List[str]  # Error messages
}
```

**Sources:** [agent/workflows/auto_search_sft.py:453-568]()

---

## Agent Components

### SearchAgent

`SearchAgent` is the primary agent that conducts research by generating search queries and browsing web pages.

**Agent Configuration:**

```mermaid
graph LR
    subgraph SearchAgent["SearchAgent"]
        Client["LLMToolClient<br/>(DR-Tulu-8B)"]
        Tools["Tools List"]
        PromptVer["prompt_version<br/>(v20250907)"]
        
        subgraph ToolsList["Registered Tools"]
            ST1["search_tool<br/>(snippet_search)"]
            ST2["search_tool2<br/>(google_search)"]
            BT["composed_browse_tool<br/>(browse_webpage)"]
        end
        
        Client --> Tools
        Tools --> ToolsList
    end
```

**Prompt Construction:**

The agent uses dataset-specific instructions from `UNIFIED_TOOL_CALLING_STRUCTURED_PROMPTS`:

| Dataset Category | Instruction Type | Examples |
|-----------------|------------------|----------|
| Short-form QA | `exact_answer` | simpleqa, 2wiki, webwalker, dsqa |
| Long-form QA | `long_form` | sqav2, genetic_diseases_qa |
| Research tasks | `short_form` | healthbench, deep_research_bench, researchqa |

**Prompt Structure:**

```python
[
    {
        "role": "system",
        "content": system_prompt  # Tool usage instructions
    },
    {
        "role": "user", 
        "content": question + additional_instructions  # Dataset-specific
    }
]
```

**Output Postprocessing:**

The agent extracts answers from structured tags:

1. Remove `</think>` tag and content before it
2. Extract content between `<answer>` and `</answer>` tags
3. Extract content from `\\boxed{}` notation (for math answers)

**Sources:** [agent/workflows/auto_search_sft.py:72-151]()

### BrowseAgent (WebPageReaderAgentV2)

`WebPageReaderAgentV2` cleans and summarizes webpage content for the SearchAgent.

**Agent Architecture:**

```mermaid
flowchart LR
    BrowseTool["Browse Tool<br/>(crawl4ai/jina)"]
    BrowseAgent["WebPageReaderAgentV2<br/>(Qwen3-8B)"]
    ChainedTool["ChainedTool"]
    
    subgraph Preprocessing["Preprocessing"]
        ExtractDocs["Extract documents<br/>from DocumentToolOutput"]
        Truncate["Truncate to<br/>32000*4/n chars per doc"]
        Format["Format as string"]
    end
    
    subgraph Postprocessing["Postprocessing"]
        RemoveThink["Remove </think> tag"]
        ExtractClean["Extract 'Cleaned webpage text:'"]
    end
    
    BrowseTool --> ChainedTool
    BrowseAgent --> ChainedTool
    
    ChainedTool --> Preprocessing
    Preprocessing --> BrowseAgent
    BrowseAgent --> Postprocessing
    Postprocessing --> Output["Cleaned Text"]
```

**Prompt Template:**

```
We are searching on the internet for the following question:
{question}

Here is some webpage scraped from the internet:
{document}

Can you clean the raw webpage text and convert it into a more readable format? 
You should remove all the unnecessary information and keep the main content of the page. 
Please produce the output in the format of "Cleaned webpage text:\n[your text here]".
```

**ChainedTool Integration:**

When `use_browse_agent: true`, the workflow creates a `ChainedTool` that pipes the browse tool output through the browse agent:

```python
ChainedTool(
    [browse_tool, browse_agent],
    name="browse_webpage",
    output_formatting="last"  # Use last tool's output
)
```

**Sources:** [agent/workflows/auto_search_sft.py:30-68](), [agent/workflows/auto_search_sft.py:417-435]()

### AnswerAgent

`AnswerAgent` synthesizes a final answer when `SearchAgent` does not produce one directly.

**Answer Agent Invocation:**

```mermaid
flowchart TD
    SearchComplete["SearchAgent completes"]
    
    CheckAnswer{"Contains<br/><answer> tag?"}
    
    SearchComplete --> CheckAnswer
    
    CheckAnswer -->|Yes| DirectReturn["Return SearchAgent output"]
    
    CheckAnswer -->|No| BuildPrompt["Build AnswerAgent prompt"]
    
    BuildPrompt --> PromptStructure["System: tool instructions<br/>User: original question<br/>Assistant: search history<br/>User: 'generate answer'"]
    
    PromptStructure --> Inference["AnswerAgent inference<br/>with generation_prefix='<answer>'"]
    
    Inference --> Postprocess["Postprocess output"]
    
    Postprocess --> FinalAnswer["Return final answer"]
```

**Multi-Turn Prompt Structure:**

The AnswerAgent uses a 4-message prompt:

```python
[
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": question + instructions},
    {"role": "assistant", "content": search_history},  # SearchAgent's output
    {"role": "user", "content": "Now please generate an answer..."}
]
```

**Generation Configuration:**

- `generation_prefix`: `"<answer>"` forces the model to start with answer tag
- Same postprocessing as SearchAgent (extract from tags)
- Uses same temperature and model as SearchAgent

**Sources:** [agent/workflows/auto_search_sft.py:154-214](), [agent/workflows/auto_search_sft.py:546-564]()

---

## Execution and Data Flow

### Complete Workflow Execution

**End-to-End Data Flow:**

```mermaid
flowchart TB
    Dataset["Dataset Instance<br/>{id, problem, ...}"]
    
    WorkflowCall["AutoReasonSearchWorkflow<br/>.__call__(problem=...)"]
    
    subgraph SearchPhase["Search Phase"]
        SetContext["Set browse context:<br/>bm25_query, question"]
        InvokeSearch["SearchAgent inference<br/>(up to 10 tool calls)"]
        
        subgraph ToolLoop["Tool Call Loop"]
            ParseTool["Parse tool call<br/>from model output"]
            ExecuteTool["Execute via MCP"]
            FormatResult["Format tool result"]
            AppendHistory["Append to conversation"]
        end
    end
    
    subgraph AnswerPhase["Answer Synthesis Phase"]
        CheckTag{"Has <answer><br/>tag?"}
        AnswerAgent["AnswerAgent synthesis"]
    end
    
    subgraph Output["Output Processing"]
        ExtractLinks["Extract browsed_links<br/>and searched_links"]
        Postprocess["Postprocess response"]
        BuildResult["Build result dict"]
    end
    
    Dataset --> WorkflowCall
    WorkflowCall --> SearchPhase
    SetContext --> InvokeSearch
    InvokeSearch --> ToolLoop
    ToolLoop --> InvokeSearch
    InvokeSearch --> AnswerPhase
    
    CheckTag -->|No| AnswerAgent
    CheckTag -->|Yes| Output
    AnswerAgent --> Output
    
    Output --> EvalOutput["EvalOutput<br/>{example_id, final_response,<br/>full_traces, ...}"]
```

**Sources:** [agent/workflows/auto_search_sft.py:453-568]()

### Tool Call Execution

**Tool Call Processing:**

```mermaid
sequenceDiagram
    participant Model as "LLM Model"
    participant Parser as "Tool Parser"
    participant MCP as "MCP Server"
    participant API as "External API"
    
    Model->>Parser: "Generated text with<br/>tool call syntax"
    
    Parser->>Parser: "Extract tool name,<br/>arguments"
    
    Parser->>MCP: "Tool call request<br/>{name, args}"
    
    MCP->>API: "API request<br/>(SERPER/S2/JINA)"
    
    API-->>MCP: "API response"
    
    MCP->>MCP: "Format as<br/>DocumentToolOutput"
    
    MCP-->>Parser: "Tool result"
    
    Parser->>Parser: "Format for model:<br/><tool_result>...</tool_result>"
    
    Parser-->>Model: "Formatted result<br/>appended to history"
```

**Tool Call Limits:**

- `search_agent_max_tool_calls`: Maximum number of tool invocations (default: 10)
- Prevents infinite loops in agent reasoning
- Configurable per workflow execution

**Sources:** [agent/workflows/auto_search_sft.py:480-488]()

### Link Extraction

The workflow tracks all URLs accessed during execution:

**Link Collection Logic:**

```python
# From search tool results
if tool_output.tool_name in ["snippet_search", "google_search"]:
    searched_links.extend([doc.url for doc in tool_output.documents])

# From browse tool results  
if tool_output.tool_name == "browse_webpage":
    if isinstance(composed_browse_tool, ChainedTool):
        # Extract from first tool in chain
        chained_outputs = tool_output.raw_output.get("tool_outputs")
        browsed_links.extend([doc.url for doc in chained_outputs[0].documents])
    else:
        browsed_links.extend([doc.url for doc in tool_output.documents])
```

This link tracking enables citation generation and result verification in downstream evaluation.

**Sources:** [agent/workflows/auto_search_sft.py:496-531]()

---

## Configuration and Customization

### Runtime Configuration Updates

The `config()` method allows runtime configuration updates:

```python
# Initial setup
workflow = AutoReasonSearchWorkflow(configuration="auto_search.yaml")

# Update configuration at runtime
workflow.config(
    search_agent_temperature=0.5,
    search_agent_max_tool_calls=15,
    reinitialize_components=True  # Recreate agents with new config
)
```

**Configuration Merge Priority:**

```mermaid
flowchart LR
    Current["Current Config"]
    NewConfig["New Config Input"]
    Overrides["Keyword Overrides"]
    
    Merge["Merge"]
    
    Current --> Merge
    NewConfig --> Merge
    Overrides --> Merge
    
    Merge --> Validate["Pydantic<br/>Validation"]
    Validate --> Reinit{"reinitialize_<br/>components?"}
    
    Reinit -->|true| Setup["setup_components()"]
    Reinit -->|false| Done["Updated Config"]
    Setup --> Done
```

**Sources:** [agent/dr_agent/workflow.py:229-276]()

### CLI Interface

The workflow exposes a Typer-based CLI through the `app()` classmethod:

**Available Commands:**

| Command | Purpose | Key Arguments |
|---------|---------|---------------|
| `generate-dataset` | Generate responses for evaluation dataset | `dataset_name`, `--num-examples`, `--max-concurrent` |
| `rejection-sampling` | Iterative rejection sampling | `--iteration`, `--threshold`, `--output` |
| `collect-rejection-sampling-data` | Merge rejection sampling results | `output_file`, `--max-iterations` |
| `debug` | Validate configuration and setup | `--config` |

**Example Usage:**

```bash
# Generate dataset with 100 examples
python auto_search_sft.py generate-dataset simpleqa \
    --num-examples 100 \
    --max-concurrent 5 \
    --config auto_search.yaml \
    --output results/simpleqa.jsonl

# Override configuration parameters
python auto_search_sft.py generate-dataset simpleqa \
    --config-overrides "search_agent_temperature=0.5,search_agent_max_tool_calls=15"

# Multi-worker parallel processing
python auto_search_sft.py generate-dataset simpleqa \
    --num_total_workers 4 \
    --worker_index 0
```

**Sources:** [agent/dr_agent/workflow.py:662-1162]()

### Dataset-Specific Instructions

The workflow uses prompt versioning to adapt instructions based on the dataset:

**Instruction Mapping:**

```python
# Short-form QA datasets -> exact_answer instructions
if dataset_name in ["2wiki", "simpleqa", "webwalker", "dsqa"]:
    instruction_field_name = "exact_answer"

# Long-form QA datasets -> long_form instructions  
elif dataset_name in ["sqav2", "genetic_diseases_qa"]:
    instruction_field_name = "long_form"

# Research datasets -> short_form instructions
elif dataset_name in ["healthbench", "deep_research_bench", "researchqa"]:
    instruction_field_name = "short_form"
```

The instructions come from `UNIFIED_TOOL_CALLING_STRUCTURED_PROMPTS[prompt_version]["additional_instructions"]`.

**Sources:** [agent/workflows/auto_search_sft.py:84-115](), [agent/workflows/auto_search_sft.py:160-175]()

---

## Summary

The workflow and agent system provides a flexible, configurable framework for orchestrating multi-agent research tasks:

- **BaseWorkflow** provides configuration management, parallel execution, and dataset generation
- **AutoReasonSearchWorkflow** implements the search-and-answer workflow with tool integration
- **SearchAgent** conducts research using search and browse tools
- **BrowseAgent** cleans and summarizes webpage content
- **AnswerAgent** synthesizes final answers from search results

These components work together to enable DR-Tulu's deep research capabilities across diverse evaluation benchmarks.

**Key Design Principles:**

1. **Modularity**: Clear separation between workflow orchestration, agent logic, and tool execution
2. **Configurability**: All parameters configurable via YAML, dictionaries, or command-line overrides
3. **Parallelism**: Built-in support for concurrent execution and multi-worker dataset processing
4. **Resumability**: Batch processing with JSONL output enables resuming interrupted evaluations
5. **Extensibility**: Abstract base classes make it easy to implement custom workflows and agents

**Sources:** [agent/workflows/auto_search_sft.py:1-573](), [agent/dr_agent/workflow.py:1-1226]()

---

# Page: MCP Backend and Tool System

# MCP Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [agent/scripts/auto_search.sh](agent/scripts/auto_search.sh)
- [agent/workflows/auto_search_sft.py](agent/workflows/auto_search_sft.py)

</details>



## Purpose and Scope

This document describes the MCP (Multi-tool Co-Pilot) Backend Server, a FastAPI-based HTTP service that provides a unified interface for agent-tool interactions. The server centralizes access to external APIs (Semantic Scholar, Serper, Crawl4AI, Jina Reader), implements global caching to minimize redundant API calls, and manages concurrency limits for rate-limited services.

For information about the tool interface and how agents interact with tools, see [Tool Interface and Parsers](#2.3). For details on using tools during RL training, see [Tool Integration in Training](#3.4).

## Architecture Overview

The MCP Backend Server operates as a standalone HTTP service that receives tool execution requests from agents, routes them to appropriate API implementations, applies caching strategies, and returns results. The architecture separates the server layer (HTTP handling, routing), the API integration layer (external service clients), and the caching layer (disk + in-memory cache).

### System Components

```mermaid
graph TB
    subgraph "MCP Backend Server Process"
        FastAPI["FastAPI Application<br/>(main.py)"]
        ToolRegistry["Tool Registry<br/>Tool name → Handler mapping"]
        ConcurrencyManager["Concurrency Manager<br/>Max 512 concurrent requests"]
        
        subgraph "Cache Layer"
            CacheDecorator["@cached() decorator<br/>(cache.py)"]
            DiskCache["Disk Cache<br/>Host-specific storage"]
            MemoryCache["In-Memory Cache<br/>LRU eviction"]
        end
        
        subgraph "API Clients (apis/)"
            Crawl4aiClient["Crawl4aiApiClient<br/>(crawl4ai_docker_api.py)"]
            JinaClient["fetch_webpage_content_jina<br/>(jina_apis.py)"]
            S2Client["Semantic Scholar APIs"]
            SerperClient["Serper API Client"]
        end
    end
    
    subgraph "External Services"
        Crawl4aiDocker["Crawl4AI Docker API<br/>CRAWL4AI_API_URL"]
        JinaAPI["Jina Reader API<br/>r.jina.ai"]
        S2API["Semantic Scholar API<br/>api.semanticscholar.org"]
        SerperAPI["Serper API<br/>google.serper.dev"]
    end
    
    FastAPI --> ToolRegistry
    FastAPI --> ConcurrencyManager
    ToolRegistry --> CacheDecorator
    
    CacheDecorator --> MemoryCache
    CacheDecorator --> DiskCache
    
    CacheDecorator --> Crawl4aiClient
    CacheDecorator --> JinaClient
    CacheDecorator --> S2Client
    CacheDecorator --> SerperClient
    
    Crawl4aiClient --> Crawl4aiDocker
    JinaClient --> JinaAPI
    S2Client --> S2API
    SerperClient --> SerperAPI
```

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:1-226](), [agent/dr_agent/mcp_backend/apis/jina_apis.py:1-94](), [agent/dr_agent/mcp_backend/apis/data_model.py:1-116](), High-Level Diagram 4

### Request Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent/LLMToolClient"
    participant HTTP as "FastAPI Server<br/>(port 8000/8008)"
    participant Registry as "Tool Registry"
    participant Cache as "@cached() Decorator"
    participant API as "API Client<br/>(e.g., Crawl4aiApiClient)"
    participant Ext as "External Service"
    
    Agent->>HTTP: POST /tool/{tool_name}<br/>with request body
    HTTP->>Registry: Lookup tool handler
    Registry->>Cache: Call cached function
    
    alt Cache hit
        Cache-->>HTTP: Return cached result
    else Cache miss
        Cache->>API: Execute API client
        API->>Ext: HTTP request
        Ext-->>API: Response
        API-->>Cache: Result
        Cache->>Cache: Store in disk + memory
        Cache-->>HTTP: Return result
    end
    
    HTTP-->>Agent: JSON response
```

Sources: High-Level Diagram 4

## HTTP Server Implementation

The MCP Backend Server runs as a FastAPI application, typically bound to port 8000 or 8008. The server exposes RESTful endpoints for tool execution, health checks, and cache management.

### Server Configuration

| Configuration | Environment Variable | Default | Description |
|--------------|---------------------|---------|-------------|
| Server Port | `MCP_SERVER_PORT` | 8000 | HTTP port for the backend |
| API Timeout | `API_TIMEOUT` | 30 | Default timeout for API requests (seconds) |
| Concurrency Limit | `MAX_CONCURRENT` | 512 | Maximum concurrent tool executions |

### Core Endpoints

The server provides tool-specific endpoints that follow a consistent pattern:

| Endpoint Pattern | Method | Purpose |
|-----------------|--------|---------|
| `/health` | GET | Health check endpoint |
| `/tool/{tool_name}` | POST | Execute a registered tool |
| `/cache/clear` | POST | Clear cache for specific keys |
| `/cache/stats` | GET | Retrieve cache statistics |

Sources: High-Level Diagram 2, High-Level Diagram 4

## Tool Registry

The tool registry maps tool names to their implementation handlers. Tools are registered during server initialization, creating a mapping from string identifiers (e.g., `"semantic_scholar"`, `"crawl4ai"`) to async functions that execute the tool logic.

### Tool Registration Pattern

```mermaid
graph LR
    ToolName["Tool Name<br/>(string identifier)"]
    Handler["Handler Function<br/>(async callable)"]
    Decorator["@cached() wrapper"]
    Implementation["API Implementation<br/>(e.g., crawl_url_docker)"]
    
    ToolName -->|Maps to| Handler
    Handler -->|Wraps| Decorator
    Decorator -->|Decorates| Implementation
```

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:114-126](), [agent/dr_agent/mcp_backend/apis/jina_apis.py:32-37]()

### Registered Tools

| Tool Name | Implementation | Purpose |
|-----------|---------------|---------|
| `crawl4ai` | `crawl_url_docker()` | Web page crawling and content extraction |
| `jina_reader` | `fetch_webpage_content_jina()` | Webpage content via Jina Reader API |
| `semantic_scholar` | Semantic Scholar API clients | Academic paper search and metadata |
| `serper` | Serper API client | Google search results |
| `massive_serve` | MassiveServe client | Custom search engine |
| `reranker` | vLLM reranking | Result reranking using LLMs |

Sources: High-Level Diagrams 2 and 4

## Caching System

The caching system implements a two-tier strategy combining in-memory LRU cache and disk-based persistent cache. The `@cached()` decorator automatically wraps API functions, intercepting calls and managing cache lookups and storage.

### Cache Architecture

```mermaid
graph TB
    CachedFunc["@cached() Decorated Function"]
    
    subgraph "Cache Lookup"
        MemLookup["Memory Cache Lookup<br/>(LRU)"]
        DiskLookup["Disk Cache Lookup<br/>(Host-specific path)"]
    end
    
    subgraph "Cache Storage"
        MemStore["Memory Cache Store<br/>(Fast access)"]
        DiskStore["Disk Cache Store<br/>(Persistent)"]
    end
    
    APIExec["API Execution<br/>(Cache miss)"]
    
    CachedFunc --> MemLookup
    MemLookup -->|Hit| Return["Return Result"]
    MemLookup -->|Miss| DiskLookup
    DiskLookup -->|Hit| MemStore
    DiskLookup -->|Hit| Return
    DiskLookup -->|Miss| APIExec
    
    APIExec --> MemStore
    APIExec --> DiskStore
    MemStore --> Return
    DiskStore --> Return
```

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:10-11](), [agent/dr_agent/mcp_backend/apis/jina_apis.py:8]()

### Cache Key Generation

Cache keys are generated from function arguments using a deterministic hashing scheme. The decorator analyzes function signature and argument values to produce unique cache identifiers.

**Cache Key Components:**
- Function name and module path
- Positional argument values
- Keyword argument values (sorted by key)
- Host identifier (for host-specific caching)

### Cache Invalidation

The cache decorator supports:
- **TTL-based expiration**: Automatic eviction after timeout
- **Manual invalidation**: Via API endpoints
- **LRU eviction**: Memory cache uses least-recently-used eviction
- **Cache bypass**: Function parameters like `bypass_cache=True`

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:114-119]()

## API Integrations

The backend integrates multiple external services through dedicated API client implementations. Each client is located in `agent/dr_agent/mcp_backend/apis/` and implements service-specific logic.

### Crawl4AI Docker Integration

The `Crawl4aiApiClient` provides web crawling capabilities through a Dockerized Crawl4AI service. The implementation extends the base `Crawl4aiDockerClient` with custom authentication and path handling.

#### Configuration Class: `Ai2BotConfig`

[agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:14-91]()

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `base_url` | `Optional[str]` | `$CRAWL4AI_API_URL` | Docker API base URL |
| `api_key` | `Optional[str]` | `$CRAWL4AI_API_KEY` | Authentication key |
| `blocklist_path` | `Optional[str]` | `$CRAWL4AI_BLOCKLIST_PATH` | Domain blocklist file |
| `user_agent` | `str` | `"AI2Bot-DeepResearchEval"` | User agent string |
| `headless` | `bool` | `True` | Run browser in headless mode |
| `check_robots_txt` | `bool` | `True` | Respect robots.txt |
| `semaphore_count` | `int` | 50 | Concurrent crawl limit |

#### Main Function: `crawl_url_docker()`

[agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:114-226]()

**Parameters:**
- `url`: Target URL to crawl
- `base_url`: API endpoint override
- `api_key`: Authentication override
- `bypass_cache`: Skip Crawl4AI internal cache
- `include_html`: Return raw HTML in response
- `use_ai2_config`: Apply AI2 bot configuration with blocklist
- `query`: BM25 query for content filtering
- `ignore_links`: Remove hyperlinks from markdown
- `use_pruning`: Apply pruning content filter
- `timeout_ms`: Request timeout (default 60000)

**Returns:** `Crawl4aiApiResult` with fields:
- `url`: Crawled URL
- `success`: Boolean status
- `markdown`: Extracted markdown content
- `fit_markdown`: Filtered/fit markdown (if query or pruning used)
- `html`: Raw HTML (if `include_html=True`)
- `error`: Error message (if `success=False`)

#### Content Filtering Strategies

The implementation supports two content filtering approaches:

1. **BM25 Content Filter**: Filters content by relevance to a user query using BM25 ranking
   - Parameters: `user_query`, `bm25_threshold`, `language`
   - Activated by passing `query` parameter

2. **Pruning Content Filter**: Removes low-quality content blocks
   - Parameters: `threshold`, `threshold_type`, `min_word_threshold`
   - Activated by `use_pruning=True` (when no query provided)

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:144-166]()

### Jina Reader Integration

The Jina Reader API provides simplified webpage content extraction through the `fetch_webpage_content_jina()` function.

[agent/dr_agent/mcp_backend/apis/jina_apis.py:32-94]()

**Request Format:**
- API endpoint: `https://r.jina.ai/{url}`
- Authentication: Bearer token in `Authorization` header
- Response format: JSON

**Response Type: `JinaWebpageResponse`**

[agent/dr_agent/mcp_backend/apis/data_model.py:21-30]()

| Field | Type | Description |
|-------|------|-------------|
| `url` | `str` | Original URL |
| `title` | `str` | Webpage title |
| `content` | `str` | Clean text/markdown content |
| `description` | `str` | Meta description |
| `publishedTime` | `str` | Publication timestamp |
| `metadata` | `JinaMetadata` | Additional metadata (lang, viewport) |
| `success` | `bool` | Request success status |
| `error` | `str` | Error message (if failed) |

Sources: [agent/dr_agent/mcp_backend/apis/jina_apis.py:1-94](), [agent/dr_agent/mcp_backend/apis/data_model.py:16-30]()

### Semantic Scholar Integration

The backend provides access to Semantic Scholar APIs for academic paper search and metadata retrieval. Data models support both full paper information and snippet-based search results.

#### Data Model: `SemanticScholarPaperData`

[agent/dr_agent/mcp_backend/apis/data_model.py:25-48]()

**Key Fields:**
- Identifiers: `paperId`, `corpusId`, `externalIds`
- Metadata: `title`, `abstract`, `year`, `venue`, `journal`
- Authors: List of `SemanticScholarAuthorData`
- Metrics: `citationCount`, `referenceCount`, `influentialCitationCount`
- Open Access: `isOpenAccess`, `openAccessPdf`
- Classification: `fieldsOfStudy`, `s2FieldsOfStudy`, `publicationTypes`

#### Data Model: `PaperSnippet`

[agent/dr_agent/mcp_backend/apis/data_model.py:100-104]()

**Structure:**
- `snippet`: `SnippetInfo` containing text, section, offsets, and annotations
- `score`: Relevance score
- `paper`: `PaperInfo` with metadata (corpusId, title, authors, openAccessInfo)

The snippet search API returns specific text segments from papers rather than full abstracts, enabling more precise citation and context retrieval.

Sources: [agent/dr_agent/mcp_backend/apis/data_model.py:1-116]()

### API Client Pattern

All API integrations follow a common pattern:

```mermaid
graph LR
    Decorator["@cached() Decorator"]
    AsyncFunc["Async Function<br/>(e.g., crawl_url_docker)"]
    EnvConfig["Environment Config<br/>(API keys, URLs)"]
    HTTPClient["HTTP Client<br/>(requests/httpx)"]
    DataModel["Pydantic Model<br/>(e.g., Crawl4aiApiResult)"]
    
    Decorator -->|Wraps| AsyncFunc
    AsyncFunc -->|Reads| EnvConfig
    AsyncFunc -->|Uses| HTTPClient
    HTTPClient -->|Returns raw data| AsyncFunc
    AsyncFunc -->|Validates| DataModel
    DataModel -->|Typed result| Decorator
```

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:114-226](), [agent/dr_agent/mcp_backend/apis/jina_apis.py:32-94]()

## Concurrency Management

The MCP Backend Server implements concurrency controls to prevent overwhelming external APIs with simultaneous requests. The system enforces a maximum of 512 concurrent tool executions, queuing additional requests until capacity becomes available.

### Concurrency Mechanisms

| Mechanism | Implementation | Purpose |
|-----------|---------------|---------|
| Semaphore | Asyncio semaphore with max count | Global concurrency limit |
| Per-API limits | Service-specific semaphore counts | Respect rate limits (e.g., Crawl4AI: 50) |
| Request queuing | Async queue for pending requests | Fair scheduling |
| Timeout handling | Per-request timeouts with cleanup | Prevent hung connections |

### Service-Specific Limits

The `Ai2BotConfig` specifies a `semaphore_count` of 50 for Crawl4AI operations [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:39](), preventing the server from exceeding Crawl4AI's concurrent request capacity.

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:39](), High-Level Diagram 4

## Configuration and Deployment

### Environment Variables

The MCP Backend requires several environment variables for API integration:

| Variable | Required | Purpose | Example |
|----------|----------|---------|---------|
| `CRAWL4AI_API_URL` | Yes (if using Crawl4AI) | Docker API base URL | `http://localhost:8080` |
| `CRAWL4AI_API_KEY` | Yes (if using Crawl4AI) | Authentication key | `sk-...` |
| `CRAWL4AI_BLOCKLIST_PATH` | Yes (if using AI2 config) | Path to domain blocklist | `/path/to/blocklist.txt` |
| `JINA_API_KEY` | Yes (if using Jina) | Jina Reader API key | `jina_...` |
| `API_TIMEOUT` | No | Default API timeout (seconds) | `30` |
| `MCP_SERVER_PORT` | No | Server port | `8000` |

### Launch Command

The server is typically launched using:

```bash
python -m dr_agent.mcp_backend.main
```

This starts the FastAPI application, initializes the tool registry, and begins accepting HTTP requests on the configured port.

### Docker Deployment

For production deployments, the MCP Backend can run as a containerized service:

1. **Separate process**: MCP Backend runs in its own container
2. **API dependencies**: Crawl4AI Docker API runs as a linked service
3. **Shared cache**: Cache directory mounted as a volume for persistence
4. **Network configuration**: Backend exposed on host network or via reverse proxy

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:18-26](), [agent/dr_agent/mcp_backend/apis/jina_apis.py:12-13](), High-Level Diagrams 4 and 6

### Blocklist Configuration

The AI2 bot configuration requires a domain blocklist for ethical crawling. The blocklist should be downloaded from:
```
https://github.com/allenai/crawler-rules/blob/main/blocklist.txt
```

The file contains one domain per line, listing sites that should not be crawled. The configuration validates that this file exists before initializing the crawler [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:41-50]().

Sources: [agent/dr_agent/mcp_backend/apis/crawl4ai_docker_api.py:41-50]()

## Integration with Agent Library

The MCP Backend Server operates as a standalone service that agents connect to via HTTP. The `LLMToolClient` (see [Core Agent Interface](#2.1)) makes HTTP requests to the backend when executing tool calls, and the backend returns structured results that are injected back into the agent's context.

### Connection Flow

```mermaid
graph LR
    Agent["BaseAgent"]
    ToolClient["LLMToolClient"]
    Parser["Tool Call Parser"]
    HTTP["HTTP Request"]
    Backend["MCP Backend Server"]
    
    Agent -->|Uses| ToolClient
    ToolClient -->|Parses tool calls| Parser
    Parser -->|Generates| HTTP
    HTTP -->|POST /tool/name| Backend
    Backend -->|JSON response| HTTP
    HTTP -->|Result| Parser
    Parser -->|Injects context| ToolClient
    ToolClient -->|Continues| Agent
```

This separation allows the backend to be scaled independently, run on different infrastructure (e.g., CPU-only nodes), and be shared across multiple agent instances.

Sources: High-Level Diagrams 1, 2, and 4

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/dr_agent/dataset_utils/load_dataset.py](agent/dr_agent/dataset_utils/load_dataset.py)

</details>



This document describes the dataset loading and management system in the DR-Tulu agent library. The system provides a unified interface for loading 11+ evaluation benchmarks, with support for caching, sampling strategies, multi-worker sharding, and dataset-specific preprocessing. The dataset management layer sits between raw benchmark data sources and the workflow evaluation pipeline.

For information about running evaluations using these datasets, see [Running Evaluations](#2.5.1). For details on benchmark-specific evaluation metrics, see [Evaluation Metrics and Benchmarks](#2.5.2).

## Dataset Configuration System

The dataset loading system is configured using `DatasetConfig` objects, which specify which dataset to load and how to process it. The main entry point is the `load_dataset()` function in [agent/dr_agent/dataset_utils/load_dataset.py:93-149]().

### DatasetConfig Structure

A `DatasetConfig` is a dictionary-like object imported from `data_types` that specifies:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Dataset identifier (e.g., "simpleqa", "healthbench") |
| `num_examples` | `int` or `str` | Number of examples to load, or special values: "ablation", "final_run", "final_run_100" |
| `subset` | `str` (optional) | Dataset subset (e.g., "hard", "consensus" for healthbench) |
| `local_path` | `str` (optional) | Override to load from local file instead of downloading |

### Special Sampling Modes

The system supports three special `num_examples` values:

- **`"ablation"`**: Loads 20% of the full dataset (min 100, max 500 examples) for ablation studies [agent/dr_agent/dataset_utils/load_dataset.py:66-90]()
- **`"final_run"`**: Loads up to 1000 examples with shuffling enabled
- **`"final_run_100"`**: Loads up to 100 examples with shuffling enabled

When using numeric values, no shuffling occurs by default unless explicitly requested.

**Sources:** [agent/dr_agent/dataset_utils/load_dataset.py:93-149]()

## Supported Benchmarks

The system supports 11+ evaluation benchmarks across long-form and short-form question answering tasks:

### Dataset Registry

```mermaid
graph TB
    subgraph "HuggingFace Datasets"
        HF1["genetic_diseases_qa<br/>rl-research/genetic_diseases_qa"]
        HF2["deep_scholar_bench<br/>xinranz3/deepscholar_bench_fixed"]
        HF3["deep_research_bench<br/>rl-research/deep_research_bench_eval"]
        HF4["sqav2<br/>allenai/asta-bench"]
        HF5["researchqa<br/>realliyifei/ResearchQA"]
        HF6["2wiki<br/>akariasai/2wiki_rand1k"]
        HF7["webwalker<br/>rl-research/webwalker_test"]
        HF8["dsqa<br/>rl-research/dsqa"]
    end
    
    subgraph "URL-Based Datasets"
        URL1["browsecomp<br/>OpenAI blob storage"]
        URL2["simpleqa<br/>OpenAI blob storage"]
        URL3["healthbench_all<br/>OpenAI blob storage"]
        URL4["healthbench_hard<br/>OpenAI blob storage"]
        URL5["healthbench_consensus<br/>OpenAI blob storage"]
    end
    
    subgraph "Cache Directory"
        Cache["~/.cache/dr_agent/datasets"]
    end
    
    HF1 --> Cache
    HF2 --> Cache
    HF3 --> Cache
    HF4 --> Cache
    HF5 --> Cache
    HF6 --> Cache
    HF7 --> Cache
    HF8 --> Cache
    URL1 --> Cache
    URL2 --> Cache
    URL3 --> Cache
    URL4 --> Cache
    URL5 --> Cache
```

### Benchmark Details

| Dataset Name | Source Type | Full Size | Task Type | Special Features |
|-------------|-------------|-----------|-----------|------------------|
| `genetic_diseases_qa` | HuggingFace | 47 | Long-form | Template-based questions, rubric evaluation |
| `deep_scholar_bench` | HuggingFace | 63 | Long-form | Academic research questions |
| `deep_research_bench` | HuggingFace | 100 | Long-form | General research questions |
| `sqav2` | HuggingFace | 100 | Long-form | SQA v2 with rubrics |
| `researchqa` | HuggingFace | 100 | Long-form | Citation coverage evaluation |
| `2wiki` | HuggingFace | 100 | Short-form | Multi-hop reasoning |
| `webwalker` | HuggingFace | 680 | Short-form | Web navigation QA |
| `dsqa` | HuggingFace | Variable | Short-form | Deep search QA |
| `browsecomp` | URL (CSV) | 1000 | Short-form | Encrypted, requires decryption |
| `simpleqa` | URL (CSV) | 1000 | Short-form | Simple factual questions |
| `healthbench` | URL (JSONL) | 366-732 | Long-form | Medical QA with subsets |

**Sources:** [agent/dr_agent/dataset_utils/load_dataset.py:16-32](), [agent/dr_agent/dataset_utils/load_dataset.py:66-90]()

## Dataset Loading Pipeline

The dataset loading system follows a consistent pipeline from configuration to processed examples:

```mermaid
flowchart TD
    Config["DatasetConfig<br/>{name, num_examples, subset, local_path}"]
    LoadFunc["load_dataset(config)"]
    
    CheckLocal{"local_path<br/>exists?"}
    CheckCache{"File in<br/>cache?"}
    
    Download["download_file(url, cache_name)"]
    LoadLocal["Load from local_path"]
    LoadCache["Load from cache"]
    
    SpecificLoader["Dataset-specific loader:<br/>load_simpleqa_data()<br/>load_healthbench_data()<br/>load_researchqa_data()<br/>etc."]
    
    Transform["Transform to unified format:<br/>- Generate id (MD5 hash)<br/>- Extract problem field<br/>- Add additional_instructions<br/>- Decrypt if needed"]
    
    Sample["Apply sampling:<br/>- Shuffle if requested<br/>- Take first num_examples"]
    
    Output["List[Dict]<br/>[{id, problem, additional_instructions, ...}]"]
    
    Config --> LoadFunc
    LoadFunc --> CheckLocal
    
    CheckLocal -->|Yes| LoadLocal
    CheckLocal -->|No| CheckCache
    
    CheckCache -->|Yes| LoadCache
    CheckCache -->|No| Download
    
    Download --> LoadCache
    LoadLocal --> SpecificLoader
    LoadCache --> SpecificLoader
    
    SpecificLoader --> Transform
    Transform --> Sample
    Sample --> Output
```

### Cache Management

The cache directory is located at `~/.cache/dr_agent/datasets` and is created automatically on first use [agent/dr_agent/dataset_utils/load_dataset.py:35-39](). Files are downloaded only once and reused on subsequent loads.

```python
# Example cache structure
~/.cache/dr_agent/datasets/
├── browse_comp_test_set.csv
├── simple_qa_test_set.csv
├── healthbench_all.jsonl
├── healthbench_hard.jsonl
└── healthbench_consensus.jsonl
```

The `download_file()` function handles caching logic [agent/dr_agent/dataset_utils/load_dataset.py:42-47]():
- Checks if file exists in cache
- Downloads from URL if not cached
- Returns path to cached file

**Sources:** [agent/dr_agent/dataset_utils/load_dataset.py:35-47](), [agent/dr_agent/dataset_utils/load_dataset.py:93-149]()

## Dataset-Specific Loaders

Each dataset has a dedicated loader function that handles its unique format and requirements. All loaders return a unified format with `id`, `problem`, and `additional_instructions` fields.

### Unified Output Format

All dataset loaders produce examples with this structure:

```python
{
    "id": str,                      # MD5 hash of problem or dataset-specific ID
    "problem": str,                 # The question or prompt
    "additional_instructions": str, # Task-specific instructions
    # Optional fields depending on dataset:
    "answers": List[str],           # Ground truth answers (short-form)
    "rubrics": List[Dict],          # Evaluation rubrics (genetic_diseases_qa)
    "orig_id": str,                 # Original dataset ID if different
}
```

### Loader Categories and Code Mapping

```mermaid
graph TB
    subgraph "URL-Based Loaders"
        BrowseComp["load_browsecomp_data()<br/>Lines 151-199"]
        SimpleQA["load_simpleqa_data()<br/>Lines 201-243"]
        HealthBench["load_healthbench_data()<br/>Lines 245-304"]
    end
    
    subgraph "HuggingFace Loaders"
        DeepScholar["load_deep_scholar_bench_data()<br/>Lines 306-324"]
        SQAV2["load_sqav2_data()<br/>Lines 326-354"]
        Genetic["load_genetic_diseases_qa_data()<br/>Lines 356-399"]
        ShortForm["load_shortformqa_data()<br/>Lines 401-441"]
        DeepResearch["load_deep_research_bench_data()<br/>Lines 443-476"]
        ResearchQA["load_researchqa_data()<br/>Lines 478-532"]
        DSQA["load_dsqa_data()<br/>Lines 533-579"]
    end
    
    subgraph "Special Processing"
        Decrypt["decrypt()<br/>XOR-based decryption<br/>Lines 58-63"]
        Conversation["format_conversation()<br/>HealthBench formatting<br/>Lines 264-268"]
        OfficialSubset["Official subset filtering<br/>ResearchQA IDs<br/>Lines 499-511"]
    end
    
    BrowseComp --> Decrypt
    HealthBench --> Conversation
    ResearchQA --> OfficialSubset
    
    ShortForm -.->|Used by| 2wiki["2wiki dataset"]
    ShortForm -.->|Used by| webwalker["webwalker dataset"]
```

### Encryption and Decryption

BrowseComp dataset uses XOR-based encryption with per-example canary keys [agent/dr_agent/dataset_utils/load_dataset.py:50-63]():

1. **Key Derivation**: SHA256 hash of canary string, extended to match ciphertext length
2. **Decryption**: XOR between base64-decoded ciphertext and derived key
3. **Application**: Both `problem` and `answer` fields are decrypted [agent/dr_agent/dataset_utils/load_dataset.py:175-176]()

### HealthBench Conversation Formatting

HealthBench datasets contain multi-turn conversations that require special formatting [agent/dr_agent/dataset_utils/load_dataset.py:264-278]():

```python
# Conversations formatted as:
# Patient: <message>
# Physician: <message>
# Patient: <final question>

# Single-turn vs multi-turn handling:
if len(prompt) == 1:
    # Simple question format
    problem = "Can you answer the question from a patient..."
elif len(prompt) > 1:
    # Conversation + question format
    problem = "Here is a conversation... Can you search for needed information..."
```

### ResearchQA Official Subset

ResearchQA uses a filtered subset of official evaluation IDs [agent/dr_agent/dataset_utils/load_dataset.py:499-511]():

1. Downloads ID list from `rl-research/researchqa_official_subset_ids` repository
2. Filters full dataset to only include examples with matching IDs
3. Uses specific revision `87cdd81df0c5ea96de293859233e8e64dac3d168` for reproducibility

**Sources:** [agent/dr_agent/dataset_utils/load_dataset.py:151-199](), [agent/dr_agent/dataset_utils/load_dataset.py:245-304](), [agent/dr_agent/dataset_utils/load_dataset.py:478-532]()

## Advanced Features

### Ablation Sampling Strategy

The `get_ablation_sample_size()` function implements a principled ablation sampling strategy [agent/dr_agent/dataset_utils/load_dataset.py:66-90]():

**Formula**: `min(max(100, int(full_size * 0.2)), 500)`

This ensures:
- Minimum 100 examples for statistical validity
- Maximum 500 examples to control compute costs
- 20% of full dataset as baseline

**Full Dataset Sizes**:

| Dataset | Subset | Full Size | Ablation Size |
|---------|--------|-----------|---------------|
| healthbench | hard | 183 | 100 |
| healthbench | consensus | 183 | 100 |
| healthbench | all | 366 | 100 |
| browsecomp | - | 1000 | 200 |
| simpleqa | - | 1000 | 200 |
| researchqa | - | 100 | 100 |
| deep_scholar_bench | - | 63 | 100 |
| deep_research_bench | - | 100 | 100 |
| sqav2 | - | 100 | 100 |
| genetic_diseases_qa | - | 47 | 100 |
| 2wiki | - | 100 | 100 |
| webwalker | - | 680 | 136 |

### Multi-Worker Dataset Sharding

While not directly visible in `load_dataset.py`, the system supports multi-worker evaluation through dataset sharding. This is referenced in Diagram 5 of the high-level architecture:

- `_shard_dataset_for_worker()`: Splits dataset across workers
- `_try_merge_worker_results()`: Combines results from multiple workers

This enables parallel processing across multiple machines or processes. See [Multi-Worker Evaluation and Rejection Sampling](#5.4) for implementation details.

### Local Path Override

All loaders support a `local_path` parameter that bypasses the download/cache system [agent/dr_agent/dataset_utils/load_dataset.py:104]():

```python
config = DatasetConfig(
    name="simpleqa",
    num_examples=100,
    local_path="/path/to/local/simple_qa_test_set.csv"
)
```

This is useful for:
- Testing with modified datasets
- Offline evaluation
- Using custom dataset versions

### Shuffling and Reproducibility

Shuffling is controlled by the loader functions and uses a fixed seed for reproducibility [agent/dr_agent/dataset_utils/load_dataset.py:191-193]():

```python
if shuffle:
    random.seed(42)
    random.shuffle(examples)
```

This ensures:
- Consistent ordering across runs when shuffle=True
- Reproducible "ablation" and "final_run" samples
- Deterministic subset selection

**Sources:** [agent/dr_agent/dataset_utils/load_dataset.py:66-90](), [agent/dr_agent/dataset_utils/load_dataset.py:191-193]()

## Integration with Workflow System

The dataset management system integrates with the workflow evaluation pipeline:

```mermaid
sequenceDiagram
    participant Workflow as "auto_search_sft.py"
    participant LoadDataset as "load_dataset()"
    participant Loader as "Dataset-specific loader"
    participant Cache as "~/.cache/dr_agent"
    participant HF as "HuggingFace Hub"
    
    Workflow->>LoadDataset: "DatasetConfig(name='simpleqa', num_examples=100)"
    LoadDataset->>LoadDataset: "Parse config parameters"
    LoadDataset->>Loader: "load_simpleqa_data(100, shuffle=False)"
    
    Loader->>Cache: "Check for cached file"
    
    alt File not in cache
        Cache-->>Loader: "File not found"
        Loader->>HF: "Download from URL"
        HF-->>Loader: "File content"
        Loader->>Cache: "Save to cache"
    else File in cache
        Cache-->>Loader: "Return cached file"
    end
    
    Loader->>Loader: "Transform to unified format"
    Loader->>Loader: "Generate MD5 IDs"
    Loader->>Loader: "Add additional_instructions"
    Loader->>Loader: "Sample first num_examples"
    
    Loader-->>LoadDataset: "List[Dict] of examples"
    LoadDataset-->>Workflow: "List[Dict] of examples"
    
    Workflow->>Workflow: "Execute workflow on each example"
```

The workflow system calls `load_dataset()` with a `DatasetConfig` and receives a list of standardized examples ready for processing. Each example contains all necessary fields for the workflow to execute and generate responses.

**Sources:** [agent/dr_agent/dataset_utils/load_dataset.py:93-149]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/evaluation/README.md](agent/evaluation/README.md)
- [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py](agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py)
- [agent/scripts/evaluate.py](agent/scripts/evaluate.py)
- [assets/dr-tulu.png](assets/dr-tulu.png)

</details>



## Purpose and Scope

This page documents the architecture of the evaluation framework in the DR-Tulu agent library. The evaluation framework provides infrastructure for benchmarking agent workflows across multiple tasks, from short-form factual QA to long-form deep research. It handles dataset loading, workflow execution, response collection, and metric computation.

For practical instructions on running evaluations, see [Running Evaluations](#2.5.1). For detailed documentation of specific metrics and benchmarks, see [Evaluation Metrics and Benchmarks](#2.5.2). For information on dataset loading mechanisms, see [Dataset Management](#2.4).

**Sources:** [README.md:66-102](), [agent/evaluation/README.md:1-130]()

---

## System Architecture

The evaluation framework follows a three-stage pipeline: **Generation → Collection → Evaluation**. The system separates workflow execution (generation) from metric computation (evaluation), allowing responses to be generated once and evaluated multiple times with different metrics or graders.

### High-Level Flow

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["launch_chat.py<br/>(Interactive)"]
        Batch["auto_search_sft.py<br/>generate-dataset<br/>(Batch)"]
        Eval["evaluate.py<br/>(Metric Computation)"]
    end
    
    subgraph "Dataset Layer"
        LoadDS["load_dataset()<br/>DatasetConfig"]
        Cache["~/.cache/dr_agent"]
        Benchmarks["11+ Benchmarks<br/>healthbench, simpleqa<br/>research_qa, genetic_diseases<br/>2wiki, webwalker, etc."]
    end
    
    subgraph "Execution Layer"
        Workflow["BaseWorkflow<br/>auto_search_sft"]
        Map["Parallel Execution<br/>map() with semaphore"]
        Agents["SearchAgent, BrowseAgent<br/>AnswerAgent"]
    end
    
    subgraph "Server Infrastructure"
        VLLM1["VLLM :30001<br/>DR-Tulu-8B"]
        VLLM2["VLLM :30002<br/>Qwen3-8B"]
        MCP["MCP Server :8000<br/>Search/Browse Tools"]
    end
    
    subgraph "Output Layer"
        JSONL["JSONL Files<br/>eval_output/"]
        EvalOutput["EvalOutput<br/>example_id<br/>final_response<br/>full_traces"]
    end
    
    subgraph "Evaluation Layer"
        Evaluators["Task-Specific Evaluators<br/>SimpleQAEval<br/>HealthBenchEval<br/>ResearchQAEval<br/>GeneticDiseasesEval<br/>ShortFormQAEval"]
        Grader["LLM Judge<br/>ChatCompletionSampler"]
        Results["Results JSON<br/>score, metrics<br/>per_example_results"]
    end
    
    CLI --> Workflow
    Batch --> LoadDS
    LoadDS --> Cache
    Cache --> Benchmarks
    Benchmarks --> Workflow
    
    Workflow --> Map
    Map --> Agents
    Agents --> VLLM1
    Agents --> VLLM2
    Agents --> MCP
    
    Map --> EvalOutput
    EvalOutput --> JSONL
    
    JSONL --> Eval
    Eval --> Evaluators
    Evaluators --> Grader
    Grader --> Results
```

**Sources:** [agent/scripts/evaluate.py:1-340](), [agent/evaluation/README.md:1-130]()

---

## Evaluation Entry Points

The framework provides three main entry points for different use cases:

### 1. Batch Evaluation: `auto_search_sft.py generate-dataset`

The primary entry point for systematic benchmark evaluation. Processes entire datasets through the agent workflow and saves responses to JSONL files.

**Key Capabilities:**
- Loads datasets via `DatasetConfig` and `load_dataset()`
- Executes workflow in parallel with configurable concurrency
- Supports dataset caching and incremental output
- Handles multi-worker sharding for distributed evaluation

**Command Structure:**
```bash
python workflows/auto_search_sft.py \
    generate-dataset <task_name> \
    --num-examples <N|'final_run'> \
    --max-concurrent 20 \
    --use-cache \
    --config workflows/auto_search_sft.yaml \
    --config-overrides "key1=value1,key2=value2" \
    --output eval_output/<task>.jsonl
```

**Configuration Hierarchy:**
1. Base YAML configuration file (`workflows/auto_search_sft.yaml`)
2. CLI arguments override YAML settings
3. `--config-overrides` provides additional runtime overrides

**Sources:** [README.md:80-97](), [agent/evaluation/README.md:38-64]()

### 2. Metric Computation: `evaluate.py`

Post-processing script that computes evaluation metrics from generated JSONL files. Auto-detects task type and routes to appropriate evaluator.

**Task Detection Logic:**
```python
# Routes to task-specific evaluators based on task name
if task == "simpleqa":
    eval_class = SimpleQAEval(grader_model=grader_sampler)
elif task == "browsecomp":
    eval_class = BrowseCompEval(grader_model=grader_sampler)
elif task == "healthbench":
    eval_class = HealthBenchEval(grader_model=grader_sampler)
elif task == "researchqa":
    evaluate_researchqa(file_path, save_path, grader_model)
elif task == "genetic_diseases_qa":
    evaluate_genetic_disease_qa(file_path, save_path, run_mode, grader_model)
elif task in ["2wiki", "webwalker", "dsqa"]:
    eval_class = ShortFormQAEval(task=task, grader_model=grader_sampler)
```

**Command Structure:**
```bash
python scripts/evaluate.py <task_name> <path/to/results.jsonl> \
    --grader-model gpt-4.1-2025-04-14 \
    --run_mode auto_reason_search
```

**Sources:** [agent/scripts/evaluate.py:194-266](), [agent/scripts/evaluate.py:268-339]()

### 3. Interactive Demo: `launch_chat.py`

Real-time evaluation interface for interactive research questions. Auto-launches required services (VLLM, MCP) and provides a chat interface.

**Key Features:**
- Automatic service health checking and launching
- Real-time workflow execution with streaming output
- Manual evaluation mode for qualitative testing

**Sources:** [README.md:37-62]()

---

## Data Flow and Processing Pipeline

### Dataset to Response Pipeline

```mermaid
graph LR
    subgraph "Dataset Loading"
        Config["DatasetConfig<br/>name: 'simpleqa'<br/>num_examples: 100<br/>subset: 'test'"]
        Loader["load_dataset()"]
        Examples["List[Dict]<br/>problem, id<br/>original_data"]
    end
    
    subgraph "Workflow Execution"
        WorkflowInit["auto_search_sft.py<br/>_call_single_example()"]
        SearchA["SearchAgent<br/>generate queries<br/>call tools"]
        BrowseA["BrowseAgent<br/>fetch pages<br/>summarize content"]
        AnswerA["AnswerAgent<br/>synthesize response<br/>add citations"]
    end
    
    subgraph "Output Collection"
        Trace["full_traces<br/>generated_text<br/>tool_calls<br/>timestamps"]
        Response["final_response<br/>with citations<br/>bibliography"]
        Output["EvalOutput<br/>example_id<br/>final_response<br/>full_traces<br/>original_data"]
    end
    
    Config --> Loader
    Loader --> Examples
    Examples --> WorkflowInit
    
    WorkflowInit --> SearchA
    SearchA --> BrowseA
    BrowseA --> AnswerA
    
    SearchA --> Trace
    BrowseA --> Trace
    AnswerA --> Response
    
    Trace --> Output
    Response --> Output
    Examples --> Output
    
    Output --> JSONL["eval_output/<task>.jsonl<br/>One JSON object per line"]
```

**Sources:** [agent/scripts/evaluate.py:52-68]()

### Example Record Flow

The framework maintains a consistent data structure throughout the pipeline:

**Input Example (from dataset):**
```python
{
    "id": "example_001",
    "problem": "What is the capital of France?",
    "metadata": {...}
}
```

**During Execution (internal):**
```python
{
    "example_id": "example_001",
    "problem": "What is the capital of France?",
    "original_data": {...},  # Original dataset record
    "workflow_state": {...}  # Intermediate state
}
```

**Output Record (JSONL):**
```python
{
    "example_id": "example_001",
    "problem": "What is the capital of France?",
    "final_response": "Paris is the capital of France...",
    "original_data": {...},
    "full_traces": {
        "generated_text": "...",
        "tool_calls": [...],
        "timestamps": {...}
    }
}
```

**Evaluation Format (converted by evaluate.py):**
```python
{
    "id": "example_001",
    "row": {...},  # original_data
    "response_text": "Paris is the capital...",
    "actual_queried_prompt_messages": [
        {"role": "user", "content": "What is the capital of France?"}
    ],
    "full_traces": {...}  # Optional for citation evaluation
}
```

**Sources:** [agent/scripts/evaluate.py:52-68]()

---

## Output Format Specification

### JSONL Output Structure

All workflow executions write results to JSONL (JSON Lines) format, with one complete record per line. This format enables:
- Incremental writing (results saved as generated)
- Easy resumption (skip already-completed examples)
- Stream processing (evaluate while generating)

**Standard Output Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `example_id` | string | Unique identifier for the example |
| `problem` | string | Original question/prompt from dataset |
| `final_response` | string | Generated answer with citations |
| `original_data` | dict | Complete original dataset record |
| `full_traces` | dict | Complete execution trace including tool calls |

**Sources:** [agent/scripts/evaluate.py:52-68]()

### Full Traces Structure

The `full_traces` field captures complete execution details for debugging and citation evaluation:

```python
{
    "generated_text": "Step 1: <search>...</search>\n<snippet id='s1'>...</snippet>\n...",
    "tool_calls": [
        {
            "tool_name": "search",
            "arguments": {"query": "..."},
            "result": "...",
            "timestamp": "..."
        }
    ],
    "cited_snippets": {
        "s1": {
            "original_source": "Full text of snippet s1...",
            "cited_spans": "Parts of response that cite s1..."
        }
    }
}
```

For citation-based evaluation (RACE, FACT), the framework extracts cited snippets from the trace:

```python
# Extract citations from full_traces
def get_citation_map(gen_data: dict, run_mode: str) -> dict[str, str]:
    full_trace = gen_data["full_traces"]["generated_text"]
    # Parse <snippet id=...>...</snippet> tags
    search_pattern = re.compile(r'<snippet\s+id=([a-zA-Z0-9\-]+)>(.*?)</snippet>')
    snippet_map = {match[0]: match[1].strip() for match in search_pattern.findall(full_trace)}
    
    # Parse <cite id="...">...</cite> tags from response
    response_text = gen_data["response_text"]
    citation_map = {}
    pattern = r'<cite\s+id="([^"]+)">(.*?)</cite>'
    for match in re.finditer(pattern, response_text):
        cite_id = match.group(1)
        span = match.group(2)
        citation_map[cite_id] = {
            "original_source": snippet_map.get(cite_id, ""),
            "cited_spans": span
        }
    return citation_map
```

**Sources:** [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:123-156]()

---

## Evaluation Results Format

After running `evaluate.py`, results are saved as JSON files with aggregated metrics:

```python
{
    "task": "healthbench",
    "run_mode": "evaluation",
    "score": 0.875,  # Overall aggregate score
    "metrics": {
        "race_score": 0.82,
        "fact_score": 0.91,
        "coverage": 0.88
    },
    "metadata": {
        "grader_model": "gpt-4.1-2025-04-14",
        "num_examples": 100
    },
    "num_examples": 100,
    "per_example_results": [
        {
            "id": "example_001",
            "score": 0.9,
            "metrics": {...},
            "pred_answer": "..."
        },
        ...
    ]
}
```

**Key Fields:**

| Field | Description |
|-------|-------------|
| `task` | Benchmark name (e.g., "simpleqa", "healthbench") |
| `run_mode` | Workflow mode used for generation |
| `score` | Aggregate score across all examples |
| `metrics` | Task-specific metric breakdown |
| `per_example_results` | List of `SingleEvalResult` objects |

**Sources:** [agent/scripts/evaluate.py:170-192]()

---

## Task-Specific Evaluators

The framework uses specialized evaluator classes for different benchmark types. Each evaluator implements the `Eval` interface with `generate()` and `evaluate()` methods:

### Evaluator Class Hierarchy

```mermaid
graph TB
    subgraph "Base Interface"
        Eval["Eval (Protocol)<br/>generate()<br/>evaluate()<br/>__call__()"]
    end
    
    subgraph "Long-Form Evaluators"
        Health["HealthBenchEval<br/>Physician-level rubrics<br/>LLM judge"]
        Research["ResearchQAEval<br/>Coverage metric<br/>Point-based scoring"]
        Genetic["GeneticDiseasesEval<br/>Rubric items<br/>Citation validation"]
        SQA["SQA-CS-V2<br/>RACE + FACT metrics<br/>Structured citations"]
    end
    
    subgraph "Short-Form Evaluators"
        Simple["SimpleQAEval<br/>Graded correctness<br/>LLM judge"]
        ShortForm["ShortFormQAEval<br/>F1 / Exact Match<br/>Multiple datasets"]
        Browse["BrowseCompEval<br/>Web content tasks<br/>Accuracy metrics"]
    end
    
    Eval --> Health
    Eval --> Research
    Eval --> Genetic
    Eval --> SQA
    Eval --> Simple
    Eval --> ShortForm
    Eval --> Browse
```

**Sources:** [agent/scripts/evaluate.py:225-244]()

### Evaluator Workflow Pattern

All evaluators follow a standard pattern:

1. **Load Generation Data**: Read JSONL file produced by workflow
2. **Convert Format**: Transform to evaluator-specific format
3. **Compute Metrics**: Apply task-specific evaluation logic
4. **Aggregate Results**: Combine per-example scores
5. **Save Results**: Write JSON output with metrics

**Example: Generic Evaluation Flow**

```python
def run_evaluation(file_path, save_path, task, grader_model="gpt-4.1-2025-04-14"):
    # 1. Load generation data
    original_examples = load_jsonl(file_path)
    
    # 2. Convert format
    converted_examples = convert_to_evaluate_format(original_examples)
    
    # 3. Setup grader
    grader_sampler = ChatCompletionSampler(
        model=grader_model,
        system_message=OPENAI_SYSTEM_MESSAGE_API,
        max_tokens=1000,
        temperature=0,
    )
    
    # 4. Select evaluator
    if task == "simpleqa":
        eval_class = SimpleQAEval(grader_model=grader_sampler)
    elif task == "healthbench":
        eval_class = HealthBenchEval(grader_model=grader_sampler)
    # ... more cases
    
    # 5. Run evaluation
    eval_results = eval_class.evaluate(converted_examples)
    final_result = common.aggregate_results(eval_results)
    
    # 6. Save results
    save_evaluation_results(save_path, task, "evaluation", final_result, converted_examples)
```

**Sources:** [agent/scripts/evaluate.py:194-266]()

---

## Special Case Evaluators

### ResearchQA Coverage Metric

ResearchQA uses a specialized `compute_coverage()` function instead of the standard evaluator pattern:

```python
def evaluate_researchqa(file_path, save_path, grader_model="gpt-4.1-mini-2025-04-14"):
    # Load and build response map
    original_examples = load_jsonl(file_path)
    response_map = {
        ele["original_data"]["orig_id"]: {"answer": ele["final_response"]}
        for ele in original_examples
    }
    
    # Compute coverage using external function
    results, coverages = compute_coverage(
        data_path="evaluation/research_qa_eval/data/test.json",
        response_map=response_map,
        output_path=None,
        batch_size=10,
        model=grader_model,
    )
    
    # Coverage is average across all examples
    score = sum(coverages) / len(coverages)
```

**Sources:** [agent/scripts/evaluate.py:71-122]()

### Genetic Diseases Citation Validation

The `GeneticDiseasesEval` class implements sophisticated citation checking:

1. **Extract Citation Map**: Parse cited snippets from full traces
2. **Grade Rubric Items**: Binary pass/fail for each criterion
3. **Validate Citations**: Check if cited spans are supported by sources
4. **Compute Consistency**: Percentage of supported claims

**Citation Grading Flow:**
```python
def grade_rubric_item(rubric_item: RubricItem) -> dict:
    if rubric_item["name"] == "consistency":
        # Special handling for citation consistency
        claims_supported = 0
        total_claims = 0
        for snippet_id, payload in citation_map.items():
            content = payload["original_source"]
            cite_spans = payload["cited_spans"]
            
            # Ask LLM judge to validate each claim
            grader_prompt = CITATION_GRADER_TEMPLATE.replace(
                "<<content>>", content
            ).replace("<<claims>>", cite_spans)
            
            grading_response = grader_model(grader_prompt)
            claims = grading_response_dict["claims"]
            claims_supported += sum(1 for c in claims if c["is_supported"])
            total_claims += len(claims)
        
        # Consistency = percentage of supported claims
        return {
            "claims_supported": claims_supported,
            "total_claims": total_claims,
            "explanation": "..."
        }
```

**Sources:** [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:293-471]()

---

## Integration with Workflows

The evaluation framework integrates deeply with the workflow system. Workflows implement the generation phase, while evaluators implement the metric computation phase.

### Workflow-Evaluator Interface

```mermaid
graph LR
    subgraph "Workflow Layer"
        Base["BaseWorkflow<br/>_call_single_example()"]
        AutoSearch["auto_search_sft<br/>SearchAgent<br/>BrowseAgent<br/>AnswerAgent"]
    end
    
    subgraph "Serialization"
        EvalOut["EvalOutput dataclass<br/>example_id<br/>final_response<br/>full_traces<br/>original_data"]
        JSONL["JSONL File<br/>One record per line"]
    end
    
    subgraph "Evaluation Layer"
        Load["load_jsonl()"]
        Convert["convert_to_evaluate_format()"]
        Evaluator["Task-Specific Evaluator"]
    end
    
    Base --> AutoSearch
    AutoSearch --> EvalOut
    EvalOut --> JSONL
    JSONL --> Load
    Load --> Convert
    Convert --> Evaluator
```

**Key Separation:**
- Workflows handle **generation** (LLM calls, tool use, response formatting)
- Evaluators handle **scoring** (LLM judges, metric computation, result aggregation)
- JSONL format decouples the two phases (generate once, evaluate many times)

**Sources:** [agent/scripts/evaluate.py:43-68]()

---

## Multi-Worker Support

The evaluation framework supports distributed evaluation through dataset sharding and result merging:

**Dataset Sharding:**
```python
def _shard_dataset_for_worker(
    dataset: list[dict],
    worker_id: int,
    num_workers: int
) -> list[dict]:
    """Distribute examples across workers"""
    return dataset[worker_id::num_workers]
```

**Result Merging:**
```python
def _try_merge_worker_results(
    output_path: str,
    num_workers: int
) -> bool:
    """Combine JSONL files from multiple workers"""
    worker_files = [
        f"{output_path}.worker_{i}"
        for i in range(num_workers)
    ]
    # Merge and deduplicate by example_id
    all_results = []
    for worker_file in worker_files:
        all_results.extend(load_jsonl(worker_file))
    # Write merged results
    with open(output_path, 'w') as f:
        for result in all_results:
            f.write(json.dumps(result) + '\n')
```

This enables parallel evaluation across multiple GPUs or machines, with each worker processing a disjoint subset of examples.

**Sources:** Based on system architecture patterns from high-level diagrams

---

## Summary

The evaluation framework provides a flexible, multi-stage pipeline for benchmarking DR-Tulu across diverse tasks:

**Key Design Principles:**
1. **Separation of Concerns**: Generation (workflows) vs. Evaluation (metrics)
2. **Format Standardization**: JSONL for all intermediate outputs
3. **Extensibility**: Task-specific evaluators implement common interface
4. **Scalability**: Multi-worker support with automatic sharding/merging
5. **Reproducibility**: Complete traces enable debugging and citation validation

**Typical Usage Flow:**
```bash
# 1. Generate responses
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --output eval_output/simpleqa.jsonl

# 2. Compute metrics
python scripts/evaluate.py simpleqa eval_output/simpleqa.jsonl

# 3. Analyze results
cat eval_output/simpleqa_eval_results.json
```

For detailed instructions on running evaluations, see [Running Evaluations](#2.5.1). For documentation of specific metrics, see [Evaluation Metrics and Benchmarks](#2.5.2).

**Sources:** [README.md:66-102](), [agent/evaluation/README.md:1-130](), [agent/scripts/evaluate.py:1-340]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py](agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py)
- [agent/scripts/auto_search-debug-oai.sh](agent/scripts/auto_search-debug-oai.sh)
- [agent/scripts/auto_search-oai.sh](agent/scripts/auto_search-oai.sh)
- [agent/scripts/evaluate.py](agent/scripts/evaluate.py)

</details>



This page provides a practical guide to running evaluations on generated model outputs using the DR-Tulu evaluation framework. It covers how to use the `evaluate.py` script to compute metrics on JSONL result files, understand the input/output formats, and run batch evaluations across multiple benchmarks.

For information about specific evaluation metrics and benchmark-specific evaluation procedures, see [Evaluation Metrics and Benchmarks](#2.5.2). For guidance on generating the JSONL files that serve as input to evaluation, see [Workflows and Agents](#2.2).

---

## Evaluation Flow Overview

The evaluation system follows a two-phase architecture: **generation** (producing model responses) and **evaluation** (computing metrics on those responses). This separation allows for offline evaluation, result caching, and iterative metric development without re-running expensive model inference.

**Evaluation Pipeline Architecture**

```mermaid
graph TB
    subgraph Generation["Generation Phase"]
        Workflow["auto_search_sft.py<br/>generate-dataset"]
        VLLM["VLLM Servers"]
        MCP["MCP Server"]
        Workflow --> VLLM
        Workflow --> MCP
    end
    
    subgraph Output["JSONL Output"]
        JSONL["eval_output/*.jsonl<br/>example_id, final_response,<br/>full_traces, original_data"]
    end
    
    subgraph Evaluation["Evaluation Phase"]
        EvalScript["evaluate.py"]
        TaskDetect["Task Type Detection"]
        EvalClass["Task-Specific Evaluator<br/>SimpleQAEval, HealthBenchEval,<br/>GeneticDiseasesEval, etc."]
        GraderLLM["Grader LLM<br/>gpt-4o-mini, gpt-4.1-2025-04-14"]
    end
    
    subgraph Results["Evaluation Results"]
        ResultsJSON["*_eval_results.json<br/>score, metrics, per_example_results"]
    end
    
    Workflow --> JSONL
    JSONL --> EvalScript
    EvalScript --> TaskDetect
    TaskDetect --> EvalClass
    EvalClass --> GraderLLM
    GraderLLM --> EvalClass
    EvalClass --> ResultsJSON
```

**Sources:** [agent/scripts/evaluate.py:1-340](), [agent/scripts/auto_search-debug-oai.sh:1-29]()

---

## Using evaluate.py

The primary entry point for evaluation is the `evaluate.py` script, which auto-detects the task type and applies the appropriate evaluation metrics.

### Basic Usage

```bash
python scripts/evaluate.py <task> <path/to/results.jsonl> [options]
```

### Command-Line Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `task` | Yes | Task type identifier (e.g., `simpleqa`, `healthbench`, `genetic_diseases_qa`) |
| `file_path` | Yes | Path to the JSONL file containing generated responses |
| `--save_path` | No | Custom path for evaluation results (default: same directory as input with `_eval_results.json` suffix) |
| `--task_type` | No | Explicitly specify task type (usually auto-detected) |
| `--grader-model` | No | LLM model for grading (default: `gpt-4.1-2025-04-14`) |
| `--run_mode` | No | Generation mode used (required for `genetic_diseases_qa`) |
| `--debug` | No | Run on subset of examples for testing |

### Examples

**Short-form QA evaluation:**
```bash
python scripts/evaluate.py simpleqa \
    eval_output/baselines-20250828/sft_search_generate/simpleqa-ablation.jsonl
```

**Long-form QA with custom grader:**
```bash
python scripts/evaluate.py healthbench \
    eval_output/baselines-20250828/sft_search_generate/healthbench-ablation.jsonl \
    --grader-model gpt-4o-mini
```

**Citation-aware evaluation:**
```bash
python scripts/evaluate.py genetic_diseases_qa \
    eval_output/genetic_diseases_qa.jsonl \
    --run_mode auto_reason_search
```

**Sources:** [agent/scripts/evaluate.py:6-13](), [agent/scripts/evaluate.py:268-336]()

---

## JSONL Input Format

The evaluation script expects JSONL (JSON Lines) files where each line represents one evaluation example. The format is standardized via the `EvalOutput` structure produced by workflow generation.

### Required Fields

```python
{
    "example_id": str,           # Unique identifier for the example
    "final_response": str,        # Model's generated answer
    "original_data": dict,        # Original dataset row with ground truth
    "problem": str,               # The original question/prompt
    "full_traces": dict          # Optional: complete execution traces
}
```

### Example JSONL Entry

```json
{
    "example_id": "simpleqa_001",
    "final_response": "The capital of France is Paris.",
    "original_data": {
        "question": "What is the capital of France?",
        "answer": "Paris"
    },
    "problem": "What is the capital of France?",
    "full_traces": {
        "generated_text": "<search>capital of France</search>...",
        "tool_calls": [...]
    }
}
```

### Format Conversion

The `evaluate.py` script internally converts JSONL entries to the evaluator-expected format using `convert_to_evaluate_format`:

```mermaid
graph LR
    Input["JSONL Entry<br/>example_id, final_response,<br/>original_data, problem"]
    Convert["convert_to_evaluate_format()"]
    Output["Evaluator Format<br/>id, row, response_text,<br/>actual_queried_prompt_messages"]
    
    Input --> Convert
    Convert --> Output
```

**Sources:** [agent/scripts/evaluate.py:52-68](), [agent/scripts/evaluate.py:86-92]()

---

## Supported Task Types and Evaluators

The evaluation system supports multiple task types, each with a specialized evaluator class. The task type determines which evaluator is instantiated and which metrics are computed.

### Task Type Mapping

| Task Type | Evaluator Class | Metrics | Grader Model |
|-----------|----------------|---------|--------------|
| `simpleqa` | `SimpleQAEval` | Accuracy (LLM judge) | gpt-4o-mini |
| `browsecomp` | `BrowseCompEval` | Coverage, accuracy | gpt-4o-mini |
| `healthbench` | `HealthBenchEval` | Clinical accuracy | gpt-4o-mini |
| `genetic_diseases_qa` | `GeneticDiseasesEval` | Rubric-based, citation quality | gpt-4.1-2025-04-14 |
| `researchqa` | `compute_coverage` | Coverage metric | gpt-4.1-mini-2025-04-14 |
| `2wiki`, `webwalker`, `dsqa` | `ShortFormQAEval` | F1, Exact Match | gpt-4o-mini |

### Task Detection and Routing

**Evaluation Task Router**

```mermaid
graph TB
    Entry["evaluate.py main()"]
    TaskArg["task argument"]
    
    Entry --> TaskArg
    
    TaskArg -->|"simpleqa"| SimpleQA["SimpleQAEval"]
    TaskArg -->|"browsecomp"| Browse["BrowseCompEval"]
    TaskArg -->|"healthbench"| Health["HealthBenchEval"]
    TaskArg -->|"genetic_diseases_qa"| Genetic["GeneticDiseasesEval"]
    TaskArg -->|"researchqa"| Research["evaluate_researchqa()"]
    TaskArg -->|"2wiki, webwalker, dsqa"| ShortForm["ShortFormQAEval"]
    
    SimpleQA --> Grader["ChatCompletionSampler<br/>grader_model"]
    Browse --> Grader
    Health --> Grader
    Genetic --> Grader
    Research --> Grader
    ShortForm --> Grader
    
    Grader --> Results["aggregate_results()"]
```

**Sources:** [agent/scripts/evaluate.py:194-265](), [agent/scripts/evaluate.py:311-335]()

---

## Evaluation Output Format

After evaluation completes, results are saved to a JSON file containing aggregated metrics and per-example scores.

### Output File Structure

```json
{
    "task": "simpleqa",
    "run_mode": "evaluation",
    "score": 0.85,
    "metrics": {
        "accuracy": 0.85,
        "f1": 0.87,
        "coverage": 0.82
    },
    "metadata": {
        "grader_model": "gpt-4o-mini",
        "num_grading_failures": 0
    },
    "num_examples": 100,
    "per_example_results": [
        {
            "id": "example_001",
            "score": 1.0,
            "metrics": {...},
            "pred_answer": "..."
        }
    ]
}
```

### Output File Location

By default, evaluation results are saved in the same directory as the input JSONL file with the suffix `_eval_results.json`:

```
eval_output/baselines-20250828/sft_search_generate/
├── simpleqa-ablation.jsonl              # Input
└── simpleqa-ablation_eval_results.json  # Output (auto-generated)
```

Use `--save_path` to override this behavior:

```bash
python scripts/evaluate.py simpleqa input.jsonl \
    --save_path custom_results/my_eval.json
```

**Sources:** [agent/scripts/evaluate.py:170-191](), [agent/scripts/evaluate.py:244-263]()

---

## Batch Evaluation Scripts

For evaluating multiple benchmarks systematically, the repository includes shell scripts that orchestrate generation and evaluation in sequence.

### auto_search.sh Structure

The `auto_search.sh` family of scripts follow this pattern:

```bash
# 1. Configure environment
DATEUID=20250902
MAX_CONCURRENT=10
SAVE_FOLDER=eval_output/baselines-$DATEUID-gpt4.1
MODEL=auto_search_sft

# 2. Define benchmark list
TASKS="deep_research_bench healthbench sqav2 genetic_diseases_qa"

# 3. Loop over benchmarks
for task in $TASKS; do
    # Generate responses
    python workflows/$MODEL.py generate-dataset $task \
        --num-examples ablation \
        --max-concurrent $MAX_CONCURRENT \
        --config workflows/$MODEL-oai.yaml \
        --output $SAVE_FOLDER/$MODEL/$task-ablation.jsonl
    
    # Evaluate responses
    python scripts/evaluate.py $task \
        $SAVE_FOLDER/$MODEL/$task-ablation.jsonl
done
```

### Batch Evaluation Pipeline

**Multi-Benchmark Evaluation Flow**

```mermaid
sequenceDiagram
    participant Script as auto_search.sh
    participant Gen as auto_search_sft.py<br/>generate-dataset
    participant JSONL as *.jsonl output
    participant Eval as evaluate.py
    participant Results as *_eval_results.json
    
    loop For each task in TASKS
        Script->>Gen: Run generation for task
        Gen->>JSONL: Write results
        Script->>Eval: Run evaluation on JSONL
        Eval->>Results: Write metrics
        Script->>Script: Continue to next task
    end
```

### Key Configuration Options

| Option | Purpose | Example Value |
|--------|---------|---------------|
| `DATEUID` | Version/timestamp for organizing runs | `20250902` |
| `MAX_CONCURRENT` | Parallel inference requests | `10` |
| `SAVE_FOLDER` | Output directory | `eval_output/baselines-$DATEUID` |
| `MODEL` | Workflow name | `auto_search_sft` |
| `TASKS` | Space-separated benchmark list | `"simpleqa healthbench"` |
| `--config` | YAML configuration file | `workflows/auto_search_sft-oai.yaml` |
| `--config-overrides` | Runtime parameter overrides | `"use_browse_agent=true,search_agent_max_tool_calls=10"` |

**Sources:** [agent/scripts/auto_search-debug-oai.sh:1-29](), [agent/scripts/auto_search-oai.sh:1-30]()

---

## Task-Specific Evaluation: ResearchQA

The `researchqa` task requires special handling because it uses a coverage-based metric and downloads external test data.

### ResearchQA Evaluation Flow

```mermaid
graph TB
    Entry["evaluate_researchqa()"]
    Load["load_jsonl()<br/>Load generated responses"]
    Map["Build response_map<br/>orig_id -> answer"]
    Download["download_researchqa_dataset()<br/>Fetch test.json"]
    Coverage["compute_coverage()<br/>Compare against ground truth"]
    Save["Save results with<br/>coverage metric"]
    
    Entry --> Load
    Load --> Map
    Map --> Download
    Download --> Coverage
    Coverage --> Save
```

### Usage

```bash
python scripts/evaluate.py researchqa \
    eval_output/researchqa-results.jsonl
```

The evaluator:
1. Extracts the `orig_id` field from `original_data` to map responses
2. Downloads the official ResearchQA test set to `evaluation/research_qa_eval/data/test.json`
3. Computes coverage by checking how many ground truth facts are mentioned in the response
4. Uses `gpt-4.1-mini-2025-04-14` as the coverage grader (hardcoded)

**Sources:** [agent/scripts/evaluate.py:71-121](), [agent/scripts/evaluate.py:311-316]()

---

## Task-Specific Evaluation: Genetic Diseases QA

The `genetic_diseases_qa` task evaluates responses using rubric-based grading and citation verification. It requires the `--run_mode` argument to correctly parse citations.

### Run Mode Parameter

The `run_mode` parameter tells the evaluator how to extract and validate citations from the response:

| Run Mode | Citation Format | Source |
|----------|----------------|--------|
| `auto_search_sft` | `<cite id="...">...</cite>` with `<snippet id="...">` traces | DR-Tulu workflows |
| `auto_reason_search` | Same as `auto_search_sft` | DR-Tulu workflows |
| `oai_search` | OpenAI-style citation format | OpenAI models |
| `gemini_search` | Gemini-style citation format | Gemini models |
| `asta` | ASTA citation format | ASTA baseline |

### Citation Extraction and Validation

**Citation Processing Pipeline**

```mermaid
graph TB
    GenData["Generated Response<br/>with citations"]
    GetMap["get_citation_map()<br/>Extract citation->source mapping"]
    FullTrace["full_traces.generated_text<br/>Contains tool outputs"]
    
    subgraph Parsing["Citation Parsing"]
        SearchSnippet["Parse <snippet> tags<br/>from tool outputs"]
        WebPage["Parse <webpage> tags<br/>from tool outputs"]
        ResponseCite["Parse <cite> tags<br/>from response"]
    end
    
    Grader["CITATION_GRADER_TEMPLATE<br/>Grade each claim"]
    Metrics["Citation Metrics<br/>claims_supported, total_claims"]
    
    GenData --> GetMap
    GetMap --> FullTrace
    FullTrace --> SearchSnippet
    FullTrace --> WebPage
    GenData --> ResponseCite
    
    SearchSnippet --> Grader
    WebPage --> Grader
    ResponseCite --> Grader
    
    Grader --> Metrics
```

### Usage Example

```bash
python scripts/evaluate.py genetic_diseases_qa \
    eval_output/genetic_qa_results.jsonl \
    --run_mode auto_reason_search \
    --grader-model gpt-4.1-2025-04-14
```

The evaluator:
1. Loads rubric criteria from the dataset (correctness, consistency, synthesis, evidence quality)
2. Extracts citations using `get_citation_map()` based on `run_mode`
3. Grades each rubric item using the grader LLM
4. Validates cited claims against source snippets
5. Computes overall score and per-rubric scores

**Sources:** [agent/scripts/evaluate.py:123-168](), [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:123-156](), [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:293-331]()

---

## Advanced: Adding Traces to Evaluation

For debugging and analysis, you can include full execution traces in the evaluation output by enabling the `add_traces` parameter in `convert_to_evaluate_format()`.

### Trace Information Structure

When traces are included, each evaluation example contains:

```python
{
    "id": "example_001",
    "row": {...},
    "response_text": "...",
    "full_traces": {
        "generated_text": "Complete model output with tool calls",
        "tool_calls": [...],
        "cited_snippets": {...}
    }
}
```

This is particularly useful for citation-aware evaluation where you need to trace which sources were actually retrieved and cited.

**Sources:** [agent/scripts/evaluate.py:52-68](), [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:133-134]()

---

## Common Workflow: End-to-End Evaluation

A typical evaluation workflow combines generation and evaluation in sequence:

```bash
# Step 1: Generate responses for a benchmark
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 100 \
    --max-concurrent 10 \
    --config workflows/auto_search_sft.yaml \
    --output eval_output/simpleqa_run1.jsonl

# Step 2: Evaluate the generated responses
python scripts/evaluate.py simpleqa eval_output/simpleqa_run1.jsonl

# Step 3: View results
cat eval_output/simpleqa_run1_eval_results.json
```

This produces two files:
- `simpleqa_run1.jsonl`: Raw model responses (can be re-evaluated)
- `simpleqa_run1_eval_results.json`: Evaluation metrics and scores

**Sources:** [agent/scripts/auto_search-debug-oai.sh:16-28]()

---

# Page: Evaluation Metrics and Benchmarks

# Evaluation Metrics and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/evaluation/deep_research_bench_eval/README.md](agent/evaluation/deep_research_bench_eval/README.md)
- [agent/evaluation/deep_research_bench_eval/drb_formatter.py](agent/evaluation/deep_research_bench_eval/drb_formatter.py)
- [agent/evaluation/deep_research_bench_eval/run_benchmark_scraped.sh](agent/evaluation/deep_research_bench_eval/run_benchmark_scraped.sh)
- [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py](agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py)
- [agent/evaluation/short_form_qa_eval/short_form_eval.py](agent/evaluation/short_form_qa_eval/short_form_eval.py)
- [agent/evaluation/sqa_eval/convert_to_asta_format.py](agent/evaluation/sqa_eval/convert_to_asta_format.py)
- [agent/evaluation/sqa_eval/test.jsonl](agent/evaluation/sqa_eval/test.jsonl)
- [agent/evaluation/sqa_eval/test_asta_format.jsonl](agent/evaluation/sqa_eval/test_asta_format.jsonl)
- [agent/scripts/evaluate.py](agent/scripts/evaluate.py)

</details>



## Purpose and Scope

This page documents the evaluation metrics and benchmarks used to assess DR-Tulu's deep research capabilities. It provides detailed specifications for each metric type (citation quality, accuracy, coverage, rubric-based) and describes how different benchmarks are evaluated. For practical instructions on running evaluations, see [Running Evaluations](#2.5.1). For the overall evaluation system architecture, see [Evaluation Framework](#2.5).

The evaluation system supports two broad categories:
- **Long-form benchmarks**: Require detailed research reports with citations (DRB, ResearchQA, HealthBench, SQA-CS-V2, Genetic Diseases QA)
- **Short-form benchmarks**: Require concise factual answers (SimpleQA, 2wiki, webwalker, DSQA)

---

## Metric Categories Overview

The evaluation framework employs four primary metric categories, each tailored to specific aspects of research quality:

```mermaid
graph TB
    subgraph "Evaluation Metrics"
        Citation["Citation Quality<br/>RACE, FACT"]
        Accuracy["Accuracy<br/>F1, Exact Match, LLM Judge"]
        Coverage["Coverage<br/>Information Completeness"]
        Rubric["Rubric-Based<br/>Custom Criteria"]
    end
    
    subgraph "Long-Form Benchmarks"
        DRB["Deep Research Bench"]
        ResearchQA["ResearchQA"]
        HealthBench["HealthBench"]
        GeneticQA["Genetic Diseases QA"]
        SQACSV2["SQA-CS-V2"]
    end
    
    subgraph "Short-Form Benchmarks"
        SimpleQA["SimpleQA"]
        TwoWiki["2wiki"]
        WebWalker["webwalker"]
        DSQA["DSQA"]
    end
    
    Citation --> DRB
    Citation --> GeneticQA
    Coverage --> ResearchQA
    Rubric --> HealthBench
    Rubric --> SQACSV2
    Rubric --> GeneticQA
    
    Accuracy --> SimpleQA
    Accuracy --> TwoWiki
    Accuracy --> WebWalker
    Accuracy --> DSQA
```

**Metric to Benchmark Mapping**

| Metric Category | Primary Benchmarks | Key Characteristics |
|-----------------|-------------------|---------------------|
| Citation Quality (RACE, FACT) | DRB, Genetic Diseases QA | Validates source attribution and claim support |
| Coverage | ResearchQA | Measures information completeness against reference facts |
| Rubric-Based | HealthBench, SQA-CS-V2, Genetic Diseases QA | LLM judges score against predefined criteria |
| Accuracy (F1, Exact Match) | SimpleQA, 2wiki, webwalker, DSQA | Token-level matching for factual correctness |

Sources: [agent/scripts/evaluate.py:1-340](), [agent/evaluation/deep_research_bench_eval/README.md:1-86]()

---

## Citation Quality Metrics

### RACE (Reference-based and Adaptive Criteria-driven Evaluation)

RACE evaluates the quality of generated research articles using an LLM judge with adaptive criteria. It focuses on content quality, structure, and research methodology rather than citation accuracy.

**Evaluation Process:**
1. Article is submitted to the Deep Research Bench evaluation framework
2. LLM judge (typically Gemini) scores the article across multiple dimensions
3. Scores are aggregated into an overall RACE metric

**Key Configuration:**
- External evaluation through [Deep Research Bench repository](https://github.com/Ayanami0730/deep_research_bench)
- Requires Gemini API key for LLM evaluation
- Model: `gemini-2.5-flash-preview-09-2025` (updated from deprecated version)

**Implementation Note:** RACE evaluation requires format conversion via `drb_formatter.py` before submission to the external repository.

Sources: [agent/evaluation/deep_research_bench_eval/README.md:1-86](), [agent/evaluation/deep_research_bench_eval/run_benchmark_scraped.sh:1-91]()

### FACT (Factual Abundance and Citation Trustworthiness)

FACT measures citation accuracy by validating whether claims in the generated text are supported by their cited sources.

**Evaluation Pipeline:**

```mermaid
graph LR
    Response["Generated Response<br/>with Citations"]
    Extract["Extract Citations<br/>drb_formatter.py"]
    Parse["Parse Claim-Source Pairs"]
    Validate["Validate Each Claim<br/>validate.py"]
    Aggregate["Compute FACT Score<br/>stat.py"]
    
    Response --> Extract
    Extract --> Parse
    Parse --> Validate
    Validate --> Aggregate
```

**FACT Components:**
1. **Citation Extraction**: Parses `<cite id="...">...</cite>` tags and matches them to source content
2. **Claim-Source Mapping**: Associates each cited span with the corresponding snippet/webpage content
3. **Validation**: LLM judge determines if source content supports the claim
4. **Aggregation**: Computes percentage of supported claims

**Key Implementation Details:**
- Citation format: `<cite id="snippet_id">claim text</cite>`
- Source content extracted from `<snippet>` or `<webpage>` tags in full traces
- Validation handled by external DRB repository tools
- Output: `results/fact/<task_name>/fact_result.txt`

Sources: [agent/evaluation/deep_research_bench_eval/README.md:1-86](), [agent/evaluation/deep_research_bench_eval/drb_formatter.py:1-301]()

---

## Accuracy Metrics

### F1 Score

F1 score measures token-level overlap between predicted and ground-truth answers, balancing precision and recall.

**Computation:**
```python
def f1_score(prediction, ground_truth):
    # Normalize both texts (lowercase, remove punctuation/articles)
    prediction_tokens = normalize_answer(prediction).split()
    ground_truth_tokens = normalize_answer(ground_truth).split()
    
    # Count common tokens
    common = Counter(prediction_tokens) & Counter(ground_truth_tokens)
    num_same = sum(common.values())
    
    # Calculate F1
    precision = num_same / len(prediction_tokens)
    recall = num_same / len(ground_truth_tokens)
    f1 = (2 * precision * recall) / (precision + recall)
    return f1
```

**Usage:** Primary metric for short-form QA tasks (2wiki, webwalker, DSQA) and optional for other tasks.

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:145-182]()

### Exact Match

Exact match determines if the normalized prediction exactly matches any of the ground-truth answers.

**Normalization Process:**
1. Convert to lowercase
2. Remove punctuation
3. Remove articles (a, an, the)
4. Collapse whitespace

**Implementation:**
```python
def is_exact_match(prediction: str, golds: Iterable[str]) -> bool:
    pred_norm = normalize_text(prediction)
    for g in golds:
        if normalize_text(str(g)) == pred_norm:
            return True
    return False
```

**Usage:** Alternative metric for short-form QA, particularly for GPQA and tasks requiring precise answers.

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:110-143]()

### LLM Judge

LLM judge uses a language model to determine answer correctness when exact matching is insufficient.

**Evaluation Template:**
```
Judge whether the following [response] to [question] is correct 
based on the precise and unambiguous [correct_answer].

[question]: <question>
[response]: <response>
[correct_answer]: <correct_answer>

Your judgement must include:
- extracted_final_answer: the final exact answer from response
- reasoning: rationale focusing on equivalence to correct_answer
- correct: yes or no
```

**Configuration:**
- Default grader model: `gpt-4.1-2025-04-14` (configurable via `--grader-model`)
- Temperature: 0 (deterministic)
- Max tokens: 1000
- System message: `OPENAI_SYSTEM_MESSAGE_API`

**Usage:** Used when `metric="judge"` in `ShortFormQAEval` initialization.

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:221-244](), [agent/scripts/evaluate.py:286-289]()

---

## Coverage and Rubric-Based Metrics

### ResearchQA Coverage

Coverage measures how completely a response addresses all aspects of a research question by comparing against reference facts.

**Evaluation Process:**
1. Load ResearchQA test set with reference facts
2. Extract coverage-relevant information from generated answer
3. LLM judge compares answer to reference facts
4. Compute coverage score as percentage of reference facts addressed

**Implementation:**
```python
results, coverages = compute_coverage(
    data_path="evaluation/research_qa_eval/data/test.json",
    response_map=response_map,  # Maps orig_id to answer
    output_path=None,
    batch_size=10,
    model="gpt-4.1-mini"
)
score = sum(coverages) / len(coverages)
```

**Key Configuration:**
- Grader model: `gpt-4.1-mini-2025-04-14` (hardcoded for ResearchQA)
- Batch size: 10
- Output includes per-example coverage scores

Sources: [agent/scripts/evaluate.py:71-121](), [agent/evaluation/research_qa_eval/compute_coverage.py]()

### Genetic Diseases QA Rubrics

Genetic Diseases QA employs custom rubrics that evaluate responses across multiple dimensions with instance-specific criteria.

**Rubric Structure:**

```mermaid
graph TB
    Example["Example with Question Type"]
    GeneralRubrics["General Rubrics<br/>correct_answer, synthesis"]
    InstanceRubrics["Instance-Specific Rubrics<br/>evidence_quality, consistency"]
    
    LLMJudge["LLM Judge<br/>Per-Rubric Evaluation"]
    CitationValidator["Citation Validator<br/>Claim Support"]
    
    Scores["Individual Rubric Scores"]
    Overall["Overall Score<br/>weighted average"]
    
    Example --> GeneralRubrics
    Example --> InstanceRubrics
    
    GeneralRubrics --> LLMJudge
    InstanceRubrics --> LLMJudge
    InstanceRubrics --> CitationValidator
    
    LLMJudge --> Scores
    CitationValidator --> Scores
    Scores --> Overall
```

**Rubric Types:**

| Rubric Name | Type | Evaluation Method | Purpose |
|-------------|------|-------------------|---------|
| `correct_answer` | Binary | LLM Judge | Validates factual accuracy |
| `synthesis` | Binary | LLM Judge | Assesses information integration |
| `evidence_quality` | Binary | LLM Judge | Checks source reliability |
| `consistency` | Continuous (0-1) | Citation Validator | Measures claim support rate |

**Citation Consistency Evaluation:**
```python
# For each cited source:
# 1. Extract claims that reference it
# 2. LLM judge validates each claim against source content
# 3. Compute: claims_supported / total_claims
# 4. Binary pass if > 50% claims supported

if rubric_item["name"] == "consistency":
    claims_supported = 0
    total_claims = 0
    for snippet_id, payload in citation_map.items():
        content = payload["original_source"]
        cite_spans = payload["cited_spans"]
        # Validate each claim against content
        grading_response = grader_model(citation_grader_prompt)
        claims_supported += num_supported
        total_claims += len(claims)
    criteria_met = (total_claims > 0 and 
                   claims_supported / total_claims > 0.5)
```

**Overall Score Calculation:**
```python
def calculate_score(rubric_items, grading_response_list):
    achieved_points = 0
    for response in grading_response_list:
        if "claims_supported" in response:
            # Citation consistency rubric
            cite_acc = response["claims_supported"] / response["total_claims"]
            achieved_points += cite_acc
        elif response["criteria_met"]:
            # Binary rubric
            achieved_points += 1
    return achieved_points / len(rubric_items)
```

**Configuration:**
- Grader model: `gpt-4.1-2025-04-14` (default)
- Run mode: Required parameter specifying citation format (`auto_search_sft`, `auto_reason_search`, `oai_search`, `gemini_search`, `asta`)
- Concurrent evaluation: Configurable threads (default: 10)

Sources: [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:1-533](), [agent/scripts/evaluate.py:123-167]()

---

## Benchmark Categories

### Long-Form vs. Short-Form Distinction

```mermaid
graph LR
    subgraph "Long-Form Benchmarks"
        LF1["Require detailed reports"]
        LF2["Citations mandatory"]
        LF3["Multi-paragraph responses"]
        LF4["Research synthesis"]
    end
    
    subgraph "Short-Form Benchmarks"
        SF1["Concise factual answers"]
        SF2["No citation requirement"]
        SF3["Single sentence typical"]
        SF4["Direct fact retrieval"]
    end
    
    subgraph "Evaluation Approach"
        LFEval["Content quality<br/>Citation accuracy<br/>Coverage depth"]
        SFEval["Answer correctness<br/>Token-level metrics<br/>Fast validation"]
    end
    
    LF1 --> LFEval
    LF2 --> LFEval
    LF3 --> LFEval
    LF4 --> LFEval
    
    SF1 --> SFEval
    SF2 --> SFEval
    SF3 --> SFEval
    SF4 --> SFEval
```

**Task Distribution:**

| Category | Benchmarks | Typical Metrics | Workflow |
|----------|-----------|-----------------|----------|
| Long-Form | DRB, ResearchQA, HealthBench, SQA-CS-V2, Genetic Diseases QA | RACE, FACT, Coverage, Rubric-Based | `auto_search_sft` workflow |
| Short-Form | SimpleQA, 2wiki, webwalker, DSQA | F1, Exact Match, LLM Judge | Direct QA with concise answers |

Sources: [agent/scripts/evaluate.py:1-340]()

---

## Long-Form Benchmark Details

### Deep Research Bench (DRB)

Deep Research Bench evaluates comprehensive research reports using RACE and FACT metrics through an external evaluation framework.

**Evaluation Workflow:**

```mermaid
sequenceDiagram
    participant Gen as Workflow Generation
    participant Format as drb_formatter.py
    participant DRBRepo as Deep Research Bench Repo
    participant RACE as RACE Evaluator
    participant FACT as FACT Evaluator
    
    Gen->>Format: Output JSONL with full_traces
    Format->>Format: Extract citations from traces
    Format->>Format: Parse cite tags and sources
    Format->>DRBRepo: Write to data/test_data/raw_data/
    Format->>DRBRepo: Write to results/fact/<task>/scraped.jsonl
    
    DRBRepo->>RACE: deepresearch_bench_race.py
    RACE->>RACE: LLM judge evaluates article
    RACE-->>DRBRepo: output_<task>.log
    
    DRBRepo->>FACT: validate.py (validate citations)
    FACT->>FACT: Check claim support
    FACT->>FACT: stat.py (aggregate results)
    FACT-->>DRBRepo: results/fact/<task>/fact_result.txt
```

**Data Format Conversion:**

The system uses a custom citation format that must be converted to DRB's expected format:

```python
# Input format (DR-Tulu):
# <cite id="snippet-id">claim text</cite>
# <snippet id="snippet-id">Title: ...\nURL: ...\nSnippet: ...</snippet>

# Output format (DRB):
# {
#   "id": "example_id",
#   "prompt": "question",
#   "article": "text with [1] [2] citations",
#   "citations_deduped": {
#     "url": {
#       "facts": ["claim1", "claim2"],
#       "url_content": "snippet content"
#     }
#   }
# }
```

**Running DRB Evaluation:**
1. Generate output: `agent/scripts/auto_search.sh` with `deep_research_bench` task
2. Convert format:
```bash
python drb_formatter.py \
    --input_file_path /path/to/drb-output.jsonl \
    --task_name drb-task-name \
    --drb_repo_path /path/to/deep_research_bench
```
3. Run evaluation in DRB repo:
```bash
bash run_benchmark_scraped.sh  # Runs both RACE and FACT
```

**Configuration:**
- RACE results: `output_<task_name>.log` in DRB repo root
- FACT results: `results/fact/<task_name>/fact_result.txt`
- API keys required: `GEMINI_API_KEY`, `JINA_API_KEY`

Sources: [agent/evaluation/deep_research_bench_eval/README.md:1-86](), [agent/evaluation/deep_research_bench_eval/drb_formatter.py:1-301](), [agent/evaluation/deep_research_bench_eval/run_benchmark_scraped.sh:1-91]()

### ResearchQA

ResearchQA evaluates coverage of research questions by comparing generated answers against curated reference facts.

**Dataset Structure:**
- Test set: `evaluation/research_qa_eval/data/test.json`
- Each example includes:
  - `orig_id`: Unique identifier
  - Question/prompt
  - Reference facts (ground truth)

**Evaluation Process:**
```python
# 1. Load dataset and responses
download_researchqa_dataset(split="test.json", 
                           output_dir="evaluation/research_qa_eval/data")
response_map = {
    example["original_data"]["orig_id"]: {"answer": example["final_response"]}
    for example in examples
}

# 2. Compute coverage
results, coverages = compute_coverage(
    data_path="evaluation/research_qa_eval/data/test.json",
    response_map=response_map,
    batch_size=10,
    model="gpt-4.1-mini-2025-04-14"
)

# 3. Aggregate
final_score = sum(coverages) / len(coverages)
```

**Invocation:**
```bash
python evaluate.py researchqa /path/to/output.jsonl \
    --grader-model gpt-4.1-mini-2025-04-14
```

Sources: [agent/scripts/evaluate.py:71-121]()

### HealthBench

HealthBench uses rubric-based evaluation for medical/health research questions. Implementation details are similar to the generic rubric-based evaluation in the framework.

**Evaluation Class:**
- Class: `HealthBenchEval`
- Location: `evaluation/health_bench_eval/healthbench_eval.py`
- Metric type: Rubric-based LLM judge

**Invocation:**
```bash
python evaluate.py healthbench /path/to/output.jsonl \
    --grader-model gpt-4.1-2025-04-14
```

Sources: [agent/scripts/evaluate.py:25-40](), [agent/scripts/evaluate.py:194-266]()

### SQA-CS-V2

SQA-CS-V2 (not to be confused with short-form QA) evaluates science question answering with rubric-based criteria.

**Format Conversion for ASTA:**

The system supports converting outputs to ASTA format for external evaluation:

```python
# Convert citations from:
# <cite id="id">text</cite>
# To:
# text [id]

def change_citations_astabench_format(text: str) -> str:
    pattern = r'<cite id=["\']?([^"\'>\s]+)["\']?>\s*(.*?)\s*</cite>'
    def repl(match):
        ids = match.group(1).split(",")
        snippet = match.group(2).strip()
        cites = "".join(f"[{cid}]" for cid in ids)
        if snippet[-1] in ".!?,":
            return snippet[:-1] + " " + cites + snippet[-1]
        return snippet + " " + cites
    return re.sub(pattern, repl, text)
```

**Usage:**
```bash
python convert_to_asta_format.py \
    --folder /path/to/eval_output \
    --file sqa-cs-v2-output.jsonl
```

Sources: [agent/evaluation/sqa_eval/convert_to_asta_format.py:1-180]()

### Genetic Diseases QA

Genetic Diseases QA evaluates clinical genetics research with highly detailed rubrics including citation validation.

**Key Features:**
1. **Hybrid Rubric System**: Combines binary criteria and continuous citation metrics
2. **Citation Validation**: Extracts and validates claims against cited sources
3. **Run-Mode Specific**: Citation parsing depends on workflow used (`auto_search_sft`, `auto_reason_search`, etc.)

**Citation Extraction by Run Mode:**

```mermaid
graph TB
    GenData["Generated Output"]
    RunMode{"Run Mode?"}
    
    AutoSearch["auto_search_sft/<br/>auto_reason_search"]
    OtherModes["oai_search/<br/>gemini_search/asta"]
    
    ExtractTags["Extract from<br/>&lt;snippet&gt;/&lt;webpage&gt; tags"]
    ExtractPrecomputed["Use precomputed<br/>cited_snippets"]
    
    ParseCites["Parse &lt;cite id=...&gt;<br/>in response"]
    
    CitationMap["Citation Map:<br/>{id: {source, spans}}"]
    
    GenData --> RunMode
    RunMode -->|auto_* modes| AutoSearch
    RunMode -->|other modes| OtherModes
    
    AutoSearch --> ExtractTags
    OtherModes --> ExtractPrecomputed
    
    ExtractTags --> ParseCites
    ExtractPrecomputed --> ParseCites
    
    ParseCites --> CitationMap
```

**Rubric Evaluation:**
```python
# Example rubric item structure
{
    "name": "consistency",  # or "correct_answer", "synthesis", etc.
    "criterion": "Citations accurately support claims",
    "points": 1.0
}

# Evaluation for citation consistency:
for snippet_id, payload in citation_map.items():
    grader_prompt = CITATION_GRADER_TEMPLATE.replace(
        "<<content>>", payload["original_source"]
    ).replace("<<claims>>", payload["cited_spans"])
    
    response = grader_model(grader_prompt)
    # Response: {"claims": [{"text": "...", "is_supported": bool}]}
    claims_supported += sum(1 for c in response["claims"] 
                           if c["is_supported"])
    total_claims += len(response["claims"])

# Pass if > 50% claims supported
criteria_met = (claims_supported / total_claims > 0.5)
```

**Invocation:**
```bash
python evaluate.py genetic_diseases_qa /path/to/output.jsonl \
    --run_mode auto_reason_search \
    --grader-model gpt-4.1-2025-04-14
```

**Critical Configuration:**
- `--run_mode` is **required** to correctly parse citations
- Different run modes use different citation formats
- Default grader: `gpt-4.1-2025-04-14`

Sources: [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:1-533](), [agent/scripts/evaluate.py:123-167]()

---

## Short-Form Benchmark Details

### Supported Short-Form Tasks

The system supports multiple short-form QA datasets through a unified evaluation interface:

```python
SUPPORTED_TASKS = {
    "2wiki": "akariasai/2wiki_rand1k",
    "webwalker": "rl-research/webwalker_test",
    "dsqa": "rl-research/dsqa",
    "simpleqa": "<simpleqa_dataset>",
    "tqa": "rulins/tqa_rlvr_no_prompt",
    "nq": "rulins/nq_rlvr_no_prompt",
    "hotpotqa": "rulins/hotpotqa_rlvr_no_prompt",
    "gpqa": "rl-rag/gpqa_diamond_rlvr_no_prompt",
    # ... and others
}
```

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:57-75]()

### SimpleQA

SimpleQA evaluates factual knowledge with straightforward questions requiring brief, accurate answers.

**Evaluation Class:**
- Class: `SimpleQAEval`
- Inherits from: `Eval` base class
- Primary metric: LLM judge (can also use F1 or exact match)

**Invocation:**
```bash
python evaluate.py simpleqa /path/to/output.jsonl \
    --grader-model gpt-4.1-2025-04-14
```

Sources: [agent/scripts/evaluate.py:228-239](), [agent/evaluation/simple_qa_eval/simpleqa_eval.py]()

### 2wiki, webwalker, DSQA

These multi-hop and web-based QA benchmarks use the `ShortFormQAEval` class with configurable metrics.

**Unified Evaluation Interface:**

```mermaid
graph TB
    Task["Task Name<br/>(2wiki/webwalker/dsqa)"]
    Loader["Dataset Loader"]
    
    Metric{"Metric Type"}
    F1["F1 Score"]
    Exact["Exact Match"]
    Judge["LLM Judge"]
    
    Eval["ShortFormQAEval"]
    Results["SingleEvalResult<br/>per example"]
    Aggregate["Aggregate Score"]
    
    Task --> Loader
    Loader --> Eval
    
    Eval --> Metric
    Metric -->|"default"| F1
    Metric -->|"GPQA"| Exact
    Metric -->|"--metric judge"| Judge
    
    F1 --> Results
    Exact --> Results
    Judge --> Results
    
    Results --> Aggregate
```

**Key Implementation Details:**

1. **Dataset Loading:**
```python
if task == "dsqa":
    rows = load_dsqa_data(num_examples)
else:
    dataset_repo = SUPPORTED_TASKS[task]
    rows = load_shortformqa_data(dataset_repo, num_examples)
```

2. **Metric Selection:**
```python
# Auto-select exact match for GPQA
if "gpqa" in dataset_repo:
    metric = "exact"

# Evaluate based on metric
if metric == "exact":
    is_correct = is_exact_match(pred, row["answers"])
elif metric == "f1":
    score = is_f1_match(pred, row["answers"])
elif metric == "judge":
    is_correct = _grade_with_judge(question, gold, pred)
```

3. **Normalization:**
- All answers normalized before comparison
- Lowercase, remove punctuation, remove articles (a/an/the)
- Collapse whitespace

**Invocation:**
```bash
# Default F1 metric
python evaluate.py 2wiki /path/to/output.jsonl

# Use exact match
python evaluate.py webwalker /path/to/output.jsonl --task_type exact

# Use LLM judge
python evaluate.py dsqa /path/to/output.jsonl --task_type judge
```

Sources: [agent/evaluation/short_form_qa_eval/short_form_eval.py:184-367](), [agent/scripts/evaluate.py:194-266]()

---

## Evaluation Script Integration

### Main Evaluation Entry Point

The `evaluate.py` script provides a unified interface for all evaluation tasks:

```mermaid
graph TB
    CLI["evaluate.py CLI"]
    
    TaskDetect{"Task Type"}
    
    ResearchQA["evaluate_researchqa()"]
    GeneticQA["evaluate_genetic_disease_qa()"]
    Other["run_evaluation()"]
    
    LoadData["Load JSONL Data"]
    Convert["convert_to_evaluate_format()"]
    
    EvalClass["Task-Specific Eval Class"]
    Results["Evaluation Results"]
    Save["save_evaluation_results()"]
    
    CLI --> TaskDetect
    
    TaskDetect -->|"researchqa"| ResearchQA
    TaskDetect -->|"genetic_diseases_qa"| GeneticQA
    TaskDetect -->|"others"| Other
    
    Other --> LoadData
    LoadData --> Convert
    Convert --> EvalClass
    
    EvalClass -->|"simpleqa"| SimpleQAEval
    EvalClass -->|"healthbench"| HealthBenchEval
    EvalClass -->|"2wiki/dsqa/..."| ShortFormQAEval
    
    ResearchQA --> Results
    GeneticQA --> Results
    EvalClass --> Results
    
    Results --> Save
```

**Format Conversion:**
```python
def convert_to_evaluate_format(original_examples):
    """Convert workflow output to evaluation format"""
    return [{
        "id": ele["example_id"],
        "row": ele["original_data"],
        "response_text": ele["final_response"],
        "actual_queried_prompt_messages": [
            {"content": ele["problem"], "role": "user"}
        ]
    } for ele in original_examples]
```

**Result Structure:**
```python
{
    "task": "task_name",
    "run_mode": "evaluation",
    "score": 0.85,
    "metrics": {
        "coverage": 0.85,  # or "is_correct", "f1", etc.
        # ... other metrics
    },
    "metadata": {},
    "num_examples": 100,
    "per_example_results": [...]  # Optional
}
```

**Common Parameters:**
- `--save_path`: Custom output path (default: `<input_stem>_eval_results.json`)
- `--grader-model`: LLM judge model (default: `gpt-4.1-2025-04-14`)
- `--run_mode`: Citation format for genetic diseases QA
- `--debug`: Limit to first 5 examples

Sources: [agent/scripts/evaluate.py:1-340]()

---

## Metric Selection Guidelines

**Choosing the Right Metric:**

| Benchmark Type | Recommended Metric | Rationale |
|----------------|-------------------|-----------|
| Research reports with citations | RACE + FACT | Validates both content quality and citation accuracy |
| Long-form QA requiring coverage | Coverage | Ensures all aspects of question are addressed |
| Medical/domain-specific research | Rubric-based | Allows custom criteria for specialized evaluation |
| Short factual QA | F1 or Exact Match | Fast, deterministic validation |
| Ambiguous short-form QA | LLM Judge | Handles paraphrasing and equivalence |
| Multi-hop reasoning | F1 + LLM Judge | Balances recall of facts with semantic correctness |

**Performance Considerations:**

| Metric | Speed | Cost | Deterministic | Best For |
|--------|-------|------|---------------|----------|
| Exact Match | ⚡⚡⚡ | Free | ✓ | Precise factual answers |
| F1 Score | ⚡⚡⚡ | Free | ✓ | Token-level overlap |
| LLM Judge | ⚡ | $$ | ✗ | Semantic equivalence |
| RACE | ⚡ | $$$ | ✗ | Article quality |
| FACT | ⚡ | $$$ | ✗ | Citation accuracy |
| Coverage | ⚡ | $$ | ✗ | Information completeness |
| Rubric-based | ⚡ | $$ | ✗ | Custom criteria |

Sources: [agent/scripts/evaluate.py:1-340](), [agent/evaluation/short_form_qa_eval/short_form_eval.py:184-367]()

---

## Summary

The DR-Tulu evaluation framework provides comprehensive assessment across multiple dimensions:

1. **Citation Quality**: RACE and FACT metrics validate source attribution in research reports
2. **Accuracy**: F1, exact match, and LLM judge metrics measure factual correctness
3. **Coverage**: ResearchQA-specific metric ensures comprehensive information retrieval
4. **Rubrics**: Flexible criterion-based evaluation for domain-specific benchmarks

The system supports **5 long-form benchmarks** (DRB, ResearchQA, HealthBench, SQA-CS-V2, Genetic Diseases QA) and **4+ short-form benchmarks** (SimpleQA, 2wiki, webwalker, DSQA), with unified evaluation through [agent/scripts/evaluate.py:1-340](). For practical usage instructions, see [Running Evaluations](#2.5.1).

Sources: [agent/scripts/evaluate.py:1-340](), [agent/evaluation/deep_research_bench_eval/README.md:1-86](), [agent/evaluation/genetic_diseases_eval/genetic_diseases_eval.py:1-533](), [agent/evaluation/short_form_qa_eval/short_form_eval.py:1-367]()

---

# Page: RL Training System (open-instruct)

# RL Training System (open-instruct)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/README.md](rl/open-instruct/README.md)
- [rl/open-instruct/convert_rar_data.py](rl/open-instruct/convert_rar_data.py)
- [rl/open-instruct/train_dr_tulu.sh](rl/open-instruct/train_dr_tulu.sh)
- [rl/open-instruct/train_dr_tulu_mini_base.sh](rl/open-instruct/train_dr_tulu_mini_base.sh)

</details>



## Purpose and Scope

The RL Training System is responsible for training deep research models using reinforcement learning. Located in the `rl/open-instruct/` directory, this system is built on top of the [Open-Instruct](https://github.com/allenai/open-instruct) codebase (commit [d075e4b](https://github.com/allenai/open-instruct/commit/d075e4bdcfc71b7713e789d2921016e0d84ee1fa)) and implements Group Relative Policy Optimization (GRPO) with tool-augmented training capabilities.

The training system enables:
- **Tool-augmented RL**: Models can call external tools (search, browse) during training rollouts via the MCP backend
- **Adaptive rubric rewards**: Dynamic evaluation criteria that evolve during training
- **Distributed training**: Ray-orchestrated multi-node training with DeepSpeed ZeRO-3
- **High-throughput inference**: vLLM engines for efficient rollout generation

This page provides an overview of the training system architecture, its core components, and how they work together. For specific implementation details, see:
- Environment setup and dependencies: [Page 3.1 - Environment Setup and Configuration](#3.1)
- GRPO training pipeline details: [Page 3.2 - Training Pipeline and GRPO Algorithm](#3.2)
- Reward calculation systems: [Page 3.3 - Reward Systems](#3.3)
- Tool usage during training: [Page 3.4 - Tool Integration in Training](#3.4)
- Distributed training setup: [Page 3.5 - Distributed Training Architecture](#3.5)

For information about using trained models with the agent library, see [Page 2 - Agent Library](#2).

**Sources:** [rl/open-instruct/README.md:1-9](), [rl/open-instruct/train_dr_tulu.sh:1-84]()

---

## System Architecture

The RL Training System uses a distributed architecture orchestrated by Ray, with separate processes for policy training and rollout generation. The system integrates MCP tools for web search and browsing during training rollouts.

### High-Level System Architecture

```mermaid
graph TB
    subgraph EntryPoint["Entry Points"]
        TrainScript["train_dr_tulu.sh"]
        MiniScript["train_dr_tulu_mini_base.sh"]
    end
    
    subgraph RayCluster["Ray Cluster"]
        HeadNode["Ray Head Node<br/>ray start --head"]
        WorkerNode["Ray Worker Node(s)<br/>ray start --address"]
    end
    
    subgraph TrainingCore["Training Core (grpo_fast.py)"]
        MainLoop["Main Training Loop"]
        GenThread["Generation Thread"]
        DataThread["Data Preparation Thread"]
        TrainThread["Training Thread"]
    end
    
    subgraph InferenceLayer["Inference Layer"]
        VLLM1["vLLM Engine 1"]
        VLLM2["vLLM Engine 2"]
        VLLM3["vLLM Engine 3"]
        VLLM4["vLLM Engine 4"]
        VLLMMore["..."]
    end
    
    subgraph TrainingLayer["Training Layer"]
        Learner1["PolicyTrainerRayProcess 1<br/>DeepSpeed ZeRO-3"]
        Learner2["PolicyTrainerRayProcess 2<br/>DeepSpeed ZeRO-3"]
        Learner3["PolicyTrainerRayProcess 3<br/>DeepSpeed ZeRO-3"]
        Learner4["PolicyTrainerRayProcess 4<br/>DeepSpeed ZeRO-3"]
    end
    
    subgraph ToolLayer["Tool Layer"]
        MCPServer["MCP Server<br/>dr_agent.mcp_backend.main"]
        ToolActor["ToolActor<br/>Tool Call Executor"]
        SearchTool["snippet_search"]
        GoogleTool["google_search"]
        BrowseTool["browse_webpage"]
    end
    
    subgraph RewardSys["Reward System"]
        AdaptiveRubric["Adaptive Rubric Reward"]
        VerifiableReward["Verifiable Reward"]
        FormatReward["Format Reward"]
        RubricBuffer["Rubric Buffer"]
        JudgeAPI["GPT-4.1-mini Judge"]
    end
    
    subgraph DataSources["Data Sources"]
        TrainDataset["rl-research/dr-tulu-rl-data"]
        RaRMed["RaR-Medicine-20k-converted"]
        RaRSci["RaR-Science-20k-converted"]
    end
    
    TrainScript --> HeadNode
    MiniScript --> HeadNode
    HeadNode --> WorkerNode
    HeadNode --> MainLoop
    
    MainLoop --> GenThread
    MainLoop --> DataThread
    MainLoop --> TrainThread
    
    GenThread --> VLLM1
    GenThread --> VLLM2
    GenThread --> VLLM3
    GenThread --> VLLM4
    GenThread --> VLLMMore
    
    VLLM1 --> ToolActor
    VLLM2 --> ToolActor
    VLLM3 --> ToolActor
    VLLM4 --> ToolActor
    
    ToolActor --> MCPServer
    MCPServer --> SearchTool
    MCPServer --> GoogleTool
    MCPServer --> BrowseTool
    
    DataThread --> AdaptiveRubric
    DataThread --> VerifiableReward
    DataThread --> FormatReward
    
    AdaptiveRubric --> RubricBuffer
    AdaptiveRubric --> JudgeAPI
    
    TrainThread --> Learner1
    TrainThread --> Learner2
    TrainThread --> Learner3
    TrainThread --> Learner4
    
    Learner1 -.->|"Weight Broadcast"| VLLM1
    Learner2 -.->|"Weight Broadcast"| VLLM2
    Learner3 -.->|"Weight Broadcast"| VLLM3
    Learner4 -.->|"Weight Broadcast"| VLLM4
    
    TrainDataset --> MainLoop
    RaRMed --> MainLoop
    RaRSci --> MainLoop
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:1-84](), [rl/open-instruct/README.md:46-60]()

---

## Core Components

### Training Entry Points

The system provides two main training scripts:

| Script | Purpose | Configuration |
|--------|---------|---------------|
| `train_dr_tulu.sh` | Full-scale training | 2 nodes, 8 GPUs/node, 4 learners + 4 vLLM engines per node |
| `train_dr_tulu_mini_base.sh` | Test training | 1 GPU, 1 learner + 1 vLLM engine, Qwen3-0.6B model |

Both scripts invoke `open_instruct/grpo_fast.py` with different configurations. The mini script is useful for testing your setup before running full distributed training.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:1-84](), [rl/open-instruct/train_dr_tulu_mini_base.sh:1-67](), [rl/open-instruct/README.md:69-74]()

### Ray Cluster Orchestration

Training uses Ray for distributed orchestration across multiple nodes:

```mermaid
graph TB
    subgraph Node1["Node 1 (Head)"]
        RayHead["ray start --head --port=8888"]
        Learner1_1["PolicyTrainerRayProcess 1"]
        Learner1_2["PolicyTrainerRayProcess 2"]
        Learner1_3["PolicyTrainerRayProcess 3"]
        Learner1_4["PolicyTrainerRayProcess 4"]
        VLLM1_1["vLLM Engine 1"]
        VLLM1_2["vLLM Engine 2"]
        VLLM1_3["vLLM Engine 3"]
        VLLM1_4["vLLM Engine 4"]
    end
    
    subgraph Node2["Node 2 (Worker)"]
        RayWorker["ray start --address=HEAD_IP:8888"]
        Learner2_1["PolicyTrainerRayProcess 5"]
        Learner2_2["PolicyTrainerRayProcess 6"]
        Learner2_3["PolicyTrainerRayProcess 7"]
        Learner2_4["PolicyTrainerRayProcess 8"]
        VLLM2_1["vLLM Engine 5"]
        VLLM2_2["vLLM Engine 6"]
        VLLM2_3["vLLM Engine 7"]
        VLLM2_4["vLLM Engine 8"]
    end
    
    RayHead --> Learner1_1
    RayHead --> Learner1_2
    RayHead --> Learner1_3
    RayHead --> Learner1_4
    RayHead --> VLLM1_1
    RayHead --> VLLM1_2
    RayHead --> VLLM1_3
    RayHead --> VLLM1_4
    
    RayWorker --> Learner2_1
    RayWorker --> Learner2_2
    RayWorker --> Learner2_3
    RayWorker --> Learner2_4
    RayWorker --> VLLM2_1
    RayWorker --> VLLM2_2
    RayWorker --> VLLM2_3
    RayWorker --> VLLM2_4
    
    RayHead -.->|"Cluster Coordination"| RayWorker
```

**Ray Setup Commands:**
```bash
# On head node
ray start --head --port=8888 --dashboard-host=0.0.0.0

# On worker node(s)
ray start --address="{HEAD_IP}:8888" --block --dashboard-host=0.0.0.0
```

**Sources:** [rl/open-instruct/README.md:49-59]()

### GRPO Training Algorithm

The system implements GRPO (Group Relative Policy Optimization) in `open_instruct/grpo_fast.py`. Key algorithm characteristics:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `num_samples_per_prompt_rollout` | 8 | Samples generated per prompt for advantage estimation |
| `num_unique_prompts_rollout` | 32 | Number of unique prompts per rollout |
| `beta` | 0.001 | KL divergence penalty coefficient |
| `learning_rate` | 5e-7 | Learning rate for policy updates |
| `kl_estimator` | kl3 | KL divergence estimation method |

The algorithm uses group-based advantage estimation, where advantages are computed relative to other responses for the same prompt. This enables learning without a value function baseline.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:31-84](), [rl/open-instruct/train_dr_tulu_mini_base.sh:15-67]()

### Training and Inference Separation

The system separates policy training from rollout generation for efficiency:

```mermaid
graph TB
    subgraph Generation["Generation Process"]
        PromptSample["Sample Prompts<br/>from Dataset Mixer"]
        VLLMGen["vLLM Engines<br/>Generate Responses<br/>with Tool Calls"]
        ToolExec["ToolActor<br/>Execute MCP Tools"]
        ResponseQueue["Response Queue"]
    end
    
    subgraph Training["Training Process"]
        RewardCalc["Calculate Rewards"]
        AdvCalc["Compute Advantages"]
        PolicyUpdate["PolicyTrainerRayProcess<br/>DeepSpeed ZeRO-3 Update"]
        WeightBroadcast["Broadcast Weights<br/>to vLLM"]
    end
    
    PromptSample --> VLLMGen
    VLLMGen --> ToolExec
    ToolExec -.->|"Tool Results"| VLLMGen
    VLLMGen --> ResponseQueue
    
    ResponseQueue --> RewardCalc
    RewardCalc --> AdvCalc
    AdvCalc --> PolicyUpdate
    PolicyUpdate --> WeightBroadcast
    WeightBroadcast -.->|"Updated Weights"| VLLMGen
```

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `PolicyTrainerRayProcess` | DeepSpeed ZeRO-3 | Distributed policy training across multiple GPUs |
| vLLM Engines | vLLM ≥0.8.5.post1 | High-throughput parallel inference for rollouts |
| `ToolActor` | Ray actor | Execute MCP tool calls during generation |
| Weight Broadcasting | Ray remote | Synchronize trained weights to inference engines |
| Reference Policy | Separate vLLM instance | Stable reference for KL divergence calculation |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:63-67](), [rl/open-instruct/README.md:76-89]()

### Dataset Configuration

Training data is configured via the `--dataset_mixer_list` parameter:

```bash
--dataset_mixer_list rl-research/dr-tulu-rl-data 1.0 \
                      rl-rag/RaR-Medicine-20k-o3-mini-converted 3000 \
                      rl-rag/RaR-Science-20k-o3-mini-converted 1000
```

Format: `<dataset_name> <weight_or_count>`
- If weight is a float (0.0-1.0), it represents sampling probability
- If weight is an integer >1, it represents number of examples to sample

The `convert_rar_data.py` script converts RaR datasets to the required format with rubrics and ground truth fields.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:2-5, 43-44](), [rl/open-instruct/convert_rar_data.py:1-53]()

### External Services and APIs

The training system integrates with several external services:

| Service | Environment Variable | Purpose |
|---------|---------------------|---------|
| SERPER API | `SERPER_API_KEY` | Google search via `google_search` tool |
| Semantic Scholar | `S2_API_KEY` | Academic paper search via `snippet_search` |
| JINA API | `JINA_API_KEY` | Optional web page browsing |
| OpenAI API | `OPENAI_API_KEY` | GPT-4.1-mini as rubric judge |
| Weights & Biases | `WANDB_API_KEY` | Training metrics tracking |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:7-15](), [rl/open-instruct/README.md:29-38]()

---

## Training Workflow

### Asynchronous Training Pipeline

The training system uses an asynchronous pipeline architecture with three concurrent threads:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Gen as Generation Thread
    participant Data as Data Prep Thread
    participant Train as Training Thread
    participant VLLM as vLLM Engines
    participant Tools as MCP Tools
    participant Learner as PolicyTrainerRayProcess
    
    Main->>Gen: Start generation for step N
    Main->>Data: Start data prep for step N-1
    Main->>Train: Start training for step N-2
    
    Gen->>VLLM: Sample 32 prompts
    loop 8 samples per prompt
        VLLM->>VLLM: Generate tokens
        alt Tool call detected
            VLLM->>Tools: Execute tool (search/browse)
            Tools-->>VLLM: Tool results
            VLLM->>VLLM: Continue generation
        end
    end
    VLLM-->>Gen: 256 responses with tool traces
    
    Data->>Data: Calculate adaptive rubric rewards
    Data->>Data: Calculate verifiable rewards
    Data->>Data: Calculate format rewards
    Data->>Data: Compute advantages
    Data-->>Train: Training batch ready
    
    Train->>Learner: Forward pass
    Train->>Learner: Backward pass
    Train->>Learner: Optimizer step
    Learner-->>VLLM: Broadcast updated weights
    
    Main->>Main: Continue to step N+1
```

**Pipeline Stages:**

1. **Generation Thread**: Produces rollouts using vLLM engines with tool calls
   - Samples `num_unique_prompts_rollout` prompts (default: 32)
   - Generates `num_samples_per_prompt_rollout` responses per prompt (default: 8)
   - Executes up to `max_tool_calls` tool calls per response (default: 10)

2. **Data Preparation Thread**: Computes rewards and advantages
   - Adaptive rubric rewards (GPT-4.1-mini judge)
   - Verifiable rewards (ground truth comparison)
   - Format rewards (structural correctness)
   - Group-based advantage estimation

3. **Training Thread**: Updates policy parameters
   - DeepSpeed ZeRO-3 distributed training
   - Broadcasts updated weights to vLLM engines
   - Updates reference policy for KL divergence

**Sources:** [rl/open-instruct/train_dr_tulu.sh:31-84]()

### Training Configuration

Key training parameters from `train_dr_tulu.sh`:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--model_name_or_path` | `rl-research/DR-Tulu-SFT-8B` | Initial model checkpoint |
| `--num_samples_per_prompt_rollout` | 8 | Responses per prompt |
| `--num_unique_prompts_rollout` | 32 | Prompts per rollout |
| `--learning_rate` | 5e-7 | Policy update learning rate |
| `--beta` | 0.001 | KL divergence penalty |
| `--temperature` | 1.0 | Sampling temperature |
| `--max_token_length` | 10240 | Maximum completion tokens |
| `--response_length` | 16384 | vLLM max response length |
| `--deepspeed_stage` | 3 | DeepSpeed ZeRO stage |
| `--num_learners_per_node` | 4 | Policy trainers per node |
| `--vllm_num_engines` | 4 | vLLM engines per node |
| `--max_tool_calls` | 10 | Maximum tool calls per response |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:31-84]()

### Tool Call Workflow During Training

```mermaid
graph TB
    subgraph Prompt["Prompt Processing"]
        UserQuery["User Query<br/>from Dataset"]
        SystemPrompt["System Prompt<br/>unified_tool_calling_v20250907.yaml"]
    end
    
    subgraph Generation["vLLM Generation"]
        TokenGen["Token Generation"]
        ToolDetect["Tool Call Detection<br/>mcp_parser_name: v20250824"]
        ToolMask["Tool Call Masking<br/>Don't train on tool outputs"]
    end
    
    subgraph Execution["Tool Execution"]
        ToolActor["ToolActor"]
        MCPServer["MCP Server<br/>:8003/mcp"]
        SnippetSearch["snippet_search"]
        GoogleSearch["google_search"]
        BrowseWeb["browse_webpage"]
    end
    
    subgraph Response["Response Processing"]
        FinalResp["Final Response<br/>with Citations"]
        ToolTrace["Tool Call Trace<br/>for Reward Calculation"]
    end
    
    UserQuery --> TokenGen
    SystemPrompt --> TokenGen
    TokenGen --> ToolDetect
    
    ToolDetect -->|"Tool call detected"| ToolActor
    ToolActor --> MCPServer
    MCPServer --> SnippetSearch
    MCPServer --> GoogleSearch
    MCPServer --> BrowseWeb
    
    SnippetSearch -.->|"Results"| TokenGen
    GoogleSearch -.->|"Results"| TokenGen
    BrowseWeb -.->|"Results"| TokenGen
    
    ToolDetect --> ToolMask
    TokenGen --> FinalResp
    TokenGen --> ToolTrace
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:75-83](), [rl/open-instruct/README.md:76-89]()

---

## Environment Configuration

### Required Environment Variables

The training system requires several environment variables to be set:

```bash
# API Keys (store in .env file)
export WANDB_API_KEY=xxx          # Weights & Biases for tracking
export OPENAI_API_KEY=xxx         # GPT-4.1-mini for rubric judging
export SERPER_API_KEY=xxx         # Google search API
export S2_API_KEY=xxx             # Semantic Scholar API
export JINA_API_KEY=xxx           # Optional: JINA browser API

# Training Configuration
export CRAWL4AI_BLOCKLIST_PATH=/path/to/blocklist.txt
export MCP_MAX_CONCURRENT_CALLS=512
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1
export RUBRIC_JUDGE_MODEL=gpt-4.1-mini
export MCP_CACHE_DIR=.cache-${RANDOM}
export MCP_TRANSPORT_PORT=8003
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:7-24](), [rl/open-instruct/README.md:29-36]()

### Dependency Management

The system uses `uv` for dependency management:

```bash
# Install all dependencies
uv sync

# Run training with extra compile dependencies
uv run --extra compile python open_instruct/grpo_fast.py ...
```

**Key Dependencies:**

| Package | Purpose |
|---------|---------|
| `deepspeed==0.15.4` | Distributed training with ZeRO-3 optimization |
| `ray[default]>=2.44.1` | Multi-node orchestration |
| `vllm>=0.8.5.post1` | High-throughput LLM inference |
| `transformers>=4.52.4` | Model loading and tokenization |
| `wandb==0.18.1` | Experiment tracking |
| `litellm` | Unified LLM API for rubric judge |
| `dr-agent>=0.1.0` | MCP tool integration |

**Sources:** [rl/open-instruct/README.md:24-27]()

---

## Resource Requirements

### Full-Scale Training Configuration

The default `train_dr_tulu.sh` configuration requires:

| Resource | Specification |
|----------|--------------|
| Nodes | 2 (1 head + 1 worker) |
| GPUs per Node | 8 (e.g., 8× H100 80GB or A100 80GB) |
| GPUs Total | 16 |
| Learners | 8 (4 per node) |
| vLLM Engines | 8 (4 per node) |
| DeepSpeed Stage | ZeRO-3 |
| Network | InfiniBand or high-speed interconnect |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:63-67]()

### Mini Test Configuration

The `train_dr_tulu_mini_base.sh` script enables testing on a single GPU:

| Resource | Specification |
|----------|--------------|
| Nodes | 1 |
| GPUs | 1 |
| Learners | 1 |
| vLLM Engines | 1 |
| Model | Qwen/Qwen3-0.6B |
| GPU Memory Utilization | 0.3 (30%) |
| Special Flags | `--single_gpu_mode True`, `--vllm_sync_backend gloo` |

This configuration is useful for validating your setup before attempting distributed training.

**Sources:** [rl/open-instruct/train_dr_tulu_mini_base.sh:1-67](), [rl/open-instruct/README.md:69-74]()

### Software Requirements

- Python 3.10 or 3.11 (Python 3.12 not supported)
- CUDA-compatible GPU drivers
- Ray cluster with head and worker nodes
- Docker (optional but recommended)

**Sources:** [rl/open-instruct/README.md:40-43]()

---

## Getting Started

To begin training:

1. **Install dependencies**: See [Environment Setup](#3.1)
2. **Set up Ray cluster**: Initialize head and worker nodes
3. **Configure training**: Set environment variables in `train_dr_tulu.sh`
4. **Launch training**: Execute `python open_instruct/grpo_fast.py` with appropriate arguments
5. **Monitor progress**: Track metrics in WandB or TensorBoard

For detailed setup instructions, see [Setting Up Training](#4.3).

**Sources:** [rl/open-instruct/README.md:12-48]()

---

# Page: Environment Setup and Configuration

# Environment Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/README.md](rl/open-instruct/README.md)
- [rl/open-instruct/convert_rar_data.py](rl/open-instruct/convert_rar_data.py)
- [rl/open-instruct/train_dr_tulu_mini_base.sh](rl/open-instruct/train_dr_tulu_mini_base.sh)

</details>



This document covers the installation and configuration of the RL training environment for DR-Tulu. It includes dependency management, environment variable setup, Ray cluster configuration, and optional Docker deployment. For information about the training pipeline itself, see [Training Pipeline and GRPO Algorithm](#3.2). For details on running agent workflows outside of training, see [Installation and Configuration](#2.1).

## Overview

The RL training system is located in the `rl/open-instruct` directory and requires:
- Python dependency management via `uv`
- External API keys for search and browsing tools
- Ray cluster setup for distributed training
- Optional Docker containerization

The setup process ensures that all components—including vLLM engines, MCP servers, and Ray workers—can communicate effectively across multiple GPUs and nodes.

## Directory Structure

```mermaid
graph TB
    subgraph "rl/open-instruct/"
        README["README.md<br/>(Setup Instructions)"]
        
        subgraph "Configuration"
            ENV[".env<br/>(API Keys)"]
            PyProject["pyproject.toml<br/>(uv Dependencies)"]
            Docker["Dockerfile"]
        end
        
        subgraph "Training Scripts"
            TrainMain["train_dr_tulu.sh<br/>(Full Training)"]
            TrainMini["train_dr_tulu_mini_base.sh<br/>(Test Training)"]
            GRPO["open_instruct/grpo_fast.py<br/>(Core Training Logic)"]
        end
        
        subgraph "Config Files"
            RaySetup["configs/beaker_configs/<br/>ray_node_setup.sh"]
            SystemPrompts["open_instruct/search_utils/<br/>system_prompts/"]
        end
        
        subgraph "Data Utilities"
            ConvertData["convert_rar_data.py<br/>(RaR Data Conversion)"]
        end
    end
    
    ENV --> TrainMain
    ENV --> TrainMini
    PyProject --> README
    Docker --> PyProject
    
    TrainMain --> GRPO
    TrainMini --> GRPO
    
    RaySetup -.->|"Reference"| TrainMain
    SystemPrompts --> GRPO
```

**Sources:** [rl/open-instruct/README.md:1-90](), [rl/open-instruct/train_dr_tulu_mini_base.sh:1-67]()

## Installation Steps

### 1. Clone Repository

```bash
git clone https://github.com/rlresearch/dr-tulu.git
cd dr-tulu/rl/open-instruct
```

### 2. Install Dependencies with uv

The project uses `uv` for fast, deterministic dependency management:

```bash
uv sync
```

This command reads `pyproject.toml` and installs all required packages including:
- PyTorch and transformers
- Ray for distributed orchestration
- vLLM for inference
- DeepSpeed for training optimization
- dr-agent-lib for tool integration

**Sources:** [rl/open-instruct/README.md:24-27]()

### 3. Configure Environment Variables

Create a `.env` file with required API keys:

```bash
touch .env
echo "S2_API_KEY=xxx" >> .env
echo "SERPER_API_KEY=xxx" >> .env
echo "JINA_API_KEY=xxx" >> .env
```

#### Core Environment Variables

| Variable | Purpose | Required | Default |
|----------|---------|----------|---------|
| `S2_API_KEY` | Semantic Scholar API access | Yes | None |
| `SERPER_API_KEY` | Google Search API via Serper | Yes | None |
| `JINA_API_KEY` | Jina web content extraction | Optional* | None |
| `OPENAI_API_KEY` | GPT-4 for rubric generation | Yes (training) | None |
| `WANDB_API_KEY` | Weights & Biases logging | Optional | None |

*Note: Original training used crawl4ai instead of Jina. See [Web Crawling Configuration](#web-crawling-configuration) below.

**Sources:** [rl/open-instruct/README.md:29-36]()

#### Training-Specific Environment Variables

These variables are typically set in training scripts like `train_dr_tulu_mini_base.sh`:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `CRAWL4AI_BLOCKLIST_PATH` | Path to crawl4ai URL blocklist | `/stage/rl-rag-mcp/utils/crawl4ai_block_list.txt` |
| `MCP_MAX_CONCURRENT_CALLS` | Max concurrent MCP tool calls | `512` |
| `VLLM_ALLOW_LONG_MAX_MODEL_LEN` | Allow extended context lengths | `1` |
| `RUBRIC_JUDGE_MODEL` | Model for adaptive rubric generation | `gpt-4.1-mini` |
| `MCP_CACHE_DIR` | Cache directory for MCP server | `.cache-${RANDOM}` |
| `MCP_TRANSPORT_PORT` | Port for MCP HTTP transport | `8003` |

**Sources:** [rl/open-instruct/train_dr_tulu_mini_base.sh:8-13]()

### Web Crawling Configuration

The system supports two approaches for web content extraction:

**Option 1: crawl4ai (Original Training)**
- Direct crawling from your IP address
- Requires `CRAWL4AI_BLOCKLIST_PATH` to filter problematic sites
- Configuration in [open_instruct/search_utils/mcp_tools.py:117-]()
- May benefit from proxy server (used in original training)

**Option 2: Jina API**
- API-based web content extraction
- Requires valid `JINA_API_KEY`
- Change `browse_webpage` tool to `JinaBrowseTool` in `MCP_TOOL_REGISTRY`
- May require additional code modifications

**Sources:** [rl/open-instruct/README.md:38-38]()

## Ray Cluster Setup

The RL training system uses Ray for distributed orchestration across multiple nodes and GPUs. The standard configuration requires 2 nodes with 8 GPUs each, though single-GPU test training is also supported.

### Ray Architecture

```mermaid
graph TB
    subgraph "Head Node"
        RayHead["ray start --head<br/>--port=8888<br/>--dashboard-host=0.0.0.0"]
        Dashboard["Ray Dashboard<br/>(Port 8888)"]
        HeadResources["GPU 0-7<br/>(8 GPUs)"]
    end
    
    subgraph "Worker Node(s)"
        RayWorker["ray start<br/>--address=HEAD_IP:8888<br/>--block"]
        WorkerResources["GPU 0-7<br/>(8 GPUs)"]
    end
    
    subgraph "Training Job"
        GRPOScript["grpo_fast.py"]
        
        subgraph "Ray Actors"
            Learners["PolicyTrainerRayProcess<br/>(4-8 Trainers)"]
            VLLMEngines["vLLM Engines<br/>(4-8 Engines)"]
            ToolActors["ToolActor<br/>(MCP Integration)"]
        end
    end
    
    RayHead --> Dashboard
    RayHead --> HeadResources
    RayWorker --> RayHead
    RayWorker --> WorkerResources
    
    GRPOScript --> RayHead
    GRPOScript --> Learners
    GRPOScript --> VLLMEngines
    GRPOScript --> ToolActors
    
    Learners --> HeadResources
    Learners --> WorkerResources
    VLLMEngines --> HeadResources
    VLLMEngines --> WorkerResources
```

**Sources:** [rl/open-instruct/README.md:49-61]()

### Head Node Setup

On the primary machine, start the Ray head node:

```bash
ray start --head --port=8888 --dashboard-host=0.0.0.0
```

This command:
- Initializes Ray with head node capabilities
- Opens port 8888 for worker connections
- Exposes dashboard on all interfaces for monitoring

### Worker Node Setup

On each worker machine (must be reachable from head node):

```bash
ray start --address="{HEAD_IP}:8888" --block --dashboard-host=0.0.0.0
```

Replace `{HEAD_IP}` with the IP address of the head node. The `--block` flag keeps the process running in the foreground.

**Network Requirements:**
- Head node and worker nodes must have bidirectional network connectivity
- Port 8888 must be accessible between nodes
- Dashboard ports should be accessible for monitoring

**Sources:** [rl/open-instruct/README.md:52-59]()

### Verifying Ray Cluster

After setting up nodes, verify the cluster:

```bash
ray status
```

Expected output should show:
- All nodes connected
- Total GPU count (e.g., 16 GPUs for 2-node setup)
- Available resources per node

## Training Execution

Once the Ray cluster is configured, run training:

```bash
export OPENAI_API_KEY=xxx
export WANDB_API_KEY=xxx

python open_instruct/grpo_fast.py \
    --exp_name dr-tulu-experiment \
    --model_name_or_path meta-llama/Llama-3.1-8B \
    ...
```

The `train_dr_tulu.sh` script provides a complete example with all parameters. **Note:** This script requires modification for your environment—it will not work out of the box.

**Sources:** [rl/open-instruct/README.md:61-68]()

## Single-GPU Test Training

To verify your setup without distributed training, use the mini test script:

```bash
./train_dr_tulu_mini_base.sh
```

This script:
- Uses `Qwen/Qwen3-0.6B` model (small for testing)
- Requires only 1 GPU
- Sets `--single_gpu_mode True`
- Configures minimal resource requirements

Key settings for single-GPU mode from [train_dr_tulu_mini_base.sh:48-52]():

```bash
--num_learners_per_node 1 \
--vllm_num_engines 1 \
--single_gpu_mode True \
--vllm_gpu_memory_utilization 0.3 \
--vllm_tensor_parallel_size 1
```

This mode is useful for:
- Verifying installation correctness
- Testing MCP tool integration
- Debugging training configurations
- Learning the system before scaling up

**Sources:** [rl/open-instruct/README.md:70-74](), [rl/open-instruct/train_dr_tulu_mini_base.sh:1-67]()

## Docker Setup (Optional)

The repository includes a Dockerfile for containerized deployment:

```bash
docker build -t dr-tulu-rl .
```

The Docker image bundles:
- Python environment with all dependencies
- uv package manager
- Ray and DeepSpeed libraries
- dr-agent-lib for tool integration

This approach is useful for:
- Reproducible environments across machines
- Simplified deployment on cloud platforms
- Isolation from host system dependencies

**Sources:** [rl/open-instruct/README.md:40-43]()

## MCP Server Verification

The Model Context Protocol (MCP) server provides tool integration during training. It's critical to verify it's running correctly.

### Debugging MCP

Check MCP server logs during training. Successful tool calls look like:

```
(ToolActor pid=500031) Using MCP tool:  google_search
(ToolActor pid=500031) Using MCP tool:  snippet_search
(ToolActor pid=500031) MCP snippet_search Tool Error: No results found for the query.
(ToolActor pid=500031) Returning error output anyway.
(ToolActor pid=500031) Using MCP tool:  google_search
```

### Common Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Port binding failure | MCP server fails to start | Check `MCP_TRANSPORT_PORT` is available |
| No tool calls logged | Training runs but no "(ToolActor)" logs | Verify MCP server command in training script |
| Consistent tool errors | All queries return errors | Check API keys in `.env` file |
| Intermittent tool errors | Some queries fail | Normal behavior—tools may not find results |

**Important:** Intermittent tool errors (like "No results found") are normal and expected. Only consistent errors across all queries indicate misconfiguration.

**Sources:** [rl/open-instruct/README.md:76-90]()

## Environment Variable Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>API Keys"]
        ShellExport["Shell exports<br/>OPENAI_API_KEY<br/>WANDB_API_KEY"]
        TrainingScript["train_dr_tulu*.sh<br/>MCP_* variables<br/>VLLM_* variables"]
    end
    
    subgraph "Python Process"
        GRPOFast["grpo_fast.py<br/>Reads env vars"]
    end
    
    subgraph "Ray Actors"
        PolicyTrainer["PolicyTrainerRayProcess<br/>DeepSpeed config"]
        VLLMEngine["vLLM Engine<br/>VLLM_* settings"]
        ToolActor["ToolActor<br/>MCP config + API keys"]
    end
    
    subgraph "External Services"
        MCPServer["MCP Server<br/>Port MCP_TRANSPORT_PORT"]
        WANDB["Weights & Biases<br/>WANDB_API_KEY"]
        OpenAI["OpenAI API<br/>OPENAI_API_KEY"]
        SearchAPIs["Search APIs<br/>SERPER/S2/JINA"]
    end
    
    EnvFile --> GRPOFast
    ShellExport --> GRPOFast
    TrainingScript --> GRPOFast
    
    GRPOFast --> PolicyTrainer
    GRPOFast --> VLLMEngine
    GRPOFast --> ToolActor
    
    ToolActor --> MCPServer
    MCPServer --> SearchAPIs
    PolicyTrainer --> WANDB
    ToolActor --> OpenAI
```

**Sources:** [rl/open-instruct/README.md:29-36](), [rl/open-instruct/train_dr_tulu_mini_base.sh:8-13]()

## Data Preparation

### Converting RaR Datasets

The `convert_rar_data.py` script converts RaR (Retrieval-Augmented Reasoning) datasets to DR-Tulu format:

```bash
uv run python convert_rar_data.py --hf_org <your_hf_username>
```

This converts:
- `anisha2102/RaR-Medicine-20k-o3-mini` → `<your_hf_org>/RaR-Medicine-20k-o3-mini-converted`
- `anisha2102/RaR-Science-20k-o3-mini` → `<your_hf_org>/RaR-Science-20k-o3-mini-converted`

The conversion process from [convert_rar_data.py:6-40]():
1. Loads original RaR dataset
2. Extracts rubrics from each example
3. Reformats to DR-Tulu schema with `messages` and `ground_truth` fields
4. Uploads to Hugging Face Hub as private dataset

These converted datasets can then be added to training via the `--dataset_mixer_list` parameter.

**Sources:** [rl/open-instruct/convert_rar_data.py:1-52](), [rl/open-instruct/README.md:11-14]()

## System Requirements

### Hardware Requirements

| Configuration | Minimum | Recommended |
|---------------|---------|-------------|
| GPUs | 1 (test mode) | 16 (2 nodes × 8 GPUs) |
| GPU Memory | 24 GB | 40-80 GB per GPU |
| System RAM | 32 GB | 256 GB per node |
| Network | N/A (single GPU) | Low-latency inter-node |

### Software Requirements

- **Python:** 3.10+
- **CUDA:** Compatible with PyTorch and vLLM
- **Operating System:** Linux (tested on Ubuntu 20.04+)
- **Package Manager:** uv (installed automatically via `uv sync`)

## Configuration File Reference

### Key Files

- **`pyproject.toml`**: Python dependencies and project metadata
- **`.env`**: API keys and secrets (not version controlled)
- **`train_dr_tulu.sh`**: Full training configuration (2 nodes, 16 GPUs)
- **`train_dr_tulu_mini_base.sh`**: Single-GPU test configuration
- **`configs/beaker_configs/ray_node_setup.sh`**: Ray cluster setup reference

### Training Script Parameters

The training scripts set numerous parameters for `grpo_fast.py`. Key configuration areas:

| Parameter Group | Examples |
|-----------------|----------|
| Model | `--model_name_or_path`, `--response_length`, `--max_token_length` |
| Dataset | `--dataset_mixer_list`, `--dataset_mixer_eval_list` |
| GRPO | `--beta`, `--num_samples_per_prompt_rollout`, `--kl_estimator` |
| Rewards | `--apply_adaptive_rubric_reward`, `--apply_verifiable_reward` |
| Distributed | `--num_learners_per_node`, `--vllm_num_engines`, `--deepspeed_stage` |
| Tools | `--max_tool_calls`, `--mcp_tool_names`, `--mcp_server_command` |

For detailed parameter documentation, see [Training Configuration and Hyperparameters](#5.3).

**Sources:** [rl/open-instruct/train_dr_tulu_mini_base.sh:15-67]()

## Next Steps

After completing environment setup:
1. **Verify installation** using `train_dr_tulu_mini_base.sh`
2. **Learn the training pipeline** in [Training Pipeline and GRPO Algorithm](#3.2)
3. **Understand reward systems** in [Reward Systems](#3.3)
4. **Explore distributed training** in [Distributed Training Architecture](#3.5)

---

# Page: Training Pipeline and GRPO Algorithm

# Training Pipeline and GRPO Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/open_instruct/grpo_fast.py](rl/open-instruct/open_instruct/grpo_fast.py)
- [rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py](rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py)
- [rl/open-instruct/train_dr_tulu.sh](rl/open-instruct/train_dr_tulu.sh)

</details>



This document describes the reinforcement learning training pipeline for DR-Tulu, focusing on the GRPO (Group Relative Policy Optimization) algorithm implementation, the asynchronous training architecture, and the interaction between generation, reward computation, and policy updates.

For information about setting up the training environment and Ray cluster configuration, see [Environment Setup and Configuration](#3.1). For details on the reward systems and adaptive rubrics, see [Reward Systems](#3.3). For distributed training architecture details, see [Distributed Training Architecture](#3.5).

## Overview

The training pipeline implements an asynchronous three-thread architecture where response generation (step N+1), reward computation (step N), and policy training (step N-1) occur in parallel. The system uses Ray for distributed orchestration, vLLM for efficient inference, DeepSpeed for distributed training, and implements the GRPO algorithm for policy optimization.

**Key Components:**
- **Entry Point**: `train_dr_tulu.sh` launches the training job with configuration parameters
- **Main Coordinator**: `grpo_fast.py` orchestrates the entire training pipeline
- **Policy Trainer**: `PolicyTrainerRayProcess` manages model updates using DeepSpeed
- **Generation Engines**: Multiple vLLM engines generate responses in parallel
- **Reward System**: Computes rewards using verifiable rewards, format rewards, and adaptive rubrics

## Asynchronous Training Architecture

The training pipeline uses three concurrent threads that form an asynchronous pipeline, allowing overlapping computation to maximize GPU utilization.

### Three-Thread Pipeline

```mermaid
graph TB
    subgraph "Main Coordinator Thread"
        Main["main() in grpo_fast.py"]
        PromptSampler["ShufflingIterator<br/>Dataset Sampling"]
        ParamPromptQ["param_prompt_Q<br/>Queue"]
        PackedSeqQ["packed_sequences_Q<br/>Queue"]
        InferenceQ["inference_results_Q<br/>Queue"]
        QueriesPromptQ["queries_prompt_Q<br/>Queue"]
    end
    
    subgraph "Generation Thread"
        GenThread["vllm_generate_thread()<br/>lines 1175-1259"]
        VLLMEngines["vLLM Engines<br/>4-8 instances"]
        GenWait["Wait for<br/>param_prompt_Q"]
        GenProduce["Put results in<br/>inference_results_Q"]
    end
    
    subgraph "Data Preparation Thread"
        DataThread["data_preparation_thread()<br/>lines 1261-1660"]
        RewardFn["reward_fn()<br/>Compute Rewards"]
        PackSeq["pack_sequences()<br/>Packing & Collation"]
        DataWait["Wait for<br/>queries_prompt_Q<br/>inference_results_Q"]
        DataProduce["Put results in<br/>packed_sequences_Q"]
    end
    
    subgraph "Policy Training (Ray Actors)"
        PolicyGroup["PolicyTrainerRayProcess<br/>lines 608-1117"]
        DSModel["DeepSpeed Model<br/>ZeRO Stage 3"]
        RefPolicy["Reference Policy<br/>KL Computation"]
        TrainWait["Wait for<br/>packed_sequences_Q"]
        Broadcast["Broadcast weights<br/>to vLLM engines"]
    end
    
    Main --> PromptSampler
    PromptSampler -->|"Prompts for step N+1"| ParamPromptQ
    PromptSampler -->|"Prompts for step N"| QueriesPromptQ
    
    ParamPromptQ --> GenWait
    GenWait --> GenThread
    GenThread --> VLLMEngines
    VLLMEngines --> GenProduce
    GenProduce --> InferenceQ
    
    QueriesPromptQ --> DataWait
    InferenceQ --> DataWait
    DataWait --> DataThread
    DataThread --> RewardFn
    RewardFn --> PackSeq
    PackSeq --> DataProduce
    DataProduce --> PackedSeqQ
    
    PackedSeqQ --> TrainWait
    TrainWait --> PolicyGroup
    PolicyGroup --> DSModel
    PolicyGroup --> RefPolicy
    DSModel --> Broadcast
    Broadcast --> VLLMEngines
    
    Broadcast -->|"Repeat for next step"| Main
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:1756-2205]()

### Async Mode Timeline

In async mode (`async_mode=True`, `async_steps=1`), the pipeline operates with a one-step delay between generation and training:

```mermaid
gantt
    title Async Training Pipeline Timeline
    dateFormat X
    axisFormat %s
    
    section Step 1
    Generate Responses :g1, 0, 30
    Compute Rewards :r1, 30, 50
    
    section Step 2
    Generate Responses :g2, 30, 60
    Compute Rewards :r2, 60, 80
    Train on Step 1 :t1, 50, 100
    
    section Step 3
    Generate Responses :g3, 60, 90
    Compute Rewards :r3, 90, 110
    Train on Step 2 :t2, 80, 130
    
    section Step 4
    Generate Responses :g4, 90, 120
    Compute Rewards :r4, 120, 140
    Train on Step 3 :t3, 110, 160
```

**Key Insight**: While training on step N, the system is already generating responses for step N+2. This means the policy used for generation is one step behind the trained policy, similar to Cleanba's async architecture.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:236-240](), [rl/open-instruct/open_instruct/grpo_fast.py:1175-1259]()

## GRPO Algorithm Implementation

GRPO (Group Relative Policy Optimization) is a policy gradient algorithm that computes advantages by comparing multiple samples from the same prompt, eliminating the need for a separate value function.

### Algorithm Overview

```mermaid
graph TB
    subgraph "1. Rollout Generation"
        Prompts["Sample N prompts<br/>from dataset"]
        GenK["Generate K responses<br/>per prompt"]
        Responses["N×K total responses"]
    end
    
    subgraph "2. Reward Computation"
        VerifyReward["Verifiable Rewards<br/>Ground truth matching"]
        AdaptiveRubric["Adaptive Rubrics<br/>LLM-based scoring"]
        FormatReward["Format Rewards<br/>R1/RL-RAG style"]
        TotalReward["Total Reward<br/>per response"]
    end
    
    subgraph "3. Advantage Calculation"
        GroupRewards["Group responses<br/>by prompt"]
        ComputeMean["Compute mean reward<br/>per group"]
        ComputeStd["Compute std reward<br/>per group"]
        Normalize["Advantage =<br/>(reward - mean) / std"]
    end
    
    subgraph "4. Policy Update"
        FilterZeroStd["Filter groups<br/>with std=0"]
        PackSeq["Pack sequences<br/>to pack_length"]
        ComputeLoss["Compute GRPO loss<br/>with KL penalty"]
        UpdatePolicy["Update policy<br/>with DeepSpeed"]
    end
    
    Prompts --> GenK
    GenK --> Responses
    Responses --> VerifyReward
    Responses --> AdaptiveRubric
    Responses --> FormatReward
    VerifyReward --> TotalReward
    AdaptiveRubric --> TotalReward
    FormatReward --> TotalReward
    TotalReward --> GroupRewards
    GroupRewards --> ComputeMean
    GroupRewards --> ComputeStd
    ComputeMean --> Normalize
    ComputeStd --> Normalize
    Normalize --> FilterZeroStd
    FilterZeroStd --> PackSeq
    PackSeq --> ComputeLoss
    ComputeLoss --> UpdatePolicy
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:1261-1660](), [rl/open-instruct/open_instruct/grpo_fast.py:864-1032]()

### Key Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_unique_prompts_rollout` | 32 | Number of unique prompts per rollout |
| `num_samples_per_prompt_rollout` | 8 | Samples generated per prompt (K) |
| `beta` | 0.001 | KL penalty coefficient |
| `kl_estimator` | "kl3" | KL estimator type (kl1/kl2/kl3/kl4) |
| `clip_lower` | 0.2 | Lower clipping bound for policy ratio |
| `clip_higher` | 0.2 | Upper clipping bound for policy ratio |
| `advantage_normalization_type` | "standard" | Type of advantage normalization |
| `temperature` | 1.0 | Sampling temperature for generation |
| `response_length` | 16384 | Maximum response length in tokens |
| `pack_length` | 18500 | Maximum packed sequence length |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:1-84](), [rl/open-instruct/open_instruct/grpo_fast.py:144-269]()

### Advantage Normalization

The system supports three types of advantage normalization:

1. **Standard Normalization** (default):
   ```
   advantage = (reward - mean_reward) / (std_reward + 1e-8)
   ```

2. **Centered Normalization**:
   ```
   advantage = reward - mean_reward
   ```

3. **Margin Normalization**:
   ```
   calibrated_mean = mean + bias * max_possible_score
   advantage = (reward - calibrated_mean) / (std_reward + 1e-8)
   ```

The normalization is computed per prompt group, ensuring that the advantage reflects how much better/worse each response is compared to other responses for the same prompt.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:1357-1377](), [rl/open-instruct/open_instruct/grpo_fast.py:263-267]()

## PolicyTrainerRayProcess

The `PolicyTrainerRayProcess` is a Ray actor that manages the policy model, reference policy, and training updates using DeepSpeed.

### Initialization and Model Loading

```mermaid
graph TB
    subgraph "PolicyTrainerRayProcess.from_pretrained()"
        InitDS["Initialize DeepSpeed<br/>distributed"]
        DSConfig["Create DeepSpeed<br/>config (ZeRO-3)"]
        LoadPolicy["Load policy model<br/>AutoModelForCausalLM"]
        DisableDropout["Disable dropout<br/>in model"]
        GradCheck["Enable gradient<br/>checkpointing"]
        CreateOptim["Create AdamW<br/>optimizer"]
        CreateSched["Create learning rate<br/>scheduler"]
        InitModel["DeepSpeed initialize<br/>model + optimizer"]
    end
    
    subgraph "Reference Policy Setup"
        LoadRef["Load reference policy<br/>from same checkpoint"]
        InitRefDS["Initialize with<br/>DeepSpeed (eval mode)"]
        SetEval["Set to eval() mode"]
    end
    
    subgraph "Checkpoint Loading"
        CheckDir["Check if checkpoint<br/>state_dir exists"]
        LoadCheckpoint["Load checkpoint<br/>with optimizer states"]
        SetStep["Set optimization_steps_done<br/>from checkpoint"]
    end
    
    InitDS --> DSConfig
    DSConfig --> LoadPolicy
    LoadPolicy --> DisableDropout
    DisableDropout --> GradCheck
    GradCheck --> CreateOptim
    CreateOptim --> CreateSched
    CreateSched --> InitModel
    
    InitModel --> LoadRef
    LoadRef --> InitRefDS
    InitRefDS --> SetEval
    
    InitModel --> CheckDir
    CheckDir --> LoadCheckpoint
    LoadCheckpoint --> SetStep
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:610-743]()

### Training Step Implementation

The `train()` method implements the core GRPO training logic:

```mermaid
graph TB
    subgraph "Input Preparation"
        MoveTensors["Move tensors to<br/>GPU device"]
        CalcAccumSteps["Calculate accumulation<br/>steps"]
        RemoveLeftover["Remove leftover samples<br/>for even batching"]
    end
    
    subgraph "Reference Policy Logprobs"
        RefLoop["Loop through<br/>all sequences"]
        RefForward["Forward pass on<br/>reference policy"]
        MaskTool["Mask tool tokens<br/>if enabled"]
        StoreRefLogprob["Store ref_logprobs<br/>for KL computation"]
    end
    
    subgraph "Training Loop"
        EpochLoop["For each epoch"]
        MBLoop["For each minibatch"]
        PolicyForward["Forward pass on<br/>policy model"]
        CalcRatio["Calculate ratio =<br/>exp(new_logprob - old_logprob)"]
        CalcPGLoss["Calculate policy gradient<br/>loss with clipping"]
        CalcKL["Calculate KL divergence<br/>from reference"]
        CalcTotalLoss["Total loss =<br/>PG_loss + beta * KL"]
        Backward["model.backward(loss)"]
        Step["model.step()"]
    end
    
    subgraph "Metrics Collection"
        CollectKL["Collect KL stats"]
        CollectPG["Collect PG loss stats"]
        CollectRatio["Collect ratio stats"]
        ReturnMetrics["Return metrics dict"]
    end
    
    MoveTensors --> CalcAccumSteps
    CalcAccumSteps --> RemoveLeftover
    RemoveLeftover --> RefLoop
    RefLoop --> RefForward
    RefForward --> MaskTool
    MaskTool --> StoreRefLogprob
    StoreRefLogprob --> EpochLoop
    EpochLoop --> MBLoop
    MBLoop --> PolicyForward
    PolicyForward --> CalcRatio
    CalcRatio --> CalcPGLoss
    CalcPGLoss --> CalcKL
    CalcKL --> CalcTotalLoss
    CalcTotalLoss --> Backward
    Backward --> Step
    Step --> CollectKL
    CollectKL --> CollectPG
    CollectPG --> CollectRatio
    CollectRatio --> ReturnMetrics
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:864-1032]()

### GRPO Loss Function

The GRPO loss combines policy gradient loss with KL divergence penalty:

```python
# Policy gradient loss with clipping (lines 963-967)
pg_losses = -advantages * ratio
pg_losses2 = -advantages * torch.clamp(ratio, 1.0 - clip_lower, 1.0 + clip_higher)
pg_loss_max = torch.max(pg_losses, pg_losses2)

# KL divergence (lines 972-984)
ref_logprobs_diff = (new_logprobs - ref_logprobs).clamp(-40.0, 40.0)
if kl_estimator == "kl3":
    kl = torch.expm1(-ref_logprobs_diff) + ref_logprobs_diff  # numerically stable

# Total loss (line 987)
loss = masked_mean(pg_loss_max + (beta * kl), response_mask)
```

The KL estimator `kl3` is preferred for numerical stability. The loss is masked to only compute over response tokens (excluding prompt tokens).

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:960-987]()

## Generation Pipeline

The generation pipeline uses multiple vLLM engines to generate responses in parallel across distributed GPUs.

### vLLM Engine Setup

```mermaid
graph LR
    subgraph "vLLM Engine Creation"
        CreateEngines["create_vllm_engines()"]
        PG["PlacementGroup<br/>Ray scheduling"]
        VLLMEngine1["VLLMEngine 1<br/>GPU bundle 0"]
        VLLMEngine2["VLLMEngine 2<br/>GPU bundle 1"]
        VLLMEngineN["VLLMEngine N<br/>GPU bundle N-1"]
    end
    
    subgraph "Engine Configuration"
        ModelPath["model_name_or_path"]
        TensorParallel["tensor_parallel_size"]
        MaxTokens["max_model_len"]
        GPUMemUtil["gpu_memory_utilization"]
        PrefixCache["enable_prefix_caching"]
    end
    
    subgraph "Tool Integration"
        ToolProxy["ToolProxy<br/>MCP integration"]
        SystemPrompt["System prompt<br/>with tool instructions"]
        MCPParser["MCP parser<br/>v20250824"]
    end
    
    CreateEngines --> PG
    PG --> VLLMEngine1
    PG --> VLLMEngine2
    PG --> VLLMEngineN
    
    ModelPath --> VLLMEngine1
    TensorParallel --> VLLMEngine1
    MaxTokens --> VLLMEngine1
    GPUMemUtil --> VLLMEngine1
    PrefixCache --> VLLMEngine1
    
    ToolProxy --> VLLMEngine1
    SystemPrompt --> VLLMEngine1
    MCPParser --> VLLMEngine1
```

**Sources:** [rl/open-instruct/open_instruct/vllm_utils3.py](), [rl/open-instruct/open_instruct/grpo_fast.py:1928-2001]()

### Generation Thread

The `vllm_generate_thread()` function coordinates parallel generation across vLLM engines:

| Step | Description | Code Location |
|------|-------------|---------------|
| 1. Wait for prompts | Get prompt token IDs from `param_prompt_Q` | [grpo_fast.py:1236-1239]() |
| 2. Shard prompts | Split prompts evenly across vLLM engines | [grpo_fast.py:1190-1191]() |
| 3. Generate in parallel | Each engine generates responses with Ray futures | [grpo_fast.py:1193-1196]() |
| 4. Gather results | Collect response IDs, finish reasons, masks, tool info | [grpo_fast.py:1198-1218]() |
| 5. Put results | Place in `inference_results_Q` for data preparation | [grpo_fast.py:1243]() |
| 6. Evaluation | Run evaluation if at eval step | [grpo_fast.py:1246-1250]() |

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:1175-1259]()

### Tool Call Handling

When tools are enabled (`--tools mcp`), vLLM engines integrate with the MCP backend to execute tool calls during generation:

```mermaid
sequenceDiagram
    participant VLLMEngine
    participant ToolProxy
    participant MCPBackend
    participant ExternalAPI
    
    VLLMEngine->>VLLMEngine: Generate tokens
    VLLMEngine->>VLLMEngine: Detect tool call tag
    VLLMEngine->>ToolProxy: Execute tool call
    ToolProxy->>MCPBackend: HTTP request to /mcp
    MCPBackend->>ExternalAPI: Execute search/browse
    ExternalAPI-->>MCPBackend: Return results
    MCPBackend-->>ToolProxy: Format results
    ToolProxy-->>VLLMEngine: Tool output text
    VLLMEngine->>VLLMEngine: Append tool output
    VLLMEngine->>VLLMEngine: Continue generation
    
    Note over VLLMEngine: Repeat up to max_tool_calls times
```

Tool call information (masks, counts, timeouts, errors) is tracked and returned with each response for reward computation.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:404-447](), [rl/open-instruct/open_instruct/tool_utils/tool_proxy.py]()

## Data Preparation and Reward Computation

The `data_preparation_thread()` function processes generated responses and prepares training data.

### Data Preparation Pipeline

```mermaid
graph TB
    subgraph "1. Receive Data"
        GetQueries["Get queries from<br/>queries_prompt_Q"]
        GetResponses["Get responses from<br/>inference_results_Q"]
        ExpandPrompts["Expand prompts by<br/>num_samples_per_prompt"]
        DecodeResponses["Decode response<br/>token IDs to text"]
    end
    
    subgraph "2. Reward Computation"
        CallRewardFn["Call reward_fn()<br/>async"]
        VerifiableReward["Verifiable rewards<br/>ground truth check"]
        AdaptiveRubrics["Adaptive rubrics<br/>LLM scoring"]
        FormatReward["Format rewards<br/>R1/RL-RAG"]
        SumRewards["Sum all reward<br/>components"]
    end
    
    subgraph "3. Advantage Calculation"
        ReshapeScores["Reshape scores by<br/>num_samples_per_prompt"]
        ComputeGroupMean["Compute mean per<br/>prompt group"]
        ComputeGroupStd["Compute std per<br/>prompt group"]
        NormalizeAdvantages["Normalize advantages<br/>based on type"]
    end
    
    subgraph "4. Filtering"
        FilterZeroStd["Filter batches with<br/>std = 0"]
        FilterTruncated["Filter truncated<br/>completions (optional)"]
        UpdateIndices["Update response/query<br/>indices"]
    end
    
    subgraph "5. Packing"
        CallPackSeq["Call pack_sequences()"]
        CreateLookup["Create advantage<br/>lookup array"]
        AssignAdvantages["Assign advantages<br/>to packed sequences"]
        PadForWorld["Pad sequences for<br/>world size (optional)"]
    end
    
    subgraph "6. Collation"
        ShardByWorld["Shard data by<br/>world_size"]
        ShufflePerDevice["Shuffle per-device<br/>data"]
        CollateMinibatch["Collate into<br/>minibatches"]
        PutInQueue["Put collated_data in<br/>packed_sequences_Q"]
    end
    
    GetQueries --> ExpandPrompts
    GetResponses --> DecodeResponses
    ExpandPrompts --> CallRewardFn
    DecodeResponses --> CallRewardFn
    CallRewardFn --> VerifiableReward
    CallRewardFn --> AdaptiveRubrics
    CallRewardFn --> FormatReward
    VerifiableReward --> SumRewards
    AdaptiveRubrics --> SumRewards
    FormatReward --> SumRewards
    SumRewards --> ReshapeScores
    ReshapeScores --> ComputeGroupMean
    ReshapeScores --> ComputeGroupStd
    ComputeGroupMean --> NormalizeAdvantages
    ComputeGroupStd --> NormalizeAdvantages
    NormalizeAdvantages --> FilterZeroStd
    FilterZeroStd --> FilterTruncated
    FilterTruncated --> UpdateIndices
    UpdateIndices --> CallPackSeq
    CallPackSeq --> CreateLookup
    CreateLookup --> AssignAdvantages
    AssignAdvantages --> PadForWorld
    PadForWorld --> ShardByWorld
    ShardByWorld --> ShufflePerDevice
    ShufflePerDevice --> CollateMinibatch
    CollateMinibatch --> PutInQueue
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:1261-1660]()

### Sequence Packing

To maximize GPU utilization, multiple sequences are packed into a single training example up to `pack_length`:

```python
# pack_sequences() in rl_utils2.py
def pack_sequences(queries, responses, masks, pack_length, pad_token_id):
    # Combine query + response
    query_responses = [query + response for query, response in zip(queries, responses)]
    
    # Pack sequences greedily into bins of size pack_length
    packed_sequences = []
    current_pack = []
    current_length = 0
    
    for qr in query_responses:
        if current_length + len(qr) <= pack_length:
            current_pack.append(qr)
            current_length += len(qr)
        else:
            # Finalize current pack and start new one
            packed_sequences.append(concatenate_and_pad(current_pack))
            current_pack = [qr]
            current_length = len(qr)
```

Each packed sequence includes:
- `query_responses`: Token IDs
- `tool_masks`: Mask for tool output tokens
- `attention_masks`: Attention mask
- `position_ids`: Position IDs (restarted for each sequence in pack)
- `response_masks`: Indexed by sequence ID (1, 2, 3...) for advantage lookup
- `advantages`: Per-token advantages (looked up via response_masks)

**Sources:** [rl/open-instruct/open_instruct/rl_utils2.py](), [rl/open-instruct/open_instruct/grpo_fast.py:1476-1492]()

### Adaptive Rubric Generation

When `apply_adaptive_rubric_reward=True`, the system generates adaptive rubrics by analyzing response quality patterns:

```mermaid
graph TB
    subgraph "Rubric Generation (async)"
        GroupResponses["Group responses by<br/>prompt (K per group)"]
        ExtractAnswers["Extract answer text<br/>from responses"]
        SubsampleAnswers["Subsample answers if<br/>length limit set"]
        CallLLM["Call LLM to generate<br/>rubrics (parallel)"]
        ParseJSON["Parse rubric JSON<br/>positive/negative"]
    end
    
    subgraph "Rubric Buffer Management"
        UpdateActive["Add new rubrics to<br/>active_rubrics list"]
        CheckMaxActive["Check if exceeds<br/>max_active_rubrics"]
        MoveToInactive["Move oldest to<br/>inactive_rubrics"]
        KeepPersistent["Keep persistent_rubrics<br/>(static) always"]
    end
    
    subgraph "Rubric Application"
        ScoreResponses["Score all responses<br/>against rubrics"]
        WeightedSum["Compute weighted sum<br/>of rubric scores"]
        NormalizeOptional["Normalize per rubric<br/>(optional)"]
        AddToReward["Add to total reward"]
    end
    
    GroupResponses --> ExtractAnswers
    ExtractAnswers --> SubsampleAnswers
    SubsampleAnswers --> CallLLM
    CallLLM --> ParseJSON
    ParseJSON --> UpdateActive
    UpdateActive --> CheckMaxActive
    CheckMaxActive --> MoveToInactive
    MoveToInactive --> KeepPersistent
    KeepPersistent --> ScoreResponses
    ScoreResponses --> WeightedSum
    WeightedSum --> NormalizeOptional
    NormalizeOptional --> AddToReward
```

**Key Parameters:**
- `max_active_rubrics`: Maximum number of active adaptive rubrics (default: 5)
- `use_static_rubrics_as_persistent_rubrics`: Keep static rubrics always active (default: True)
- `normalize_rubric_scores`: Normalize scores per rubric before weighted sum (default: False)
- `use_full_responses_for_adaptive_rubric`: Use full responses vs just answer text (default: True)
- `answer_length_limit_in_words`: Word limit for answer subset when generating rubrics

**Sources:** [rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py:410-467](), [rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py:470-592]()

## Weight Broadcasting

After each training step, the updated policy weights are broadcast from the DeepSpeed trainers to the vLLM engines.

### Broadcast Architecture

```mermaid
graph TB
    subgraph "DeepSpeed Trainers"
        Rank0["Rank 0 Trainer<br/>(Master)"]
        Rank1["Rank 1 Trainer"]
        RankN["Rank N Trainer"]
    end
    
    subgraph "NCCL Communication Group"
        ModelUpdateGroup["model_update_group<br/>NCCL/Gloo backend"]
    end
    
    subgraph "vLLM Engines"
        Engine1["vLLM Engine 1<br/>update_weight()"]
        Engine2["vLLM Engine 2<br/>update_weight()"]
        EngineN["vLLM Engine N<br/>update_weight()"]
    end
    
    subgraph "Weight Gathering (ZeRO-3)"
        GatherParams["GatheredParameters<br/>context manager"]
        AllGather["All-gather sharded<br/>parameters"]
        BroadcastParam["Broadcast each<br/>parameter"]
    end
    
    Rank0 --> GatherParams
    Rank1 --> GatherParams
    RankN --> GatherParams
    GatherParams --> AllGather
    AllGather --> BroadcastParam
    BroadcastParam --> ModelUpdateGroup
    ModelUpdateGroup --> Engine1
    ModelUpdateGroup --> Engine2
    ModelUpdateGroup --> EngineN
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:804-850]()

### Broadcast Implementation

The `broadcast_to_vllm()` method in `PolicyTrainerRayProcess` handles weight synchronization:

```python
def broadcast_to_vllm(self):
    # 1. Clear vLLM prefix cache if enabled
    if self.args.vllm_enable_prefix_caching and rank == 0:
        for engine in self.vllm_engines:
            engine.reset_prefix_cache.remote()
    
    # 2. Gather parameters (for ZeRO-3) and broadcast
    model = self.model.module
    if self.args.gather_whole_model:
        # Gather all parameters at once (faster for small models)
        with deepspeed.zero.GatheredParameters(
            model.parameters(), 
            enabled=self.args.deepspeed_stage == 3
        ):
            for name, param in model.named_parameters():
                # Notify vLLM engines to prepare for this parameter
                if rank == 0:
                    for engine in self.vllm_engines:
                        engine.update_weight.remote(name, dtype, shape)
                # Broadcast parameter to all engines
                if rank == 0:
                    torch.distributed.broadcast(param.data, 0, group=self.model_update_group)
    else:
        # Gather parameters one at a time (for large models)
        for name, param in model.named_parameters():
            with deepspeed.zero.GatheredParameters([param], enabled=True):
                # Same broadcast logic...
```

The `update_weight()` method in vLLM engines receives the broadcasted weights and updates the model:

```python
def update_weight(self, name: str, dtype, shape, empty_cache: bool):
    # Receive parameter via NCCL broadcast
    param = torch.empty(shape, dtype=dtype, device="cuda")
    torch.distributed.broadcast(param, 0, group=self.model_update_group)
    
    # Update the corresponding parameter in vLLM model
    set_weight_attrs(self.model, {name: param})
    
    # Clear CUDA cache after all parameters updated
    if empty_cache:
        torch.cuda.empty_cache()
```

**Broadcasting Modes:**
- **`gather_whole_model=True`**: Gather all parameters at once using a single `GatheredParameters` context. Faster for models ≤8B parameters.
- **`gather_whole_model=False`**: Gather parameters one at a time. Required for large models (70B+) to avoid OOM.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:804-850]()

## Training Step Sequence

The complete sequence for a single training step:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant DS as Dataset Iterator
    participant GenQ as param_prompt_Q
    participant QP as queries_prompt_Q
    participant Gen as Generation Thread
    participant VLLM as vLLM Engines
    participant InfQ as inference_results_Q
    participant Data as Data Prep Thread
    participant PackQ as packed_sequences_Q
    participant Policy as Policy Trainers
    
    Main->>DS: Sample N prompts (step N)
    DS-->>Main: Return prompt token IDs
    Main->>GenQ: Put (params, prompts)
    Main->>QP: Put (prompts, ground_truths)
    
    Note over Gen: Wait for param_prompt_Q
    GenQ-->>Gen: Get prompts
    Gen->>VLLM: Shard and generate (K per prompt)
    VLLM-->>Gen: Return N×K responses + metadata
    Gen->>InfQ: Put (responses, masks, info)
    
    Note over Data: Wait for queries_prompt_Q and inference_results_Q
    QP-->>Data: Get prompts and ground truths
    InfQ-->>Data: Get responses and metadata
    Data->>Data: Decode responses
    Data->>Data: Compute rewards (verifiable + rubric)
    Data->>Data: Calculate advantages per group
    Data->>Data: Filter zero-std groups
    Data->>Data: Pack sequences
    Data->>Data: Shard and collate by world_size
    Data->>PackQ: Put collated_data
    
    Note over Policy: Wait for packed_sequences_Q
    PackQ-->>Policy: Get collated_data
    Policy->>Policy: Move tensors to GPU
    Policy->>Policy: Compute ref_logprobs
    Policy->>Policy: Training loop (epochs × minibatches)
    Policy->>Policy: Compute loss with KL penalty
    Policy->>Policy: Backward + optimizer step
    Policy->>VLLM: Broadcast updated weights
    VLLM-->>Policy: Weights updated
    Policy-->>Main: Training step complete
    
    Main->>Main: Repeat for next step
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:2062-2205]()

## Configuration and Launch

### Training Script

The `train_dr_tulu.sh` script provides the main entry point with all configuration:

```bash
# Model and dataset configuration
model_name=rl-research/DR-Tulu-SFT-8B
dataset_list="rl-research/dr-tulu-rl-data 1.0"

# Environment variables
export RUBRIC_JUDGE_MODEL=gpt-4.1-mini
export MCP_MAX_CONCURRENT_CALLS=512
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1

# Launch training
uv run --extra compile python open_instruct/grpo_fast.py \
    --exp_name ${exp_name} \
    --model_name_or_path ${model_name} \
    --dataset_mixer_list ${dataset_list} \
    --num_samples_per_prompt_rollout 8 \
    --num_unique_prompts_rollout 32 \
    --beta 0.001 \
    --learning_rate 5e-7 \
    --response_length 16384 \
    --pack_length 18500 \
    --deepspeed_stage 3 \
    --num_learners_per_node 4 \
    --vllm_num_engines 4 \
    --vllm_tensor_parallel_size 1 \
    --apply_adaptive_rubric_reward true \
    --max_active_rubrics 5 \
    --tools mcp \
    --max_tool_calls 10
```

**Key Configuration Groups:**
- **Model**: `model_name_or_path`, `model_revision`
- **Dataset**: `dataset_mixer_list`, `dataset_mixer_list_splits`
- **GRPO**: `beta`, `kl_estimator`, `clip_lower`, `clip_higher`, `advantage_normalization_type`
- **Rewards**: `apply_verifiable_reward`, `apply_adaptive_rubric_reward`, `verification_reward`
- **Tools**: `tools`, `max_tool_calls`, `mcp_server_command`, `mcp_tool_names`
- **Distributed**: `num_learners_per_node`, `vllm_num_engines`, `deepspeed_stage`
- **Generation**: `temperature`, `response_length`, `num_samples_per_prompt_rollout`
- **Training**: `learning_rate`, `num_epochs`, `num_mini_batches`, `per_device_train_batch_size`

**Sources:** [rl/open-instruct/train_dr_tulu.sh:1-84]()

### Ray Initialization

The training script initializes Ray for distributed coordination:

```python
# main() in grpo_fast.py
ray.init(address="auto")  # Connect to existing Ray cluster

# Create placement groups for learners and vLLM engines
learner_pg = placement_group(bundles=[
    {"GPU": 1, "CPU": 4} for _ in range(sum(args.num_learners_per_node))
])

vllm_pg = placement_group(bundles=[
    {"GPU": args.vllm_tensor_parallel_size, "CPU": 4} 
    for _ in range(args.vllm_num_engines)
])

# Create model group with PolicyTrainerRayProcess actors
policy_group = ModelGroup(
    pg=learner_pg,
    ray_process_cls=PolicyTrainerRayProcess,
    num_gpus_per_node=args.num_learners_per_node,
    single_gpu_mode=args.single_gpu_mode
)
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:1872-1928]()

---

# Page: Reward Systems

# Reward Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/open_instruct/grpo_fast.py](rl/open-instruct/open_instruct/grpo_fast.py)
- [rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py](rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py)

</details>



## Purpose and Scope

This document describes the reward calculation pipeline used during reinforcement learning training in the DR-Tulu system. It covers the types of rewards applied to model responses, their configuration, and how they are combined to provide training signals. For information about the training algorithms that use these rewards (GRPO and PPO), see [Training Algorithms](#3.2). For details on how tools are integrated into the generation process that produces responses to be rewarded, see [Tool Integration in Training](#3.4).

The reward systems provide scalar feedback signals that guide the policy optimization process. Multiple reward types can be combined additively or used in conjunction to shape model behavior across different dimensions: correctness, format compliance, response quality, and generation completeness.

---

## Reward System Architecture

The reward system consists of multiple independent reward components that can be enabled or disabled via configuration. Each component evaluates a specific aspect of the generated response and contributes to the final reward signal used for policy gradient calculations.

```mermaid
graph TB
    subgraph "Response Generation"
        vLLM[vLLM Engines]
        GenResponse[Generated Response]
        vLLM --> GenResponse
    end
    
    subgraph "Reward Calculation Pipeline"
        GenResponse --> RewardCalc[Reward Calculator]
        
        subgraph "Verifiable Rewards"
            VerifierBuilder[build_all_verifiers]
            LLMJudge[LLM Judge Verifier]
            CodeVerifier[Code Execution Verifier]
            ExactMatch[F1/EM Verifier]
            
            VerifierBuilder --> LLMJudge
            VerifierBuilder --> CodeVerifier
            VerifierBuilder --> ExactMatch
        end
        
        subgraph "Format Rewards"
            R1Format[R1-Style Format]
            RLRAGFormat[RL-RAG Format]
            FormatCheck[soft_format_reward_func]
            GoodOutput[is_a_good_rl_rag_response]
            
            R1Format --> FormatCheck
            RLRAGFormat --> GoodOutput
        end
        
        subgraph "Adaptive Rubrics"
            RubricBuffer[Rubric Buffer]
            RubricJudge[GPT-4.1-mini Judge]
            StaticRubrics[Static Persistent Rubrics]
            ActiveRubrics[Active Rubrics]
            
            RubricBuffer --> ActiveRubrics
            StaticRubrics --> RubricBuffer
            RubricJudge --> RubricBuffer
        end
        
        subgraph "Other Penalties"
            NonStopPenalty[Non-Stop Penalty]
            CitationReward[Citation Reward]
        end
        
        RewardCalc --> VerifierBuilder
        RewardCalc --> FormatCheck
        RewardCalc --> RubricBuffer
        RewardCalc --> NonStopPenalty
        RewardCalc --> CitationReward
    end
    
    subgraph "Advantage Computation"
        FinalReward[Combined Reward]
        AdvCalc[Advantage Calculation]
        
        LLMJudge --> FinalReward
        CodeVerifier --> FinalReward
        ExactMatch --> FinalReward
        FormatCheck --> FinalReward
        GoodOutput --> FinalReward
        RubricJudge --> FinalReward
        NonStopPenalty --> FinalReward
        CitationReward --> FinalReward
        
        FinalReward --> AdvCalc
    end
    
    subgraph "Policy Update"
        AdvCalc --> PolicyLoss[Policy Gradient Loss]
        PolicyLoss --> ModelUpdate[Model Parameter Update]
    end
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:270-311](), [rl/open-instruct/open_instruct/grpo_fast_rubric.py:270-456]()

---

## Reward Types

### Verifiable Rewards

Verifiable rewards provide binary or scalar feedback based on comparison with ground truth data. This is the primary correctness signal for training.

#### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `apply_verifiable_reward` | bool | `True` | Whether to apply verifiable reward |
| `verification_reward` | float | `10.0` | Reward value for correct responses |
| `verifier_strategy` | str | `"judge"` | Strategy for verification: `"f1"`, `"em"`, or `"judge"` |

#### Verifier Types

The system supports multiple verifier implementations, selected based on the dataset and configuration:

1. **LLM Judge Verifier**: Uses an external LLM to evaluate response correctness
   - Configured via `llm_judge_model` (default: `"azure/gpt-4o-mini-standard"`)
   - Parameters: `llm_judge_max_tokens`, `llm_judge_temperature`, `llm_judge_timeout`
   - Implementation: [rl/open-instruct/open_instruct/ground_truth_utils.py]()

2. **Code Execution Verifier**: Executes code and checks against test cases
   - Configured via `code_api_url`
   - Max execution time: `code_max_execution_time`

3. **Exact Match Verifiers**: F1 score or exact match comparison
   - Used for datasets with clear ground truth answers
   - Strategy controlled by `verifier_strategy` parameter

```mermaid
graph LR
    subgraph "Verifier Selection"
        Dataset[Dataset Row]
        SourceKey[DATASET_SOURCE_KEY]
        GroundTruth[GROUND_TRUTHS_KEY]
        
        Dataset --> SourceKey
        Dataset --> GroundTruth
    end
    
    subgraph "build_all_verifiers"
        VerifierFactory["build_all_verifiers()"]
        
        SourceKey --> VerifierFactory
        GroundTruth --> VerifierFactory
    end
    
    subgraph "Verifier Instances"
        LLMJudgeV["LLMJudgeVerifier<br/>(llm_judge_model)"]
        CodeV["CodeVerifier<br/>(code_api_url)"]
        F1V["F1Verifier"]
        EMV["ExactMatchVerifier"]
        
        VerifierFactory --> LLMJudgeV
        VerifierFactory --> CodeV
        VerifierFactory --> F1V
        VerifierFactory --> EMV
    end
    
    subgraph "Reward Application"
        Response[Generated Response]
        ApplyReward["apply_verifiable_reward()"]
        
        LLMJudgeV --> ApplyReward
        CodeV --> ApplyReward
        F1V --> ApplyReward
        EMV --> ApplyReward
        Response --> ApplyReward
        
        RewardValue[Reward Value<br/>0.0 or verification_reward]
        ApplyReward --> RewardValue
    end
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:282-300](), [rl/open-instruct/open_instruct/model_utils.py:apply_verifiable_reward]()

---

### Format Rewards

Format rewards encourage the model to follow specific structural patterns in its responses. Two format reward types are available:

#### R1-Style Format Reward

Rewards responses that follow the R1 reasoning format (typically used for chain-of-thought reasoning).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `apply_r1_style_format_reward` | bool | `False` | Enable R1 format reward |
| `r1_style_format_reward` | float | `1.0` | Reward value for R1 format |
| `additive_format_reward` | bool | `False` | Add to final reward vs. replace |

Implementation uses `soft_format_reward_func()` from [rl/open-instruct/open_instruct/ground_truth_utils.py]().

#### RL-RAG Format Reward

Rewards responses that contain both a valid answer and at least one valid query (for retrieval-augmented generation scenarios).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `apply_rl_rag_format_reward` | bool | `False` | Enable RL-RAG format reward |

Validation uses `is_a_good_rl_rag_response()` from [rl/open-instruct/open_instruct/ground_truth_utils.py]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:271-279]()

---

### Adaptive Rubric Rewards

Adaptive rubric rewards are a sophisticated evaluation system where rubrics (evaluation criteria) are dynamically generated and evolve during training. This system is implemented in `grpo_fast_rubric.py` and provides fine-grained quality assessment beyond binary correctness.

#### Core Concept

Instead of fixed evaluation criteria, the system:
1. Generates rubrics based on actual model outputs
2. Maintains a buffer of active rubrics
3. Evaluates responses against multiple rubrics
4. Updates rubric selection based on effectiveness

```mermaid
graph TB
    subgraph "Rubric Generation"
        Responses["Model Responses<br/>(Batch)"]
        RubricGen["Rubric Generation<br/>(GPT-4.1-mini)"]
        Responses --> RubricGen
    end
    
    subgraph "Rubric Buffer Management"
        NewRubric[New Generated Rubric]
        RubricBuffer["RubricBuffer<br/>(max_active_rubrics)"]
        StaticRubrics[Static Persistent Rubrics]
        ActiveSet[Active Rubrics Set]
        
        RubricGen --> NewRubric
        NewRubric --> RubricBuffer
        StaticRubrics --> RubricBuffer
        RubricBuffer --> ActiveSet
    end
    
    subgraph "Scoring"
        ActiveSet --> Eval[Evaluate Response]
        Response[New Response] --> Eval
        Scores[Per-Rubric Scores]
        Eval --> Scores
    end
    
    subgraph "Normalization"
        Scores --> Normalize["normalize_rubric_scores<br/>(if enabled)"]
        Normalize --> FinalScore[Final Rubric Reward]
    end
    
    subgraph "Buffer Updates"
        FinalScore --> UpdateBuffer["Update Rubric Stats"]
        UpdateBuffer --> RubricBuffer
        Frequency["add_static_rubrics_<br/>to_active_rubrics_<br/>every_n_steps"] --> RubricBuffer
    end
```

#### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `apply_adaptive_rubric_reward` | bool | `False` | Enable adaptive rubrics |
| `use_rubric_buffer` | bool | `False` | Use rubric buffer system |
| `max_active_rubrics` | int | `5` | Maximum active rubrics in buffer |
| `normalize_rubric_scores` | bool | `False` | Normalize scores per rubric |
| `use_static_rubrics_as_persistent_rubrics` | bool | `True` | Keep static rubrics in buffer |
| `add_static_rubrics_to_active_rubrics_every_n_steps` | int | `10` | Frequency to re-add static rubrics |
| `use_full_responses_for_adaptive_rubric` | bool | `True` | Use full responses for rubric generation |
| `answer_length_limit_in_words` | int | `None` | Word limit for rubric generation input |

#### Rubric Judge Configuration

The rubric evaluation uses a separate LLM judge:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm_judge_model` | str | `"azure/gpt-4o-mini-standard"` | Model for rubric evaluation |
| `llm_judge_max_tokens` | int | `2048` | Max tokens for judge |
| `llm_judge_temperature` | float | `1.0` | Sampling temperature for judge |
| `llm_judge_timeout` | int | `60` | Timeout for judge API calls |
| `llm_judge_max_context_length` | int | `2048` | Max context length for judge |

In production (see [rl/open-instruct/train_dr_tulu.sh:14]()), the rubric judge is typically set via environment variable `RUBRIC_JUDGE_MODEL=gpt-4.1-mini`.

#### Rubric Buffer System

The rubric buffer maintains a dynamic set of evaluation criteria:

1. **Static Rubrics**: Fixed rubrics that are always available (if `use_static_rubrics_as_persistent_rubrics=True`)
2. **Dynamic Rubrics**: Generated from model outputs during training
3. **Buffer Management**: Keeps only `max_active_rubrics` most effective rubrics
4. **Periodic Refresh**: Re-adds static rubrics every N steps (controlled by `add_static_rubrics_to_active_rubrics_every_n_steps`)

**Sources:** [rl/open-instruct/open_instruct/grpo_fast_rubric.py:438-456](), [rl/open-instruct/train_dr_tulu.sh:38-42]()

---

### Non-Stop Penalty

The non-stop penalty penalizes responses that exceed the maximum generation length without completing naturally (i.e., without generating an EOS token).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `non_stop_penalty` | bool | `False` | Enable penalty for incomplete generations |
| `non_stop_penalty_value` | float | `0.0` | Penalty value (typically negative) |

This encourages the model to generate concise, complete responses that terminate naturally.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:307-311]()

---

### Citation Rewards

For search-augmented responses, the system can apply rewards based on citation quality and usage.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `no_citation_reward` | bool | `False` | Disable citation rewards |

When citation rewards are enabled (default), responses that properly cite sources from retrieved documents receive additional reward.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:469]()

---

## Reward Composition and Calculation Flow

Rewards are calculated during the data preparation phase of the training loop, between generation and policy update steps. The process follows this sequence:

```mermaid
sequenceDiagram
    participant vLLM as vLLM Engines
    participant DataPrep as Data Preparation Thread
    participant Verifiers as Verifier Suite
    participant Judge as LLM Judge
    participant Buffer as Rubric Buffer
    participant Advantage as Advantage Computation
    
    vLLM->>DataPrep: Generated Responses
    
    DataPrep->>DataPrep: Extract prompt/response
    
    alt Verifiable Reward Enabled
        DataPrep->>Verifiers: Check correctness
        Verifiers->>Judge: Evaluate (if needed)
        Judge-->>Verifiers: Correctness score
        Verifiers-->>DataPrep: verification_reward or 0.0
    end
    
    alt Format Reward Enabled
        DataPrep->>DataPrep: Check format compliance
        DataPrep->>DataPrep: Add format reward
    end
    
    alt Adaptive Rubric Enabled
        DataPrep->>Buffer: Get active rubrics
        Buffer-->>DataPrep: Active rubric set
        DataPrep->>Judge: Evaluate against rubrics
        Judge-->>DataPrep: Per-rubric scores
        DataPrep->>DataPrep: Normalize/combine scores
        DataPrep->>Buffer: Update rubric stats
    end
    
    alt Non-Stop Penalty Enabled
        DataPrep->>DataPrep: Check for EOS token
        DataPrep->>DataPrep: Apply penalty if truncated
    end
    
    DataPrep->>DataPrep: Combine all rewards
    DataPrep->>Advantage: Final reward values
    Advantage->>Advantage: Calculate advantages
    Advantage-->>DataPrep: Advantages for policy update
```

### Reward Combination Logic

The final reward is computed as a sum of all enabled reward components:

```
final_reward = base_reward

if apply_verifiable_reward:
    final_reward += verification_reward if correct else 0.0

if apply_r1_style_format_reward:
    final_reward += r1_style_format_reward if has_r1_format else 0.0
    # OR (if not additive_format_reward):
    final_reward = r1_style_format_reward if has_r1_format else 0.0

if apply_rl_rag_format_reward:
    final_reward = (final_reward if is_good_output else 0.0) if additive else (1.0 if is_good_output else 0.0)

if apply_adaptive_rubric_reward:
    rubric_scores = [evaluate(rubric, response) for rubric in active_rubrics]
    if normalize_rubric_scores:
        rubric_scores = normalize(rubric_scores)
    final_reward += mean(rubric_scores)

if non_stop_penalty and not finished_naturally:
    final_reward += non_stop_penalty_value

if not no_citation_reward and has_citations:
    final_reward += citation_reward
```

The `only_reward_good_outputs` flag (when enabled) acts as a filter: rewards are only applied to responses that meet minimum quality criteria (e.g., valid format, tool usage).

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:498-531](), [rl/open-instruct/open_instruct/grpo_fast_rubric.py:458-493]()

---

## Advantage Normalization

After rewards are computed, they are used to calculate advantages for policy gradient training. The advantage normalization type affects how the advantage estimates are scaled:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `advantage_normalization_type` | str | `"standard"` | Type: `"standard"`, `"centered"`, or `"margin"` |

- **Standard**: Subtracts mean and divides by standard deviation (classic normalization)
- **Centered**: Subtracts mean only, preserves scale (used in DR.GRPO paper)
- **Margin**: Used with additional bias parameters for more sophisticated advantage shaping

In GRPO, advantages are computed across multiple samples per prompt (controlled by `num_samples_per_prompt_rollout`), allowing for group-relative optimization where the policy learns from relative quality differences among responses to the same prompt.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:263-268]()

---

## Configuration Example

Here is a typical configuration for training with multiple reward types, as used in the DR-Tulu training:

```bash
# Verifiable reward
--apply_verifiable_reward true \
--verification_reward 10.0 \
--verifier_strategy judge \
--llm_judge_model azure/gpt-4o-mini-standard \

# Adaptive rubric reward
--apply_adaptive_rubric_reward true \
--normalize_rubric_scores false \
--use_rubric_buffer true \
--use_static_rubrics_as_persistent_rubrics true \
--max_active_rubrics 5 \

# Format rewards (disabled in this example)
--apply_r1_style_format_reward false \
--apply_rl_rag_format_reward false \

# Non-stop penalty (disabled in this example)
--non_stop_penalty false \
--non_stop_penalty_value 0.0 \

# Citation rewards (enabled by default)
--no_citation_reward false
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:38-73]()

---

## Logging and Debugging

During training, reward-related metrics are logged to WandB and TensorBoard:

- `rewards/mean`: Mean reward across all responses
- `rewards/std`: Standard deviation of rewards
- `rewards/verifiable`: Mean verifiable reward component
- `rewards/format`: Mean format reward component
- `rewards/rubric`: Mean rubric reward component (if enabled)
- `advantages/mean`: Mean advantage value
- `advantages/std`: Standard deviation of advantages

Additional logging options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `log_training_rollouts` | bool | `False` | Log full rollout samples to wandb |
| `log_training_rollouts_freq` | int | `10` | Frequency of rollout logging |
| `num_training_rollouts_to_log` | int | `16` | Number of rollouts to log |
| `log_direction_agreement` | bool | `False` | Log agreement between reward components |
| `log_separation_scores` | bool | `False` | Log reward concentration metrics |

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:386-396]()

---

## Related Implementations

- **GRPO with Rubrics**: [rl/open-instruct/open_instruct/grpo_fast_rubric.py]() - Full implementation with adaptive rubric buffer
- **GRPO Standard**: [rl/open-instruct/open_instruct/grpo_fast.py]() - Standard GRPO with verifiable and format rewards
- **PPO**: [rl/open-instruct/open_instruct/ppo_fast.py:262-297]() - Similar reward system adapted for PPO algorithm
- **Verifier Utilities**: [rl/open-instruct/open_instruct/ground_truth_utils.py]() - Core verifier implementations
- **Model Utilities**: [rl/open-instruct/open_instruct/model_utils.py]() - Helper functions for reward application

---

# Page: Tool Integration in Training

# Tool Integration in Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/open_instruct/grpo_fast.py](rl/open-instruct/open_instruct/grpo_fast.py)
- [rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py](rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py)
- [rl/open-instruct/train_dr_tulu.sh](rl/open-instruct/train_dr_tulu.sh)

</details>



## Purpose and Scope

This document explains how external tools (primarily MCP-based tools) are integrated into the RL training pipeline during model rollouts. It covers the configuration system, MCP server lifecycle management, tool call execution during VLLM generation, tool output masking for gradient computation, max tool call limits enforcement, and the metrics tracking system used to monitor tool usage during training.

For information about using MCP tools during inference with the agent library, see [MCP Backend and Tool System](#2.3). For the overall RL training architecture and GRPO algorithm, see [Training Pipeline and GRPO Algorithm](#3.2).

---

## Tool Integration Architecture

During RL training, the model generates responses that can include tool calls to external APIs via the MCP (Multi-Agent Communication Protocol) backend. The tool system operates during the generation phase (rollouts) and integrates with VLLM engines to enable the policy model to make search queries, browse webpages, or execute code.

```mermaid
graph TB
    subgraph "Training Configuration"
        CLI["train_dr_tulu.sh<br/>CLI Arguments"]
        ArgsClass["Args Dataclass<br/>grpo_fast.py"]
    end
    
    subgraph "MCP Server Lifecycle"
        LaunchMCP["launch_mcp_subprocess()<br/>grpo_fast.py:1662-1753"]
        MCPProcess["MCP Subprocess<br/>Port 8003"]
        CleanupMCP["atexit.register(cleanup_mcp)"]
    end
    
    subgraph "Tool System Abstractions"
        ToolActor["ToolActor<br/>tool_actor.py"]
        ToolProxy["ToolProxy<br/>tool_proxy.py"]
        ToolRegistry["TOOL_CLASS_REGISTRY<br/>MCP_TOOL_REGISTRY"]
    end
    
    subgraph "VLLM Generation with Tools"
        VLLMEngines["VLLM Engines<br/>with ToolProxy"]
        GenerateThread["vllm_generate_thread()<br/>grpo_fast.py:1175-1259"]
        ToolCalls["Tool Call Execution<br/>Search/Browse/Code"]
    end
    
    subgraph "Response Processing"
        Masks["Tool Output Masks<br/>List[List[int]]"]
        ToolMetrics["Tool Metrics<br/>num_calls, timeouts, errors"]
        ResponseIDs["Response Token IDs<br/>with masked regions"]
    end
    
    subgraph "Training Updates"
        DataPrepThread["data_preparation_thread()<br/>grpo_fast.py:1261-1660"]
        MaskTool["Mask Tool Use<br/>grpo_fast.py:910-914"]
        PolicyTrainer["PolicyTrainerRayProcess<br/>grpo_fast.py:609-1117"]
    end
    
    CLI --> ArgsClass
    ArgsClass --> LaunchMCP
    LaunchMCP --> MCPProcess
    LaunchMCP --> CleanupMCP
    
    ArgsClass --> ToolRegistry
    ToolRegistry --> ToolActor
    ToolActor --> ToolProxy
    ToolProxy --> VLLMEngines
    
    MCPProcess --> ToolCalls
    VLLMEngines --> GenerateThread
    GenerateThread --> ToolCalls
    ToolCalls --> Masks
    ToolCalls --> ToolMetrics
    ToolCalls --> ResponseIDs
    
    Masks --> DataPrepThread
    ToolMetrics --> DataPrepThread
    ResponseIDs --> DataPrepThread
    DataPrepThread --> MaskTool
    MaskTool --> PolicyTrainer
```

**Architecture Overview**: Tool integration spans the entire training loop from configuration to gradient computation. The MCP server is launched as a subprocess during training initialization, VLLM engines use the ToolProxy to execute tool calls during generation, and tool output masks are applied during policy training to control which tokens receive gradients.

Sources: [rl/open-instruct/train_dr_tulu.sh:75-83](), [rl/open-instruct/open_instruct/grpo_fast.py:135-138](), [rl/open-instruct/open_instruct/grpo_fast.py:403-447]()

---

## Tool Configuration System

Tool integration is configured via command-line arguments that control which tools are enabled, their limits, and how they behave during training.

### Core Tool Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--tools` | List[str] | None | Tool types to enable (e.g., `mcp`, `search`, `code`) |
| `--max_tool_calls` | List[int] | [5] | Maximum tool calls per rollout (per-tool or global) |
| `--mask_tool_use` | bool | True | Whether to mask tool output tokens during training |
| `--only_reward_good_outputs` | bool | False | Only reward outputs that successfully use tools |
| `--tool_max_concurrency` | int | 512 | Max concurrent tool calls across all rollouts |

### MCP-Specific Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--mcp_tool_names` | str | "snippet_search,google_search,browse_webpage" | Comma-separated MCP tool names |
| `--mcp_parser_name` | str | None | Parser version for MCP tool call format |
| `--mcp_server_command` | str | None | Command to launch MCP server subprocess |
| `--mcp_host` | str | None | MCP server host (must match server command) |
| `--mcp_port` | int | None | MCP server port (must match server command) |
| `--mcp_timeout` | int | 180 | Timeout in seconds for MCP tool calls |

### Configuration Validation

The `Args.__post_init__()` method validates tool configuration during initialization:

```python
# From grpo_fast.py:522-536
if self.tools is not None and len(self.tools) > 0:
    for tool in self.tools:
        if tool not in TOOL_CLASS_REGISTRY:
            raise ValueError(f"Tool {tool} is not supported...")
    assert len(self.tools) == len(set(self.tools)), "Duplicate tools not allowed"
    
if self.tools and "mcp" in self.tools:
    if self.mcp_tool_names is None:
        raise ValueError("mcp_tool_names must be provided when mcp is in tools")
    self.mcp_tool_names = [n.strip() for n in self.mcp_tool_names.split(",")]
    for mcp_tool_name in self.mcp_tool_names:
        if mcp_tool_name not in MCP_TOOL_REGISTRY:
            raise ValueError(f"MCP tool {mcp_tool_name} not supported...")
```

The `args.tool_use` flag is set during runtime configuration to enable tool-specific logic throughout the training pipeline:

```python
# From grpo_fast.py:1802
args.tool_use = (args.tools is not None and len(args.tools) > 0)
```

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:403-447](), [rl/open-instruct/open_instruct/grpo_fast.py:498-536](), [rl/open-instruct/open_instruct/grpo_fast.py:1802](), [rl/open-instruct/train_dr_tulu.sh:75-83]()

---

## MCP Server Lifecycle Management

When MCP tools are enabled, the training script manages an MCP server subprocess that handles all tool calls during generation.

### Server Launch Process

```mermaid
sequenceDiagram
    participant Main as "main()<br/>grpo_fast.py"
    participant Launch as "launch_mcp_subprocess()<br/>grpo_fast.py:1662-1753"
    participant Subprocess as "MCP Server Subprocess"
    participant Logs as "mcp_logs/<br/>stdout/stderr"
    participant Atexit as "atexit cleanup handler"
    
    Main->>Launch: mcp_server_command
    Launch->>Logs: Create log directory
    Launch->>Subprocess: Popen(shell=True, preexec_fn=setsid)
    Launch->>Subprocess: sleep(3) to allow startup
    
    alt Server started successfully
        Subprocess-->>Launch: poll() == None
        Launch->>Atexit: register(cleanup_mcp)
        Launch-->>Main: Return Popen object
    else Server failed to start
        Subprocess-->>Launch: poll() != None
        Launch->>Logs: Read error logs
        Launch-->>Main: Return None
    end
    
    Note over Main,Atexit: Training continues with MCP server running
    
    Main->>Atexit: Training completes or crashes
    Atexit->>Subprocess: SIGTERM to process group
    Atexit->>Subprocess: sleep(2)
    alt Still running
        Atexit->>Subprocess: SIGKILL to process group
    end
    Atexit->>Logs: Close log files
```

### MCP Server Launch Implementation

The `launch_mcp_subprocess()` function handles the complete lifecycle of the MCP server:

**1. Log Directory Setup**:
```python
# From grpo_fast.py:1690-1693
mcp_logs_dir = os.path.join(output_dir, "mcp_logs")
os.makedirs(mcp_logs_dir, exist_ok=True)
mcp_stdout = open(os.path.join(mcp_logs_dir, "mcp_server_stdout.log"), "w")
mcp_stderr = open(os.path.join(mcp_logs_dir, "mcp_server_stderr.log"), "w")
```

**2. Subprocess Launch**:
```python
# From grpo_fast.py:1695-1701
mcp_process = subprocess.Popen(
    [run_mcp_command],
    shell=True,
    stdout=mcp_stdout,
    stderr=mcp_stderr,
    preexec_fn=os.setsid if hasattr(os, 'setsid') else None,
)
```

The `preexec_fn=os.setsid` creates a new process group, preventing signal interference between the training process and MCP server.

**3. Startup Verification**:
```python
# From grpo_fast.py:1706-1711
time.sleep(3)
if mcp_process.poll() is None:
    print(f"✅ MCP server started successfully (PID: {mcp_process.pid})")
else:
    print(f"❌ MCP server failed to start (exit code: {mcp_process.returncode})")
```

**4. Cleanup Registration**:
```python
# From grpo_fast.py:1714-1728
def cleanup_mcp():
    if mcp_process.poll() is None:
        print("🧹 Cleaning up MCP server...")
        try:
            # Kill the entire process group
            os.killpg(os.getpgid(mcp_process.pid), signal.SIGTERM)
            time.sleep(2)
            if mcp_process.poll() is None:
                os.killpg(os.getpgid(mcp_process.pid), signal.SIGKILL)
        except (OSError, ProcessLookupError):
            pass
    mcp_stdout.close()
    mcp_stderr.close()

atexit.register(cleanup_mcp)
```

### Integration with Main Training Loop

The MCP server is launched early in the `main()` function, before Ray cluster initialization:

```python
# From grpo_fast.py:1959-1964
mcp_process = None
if args.mcp_server_command:
    mcp_process = launch_mcp_subprocess(args.mcp_server_command, args.output_dir)
    if mcp_process is None:
        raise RuntimeError("Failed to launch MCP server. Cannot continue training.")
```

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:1662-1753](), [rl/open-instruct/open_instruct/grpo_fast.py:1959-1964]()

---

## Tool Call Execution During Rollout

During the generation phase of each training step, VLLM engines execute tool calls as part of the autoregressive generation process. The ToolProxy system bridges VLLM with the MCP backend.

### Generation Flow with Tools

```mermaid
graph TB
    subgraph "Training Step N"
        ParamPromptQ["param_prompt_Q<br/>Prompts for Generation"]
        GenerateThread["vllm_generate_thread()<br/>grpo_fast.py:1175-1259"]
    end
    
    subgraph "VLLM Engine (Ray Actor)"
        VLLMEngine["VLLMEngine<br/>with ToolProxy"]
        GenerateMethod["generate()<br/>SamplingParams"]
        ToolProxyInstance["ToolProxy Instance<br/>tool_proxy.py"]
    end
    
    subgraph "Tool Execution"
        ParseCall["Parse Tool Call<br/>from tokens"]
        MCPClient["MCP HTTP Client<br/>Port 8003"]
        MCPBackend["MCP Backend<br/>dr_agent.mcp_backend"]
        ExternalAPIs["External APIs<br/>SERPER/S2/JINA"]
    end
    
    subgraph "Response Assembly"
        TokenIDs["Response Token IDs<br/>List[List[int]]"]
        ToolMasks["Tool Output Masks<br/>List[List[int]]"]
        ToolMetrics["Tool Call Metrics<br/>num_calls, timeouts, errors"]
        FinishReasons["Finish Reasons<br/>'stop' or 'length'"]
    end
    
    subgraph "Result Collection"
        InferenceResultsQ["inference_results_Q<br/>grpo_fast.py:1243"]
    end
    
    ParamPromptQ --> GenerateThread
    GenerateThread --> GenerateMethod
    GenerateMethod --> VLLMEngine
    
    VLLMEngine --> ParseCall
    ParseCall --> ToolProxyInstance
    ToolProxyInstance --> MCPClient
    MCPClient --> MCPBackend
    MCPBackend --> ExternalAPIs
    
    ExternalAPIs --> MCPBackend
    MCPBackend --> MCPClient
    MCPClient --> ToolProxyInstance
    ToolProxyInstance --> VLLMEngine
    
    VLLMEngine --> TokenIDs
    VLLMEngine --> ToolMasks
    VLLMEngine --> ToolMetrics
    VLLMEngine --> FinishReasons
    
    TokenIDs --> InferenceResultsQ
    ToolMasks --> InferenceResultsQ
    ToolMetrics --> InferenceResultsQ
    FinishReasons --> InferenceResultsQ
```

### Generation Thread Implementation

The `vllm_generate_thread()` function runs asynchronously, distributing prompts across multiple VLLM engines and collecting tool-augmented responses:

```python
# From grpo_fast.py:1188-1233
def generate_with_engines(prompts: List[List[int]], sampling_params: SamplingParams):
    # Split queries between engines
    queries_per_engine = (len(prompts) + len(vllm_engines) - 1) // len(vllm_engines)
    split_queries = [prompts[i : i + queries_per_engine] for i in range(0, len(prompts), queries_per_engine)]
    
    # Generate responses in parallel across engines
    futures = [
        vllm_engine.generate.remote(sampling_params=sampling_params, prompt_token_ids=queries, use_tqdm=False)
        for vllm_engine, queries in zip(vllm_engines, split_queries)
    ]
    
    # Gather all responses
    all_outputs = ray.get(futures)
    response_ids = []
    finish_reasons = []
    masks = []
    num_calls = []
    timeouts = []
    tool_errors = []
    tool_outputs = []
    tool_runtimes = []
    tool_calleds = []
    
    for outputs in all_outputs:
        response_ids.extend([list(out.token_ids) for output in outputs for out in output.outputs])
        finish_reasons.extend([out.finish_reason for output in outputs for out in output.outputs])
        if tool_use:
            masks.extend([out.mask for output in outputs for out in output.outputs])
            num_calls.extend([out.num_calls for output in outputs for out in output.outputs])
            timeouts.extend([out.timeout for output in outputs for out in output.outputs])
            tool_errors.extend([out.tool_error for output in outputs for out in output.outputs])
            tool_outputs.extend([out.tool_output for output in outputs for out in output.outputs])
            tool_runtimes.extend([out.tool_runtime for output in outputs for out in output.outputs])
            tool_calleds.extend([out.tool_called for output in outputs for out in output.outputs])
```

When `tool_use=False`, all masks default to 1s (no masking):

```python
# From grpo_fast.py:1219-1227
if not tool_use:
    masks = [[1] * len(response_ids[i]) for i in range(len(response_ids))]
    num_calls = [0] * len(response_ids)
    timeouts = [0] * len(response_ids)
    tool_errors = [""] * len(response_ids)
    tool_outputs = [""] * len(response_ids)
    tool_runtimes = [0] * len(response_ids)
    tool_calleds = [False] * len(response_ids)
```

### Max Tool Calls Enforcement

The maximum number of tool calls per rollout is enforced at the VLLM engine level through the ToolProxy configuration. This limit prevents runaway tool usage and ensures bounded generation time.

Configuration is passed to VLLM engines during initialization:

```python
# From train_dr_tulu.sh:75
--max_tool_calls 10
```

The ToolActor (which wraps the ToolProxy) receives this limit and enforces it during generation by tracking calls and stopping tool execution once the limit is reached.

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:1175-1233](), [rl/open-instruct/train_dr_tulu.sh:75]()

---

## Tool Output Masking System

Tool output masking is a critical feature that controls which tokens receive gradients during policy training. When enabled, tokens generated by tool calls (e.g., search results, webpage content) are masked out so that only the model's own reasoning receives gradient updates.

### Masking Rationale

Without masking, the model would receive gradients for tokens it didn't generate (tool outputs), which would:
1. Provide misleading training signals
2. Encourage the model to memorize tool outputs rather than learn to use tools effectively
3. Create unstable training dynamics

With masking enabled (default), only the model's queries and reasoning are trained, while tool outputs serve as context without gradient flow.

### Mask Structure

Each response has an associated mask vector where:
- `mask[i] = 1`: Token at position i receives gradients (model-generated)
- `mask[i] = 0`: Token at position i is masked out (tool-generated)

```mermaid
graph LR
    subgraph "Example Response with Tool Call"
        T1["'What'<br/>mask=1"]
        T2["'is'<br/>mask=1"]
        T3["'the'<br/>mask=1"]
        T4["'capital'<br/>mask=1"]
        T5["'&lt;search&gt;'<br/>mask=1"]
        T6["'France'<br/>mask=0"]
        T7["'capital'<br/>mask=0"]
        T8["'&lt;/search&gt;'<br/>mask=0"]
        T9["'The'<br/>mask=1"]
        T10["'capital'<br/>mask=1"]
        T11["'is'<br/>mask=1"]
        T12["'Paris'<br/>mask=1"]
    end
    
    T1 --> T2 --> T3 --> T4 --> T5
    T5 --> T6
    T6 --> T7 --> T8
    T8 --> T9
    T9 --> T10 --> T11 --> T12
```

**Mask Application**: Tokens inside tool call tags (e.g., between `<search>` and `</search>`) are marked with `mask=0` and excluded from gradient computation. The model's reasoning before and after tool calls receives normal gradients.

### Mask Application in Training

During the forward pass in `PolicyTrainerRayProcess.train()`, masks are applied to response masks before computing advantages:

```python
# From grpo_fast.py:910-916
if args.mask_tool_use and args.tool_use:
    # mask logprobs for tool tokens
    response_mask = response_mask.bool() & tool_mask.bool()
else:
    response_mask = response_mask.bool()
ref_logprob = torch.masked_fill(ref_logprob, ~response_mask[:, 1:], INVALID_LOGPROB)
```

The same masking is applied when computing the policy loss:

```python
# From grpo_fast.py:938-952
# if masking snippets, do it here.
if args.mask_tool_use and args.tool_use:
    mb_response_masks_bool = mb_response_masks[:, 1:].bool() & mb_tool_mask[:, 1:].bool()
mb_attention_mask = collated_attention_masks[i]
mb_position_id = collated_position_ids[i]
mb_new_logprobs = self.forward(
    self.model,
    mb_query_responses,
    mb_attention_mask,
    mb_position_id,
    pad_token_id,
    args.temperature,
)
mb_new_logprobs = torch.masked_fill(mb_new_logprobs, ~mb_response_masks_bool, INVALID_LOGPROB)
```

Finally, when computing KL divergence and policy gradient loss, the `masked_mean()` function uses these masks to exclude tool tokens:

```python
# From grpo_fast.py:987
loss = masked_mean(pg_loss_max + (args.beta * kl), mb_response_masks_bool, args.masked_mean_axis)
```

The `masked_mean()` function implementation:

```python
# From grpo_fast.py:537-542
def masked_mean(values: torch.Tensor, mask: torch.Tensor, axis: Optional[int] = None) -> torch.Tensor:
    """Compute mean of tensor with a masked values."""
    if axis is not None:
        return ((values * mask).sum(axis=axis) / mask.sum(axis=axis)).mean()
    else:
        return (values * mask).sum() / mask.sum()
```

### Data Preparation Thread Processing

The `data_preparation_thread()` receives masks from the inference queue and processes them for training:

```python
# From grpo_fast.py:1284-1299
with Timer("🚀 [Data Preparation Thread] Getting response ids"):
    responses, finish_reasons, masks, infos = inference_results_Q.get()
    num_calls, timeouts, tool_errors, tool_outputs, tool_runtimes, tool_calleds = infos
    good_outputs = [
        len(tool_outputs[i]) > 0 and tool_calleds[i] and not timeouts[i] and not tool_errors[i]
        for i in range(len(tool_outputs))
    ]
    for i in range(len(finish_reasons)):
        if finish_reasons[i] == "stop" and (
            len(responses[i]) == 0 or responses[i][-1] != tokenizer.eos_token_id
        ):
            responses[i].append(tokenizer.eos_token_id)
            masks[i].append(1)  # never mask the eos token
```

Masks are then passed through the packing stage and included in collated batches:

```python
# From grpo_fast.py:1475-1482
packed_sequences = pack_sequences(
    queries=queries,
    responses=responses,
    masks=masks,
    pack_length=args.pack_length,
    pad_token_id=tokenizer.pad_token_id,
)
```

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:537-542](), [rl/open-instruct/open_instruct/grpo_fast.py:867-916](), [rl/open-instruct/open_instruct/grpo_fast.py:938-952](), [rl/open-instruct/open_instruct/grpo_fast.py:987](), [rl/open-instruct/open_instruct/grpo_fast.py:1284-1299](), [rl/open-instruct/open_instruct/grpo_fast.py:1475-1482]()

---

## Tool Metrics Tracking

The training pipeline tracks comprehensive metrics about tool usage to monitor tool effectiveness and identify issues during training.

### Collected Metrics

| Metric Name | Type | Description | Location |
|-------------|------|-------------|----------|
| `val/num_calls_rate` | float | Average number of tool calls per response | [grpo_fast.py:1601]() |
| `val/timeouts_rate` | float | Proportion of responses with tool timeouts | [grpo_fast.py:1602]() |
| `val/tool_errors_rate` | float | Proportion of responses with tool errors | [grpo_fast.py:1603]() |
| `val/good_outputs_rate` | float | Proportion of responses with successful tool usage | [grpo_fast.py:1604]() |
| `val/tool_runtimes_rate` | float | Average tool execution time per response | [grpo_fast.py:1605]() |
| `val/tool_calleds_rate` | float | Proportion of responses that called any tool | [grpo_fast.py:1606]() |

### Metric Computation

Tool metrics are computed in the `data_preparation_thread()` after receiving inference results:

```python
# From grpo_fast.py:1286-1290
num_calls, timeouts, tool_errors, tool_outputs, tool_runtimes, tool_calleds = infos
good_outputs = [
    len(tool_outputs[i]) > 0 and tool_calleds[i] and not timeouts[i] and not tool_errors[i]
    for i in range(len(tool_outputs))
]
```

These raw values are aggregated into mean rates:

```python
# From grpo_fast.py:1601-1606
"val/num_calls_rate": np.array(num_calls).mean(),
"val/timeouts_rate": np.array(timeouts).mean(),
"val/tool_errors_rate": np.array([len(item) > 0 for item in tool_errors]).mean(),
"val/good_outputs_rate": np.array(good_outputs).mean(),
"val/tool_runtimes_rate": np.array(tool_runtimes).mean(),
"val/tool_calleds_rate": np.array(tool_calleds).mean(),
```

### Metric Flow Through Training Pipeline

```mermaid
sequenceDiagram
    participant VLLM as "VLLM Engine"
    participant GenThread as "vllm_generate_thread()"
    participant InfQ as "inference_results_Q"
    participant DataPrep as "data_preparation_thread()"
    participant PackedQ as "packed_sequences_Q"
    participant Main as "main() Training Loop"
    participant WandB as "W&B / TensorBoard"
    
    VLLM->>VLLM: Execute tool calls during generation
    VLLM->>VLLM: Track: num_calls, timeouts, errors, runtimes
    VLLM->>GenThread: Return outputs with tool metadata
    GenThread->>GenThread: Aggregate metrics across engines
    GenThread->>InfQ: Put (response_ids, finish_reasons, masks, infos)
    
    DataPrep->>InfQ: Get inference results
    DataPrep->>DataPrep: Unpack infos tuple
    DataPrep->>DataPrep: Compute good_outputs flags
    DataPrep->>DataPrep: Calculate mean rates for all metrics
    DataPrep->>PackedQ: Put metrics dict with packed sequences
    
    Main->>PackedQ: Get packed data with metrics
    Main->>Main: Add metrics to episode_metrics dict
    Main->>WandB: Log metrics at training step N
```

### Tool Metrics in Logging

Tool metrics are logged alongside other training metrics at each training step:

```python
# From grpo_fast.py (main loop, metric aggregation section)
# Metrics are collected from packed_sequences_Q and logged via:
# - writer.add_scalar() for TensorBoard
# - wandb.log() if with_tracking=True
```

The metrics help identify:
- **High timeout rates**: May indicate MCP server overload or network issues
- **High error rates**: May indicate malformed tool calls or API failures  
- **Low tool_called rates**: May indicate the model isn't learning to use tools
- **Low good_outputs rates**: Suggests tool usage isn't successful even when attempted

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:1286-1290](), [rl/open-instruct/open_instruct/grpo_fast.py:1601-1606]()

---

## Tool Actor and Proxy Architecture

The tool system uses a two-layer abstraction to enable flexible tool integration:

1. **ToolActor**: High-level Ray actor that manages tool initialization and state
2. **ToolProxy**: Low-level proxy that VLLM engines use to execute tool calls

```mermaid
graph TB
    subgraph "Configuration Layer"
        ToolRegistry["TOOL_CLASS_REGISTRY<br/>tool_actor.py"]
        MCPRegistry["MCP_TOOL_REGISTRY<br/>mcp_tools.py"]
    end
    
    subgraph "Actor Layer (Ray)"
        ToolActorClass["ToolActor Ray Actor<br/>tool_actor.py"]
        MCPServerProc["MCP Server Subprocess<br/>Port 8003"]
    end
    
    subgraph "Proxy Layer"
        ToolProxyClass["ToolProxy<br/>tool_proxy.py"]
        ProxyMethods["execute_tool_call()<br/>parse_tool_output()<br/>format_tool_result()"]
    end
    
    subgraph "VLLM Integration"
        VLLMEngine["VLLMEngine<br/>vllm_utils3.py"]
        GenerationLoop["Autoregressive Loop<br/>with tool calls"]
    end
    
    subgraph "External Services"
        MCPBackend["MCP Backend<br/>dr_agent.mcp_backend"]
        SearchAPI["SERPER API"]
        S2API["Semantic Scholar API"]
        JinaAPI["Jina AI API"]
    end
    
    ToolRegistry --> ToolActorClass
    MCPRegistry --> MCPServerProc
    ToolActorClass --> ToolProxyClass
    ToolProxyClass --> ProxyMethods
    
    ProxyMethods --> VLLMEngine
    VLLMEngine --> GenerationLoop
    GenerationLoop --> ProxyMethods
    
    ProxyMethods --> MCPBackend
    MCPBackend --> SearchAPI
    MCPBackend --> S2API
    MCPBackend --> JinaAPI
```

### Tool Registry System

The `TOOL_CLASS_REGISTRY` maps tool names to their actor classes:

```python
# From tool_actor.py (referenced in grpo_fast.py:135)
TOOL_CLASS_REGISTRY = {
    "search": SearchToolActor,
    "code": CodeToolActor,
    "mcp": MCPToolActor,
}
```

When MCP tools are configured, the `MCP_TOOL_REGISTRY` defines available MCP tool types:

```python
# From mcp_tools.py (referenced in grpo_fast.py:138)
MCP_TOOL_REGISTRY = {
    "snippet_search": ...,
    "google_search": ...,
    "browse_webpage": ...,
}
```

### ToolActor Initialization

ToolActors are initialized during VLLM engine creation. The actor handles:
- Connecting to the MCP server
- Configuring tool parameters (max calls, timeouts, etc.)
- Creating ToolProxy instances for each VLLM engine

The ToolProxy is the actual object VLLM engines interact with during generation. It provides a synchronous interface to async tool operations.

### ToolProxy Methods

The ToolProxy exposes methods that VLLM engines call during token generation:

- **Tool Call Detection**: Parse generated tokens to identify tool call markers
- **Tool Execution**: Send requests to MCP backend and retrieve results
- **Result Formatting**: Convert tool outputs to tokens for continuation
- **Mask Generation**: Track which tokens should be masked for training
- **Metrics Collection**: Accumulate statistics about tool usage

### Integration with VLLM Generation

VLLM engines use the ToolProxy within their autoregressive generation loop:

1. Generate tokens as usual
2. When tool call markers are detected, pause generation
3. Execute tool call via ToolProxy
4. Insert tool output tokens (marked for masking)
5. Resume generation with tool context

This seamless integration allows the model to make tool calls without special generation modes or separate inference passes.

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:135-138](), [rl/open-instruct/train_dr_tulu.sh:77-83]()

---

## Tool Configuration Example

A complete example of tool configuration in the training script:

```bash
# From train_dr_tulu.sh:75-83
--max_tool_calls 10 \
--only_reward_good_outputs False \
--tools mcp \
--mcp_parser_name v20250824 \
--system_prompt_file open_instruct/search_utils/system_prompts/unified_tool_calling_v20250907.yaml \
--mcp_tool_names 'snippet_search,google_search,browse_webpage' \
--mcp_server_command "uv run python -m dr_agent.mcp_backend.main --transport http --port 8003 --host 0.0.0.0 --path /mcp"
```

This configuration:
- Enables MCP tools with a limit of 10 calls per rollout
- Does not filter out failed tool usage (allows learning from mistakes)
- Uses parser version `v20250824` for tool call format
- Loads system prompt from YAML file (defines tool calling format)
- Enables three MCP tool types: snippet search, Google search, and webpage browsing
- Launches MCP server on port 8003 with HTTP transport

Environment variables also affect tool behavior:

```bash
# From train_dr_tulu.sh:7-24
export MCP_MAX_CONCURRENT_CALLS=512  # Max concurrent calls across all engines
export MCP_TRANSPORT_PORT=8003        # MCP server port (must match command)
export SERPER_API_KEY=xxx             # Required for Google search
export S2_API_KEY=xxx                 # Required for Semantic Scholar
export JINA_API_KEY=xxx               # Required if using Jina browse
```

Sources: [rl/open-instruct/train_dr_tulu.sh:7-24](), [rl/open-instruct/train_dr_tulu.sh:75-83]()

---

# Page: Distributed Training Architecture

# Distributed Training Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/open_instruct/grpo_fast.py](rl/open-instruct/open_instruct/grpo_fast.py)
- [rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py](rl/open-instruct/open_instruct/search_rewards/utils/rubric_utils.py)
- [rl/open-instruct/train_dr_tulu.sh](rl/open-instruct/train_dr_tulu.sh)

</details>



## Purpose and Scope

This document describes the distributed training infrastructure used by DR-Tulu's reinforcement learning pipeline. It covers Ray-based orchestration, DeepSpeed ZeRO optimization, weight broadcasting to vLLM engines, and multi-node scaling patterns. For information about the GRPO training algorithm itself, see [Training Pipeline and GRPO Algorithm](#3.2). For details about reward computation, see [Reward Systems](#3.3).

The distributed architecture enables training 8B parameter models across multiple nodes with up to 8 GPUs per node, supporting both single-node and multi-node configurations with efficient memory management through DeepSpeed ZeRO-3.

---

## System Overview

The training system distributes computation across three types of Ray actors:

1. **PolicyTrainerRayProcess**: DeepSpeed-managed training processes (1 per GPU)
2. **vLLM Engines**: Inference engines for generation (configurable count)
3. **ToolActor**: Manages external API calls during generation (if tools enabled)

```mermaid
graph TB
    subgraph "Ray Cluster"
        subgraph "Node 0"
            PT0["PolicyTrainerRayProcess<br/>Rank 0 (Master)<br/>GPU 0"]
            PT1["PolicyTrainerRayProcess<br/>Rank 1<br/>GPU 1"]
            PT2["PolicyTrainerRayProcess<br/>Rank 2<br/>GPU 2"]
            PT3["PolicyTrainerRayProcess<br/>Rank 3<br/>GPU 3"]
        end
        
        subgraph "Node 1"
            PT4["PolicyTrainerRayProcess<br/>Rank 4<br/>GPU 0"]
            PT5["PolicyTrainerRayProcess<br/>Rank 5<br/>GPU 1"]
            PT6["PolicyTrainerRayProcess<br/>Rank 6<br/>GPU 2"]
            PT7["PolicyTrainerRayProcess<br/>Rank 7<br/>GPU 3"]
        end
        
        subgraph "vLLM Pool"
            VLLM0["vLLM Engine 0<br/>Generation"]
            VLLM1["vLLM Engine 1<br/>Generation"]
            VLLM2["vLLM Engine 2<br/>Generation"]
            VLLM3["vLLM Engine 3<br/>Generation"]
        end
        
        ToolActor["ToolActor<br/>MCP Backend"]
    end
    
    PT0 -.->|"Weight Broadcast<br/>(NCCL/GLOO)"| VLLM0
    PT0 -.->|"Weight Broadcast"| VLLM1
    PT0 -.->|"Weight Broadcast"| VLLM2
    PT0 -.->|"Weight Broadcast"| VLLM3
    
    VLLM0 --> ToolActor
    VLLM1 --> ToolActor
    VLLM2 --> ToolActor
    VLLM3 --> ToolActor
    
    PT0 <--> PT1
    PT0 <--> PT2
    PT0 <--> PT3
    PT1 <--> PT2
    PT1 <--> PT3
    PT2 <--> PT3
    
    PT4 <--> PT5
    PT4 <--> PT6
    PT4 <--> PT7
    PT5 <--> PT6
    PT5 <--> PT7
    PT6 <--> PT7
    
    PT0 <-..->|"DeepSpeed<br/>All-Reduce"| PT4
```

**Key Configuration Parameters:**

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `num_learners_per_node` | GPUs allocated to training per node | `[4, 4]` = 4 GPUs on each of 2 nodes |
| `vllm_num_engines` | Number of parallel vLLM inference engines | `4` |
| `vllm_tensor_parallel_size` | GPUs per vLLM engine (for large models) | `1` (no TP), `2`, `4`, etc. |
| `deepspeed_stage` | ZeRO optimization stage | `0`, `2`, or `3` |
| `vllm_sync_backend` | Communication backend for weight sync | `"nccl"` or `"gloo"` |

Sources: [rl/open-instruct/train_dr_tulu.sh:26-66](), [rl/open-instruct/open_instruct/grpo_fast.py:314-337]()

---

## Ray PlacementGroups and Resource Allocation

### PlacementGroup Construction

Ray PlacementGroups ensure that actors are co-located or distributed according to specific constraints. The system creates a placement group with bundles corresponding to the GPU topology:

```mermaid
graph LR
    subgraph "PlacementGroup Creation"
        PG["placement_group()"]
        
        subgraph "Bundle 0 - Node 0"
            B0["num_cpus: 4<br/>num_gpus: 1"]
            B1["num_cpus: 4<br/>num_gpus: 1"]
            B2["num_cpus: 4<br/>num_gpus: 1"]
            B3["num_cpus: 4<br/>num_gpus: 1"]
        end
        
        subgraph "Bundle 1 - Node 1"
            B4["num_cpus: 4<br/>num_gpus: 1"]
            B5["num_cpus: 4<br/>num_gpus: 1"]
            B6["num_cpus: 4<br/>num_gpus: 1"]
            B7["num_cpus: 4<br/>num_gpus: 1"]
        end
        
        PG --> B0
        PG --> B1
        PG --> B2
        PG --> B3
        PG --> B4
        PG --> B5
        PG --> B6
        PG --> B7
    end
    
    MG["ModelGroup<br/>num_gpus_per_node=[4, 4]"]
    MG -.->|"Assigns actors to bundles"| PG
```

The `ModelGroup` class manages this allocation:

- Takes `num_gpus_per_node` as a list (e.g., `[4, 4, 8]` for 3 nodes with 4, 4, and 8 GPUs respectively)
- Creates one bundle per GPU
- Uses `PlacementGroupSchedulingStrategy` to assign each `PolicyTrainerRayProcess` to its bundle
- Master actor (rank 0) always placed on bundle 0

### Bundle Index Calculation

The system calculates which bundle (node) a given rank belongs to using `get_bundle_index()`:

```python
def get_bundle_index(rank, num_gpus_per_node):
    """Given a rank and list of num_gpus_per_node, 
    return the index of the bundle that the rank belongs to"""
    bundle_idx = 0
    while rank >= num_gpus_per_node[bundle_idx]:
        rank -= num_gpus_per_node[bundle_idx]
        bundle_idx += 1
    return bundle_idx
```

**Example:** With `num_gpus_per_node = [7, 8, 4]`:
- Ranks 0-6 → Node 0 (bundle index 0)
- Ranks 7-14 → Node 1 (bundle index 1)  
- Ranks 15-18 → Node 2 (bundle index 2)

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:1119-1173]()

---

## PolicyTrainerRayProcess Architecture

### Initialization and DeepSpeed Setup

Each `PolicyTrainerRayProcess` is a Ray remote actor (decorated with `@ray.remote(num_gpus=1)`) that initializes:

1. **DeepSpeed Distributed Context**
2. **Policy Model** (trainable)
3. **Reference Policy** (for KL divergence)
4. **Optimizer and Scheduler**

```mermaid
graph TB
    Init["from_pretrained()"]
    
    Init --> SetDevice["torch.cuda.set_device(local_rank)"]
    SetDevice --> DSInit["deepspeed.init_distributed()"]
    
    DSInit --> LoadPolicy["AutoModelForCausalLM.from_pretrained()<br/>Policy Model"]
    DSInit --> LoadRef["AutoModelForCausalLM.from_pretrained()<br/>Reference Policy"]
    
    LoadPolicy --> DSPolicyInit["deepspeed.initialize()<br/>policy + optimizer + scheduler"]
    LoadRef --> DSRefInit["deepspeed.initialize()<br/>ref_policy (eval only)"]
    
    DSPolicyInit --> CheckCkpt{"Checkpoint exists?"}
    CheckCkpt -->|Yes| LoadCkpt["model.load_checkpoint()<br/>Restore optimizer/scheduler state"]
    CheckCkpt -->|No| Done
    LoadCkpt --> Done["Return optimization_steps_done"]
    
    subgraph "DeepSpeed Config"
        TrainConfig["get_train_ds_config()<br/>- ZeRO stage<br/>- Gradient accumulation<br/>- Offload settings"]
        EvalConfig["get_eval_ds_config()<br/>- ZeRO stage (3 or 0)<br/>- No gradients"]
    end
    
    TrainConfig -.-> DSPolicyInit
    EvalConfig -.-> DSRefInit
```

### Key Methods

| Method | Purpose | DeepSpeed Integration |
|--------|---------|----------------------|
| `from_pretrained()` | Initialize models, optimizer, scheduler | Calls `deepspeed.initialize()` |
| `forward()` | Compute logprobs for policy/reference | Uses DeepSpeed forward pass |
| `train()` | Execute GRPO update step | Uses `model.backward()`, `model.step()` |
| `setup_model_update_group()` | Initialize NCCL/GLOO process group | Coordinate with vLLM engines |
| `broadcast_to_vllm()` | Sync weights to vLLM engines | Uses `deepspeed.zero.GatheredParameters` |
| `update_ref_policy()` | Polyak averaging for reference policy | ZeRO-3 aware parameter gathering |
| `save_checkpoint_state()` | Save full training state | Uses `model.save_checkpoint()` |
| `save_model()` | Save final model weights | Gathers ZeRO-3 sharded params |

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:608-1117]()

---

## DeepSpeed ZeRO Stages

### Stage Selection

The training pipeline supports three ZeRO stages via `--deepspeed_stage`:

| Stage | Optimizer State | Gradients | Parameters | Use Case |
|-------|----------------|-----------|------------|----------|
| **0** | Replicated | Replicated | Replicated | Small models, single node |
| **2** | Sharded | Sharded | Replicated | Medium models, better memory |
| **3** | Sharded | Sharded | Sharded | Large models (8B+), required for multi-node |

```mermaid
graph TB
    subgraph "ZeRO Stage 0"
        Z0Model["Full Model Copy<br/>on each GPU"]
        Z0Opt["Full Optimizer State<br/>on each GPU"]
        Z0Grad["Full Gradients<br/>on each GPU"]
    end
    
    subgraph "ZeRO Stage 2"
        Z2Model["Full Model Copy<br/>on each GPU"]
        Z2Opt["Optimizer State<br/>SHARDED across GPUs"]
        Z2Grad["Gradients<br/>SHARDED across GPUs"]
    end
    
    subgraph "ZeRO Stage 3"
        Z3Model["Model Parameters<br/>SHARDED across GPUs"]
        Z3Opt["Optimizer State<br/>SHARDED across GPUs"]
        Z3Grad["Gradients<br/>SHARDED across GPUs"]
        Z3Note["Parameters gathered<br/>just-in-time for forward/backward"]
    end
    
    Small["Small Models<br/><3B params"] --> Z0Model
    Medium["Medium Models<br/>3B-7B params"] --> Z2Model
    Large["Large Models<br/>7B+ params<br/>Multi-node"] --> Z3Model
```

### Configuration Details

**Training Config** ([rl/open-instruct/open_instruct/grpo_fast.py:643-650]()):
```python
ds_config = get_train_ds_config(
    offload=False,
    adam_offload=False,
    stage=args.deepspeed_stage,
    bf16=True,
)
ds_config["train_micro_batch_size_per_gpu"] = args.per_device_train_batch_size
ds_config["gradient_accumulation_steps"] = 1
```

**Evaluation Config** (for reference policy) ([rl/open-instruct/open_instruct/grpo_fast.py:717-725]()):
```python
ds_config = get_eval_ds_config(
    offload=False,
    # Inference model: stage 3 (sharding) or stage 0 (no sharding)
    # Stage 2 is optimizer sharding, doesn't apply to inference
    stage=args.deepspeed_stage if args.deepspeed_stage == 3 else 0,
    bf16=True,
)
```

### HfDeepSpeedConfig Integration

When using ZeRO-3, the `HfDeepSpeedConfig` must be initialized **before** calling `from_pretrained()` to enable automatic model partitioning:

```python
if ds_config is not None and ds_config["zero_optimization"]["stage"] == 3:
    dschf = HfDeepSpeedConfig(ds_config)
else:
    dschf = None
```

This instructs Transformers to partition the model directly during weight loading using `deepspeed.zero.Init`.

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:643-660](), [rl/open-instruct/open_instruct/grpo_fast.py:717-730]()

---

## Weight Broadcasting to vLLM Engines

### Process Group Initialization

Before weight broadcasting can occur, all trainers and vLLM engines must join a shared PyTorch distributed process group:

```mermaid
sequenceDiagram
    participant Master as PolicyTrainerRayProcess<br/>Rank 0
    participant Workers as PolicyTrainerRayProcess<br/>Ranks 1-N
    participant VLLM as vLLM Engines
    
    Master->>Master: Get master_address (node IP)
    Master->>Master: Allocate master_port (random socket)
    
    Master->>VLLM: engine.init_process_group.remote(<br/>master_addr, master_port, rank, world_size)
    
    VLLM->>VLLM: torch.distributed.init_process_group()
    
    Master->>Master: init_process_group(rank=0)
    
    Note over Master,VLLM: Process group "openrlhf" created<br/>world_size = num_engines * tp_size + 1
    
    Master->>Workers: Barrier signal
    Workers->>Workers: torch.distributed.barrier()
```

**World Size Calculation:**
```python
world_size = vllm_num_engines * vllm_tensor_parallel_size + 1
#            ^-- vLLM processes --^   ^-- TP per engine --^   ^-- Master trainer
```

For example, with 4 vLLM engines and TP=1: `world_size = 4 * 1 + 1 = 5`

### Broadcast Mechanism

After each training step, the master trainer (rank 0) broadcasts updated weights to all vLLM engines:

```mermaid
graph TB
    TrainStep["Training Step Complete"]
    
    TrainStep --> Broadcast["broadcast_to_vllm()"]
    
    Broadcast --> ClearCache{"Prefix caching?"}
    ClearCache -->|Yes| ResetCache["engine.reset_prefix_cache.remote()"]
    ClearCache -->|No| EmptyGPU
    
    ResetCache --> EmptyGPU["torch.cuda.empty_cache()"]
    
    EmptyGPU --> GatherMode{"gather_whole_model?"}
    
    GatherMode -->|True| GatherAll["GatheredParameters(model.parameters())<br/>Gather all params at once"]
    GatherMode -->|False| GatherIter["Iterate params, gather individually"]
    
    GatherAll --> BroadcastLoop
    GatherIter --> BroadcastLoop
    
    BroadcastLoop["For each parameter:"]
    BroadcastLoop --> NotifyVLLM["engine.update_weight.remote(name, dtype, shape)"]
    BroadcastLoop --> BCast["torch.distributed.broadcast(param.data, 0)"]
    
    NotifyVLLM --> Wait["ray.get(refs)"]
    BCast --> Wait
```

### Gathered Parameters for ZeRO-3

When `deepspeed_stage=3`, parameters are sharded across GPUs. The `deepspeed.zero.GatheredParameters` context manager temporarily gathers them for broadcasting:

**Whole Model Gathering** ([rl/open-instruct/open_instruct/grpo_fast.py:816-831]()):
```python
if args.gather_whole_model:
    with deepspeed.zero.GatheredParameters(model.parameters(), enabled=stage == 3):
        for name, param in model.named_parameters():
            # Fire all vLLM engines for broadcast
            if torch.distributed.get_rank() == 0:
                shape = param.shape if stage != 3 else param.ds_shape
                refs = [engine.update_weight.remote(name, dtype=param.dtype, shape=shape)
                        for engine in self.vllm_engines]
                torch.distributed.broadcast(param.data, 0, group=self.model_update_group)
```

**Per-Parameter Gathering** ([rl/open-instruct/open_instruct/grpo_fast.py:832-846]()):
```python
else:  # broadcast each parameter independently
    for name, param in model.named_parameters():
        with deepspeed.zero.GatheredParameters([param], enabled=stage == 3):
            if torch.distributed.get_rank() == 0:
                refs = [engine.update_weight.remote(name, dtype=param.dtype, shape=shape)
                        for engine in self.vllm_engines]
                torch.distributed.broadcast(param.data, 0, group=self.model_update_group)
```

The `gather_whole_model` flag trades off memory (gathers everything) vs. communication overhead (gather per-param).

### Backend Selection

The `vllm_sync_backend` parameter controls the communication backend:

| Backend | Use Case | Multi-Node Support |
|---------|----------|-------------------|
| `"nccl"` | GPU-to-GPU, fastest | Yes, requires multi-node NCCL setup |
| `"gloo"` | CPU fallback, slower | Yes, more stable across heterogeneous networks |

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:770-851]()

---

## Reference Policy Updates

The reference policy is updated periodically using Polyak averaging (exponential moving average):

```python
ref_param = alpha * param + (1 - alpha) * ref_param
```

where `alpha` (default 0.6) controls the update rate.

```mermaid
graph LR
    Train["Training Step"]
    
    Train --> Check{"Update freq reached?"}
    Check -->|No| Skip["Skip update"]
    Check -->|Yes| Update["update_ref_policy()"]
    
    Update --> Stage{"deepspeed_stage == 3?"}
    
    Stage -->|Yes| Z3Update["with GatheredParameters([param, ref_param]):<br/>  if rank == 0:<br/>    ref_param = alpha*param + (1-alpha)*ref_param"]
    Stage -->|No| DirectUpdate["ref_param = alpha*param + (1-alpha)*ref_param"]
    
    Z3Update --> Done
    DirectUpdate --> Done["Reference policy updated"]
```

**Key Configuration:**
- `--ref_policy_update_freq`: Steps between reference policy updates (default: None = no updates)
- `--alpha`: Polyak averaging coefficient (default: 0.6)

With ZeRO-3, the update is only performed on rank 0 after gathering parameters, then DeepSpeed automatically re-shards them.

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:852-863](), [rl/open-instruct/open_instruct/grpo_fast.py:245-260]()

---

## Multi-Node Setup and Scaling

### Ray Cluster Configuration

Multi-node training requires a Ray cluster with a head node and worker nodes. The typical setup:

1. **Start Ray head node** (on first node):
   ```bash
   ray start --head --port=6379
   ```

2. **Join worker nodes** (on other nodes):
   ```bash
   ray start --address=<head_node_ip>:6379
   ```

3. **Configure `num_learners_per_node`**:
   ```bash
   --num_learners_per_node 4 4  # 4 GPUs on node 0, 4 GPUs on node 1
   --num_learners_per_node 8 8  # 8 GPUs on each of 2 nodes
   ```

### Example: 2-Node, 16-GPU Setup

```mermaid
graph TB
    subgraph "Node 0 - Head"
        Head["Ray Head<br/>:6379"]
        
        subgraph "Training Processes"
            T0["Rank 0 (Master)<br/>GPU 0"]
            T1["Rank 1<br/>GPU 1"]
            T2["Rank 2<br/>GPU 2"]
            T3["Rank 3<br/>GPU 3"]
            T4["Rank 4<br/>GPU 4"]
            T5["Rank 5<br/>GPU 5"]
            T6["Rank 6<br/>GPU 6"]
            T7["Rank 7<br/>GPU 7"]
        end
        
        Head -.-> T0
        Head -.-> T1
        Head -.-> T2
        Head -.-> T3
        Head -.-> T4
        Head -.-> T5
        Head -.-> T6
        Head -.-> T7
    end
    
    subgraph "Node 1 - Worker"
        Worker["Ray Worker<br/>Connected to :6379"]
        
        subgraph "Training Processes "
            T8["Rank 8<br/>GPU 0"]
            T9["Rank 9<br/>GPU 1"]
            T10["Rank 10<br/>GPU 2"]
            T11["Rank 11<br/>GPU 3"]
            T12["Rank 12<br/>GPU 4"]
            T13["Rank 13<br/>GPU 5"]
            T14["Rank 14<br/>GPU 6"]
            T15["Rank 15<br/>GPU 7"]
        end
        
        Worker -.-> T8
        Worker -.-> T9
        Worker -.-> T10
        Worker -.-> T11
        Worker -.-> T12
        Worker -.-> T13
        Worker -.-> T14
        Worker -.-> T15
    end
    
    subgraph "vLLM Engines"
        V0["Engine 0<br/>Inference"]
        V1["Engine 1<br/>Inference"]
        V2["Engine 2<br/>Inference"]
        V3["Engine 3<br/>Inference"]
        V4["Engine 4<br/>Inference"]
        V5["Engine 5<br/>Inference"]
        V6["Engine 6<br/>Inference"]
        V7["Engine 7<br/>Inference"]
    end
    
    Head -.-> V0
    Head -.-> V1
    Head -.-> V2
    Head -.-> V3
    Worker -.-> V4
    Worker -.-> V5
    Worker -.-> V6
    Worker -.-> V7
    
    T0 -->|Weight Broadcast| V0
    T0 -->|Weight Broadcast| V1
    T0 -->|Weight Broadcast| V2
    T0 -->|Weight Broadcast| V3
    T0 -->|Weight Broadcast| V4
    T0 -->|Weight Broadcast| V5
    T0 -->|Weight Broadcast| V6
    T0 -->|Weight Broadcast| V7
```

**Configuration Example** ([rl/open-instruct/train_dr_tulu.sh:64-66]()):
```bash
--num_learners_per_node 8 8   # 8 training processes per node
--vllm_num_engines 8           # 8 vLLM engines total
--vllm_tensor_parallel_size 1  # No tensor parallelism
--deepspeed_stage 3            # Required for multi-node
```

### Beaker-Specific Setup (AI2 Infrastructure)

For users at AI2, multi-node Ray cluster setup is handled by `ray_node_setup.sh`:

```bash
source configs/beaker_configs/ray_node_setup.sh
```

This script:
1. Detects all allocated nodes via Beaker environment variables
2. Starts Ray head on the first node
3. Connects worker nodes to the head
4. Sets up network configuration for NCCL

Sources: [rl/open-instruct/train_dr_tulu.sh:26-28](), [rl/open-instruct/train_dr_tulu.sh:86-161]()

---

## Scaling Considerations and Best Practices

### Memory vs. Compute Tradeoffs

| Configuration | Memory per GPU | Throughput | Use Case |
|--------------|----------------|------------|----------|
| Many learners, few vLLM | Lower | Higher training steps/sec | Memory-constrained, fast training |
| Few learners, many vLLM | Higher | Higher samples/sec | Compute-constrained, large rollouts |
| Balanced | Medium | Balanced | General purpose |

### Recommended Configurations

**Single Node (8 x H100-80GB):**
```bash
--num_learners_per_node 4
--vllm_num_engines 4
--deepspeed_stage 3
--per_device_train_batch_size 1
```

**Two Nodes (16 x H100-80GB):**
```bash
--num_learners_per_node 4 4
--vllm_num_engines 8
--deepspeed_stage 3
--vllm_enforce_eager  # Required for multi-node vLLM
```

**Large Model (70B+) with Tensor Parallelism:**
```bash
--num_learners_per_node 2 2
--vllm_num_engines 2
--vllm_tensor_parallel_size 4  # 4 GPUs per vLLM engine
--deepspeed_stage 3
```

### Tensor Parallelism Impact

When using `vllm_tensor_parallel_size > 1`, each vLLM engine spans multiple GPUs:

```mermaid
graph LR
    subgraph "vLLM Engine with TP=4"
        TP0["GPU 0<br/>Layer 0-7"]
        TP1["GPU 1<br/>Layer 8-15"]
        TP2["GPU 2<br/>Layer 16-23"]
        TP3["GPU 3<br/>Layer 24-31"]
        
        TP0 <--> TP1
        TP1 <--> TP2
        TP2 <--> TP3
    end
    
    Request["Inference Request"] --> TP0
    TP3 --> Response["Generated Tokens"]
```

The model's layers are split across `vllm_tensor_parallel_size` GPUs, enabling inference of models larger than single-GPU memory.

### vLLM Memory Management

**Key Parameters:**
- `--vllm_gpu_memory_utilization` (default: 0.9): Fraction of GPU memory for KV cache
- `--vllm_enable_prefix_caching`: Shares KV cache across requests with common prefixes
- `--vllm_enforce_eager`: Disables CUDA graph capture (required for multi-node, slower)

**Prefix Caching Reset** ([rl/open-instruct/open_instruct/grpo_fast.py:805-809]()):
```python
if args.vllm_enable_prefix_caching and torch.distributed.get_rank() == 0:
    for engine in self.vllm_engines:
        cache_reset_refs.append(engine.reset_prefix_cache.remote())
```

Prefix caching must be cleared after weight updates to prevent using stale cached activations.

### Gradient Accumulation and Mini-Batches

The system supports splitting batches across multiple gradient accumulation steps:

```python
accumulation_steps = math.ceil(len(collated_query_responses) / num_mini_batches - 0.5)
```

With `--num_mini_batches 1` (default), no gradient accumulation occurs. Higher values trade memory for computation time.

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:314-337](), [rl/open-instruct/open_instruct/grpo_fast.py:882-998]()

---

## Checkpoint Management

### Checkpoint State vs. Model Weights

The system distinguishes between two types of saves:

| Type | Contents | Frequency | Method |
|------|----------|-----------|--------|
| **Checkpoint State** | Full training state: model, optimizer, scheduler, step count | `--checkpoint_state_freq` steps | `save_checkpoint_state()` |
| **Model Weights** | Final model weights only | End of training, eval checkpoints | `save_model()` |

### Checkpoint State Saving

Checkpoint states enable resuming training from exact training step:

```mermaid
graph TB
    Train["Training Step"]
    
    Train --> Check{"step % checkpoint_state_freq == 0?"}
    Check -->|No| Continue
    Check -->|Yes| Save["save_checkpoint_state()"]
    
    Save --> DeepSpeed["model.save_checkpoint(dir, client_state)"]
    
    DeepSpeed --> Rank0{"rank == 0?"}
    Rank0 -->|Yes| Clean["clean_last_n_checkpoints_deepspeed()<br/>Keep only last N"]
    Rank0 -->|No| Done
    
    Clean --> GS{"gs_bucket_path set?"}
    GS -->|Yes| Upload["ray.remote(sync_gs_bucket)()<br/>Upload to Google Cloud Storage"]
    GS -->|No| Done
    
    Upload --> Done["Checkpoint saved"]
```

**Configuration** ([rl/open-instruct/train_dr_tulu.sh:78-79]()):
```bash
--checkpoint_state_freq 50        # Save every 50 steps
--checkpoint_state_dir output/checkpoints
--keep_last_n_checkpoints 3       # Keep only last 3 checkpoints
```

### Resuming from Checkpoint

On initialization, the system attempts to load checkpoint state:

```python
if args.checkpoint_state_dir:
    path, states = self.model.load_checkpoint(
        args.checkpoint_state_dir,
        load_module_strict=True,
        load_optimizer_states=True,
        load_lr_scheduler_states=True,
    )
    optimization_steps_done = states["training_step"]
```

If successful, training resumes from `optimization_steps_done + 1`.

### Model Weight Gathering for ZeRO-3

Saving model weights with ZeRO-3 requires gathering sharded parameters:

```python
output_state_dict = {}
for k, v in model_to_save.named_parameters():
    params_to_fetch = _z3_params_to_fetch([v])
    with deepspeed.zero.GatheredParameters(params_to_fetch, enabled=len(params_to_fetch) > 0):
        vv = v.data.cpu()
        if self.rank == 0:
            output_state_dict[k] = vv
```

Only rank 0 collects the full state dict, which is then saved via `model_to_save.save_pretrained()`.

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:1034-1101](), [rl/open-instruct/open_instruct/grpo_fast.py:696-714]()

---

## Performance Monitoring

### Key Metrics

The distributed training logs several metrics to track efficiency:

| Metric | Purpose | Ideal Value |
|--------|---------|-------------|
| `val/stop_rate` | % of generations that finish naturally | High (>0.8) |
| `val/ratio` | Policy/reference logprob ratio | Near 1.0 |
| `val/ratio_var` | Variance of logprob ratio | Low variance |
| `loss/kl_avg` | KL divergence loss | Gradually increasing |
| `policy/clipfrac_avg` | % of clipped gradient steps | 0.2-0.4 |
| `real_batch_size_ratio` | % of batches with non-zero std | High (>0.8) |

### Debugging Tools

**1. Training Rollout Logging** ([rl/open-instruct/open_instruct/grpo_fast.py:390-400]()):
```bash
--log_training_rollouts
--log_training_rollouts_freq 10
--num_training_rollouts_to_log 16
```

Logs sample prompts, responses, and rewards to W&B for inspection.

**2. Trace Saving** ([rl/open-instruct/open_instruct/grpo_fast.py:357-358]()):
```bash
--save_traces
```

Saves all responses, scores, and metadata to `output/<run_name>/traces_<run_name>.jsonl`.

**3. DeepSpeed Monitor**:
DeepSpeed automatically logs memory usage, communication time, and gradient norms when `--with_tracking` is enabled.

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:1581-1611](), [rl/open-instruct/open_instruct/grpo_fast.py:1613-1628]()

---

## Common Issues and Solutions

### Issue: OOM During Weight Broadcasting

**Symptom:** CUDA out of memory during `broadcast_to_vllm()`

**Solution:**
- Set `gather_whole_model=False` to gather parameters individually
- Increase `vllm_gpu_memory_utilization` to reduce vLLM KV cache size
- Reduce `vllm_num_engines` to allocate more memory to trainers

### Issue: Multi-Node Training Hangs

**Symptom:** Training hangs at process group initialization or first broadcast

**Solutions:**
1. Enable eager execution: `--vllm_enforce_eager` (disables CUDA graphs)
2. Use GLOO backend: `--vllm_sync_backend gloo` (slower but more stable)
3. Check network connectivity between nodes (NCCL requires specific ports)
4. Verify Ray cluster is properly initialized (all nodes visible in `ray status`)

### Issue: Gradient Accumulation Errors

**Symptom:** Training crashes with batch size mismatch

**Solution:**
- Ensure `len(collated_query_responses) % world_size == 0` or enable `--allow_world_padding`
- Increase `num_unique_prompts_rollout` to generate more samples per step
- Adjust `num_samples_per_prompt_rollout` to ensure sufficient diversity

### Issue: Checkpoint Loading Failures

**Symptom:** `Failed to load checkpoint from <dir>`

**Solutions:**
- Verify checkpoint directory contains `latest` file (created by DeepSpeed)
- Check that `deepspeed_stage` matches the stage used during checkpoint saving
- Ensure `num_learners_per_node` matches (world size must be consistent)

Sources: [rl/open-instruct/open_instruct/grpo_fast.py:804-851](), [rl/open-instruct/open_instruct/grpo_fast.py:696-714]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/README.md](agent/README.md)
- [agent/evaluation/README.md](agent/evaluation/README.md)
- [agent/scripts/auto_search.sh](agent/scripts/auto_search.sh)
- [assets/dr-tulu.png](assets/dr-tulu.png)

</details>



This page provides a practical quickstart guide for new users to get DR-Tulu running. It covers the essential setup steps and introduces the three main usage paths: interactive demo, evaluation, and training.

For detailed installation instructions, see [Installation](#4.1). For comprehensive guides on each usage mode, see [Running Agent Workflows](#4.2), [Interactive Demo](#4.3), and [Setting Up Training](#4.4).

---

## Prerequisites

Before getting started with DR-Tulu, ensure you have:

| Requirement | Specification | Purpose |
|------------|---------------|---------|
| **GPU** | 1-2 GPUs (16GB+ VRAM each) | For running VLLM inference servers |
| **Python** | 3.10 | Required by all components |
| **Conda** | Latest version | For environment management |
| **API Keys** | SERPER, S2, JINA | For web search and browsing tools |
| **Disk Space** | ~50GB | For model weights and dataset cache |

**Sources:** [README.md:39-53](), [agent/README.md:14-32]()

---

## Getting Started Paths

DR-Tulu supports three main usage paths depending on your goals:

```mermaid
graph TB
    Start["New User"]
    
    subgraph "Path 1: Interactive Demo"
        Demo["launch_chat.py"]
        DemoSetup["Auto-launches<br/>MCP + VLLM"]
        DemoUse["Interactive CLI<br/>Research Questions"]
    end
    
    subgraph "Path 2: Evaluation"
        Eval["auto_search_sft.py<br/>generate-dataset"]
        EvalServers["Manual Server Launch<br/>MCP + 2x VLLM"]
        EvalRun["Batch Processing<br/>Benchmarks"]
        EvalMetrics["evaluate.py<br/>Compute Metrics"]
    end
    
    subgraph "Path 3: Training"
        Train["train_dr_tulu.sh"]
        TrainSFT["SFT Pipeline<br/>LLaMA-Factory"]
        TrainRL["RL Pipeline<br/>Open-Instruct GRPO"]
    end
    
    Start -->|"Try DR-Tulu"| Demo
    Start -->|"Benchmark Models"| Eval
    Start -->|"Train Models"| Train
    
    Demo --> DemoSetup
    DemoSetup --> DemoUse
    
    Eval --> EvalServers
    EvalServers --> EvalRun
    EvalRun --> EvalMetrics
    
    Train --> TrainSFT
    Train --> TrainRL
    
    DemoUse -.->|"See Section 4.3"| Start
    EvalMetrics -.->|"See Section 4.2"| Start
    TrainRL -.->|"See Section 4.4"| Start
```

**Path 1 (Interactive Demo)**: Best for quick experimentation. The `launch_chat.py` script automatically checks and launches required services, then starts an interactive CLI where you can ask research questions.

**Path 2 (Evaluation)**: For benchmarking models on established datasets. Requires manual server setup, then uses `auto_search_sft.py` to process benchmarks and `evaluate.py` to compute metrics.

**Path 3 (Training)**: For fine-tuning or RL training. Choose between supervised fine-tuning (SFT) using LLaMA-Factory or reinforcement learning (RL) using Open-Instruct GRPO.

**Sources:** [README.md:37-127](), [agent/README.md:34-136]()

---

## Service Architecture and Dependencies

Understanding the service architecture is essential before starting. DR-Tulu requires multiple services to operate:

```mermaid
graph TB
    subgraph "Client Layer"
        LaunchChat["scripts/launch_chat.py<br/>Interactive CLI"]
        AutoSearch["workflows/auto_search_sft.py<br/>Batch Evaluation"]
        TrainScript["train_dr_tulu.sh<br/>RL Training"]
    end
    
    subgraph "Inference Services"
        VLLMSearch["VLLM Server 1<br/>Port 30001<br/>GPU 0<br/>DR-Tulu-8B"]
        VLLMBrowse["VLLM Server 2<br/>Port 30002<br/>GPU 1<br/>Qwen3-8B"]
    end
    
    subgraph "Tool Backend"
        MCPServer["dr_agent.mcp_backend.main<br/>Port 8000<br/>MCP Server"]
        ToolRegistry["Tool Registry<br/>search_api<br/>snippet_search_api<br/>jina_browse<br/>crawl4ai_browse"]
    end
    
    subgraph "External APIs"
        SERPER["SERPER API<br/>Web Search"]
        S2["S2 API<br/>Scholar Search"]
        JINA["JINA API<br/>Web Reader"]
    end
    
    subgraph "Environment Config"
        EnvVars["Environment Variables<br/>SERPER_API_KEY<br/>S2_API_KEY<br/>JINA_API_KEY"]
        YAMLConfig["YAML Config<br/>workflows/auto_search_sft.yaml"]
    end
    
    LaunchChat -->|"Auto-launch if needed"| VLLMSearch
    LaunchChat -->|"Auto-launch if needed"| VLLMBrowse
    LaunchChat -->|"Auto-launch if needed"| MCPServer
    
    AutoSearch -->|"HTTP Requests"| VLLMSearch
    AutoSearch -->|"HTTP Requests"| VLLMBrowse
    AutoSearch -->|"HTTP Requests"| MCPServer
    
    TrainScript -->|"Ray Cluster"| VLLMSearch
    TrainScript -->|"HTTP Requests"| MCPServer
    
    VLLMSearch -.->|"Tool calls"| MCPServer
    VLLMBrowse -.->|"Tool calls"| MCPServer
    
    MCPServer --> ToolRegistry
    ToolRegistry -->|"API calls"| SERPER
    ToolRegistry -->|"API calls"| S2
    ToolRegistry -->|"API calls"| JINA
    
    EnvVars -.->|"Configure"| MCPServer
    YAMLConfig -.->|"Configure"| LaunchChat
    YAMLConfig -.->|"Configure"| AutoSearch
```

**Service Launch Order:**

1. **MCP Server** (always required): Provides tool backend for search and browse operations
   - Command: `python -m dr_agent.mcp_backend.main --port 8000`
   - Default port: 8000

2. **VLLM Servers** (required for inference): Serve language models for agent execution
   - Search Agent (GPU 0): `CUDA_VISIBLE_DEVICES=0 vllm serve rl-research/DR-Tulu-8B --dtype auto --port 30001 --max-model-len 40960`
   - Browse Agent (GPU 1): `CUDA_VISIBLE_DEVICES=1 vllm serve Qwen/Qwen3-8B --dtype auto --port 30002 --max-model-len 40960`

3. **Client Scripts**: Connect to running services
   - `launch_chat.py`: Auto-launches services if not running
   - `auto_search_sft.py`: Expects services to be running
   - Training scripts: Launch VLLM engines via Ray cluster

**Sources:** [README.md:70-78](), [agent/README.md:36-56](), [agent/scripts/auto_search.sh:2-8]()

---

## Quick Start: Interactive Demo

The fastest way to try DR-Tulu is through the interactive demo. This requires minimal setup and automatically handles service launching.

### Setup Steps

```bash
# 1. Navigate to agent directory and create environment
cd agent/
conda create -n dr_agent python=3.10 -y && conda activate dr_agent
uv pip install -e .

# 2. Set API keys (get free keys from respective services)
export SERPER_API_KEY="your_key"  # https://serper.dev/
export S2_API_KEY="your_key"      # https://api.semanticscholar.org/
export JINA_API_KEY="your_key"    # https://jina.ai/reader/

# 3. Launch interactive demo
uv run --extra vllm python scripts/launch_chat.py --model rl-research/DR-Tulu-8B
```

The `launch_chat.py` script will:
1. Check if MCP server is running on port 8000 (launch if needed)
2. Check if VLLM servers are running on ports 30001-30002 (launch if needed)
3. Initialize `auto_search_sft` workflow with configuration from [workflows/auto_search_sft.yaml]()
4. Start interactive CLI for research questions

**Interactive CLI Features:**
- Real-time display of agent reasoning and tool calls
- Automatic citation extraction and bibliography generation
- Optional verbose mode (`--verbose`) and full tool output (`--show-full-tool-output`)
- Dataset-specific instruction templates (`--dataset-name`)

For detailed interactive demo usage, see [Interactive Demo](#4.3).

**Sources:** [README.md:37-62](), [agent/README.md:64-127]()

---

## Quick Start: Running Evaluations

To benchmark DR-Tulu on evaluation datasets, you'll need to manually launch services and run evaluation scripts.

### Setup Steps

```bash
# 1. Launch MCP Server (terminal 1)
python -m dr_agent.mcp_backend.main --port 8000

# 2. Launch VLLM Server for Search Agent (terminal 2)
CUDA_VISIBLE_DEVICES=0 vllm serve rl-research/DR-Tulu-8B --dtype auto --port 30001 --max-model-len 40960

# 3. Launch VLLM Server for Browse Agent (terminal 3)
CUDA_VISIBLE_DEVICES=1 vllm serve Qwen/Qwen3-8B --dtype auto --port 30002 --max-model-len 40960

# 4. Run evaluation (terminal 4)
cd agent/

# Single benchmark example
python workflows/auto_search_sft.py \
    generate-dataset healthbench \
    --num-examples final_run \
    --max-concurrent 20 \
    --use-cache \
    --config workflows/auto_search_sft.yaml \
    --config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10,browse_tool_name=jina" \
    --output eval_output/auto_search_sft/healthbench.jsonl

# Compute metrics
python scripts/evaluate.py healthbench eval_output/auto_search_sft/healthbench.jsonl
```

### Evaluation Workflow Execution

```mermaid
sequenceDiagram
    participant User
    participant AutoSearchSFT as "auto_search_sft.py"
    participant LoadDataset as "load_dataset.py"
    participant SearchAgent as "SearchAgent"
    participant VLLMSearch as "VLLM :30001"
    participant MCPServer as "MCP :8000"
    participant EvaluatePy as "evaluate.py"
    
    User->>AutoSearchSFT: "generate-dataset healthbench"
    AutoSearchSFT->>LoadDataset: "load_benchmark_data('healthbench')"
    LoadDataset-->>AutoSearchSFT: "Dataset examples"
    
    loop For each example
        AutoSearchSFT->>SearchAgent: "run(query, config)"
        SearchAgent->>VLLMSearch: "generate(prompt)"
        VLLMSearch-->>SearchAgent: "Tool call: search_api"
        SearchAgent->>MCPServer: "execute_tool(search_api, args)"
        MCPServer-->>SearchAgent: "Search results"
        SearchAgent->>VLLMSearch: "continue generation"
        VLLMSearch-->>SearchAgent: "Final answer"
        SearchAgent-->>AutoSearchSFT: "EvalOutput object"
        AutoSearchSFT->>AutoSearchSFT: "Write to JSONL"
    end
    
    AutoSearchSFT-->>User: "eval_output/*/healthbench.jsonl"
    
    User->>EvaluatePy: "evaluate healthbench jsonl_file"
    EvaluatePy->>EvaluatePy: "Load benchmark-specific metrics"
    EvaluatePy->>EvaluatePy: "Compute RACE/FACT/F1/EM"
    EvaluatePy-->>User: "Aggregate scores"
```

### Supported Benchmarks

| Benchmark | Type | Dataset Name | Metrics |
|-----------|------|--------------|---------|
| HealthBench | Long-form | `healthbench` | RACE, FACT |
| Deep Research Bench | Long-form | `deep_research_bench` | RACE, FACT |
| ResearchQA | Long-form | `research_qa` | Coverage, F1 |
| Genetic Diseases | Domain-specific | `genetic_diseases` | Custom rubrics |
| SimpleQA | Short-form | `simpleqa` | Exact Match |
| 2WikiMultiHopQA | Short-form | `2wiki` | F1, Exact Match |
| WebWalker | Short-form | `webwalker` | F1, Exact Match |

For detailed evaluation instructions and benchmark-specific requirements, see [Running Evaluations](#4.2) and [Evaluation Metrics and Benchmarks](#2.5.2).

**Note:** SQA-CS-V2 and Deep Research Bench require additional format conversion steps. See [agent/evaluation/README.md:70-128]() for details.

**Sources:** [README.md:66-101](), [agent/scripts/auto_search.sh:1-33](), [agent/evaluation/README.md:1-130]()

---

## Quick Start: Training

DR-Tulu supports two training approaches: supervised fine-tuning (SFT) and reinforcement learning (RL).

### SFT Training

For supervised fine-tuning using high-quality demonstration data:

```bash
cd sft/llama-factory/

# See sft/llama-factory/README.md for:
# - Dataset preparation
# - Configuration setup
# - Training scripts
# - Hyperparameter tuning
```

The SFT pipeline uses LLaMA-Factory for efficient supervised fine-tuning. The resulting checkpoint can be used directly or serve as initialization for RL training.

### RL Training

For reinforcement learning with GRPO and evolving rubrics:

```bash
cd rl/open-instruct/

# See rl/open-instruct/README.md for:
# - Ray cluster setup
# - Environment configuration
# - Training script usage
# - Reward system configuration
```

The RL pipeline uses Open-Instruct with GRPO algorithm, adaptive rubrics, and tool integration via MCP. Training typically requires 8-16 GPUs across multiple nodes.

### Training Architecture Overview

```mermaid
graph TB
    subgraph "Data Preparation"
        TrainData["dr-tulu-rl-data<br/>Training prompts"]
        SFTData["High-quality demos<br/>For SFT"]
    end
    
    subgraph "SFT Stage"
        LlamaFactory["sft/llama-factory/<br/>LLaMA-Factory"]
        SFTCheckpoint["SFT Checkpoint<br/>DR-Tulu-SFT-8B"]
    end
    
    subgraph "RL Stage"
        OpenInstruct["rl/open-instruct/<br/>train_dr_tulu.sh"]
        RayCluster["Ray Cluster<br/>Distributed compute"]
        VLLMEngines["VLLM Engines<br/>4-8 instances"]
        MCPTools["MCP Server<br/>Tool backend"]
        PolicyTrainer["PolicyTrainerRayProcess<br/>DeepSpeed ZeRO"]
        RubricSystem["AdaptiveRubricBuffer<br/>Evolving criteria"]
    end
    
    subgraph "Output"
        FinalModel["DR-Tulu-RL-8B<br/>Final checkpoint"]
    end
    
    SFTData --> LlamaFactory
    LlamaFactory --> SFTCheckpoint
    
    TrainData --> OpenInstruct
    SFTCheckpoint -.->|"Optional init"| OpenInstruct
    
    OpenInstruct --> RayCluster
    RayCluster --> VLLMEngines
    RayCluster --> PolicyTrainer
    
    VLLMEngines <--> MCPTools
    VLLMEngines --> RubricSystem
    RubricSystem --> PolicyTrainer
    PolicyTrainer -.->|"Weight broadcast"| VLLMEngines
    
    PolicyTrainer --> FinalModel
```

For detailed training setup and configuration, see:
- SFT: Documentation in `sft/llama-factory/` directory
- RL: [Environment Setup and Configuration](#3.1) and [Training Pipeline and GRPO Algorithm](#3.2)
- Test training: [Setting Up Training](#4.4) for `mini_base` script

**Sources:** [README.md:105-127]()

---

## Configuration Overview

All DR-Tulu components use a hierarchical configuration system:

### Configuration Sources (Priority Order)

1. **Base YAML Config**: Default settings in [workflows/auto_search_sft.yaml]()
2. **CLI Overrides**: `--config-overrides` flag
3. **Environment Variables**: API keys and runtime settings

### Key Configuration Parameters

| Parameter | Default | Purpose | Config Location |
|-----------|---------|---------|-----------------|
| `search_agent_max_tool_calls` | 10 | Max tool calls per query | YAML / CLI override |
| `use_browse_agent` | false | Enable BrowseAgent | YAML / CLI override |
| `browse_tool_name` | "jina" | Browse tool selection | YAML / CLI override |
| `max_concurrent` | 20 | Parallel execution limit | CLI argument |
| `SERPER_API_KEY` | - | Web search API | Environment |
| `S2_API_KEY` | - | Scholar search API | Environment |
| `JINA_API_KEY` | - | Web reader API | Environment |

### Example Configuration Override

```bash
python workflows/auto_search_sft.py generate-dataset healthbench \
    --config workflows/auto_search_sft.yaml \
    --config-overrides "use_browse_agent=true,search_agent_max_tool_calls=15,browse_tool_name=crawl4ai"
```

**Sources:** [agent/README.md:23-32](), [README.md:48-53]()

---

## Troubleshooting Common Issues

### Service Connection Errors

**Symptom:** `ConnectionError: Cannot connect to MCP server at http://localhost:8000`

**Solution:**
1. Verify MCP server is running: `curl http://localhost:8000/health` (if health endpoint exists)
2. Check port availability: `lsof -i :8000`
3. Launch MCP server: `python -m dr_agent.mcp_backend.main --port 8000`

### VLLM Out of Memory

**Symptom:** `torch.cuda.OutOfMemoryError` when launching VLLM

**Solution:**
1. Reduce `--max-model-len`: Try `--max-model-len 32768` instead of 40960
2. Ensure GPU has sufficient VRAM (16GB+ recommended)
3. Close other GPU processes: `nvidia-smi` to check usage

### Missing API Keys

**Symptom:** Tool calls fail with authentication errors

**Solution:**
1. Verify environment variables are set: `echo $SERPER_API_KEY`
2. Export keys in current shell session
3. Add keys to `.env` file in `agent/` directory for persistence

### Dataset Cache Issues

**Symptom:** Datasets fail to load or download repeatedly

**Solution:**
1. Check cache directory: Default is `~/.cache/dr_agent`
2. Clear cache if corrupted: `rm -rf ~/.cache/dr_agent`
3. Verify internet connectivity for initial downloads

**Sources:** [agent/README.md:36-56](), [README.md:70-78]()

---

## Next Steps

Now that you understand the basic setup, proceed to detailed guides:

- **[Installation](#4.1)**: Comprehensive installation instructions for both agent library and RL training
- **[Running Agent Workflows](#4.2)**: Detailed guide to batch evaluation and dataset processing
- **[Interactive Demo](#4.3)**: Full tutorial on interactive CLI features and usage patterns
- **[Setting Up Training](#4.4)**: Step-by-step training setup for both SFT and RL pipelines

For advanced topics, see:
- **[Customizing Workflows](#5.1)**: Create custom agents and workflows
- **[Extending the Tool System](#5.2)**: Add custom tools to MCP backend
- **[Training Configuration](#5.3)**: Advanced hyperparameter tuning and configuration

**Sources:** [README.md:1-150](), [agent/README.md:1-137]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/README.md](agent/README.md)
- [agent/pyproject.toml](agent/pyproject.toml)
- [agent/scripts/auto_search.sh](agent/scripts/auto_search.sh)
- [agent/workflows/auto_search_sft-oai.yaml](agent/workflows/auto_search_sft-oai.yaml)
- [rl/open-instruct/README.md](rl/open-instruct/README.md)
- [rl/open-instruct/convert_rar_data.py](rl/open-instruct/convert_rar_data.py)
- [rl/open-instruct/train_dr_tulu_mini_base.sh](rl/open-instruct/train_dr_tulu_mini_base.sh)

</details>



This page provides step-by-step installation instructions for both the DR-Tulu agent library and RL training system. After completing these steps, you will have a working environment ready to run workflows, evaluations, and training jobs.

For detailed configuration options specific to each subsystem, see [Agent Library Installation and Configuration](#2.1) or [RL Environment Setup](#3.1). For running your first workflow after installation, see [Running Agent Workflows](#4.2).

## Prerequisites

DR-Tulu requires the following base prerequisites:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | ≥3.10 | Runtime environment |
| CUDA | Compatible with PyTorch | GPU acceleration (optional for inference, required for training) |
| Conda/Mamba | Latest | Environment management (recommended) |
| uv | Latest | Fast Python package installer |

**Hardware Requirements:**

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU (Inference) | 1x GPU with 24GB VRAM | 2x GPUs for parallel search/browse agents |
| GPU (Training) | 1x GPU with 40GB VRAM | 8-16x GPUs across 1-2 nodes |
| RAM | 32GB | 64GB+ |
| Disk | 50GB | 100GB+ for datasets and model checkpoints |

Sources: [agent/README.md:10-19](), [rl/open-instruct/README.md:16-27](), [rl/open-instruct/train_dr_tulu_mini_base.sh:48-50]()

## Installation Architecture Overview

```mermaid
graph TB
    subgraph "Repository Structure"
        Repo["dr-tulu/<br/>Repository Root"]
        AgentDir["agent/<br/>dr-agent-lib"]
        RLDir["rl/open-instruct/<br/>RL Training"]
    end
    
    subgraph "Agent Library Installation"
        AgentClone["Clone repository"]
        AgentEnv["Create conda env<br/>dr_agent"]
        AgentPyproject["pyproject.toml<br/>dependencies"]
        AgentUV["uv pip install -e ."]
        AgentOptional["Optional: vllm,<br/>playwright"]
        AgentEnvFile[".env file<br/>API keys"]
    end
    
    subgraph "RL Training Installation"
        RLClone["Navigate to<br/>rl/open-instruct/"]
        RLSync["uv sync"]
        RLPyproject["pyproject.toml<br/>in RL dir"]
        RLEnvFile[".env file<br/>API keys"]
        RLDocker["Optional:<br/>Docker build"]
    end
    
    subgraph "External Services"
        APIs["API Keys:<br/>SERPER, S2, JINA,<br/>OPENAI, WANDB"]
        VLLM["vLLM Servers<br/>ports 30001-30003"]
        MCP["MCP Server<br/>port 8000"]
    end
    
    Repo --> AgentDir
    Repo --> RLDir
    
    AgentDir --> AgentClone
    AgentClone --> AgentEnv
    AgentEnv --> AgentUV
    AgentUV --> AgentPyproject
    AgentPyproject --> AgentOptional
    AgentOptional --> AgentEnvFile
    AgentEnvFile --> APIs
    
    RLDir --> RLClone
    RLClone --> RLSync
    RLSync --> RLPyproject
    RLPyproject --> RLEnvFile
    RLEnvFile --> APIs
    RLSync --> RLDocker
    
    AgentEnvFile --> VLLM
    AgentEnvFile --> MCP
    RLEnvFile --> VLLM
    RLEnvFile --> MCP
```

Sources: [agent/README.md:10-33](), [rl/open-instruct/README.md:16-42]()

## Repository Clone

Clone the DR-Tulu repository from GitHub:

```bash
git clone https://github.com/rlresearch/dr-tulu.git
cd dr-tulu
```

The repository has two main installation targets:
- `agent/` - The dr-agent-lib for inference and evaluation
- `rl/open-instruct/` - The RL training system

Sources: [rl/open-instruct/README.md:18-22]()

## Agent Library Installation

### Step 1: Create Python Environment

Navigate to the agent directory and create a conda environment:

```bash
cd agent
conda create -n dr_agent python=3.10 -y
conda activate dr_agent
```

Sources: [agent/README.md:14-15]()

### Step 2: Install Core Dependencies

Install the agent library using `uv` for fast dependency resolution:

```bash
# Install development version (editable)
uv pip install -e .

# OR install from PyPI (non-editable)
uv pip install dr_agent
```

The development version (`-e .`) is recommended for customization and development work. The `pyproject.toml` file defines all core dependencies including:

| Dependency | Purpose |
|------------|---------|
| `fastmcp` | MCP server framework |
| `requests`, `aiohttp` | HTTP clients |
| `pydantic` | Configuration validation |
| `transformers` | Model interfaces |
| `litellm`, `cohere` | LLM API clients |
| `crawl4ai` | Web content extraction |
| `datasets` | Benchmark dataset loading |

Sources: [agent/README.md:17-19](), [agent/pyproject.toml:30-55]()

### Step 3: Install Optional Dependencies

For running vLLM servers locally:

```bash
uv pip install -e ".[vllm]"
```

For web browsing with `crawl4ai` (requires Playwright):

```bash
playwright install
playwright install-deps
```

The `[vllm]` extra is defined in `pyproject.toml` and includes the `vllm` package needed for local model serving. The `[all]` extra includes all optional dependencies.

Sources: [agent/README.md:21](), [agent/pyproject.toml:64-69]()

### Step 4: Configure API Keys

Create a `.env` file in the `agent/` directory with required API keys:

```bash
cd agent
touch .env
```

Add the following environment variables to `.env`:

```bash
S2_API_KEY=your_semantic_scholar_key
SERPER_API_KEY=your_serper_key
JINA_API_KEY=your_jina_key
OPENAI_API_KEY=your_openai_key  # Optional, for OpenAI models
```

**API Key Sources:**

| Service | Purpose | URL |
|---------|---------|-----|
| Semantic Scholar (S2) | Academic paper search | https://api.semanticscholar.org/ |
| SERPER | Web search API | https://serper.dev/ |
| JINA | Web page reader/cleaner | https://jina.ai/reader/ |
| OpenAI | GPT models (optional) | https://platform.openai.com/ |

Sources: [agent/README.md:23-32](), [agent/workflows/auto_search_sft-oai.yaml:4-5]()

## RL Training System Installation

### Step 1: Navigate to RL Directory

```bash
cd rl/open-instruct
```

Sources: [rl/open-instruct/README.md:18-22]()

### Step 2: Install Dependencies with uv

The RL training system uses `uv` for dependency management:

```bash
uv sync
```

This command reads the `pyproject.toml` in the `rl/open-instruct/` directory and installs all required dependencies including Ray, DeepSpeed, and the dr-agent-lib package.

Sources: [rl/open-instruct/README.md:24-27]()

### Step 3: Configure Environment Variables

Create a `.env` file in the `rl/open-instruct/` directory:

```bash
cd rl/open-instruct
touch .env
```

Add the required API keys:

```bash
S2_API_KEY=your_semantic_scholar_key
SERPER_API_KEY=your_serper_key
JINA_API_KEY=your_jina_key
OPENAI_API_KEY=your_openai_key  # Required for rubric generation
WANDB_API_KEY=your_wandb_key    # Required for experiment tracking
```

For training with `crawl4ai` instead of JINA:

```bash
export CRAWL4AI_BLOCKLIST_PATH=/path/to/blocklist.txt
```

Sources: [rl/open-instruct/README.md:29-36](), [rl/open-instruct/train_dr_tulu_mini_base.sh:8-13]()

### Step 4: Optional Docker Setup

For containerized deployments, build the Docker image:

```bash
docker build -t dr-tulu-rl .
```

The Dockerfile is located at `rl/open-instruct/Dockerfile` and includes all necessary dependencies.

Sources: [rl/open-instruct/README.md:40-43]()

## Installation Component Mapping

```mermaid
graph LR
    subgraph "Agent Library Components"
        PyprojectAgent["agent/pyproject.toml"]
        SetupAgent["setuptools build"]
        DrAgentPkg["dr_agent/<br/>Python package"]
        
        MCPBackend["dr_agent.mcp_backend.main"]
        Workflows["dr_agent.workflows"]
        SharedPrompts["dr_agent.shared_prompts"]
    end
    
    subgraph "RL Training Components"
        PyprojectRL["rl/open-instruct/<br/>pyproject.toml"]
        UVLock["uv.lock"]
        OpenInstruct["open_instruct/<br/>Python package"]
        
        GRPOFast["open_instruct.grpo_fast"]
        SearchUtils["open_instruct.search_utils"]
        MCPTools["search_utils.mcp_tools"]
    end
    
    subgraph "Configuration Files"
        EnvAgent[".env in agent/"]
        EnvRL[".env in rl/open-instruct/"]
        YAMLConfig["workflows/*.yaml"]
        TrainScript["train_dr_tulu.sh"]
    end
    
    PyprojectAgent --> SetupAgent
    SetupAgent --> DrAgentPkg
    DrAgentPkg --> MCPBackend
    DrAgentPkg --> Workflows
    DrAgentPkg --> SharedPrompts
    
    PyprojectRL --> UVLock
    UVLock --> OpenInstruct
    OpenInstruct --> GRPOFast
    OpenInstruct --> SearchUtils
    SearchUtils --> MCPTools
    
    EnvAgent --> MCPBackend
    EnvRL --> GRPOFast
    YAMLConfig --> Workflows
    TrainScript --> GRPOFast
```

Sources: [agent/pyproject.toml:1-83](), [agent/README.md:10-33](), [rl/open-instruct/README.md:16-43]()

## Verifying the Installation

### Verify Agent Library Installation

Check that the package is installed correctly:

```bash
python -c "import dr_agent; print(dr_agent.__file__)"
```

This should print the path to the installed `dr_agent` package.

### Verify RL Training Installation

Check that Ray and DeepSpeed are available:

```bash
python -c "import ray; import deepspeed; print('RL dependencies installed')"
```

### Check Service Availability

Verify that you can launch the MCP server:

```bash
cd agent
python -m dr_agent.mcp_backend.main --port 8000 --help
```

This should display the help message for the MCP server without errors.

Sources: [agent/README.md:36-40](), [agent/scripts/auto_search.sh:8]()

## Environment Variables Reference

The following environment variables are used across the system:

| Variable | Required By | Purpose | Default |
|----------|-------------|---------|---------|
| `S2_API_KEY` | Both | Semantic Scholar API access | None |
| `SERPER_API_KEY` | Both | Web search via SERPER | None |
| `JINA_API_KEY` | Both | Web page cleaning via JINA | None |
| `OPENAI_API_KEY` | RL Training | GPT models for rubric generation | None |
| `WANDB_API_KEY` | RL Training | Experiment tracking | None |
| `MCP_CACHE_DIR` | Both | MCP server cache directory | `.cache-{hostname}` |
| `MCP_TRANSPORT_PORT` | RL Training | MCP server port | `8003` |
| `CRAWL4AI_BLOCKLIST_PATH` | RL Training (optional) | Blocklist for web crawling | None |
| `VLLM_ALLOW_LONG_MAX_MODEL_LEN` | Both | Allow longer context in vLLM | `0` |
| `MCP_MAX_CONCURRENT_CALLS` | RL Training | Max concurrent tool calls | `512` |
| `RUBRIC_JUDGE_MODEL` | RL Training | Model for rubric evaluation | `gpt-4o-mini` |

Sources: [agent/README.md:23-32](), [rl/open-instruct/train_dr_tulu_mini_base.sh:8-13](), [agent/workflows/auto_search_sft-oai.yaml:4-14]()

## Common Installation Issues

### Missing API Keys

**Symptom:** MCP server fails to start or tools return errors.

**Solution:** Ensure all required API keys are set in the `.env` file. The MCP server loads environment variables using `python-dotenv`.

### vLLM Installation Conflicts

**Symptom:** `uv pip install -e ".[vllm]"` fails with CUDA version mismatches.

**Solution:** Install vLLM separately with your specific CUDA version:

```bash
pip install vllm --extra-index-url https://download.pytorch.org/whl/cu121
```

### Playwright Browser Installation

**Symptom:** `crawl4ai` fails with "Browser not found" errors.

**Solution:** Run playwright installation commands:

```bash
playwright install chromium
playwright install-deps
```

### Ray Cluster Connection Issues

**Symptom:** RL training fails to connect to Ray head node.

**Solution:** Verify firewall rules allow connections on port 8888. Check that head node IP is accessible from worker nodes.

Sources: [agent/README.md:21](), [rl/open-instruct/README.md:49-59]()

## Next Steps

After installation, you can:

1. **Launch the interactive chat demo** - See [Interactive Demo](#4.3)
2. **Run batch evaluations** - See [Running Evaluations](#2.5.1)
3. **Start an RL training job** - See [Setting Up Training](#4.4)
4. **Customize workflows** - See [Customizing Workflows](#5.1)

The basic workflow requires launching three services:
1. MCP server on port 8000 (tools backend)
2. vLLM server on port 30001 (search agent model)
3. vLLM server on port 30002 (browse agent model, optional)

For detailed instructions on launching these services, see [Running Agent Workflows](#4.2).

Sources: [agent/README.md:34-77](), [agent/scripts/auto_search.sh:1-9]()

---

# Page: Running Agent Workflows

# Running Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [agent/scripts/auto_search-debug-oai.sh](agent/scripts/auto_search-debug-oai.sh)
- [agent/scripts/auto_search.sh](agent/scripts/auto_search.sh)
- [agent/workflows/auto_search_sft.py](agent/workflows/auto_search_sft.py)

</details>



This page provides a practical guide to executing agent workflows for research tasks using the DR-Tulu agent library. It covers the command-line interface, configuration system, and batch evaluation workflows. For interactive chat-based usage, see [Interactive Demo](#4.3). For detailed explanations of the workflow architecture and agent implementations, see [Workflows and Agents](#2.2).

## Purpose and Scope

This tutorial demonstrates how to run the `auto_search_sft` workflow to process research questions through the AutoReasonSearchWorkflow pipeline. The workflow executes search queries, browses web pages, and synthesizes answers with citations using the DR-Tulu model. This page focuses on batch evaluation mode where multiple examples from benchmark datasets are processed programmatically.

**Sources:** [agent/README.md:34-62]()

## Prerequisites and Service Requirements

Before running workflows, three services must be active:

1. **MCP Server** (port 8000): Provides tool backend for search and browse operations
2. **Search Agent VLLM Server** (port 30001): Serves the DR-Tulu-8B model
3. **Browse Agent VLLM Server** (port 30002): Serves the Qwen3-8B model for webpage summarization

### Service Launch Commands

```bash
# Terminal 1: Launch MCP Server
MCP_CACHE_DIR=".cache-$(hostname)" python -m dr_agent.mcp_backend.main --port 8000

# Terminal 2: Launch Search Agent VLLM Server
CUDA_VISIBLE_DEVICES=0 vllm serve rl-research/DR-Tulu-8B --dtype auto --port 30001 --max-model-len 40960

# Terminal 3: Launch Browse Agent VLLM Server (if using browse agent)
CUDA_VISIBLE_DEVICES=1 vllm serve Qwen/Qwen3-8B --dtype auto --port 30002 --max-model-len 40960
```

```mermaid
graph TB
    subgraph "Service Infrastructure"
        MCP["MCP Server<br/>:8000<br/>python -m dr_agent.mcp_backend.main"]
        VLLM1["Search Agent VLLM<br/>:30001 GPU 0<br/>DR-Tulu-8B"]
        VLLM2["Browse Agent VLLM<br/>:30002 GPU 1<br/>Qwen3-8B"]
    end
    
    subgraph "Workflow Execution"
        CLI["python workflows/auto_search_sft.py<br/>generate-dataset"]
        Workflow["AutoReasonSearchWorkflow"]
        SearchAgent["SearchAgent"]
        BrowseAgent["WebPageReaderAgentV2"]
    end
    
    CLI --> Workflow
    Workflow --> SearchAgent
    Workflow --> BrowseAgent
    
    SearchAgent --> VLLM1
    SearchAgent --> MCP
    BrowseAgent --> VLLM2
    BrowseAgent --> MCP
    
    MCP --> Tools["External APIs<br/>SERPER/S2/JINA"]
```

**Sources:** [agent/README.md:36-50](), [agent/scripts/auto_search.sh:1-8]()

## Command-Line Interface

The workflow is executed through the `auto_search_sft.py` script with the `generate-dataset` command:

```bash
python workflows/auto_search_sft.py generate-dataset <dataset_name> [options]
```

### Core Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `dataset_name` | Name of the evaluation dataset to process | `healthbench`, `researchqa`, `simpleqa` |
| `--num-examples` | Number of examples to process | `10`, `final_run` (all examples) |
| `--max-concurrent` | Maximum parallel executions | `20` |
| `--batch-size` | Batch size for processing | `20` |
| `--config` | YAML configuration file path | `workflows/auto_search_sft.yaml` |
| `--config-overrides` | Comma-separated config overrides | `use_browse_agent=true,search_agent_max_tool_calls=10` |
| `--output` | Output JSONL file path | `eval_output/healthbench.jsonl` |
| `--use-cache` | Enable result caching | flag |

### Entry Point Mapping

```mermaid
graph LR
    CLI["workflows/auto_search_sft.py<br/>generate-dataset"]
    
    Main["if __name__ == '__main__':<br/>AutoReasonSearchWorkflow.app()"]
    
    BaseApp["BaseWorkflow.app()<br/>CLI argument parsing"]
    
    GenDataset["generate_dataset()<br/>Load dataset & execute"]
    
    Map["map()<br/>Parallel execution with semaphore"]
    
    Call["__call__()<br/>Single example workflow"]
    
    CLI --> Main
    Main --> BaseApp
    BaseApp --> GenDataset
    GenDataset --> Map
    Map --> Call
```

**Sources:** [agent/workflows/auto_search_sft.py:571-572](), [agent/scripts/auto_search.sh:22-30]()

## Configuration System

The workflow uses a three-tier configuration merge hierarchy:

```mermaid
graph TB
    YAML["YAML Configuration File<br/>workflows/auto_search_sft.yaml<br/>Base defaults"]
    
    CLI["CLI Arguments<br/>--config-overrides<br/>Override specific params"]
    
    ENV["Environment Variables<br/>API keys, ports<br/>Runtime injection"]
    
    Config["AutoReasonSearchWorkflow.Configuration<br/>Final merged configuration"]
    
    Components["setup_components()<br/>Initialize agents, tools, clients"]
    
    YAML --> Config
    CLI --> Config
    ENV --> Config
    
    Config --> Components
    
    Components --> SearchAgent["SearchAgent instance"]
    Components --> BrowseAgent["WebPageReaderAgentV2 instance"]
    Components --> Tools["Tool instances<br/>SerperSearchTool<br/>Crawl4AIBrowseTool"]
```

### Configuration Class Structure

The `AutoReasonSearchWorkflow.Configuration` class defines all configurable parameters:

| Parameter Category | Key Parameters |
|-------------------|----------------|
| **Search Agent** | `search_agent_base_url`, `search_agent_model_name`, `search_agent_max_tool_calls`, `search_agent_temperature` |
| **Browse Agent** | `use_browse_agent`, `browse_agent_base_url`, `browse_agent_model_name` |
| **MCP Transport** | `mcp_transport_type`, `mcp_port`, `mcp_executable` |
| **Search Config** | `search_tool_name` (`serper`/`s2`), `number_documents_to_search`, `search_timeout` |
| **Browse Config** | `browse_tool_name` (`crawl4ai`/`jina`/`serper`), `browse_max_pages_to_fetch`, `browse_timeout` |
| **Prompt** | `prompt_version`, `tool_parser` |

**Sources:** [agent/workflows/auto_search_sft.py:250-292]()

### Configuration Overrides

Configuration overrides are specified as comma-separated `key=value` pairs:

```bash
--config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10,browse_tool_name=jina"
```

This override syntax allows runtime customization without modifying YAML files.

**Sources:** [agent/scripts/auto_search.sh:29]()

## Workflow Execution Flow

When a workflow executes, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Script as auto_search_sft.py
    participant Workflow as AutoReasonSearchWorkflow
    participant Dataset as load_dataset()
    participant Map as map() executor
    participant Call as __call__()
    participant SearchAgent
    participant BrowseAgent
    participant Output as EvalOutput JSONL
    
    Script->>Workflow: generate-dataset command
    Workflow->>Dataset: Load benchmark dataset
    Dataset-->>Workflow: List of examples
    
    Workflow->>Workflow: _shard_dataset_for_worker()
    
    Workflow->>Map: Execute with semaphore
    
    loop For each example
        Map->>Call: Process single question
        Call->>SearchAgent: Generate search queries & execute tools
        SearchAgent-->>Call: Search results + traces
        
        opt Browse agent enabled
            Call->>BrowseAgent: Summarize webpage content
            BrowseAgent-->>Call: Cleaned summaries
        end
        
        opt No <answer> tag in search output
            Call->>SearchAgent: Call AnswerAgent.prompt()
            SearchAgent-->>Call: Synthesized answer
        end
        
        Call-->>Map: EvalOutput object
        Map->>Output: Write JSONL line
    end
    
    Workflow->>Workflow: _try_merge_worker_results()
    Workflow->>Output: Final output file
```

**Sources:** [agent/workflows/auto_search_sft.py:453-568]()

## Workflow Implementation Details

### Component Setup

The `setup_components()` method initializes all agents and tools based on configuration:

```mermaid
graph TB
    Setup["setup_components()"]
    
    subgraph "Tool Initialization"
        SearchTool["SerperSearchTool or<br/>SemanticScholarSnippetSearchTool<br/>name='snippet_search'"]
        SearchTool2["SerperSearchTool<br/>name='google_search'"]
        BrowseTool["Crawl4AIBrowseTool or<br/>JinaBrowseTool or<br/>SerperBrowseTool<br/>name='browse_webpage'"]
    end
    
    subgraph "Agent Initialization"
        LLMClient["LLMToolClient<br/>VLLM connection"]
        SearchAgentInit["SearchAgent instance<br/>tools list + prompt_version"]
        AnswerAgentInit["AnswerAgent instance<br/>prompt_version"]
    end
    
    subgraph "Optional Browse Agent"
        BrowseAgentInit["WebPageReaderAgentV2<br/>as_tool()"]
        ChainedTool["ChainedTool<br/>[browse_tool, browse_agent]<br/>output_formatting='last'"]
    end
    
    Setup --> SearchTool
    Setup --> SearchTool2
    Setup --> BrowseTool
    
    Setup --> LLMClient
    LLMClient --> SearchAgentInit
    LLMClient --> AnswerAgentInit
    
    BrowseTool --> ChainedTool
    BrowseAgentInit --> ChainedTool
    
    SearchTool --> SearchAgentInit
    SearchTool2 --> SearchAgentInit
    ChainedTool --> SearchAgentInit
```

**Sources:** [agent/workflows/auto_search_sft.py:294-451]()

### Agent Prompt Construction

Each agent type has specific prompt formatting:

**SearchAgent** constructs prompts based on dataset type:

- Short-form datasets (`simpleqa`, `2wiki`, `webwalker`, etc.) use `exact_answer` instruction field
- Long-form datasets (`sqav2`, `genetic_diseases_qa`) use `long_form` instruction field  
- Research datasets (`healthbench`, `deep_research_bench`, `researchqa`) use `short_form` instruction field

The prompt includes system instructions from `UNIFIED_TOOL_CALLING_STRUCTURED_PROMPTS` and dataset-specific additional instructions.

**Sources:** [agent/workflows/auto_search_sft.py:72-150]()

**AnswerAgent** synthesizes final answers when the SearchAgent doesn't produce an `<answer>` tag. It receives the question, search history, and a synthesis instruction.

**Sources:** [agent/workflows/auto_search_sft.py:154-214]()

### Tool Call Processing

The workflow tracks all tool calls and extracts citation metadata:

```python
# Pseudocode from __call__ method
browsed_links = []
searched_links = []
total_tool_calls = 0
failed_tool_calls = 0

for tool_output in results.tool_calls:
    if tool_output.error:
        failed_tool_calls += 1
    
    if tool_output.tool_name in ["snippet_search", "google_search"]:
        searched_links.extend([doc.url for doc in tool_output.documents])
    
    if tool_output.tool_name == "browse_webpage":
        browsed_links.extend([doc.url for doc in tool_output.documents])
```

**Sources:** [agent/workflows/auto_search_sft.py:496-531]()

## Output Format

The workflow produces JSONL files where each line is an `EvalOutput` object:

```json
{
  "example_id": "healthbench_123",
  "final_response": "The answer with citations...",
  "full_traces": {
    "generated_text": "Full model output including tool calls...",
    "tool_calls": [...],
    "num_tool_calls": 7,
    "messages": [...]
  },
  "browsed_links": ["https://example.com/page1", ...],
  "searched_links": ["https://google.com/result1", ...],
  "total_tool_calls": 7,
  "total_failed_tool_calls": 0,
  "failed_tool_call_errors": []
}
```

This format enables:
- **Resumption**: Re-running with `--use-cache` skips completed examples
- **Analysis**: Full traces contain all tool call details for debugging
- **Evaluation**: Downstream evaluation scripts parse JSONL for metrics computation

**Sources:** [agent/workflows/auto_search_sft.py:536-567]()

## Practical Examples

### Example 1: Basic Workflow Execution

Process 10 examples from HealthBench with default configuration:

```bash
python workflows/auto_search_sft.py \
    generate-dataset healthbench \
    --num-examples 10 \
    --max-concurrent 5 \
    --batch-size 5 \
    --config workflows/auto_search_sft.yaml \
    --output eval_output/healthbench_test.jsonl
```

**Sources:** [agent/scripts/auto_search.sh:20-30]()

### Example 2: Workflow with Browse Agent

Enable webpage browsing and limit tool calls:

```bash
python workflows/auto_search_sft.py \
    generate-dataset researchqa \
    --num-examples 50 \
    --max-concurrent 20 \
    --batch-size 20 \
    --use-cache \
    --config workflows/auto_search_sft.yaml \
    --config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10,browse_tool_name=jina" \
    --output eval_output/researchqa_with_browse.jsonl
```

This configuration:
- Enables `WebPageReaderAgentV2` for webpage summarization
- Limits each question to 10 tool calls maximum
- Uses JINA browse tool for webpage fetching

**Sources:** [agent/scripts/auto_search.sh:29]()

### Example 3: Full Benchmark Suite

Process all benchmark datasets:

```bash
#!/bin/bash
SAVE_FOLDER=eval_output/
MODEL=auto_search_sft
YAML_CONFIG=workflows/auto_search_sft.yaml

for task in healthbench researchqa genetic_diseases_qa; do
    echo "Running $MODEL on $task"
    python workflows/$MODEL.py \
        generate-dataset $task \
        --num-examples final_run \
        --max-concurrent 20 \
        --batch-size 20 \
        --use-cache \
        --config $YAML_CONFIG \
        --config-overrides "use_browse_agent=true,search_agent_max_tool_calls=10,browse_tool_name=jina" \
        --output $SAVE_FOLDER/$MODEL/$task.jsonl

    python scripts/evaluate.py $task $SAVE_FOLDER/$MODEL/$task.jsonl
done
```

**Sources:** [agent/scripts/auto_search.sh:20-33]()

### Example 4: Using OpenAI Models

The workflow supports OpenAI-compatible API endpoints:

```bash
export OPENAI_API_KEY="sk-..."

python workflows/auto_search_sft.py \
    generate-dataset deep_research_bench \
    --num-examples 10 \
    --config workflows/auto_search_sft-oai.yaml \
    --config-overrides "use_browse_agent=true" \
    --output eval_output/drb_gpt4.jsonl
```

The OAI configuration file specifies OpenAI model endpoints instead of VLLM servers.

**Sources:** [agent/scripts/auto_search-debug-oai.sh:18-26](), [agent/README.md:58-62]()

## Multi-Worker Execution

For large-scale evaluation, the workflow supports dataset sharding across multiple workers:

```bash
# Worker 0 of 4
python workflows/auto_search_sft.py \
    generate-dataset healthbench \
    --num-examples final_run \
    --worker-id 0 \
    --num-workers 4 \
    --output eval_output/healthbench_worker0.jsonl

# Worker 1 of 4
python workflows/auto_search_sft.py \
    generate-dataset healthbench \
    --num-examples final_run \
    --worker-id 1 \
    --num-workers 4 \
    --output eval_output/healthbench_worker1.jsonl

# ... workers 2 and 3 ...

# Merge results
python workflows/auto_search_sft.py \
    merge-results \
    --input-pattern "eval_output/healthbench_worker*.jsonl" \
    --output eval_output/healthbench_merged.jsonl
```

The `_shard_dataset_for_worker()` method ensures each worker processes a disjoint subset of examples.

**Sources:** For detailed multi-worker patterns, see [Multi-Worker Evaluation and Rejection Sampling](#5.4)

## Common Configuration Patterns

### Tool Selection Patterns

| Use Case | `search_tool_name` | `browse_tool_name` |
|----------|-------------------|-------------------|
| General web research | `serper` | `jina` |
| Academic paper research | `s2` | `crawl4ai` |
| Cost-optimized (S2 only) | `s2-only` | `None` |
| No browsing | `serper` | `None` |

### Performance Tuning

| Parameter | Low Resource | Balanced | High Performance |
|-----------|--------------|----------|------------------|
| `max_concurrent` | 5 | 10 | 20 |
| `batch_size` | 5 | 10 | 20 |
| `search_agent_max_tool_calls` | 5 | 10 | 15 |
| `search_timeout` | 30 | 60 | 120 |
| `browse_timeout` | 30 | 60 | 120 |

**Sources:** [agent/workflows/auto_search_sft.py:250-292]()

## Troubleshooting

### Service Connection Failures

If workflow fails with connection errors:

1. Verify MCP server is running: `curl http://localhost:8000/health`
2. Verify VLLM servers are running: `curl http://localhost:30001/health`
3. Check API keys in `.env` file: `SERPER_API_KEY`, `S2_API_KEY`, `JINA_API_KEY`

### Tool Call Timeouts

If tool calls frequently timeout:

- Increase `search_timeout` or `browse_timeout` in config overrides
- Reduce `max_concurrent` to limit simultaneous API requests
- Check external API rate limits

### Memory Issues

If VLLM servers crash with OOM:

- Reduce `max_model_len` parameter in VLLM server launch command
- Use fewer concurrent workers
- Process smaller batches (`--batch-size` parameter)

**Sources:** [agent/README.md:23-32]()

---

# Page: Interactive Demo

# Interactive Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/evaluation/README.md](agent/evaluation/README.md)
- [agent/scripts/interactive_auto_search.py](agent/scripts/interactive_auto_search.py)
- [agent/scripts/launch_chat.py](agent/scripts/launch_chat.py)
- [assets/dr-tulu.png](assets/dr-tulu.png)

</details>



This document describes the interactive CLI demo for DR-Tulu, which provides a user-friendly interface for asking research questions and observing the model's search, reasoning, and synthesis process in real-time. The demo automatically manages required services and displays structured output with citations.

For running batch evaluations across benchmarks, see [Running Evaluations](#2.5.1). For creating custom workflows programmatically, see [Customizing Workflows](#5.1).

**Sources:** [README.md:36-62](), [agent/scripts/launch_chat.py:1-506](), [agent/scripts/interactive_auto_search.py:1-711]()

---

## System Overview

The interactive demo consists of two primary scripts:

| Script | Purpose | Key Responsibilities |
|--------|---------|---------------------|
| `launch_chat.py` | Service orchestrator | Checks/launches MCP and vLLM servers, manages cleanup, invokes interactive chat |
| `interactive_auto_search.py` | Chat interface | Provides rich terminal UI, executes workflow, displays real-time results |

The system requires 1-2 GPUs and external API keys (SERPER, S2, JINA) to function.

**Sources:** [agent/scripts/launch_chat.py:1-10](), [agent/scripts/interactive_auto_search.py:1-12]()

---

## Launch Process Architecture

### Service Launch Sequence

```mermaid
sequenceDiagram
    participant User
    participant LaunchChat as "launch_chat.py"
    participant MCP as "MCP Server<br/>Port 8000"
    participant VLLM1 as "vLLM Search<br/>Port 30001 GPU 0"
    participant VLLM2 as "vLLM Browse<br/>Port 30002 GPU 1"
    participant InteractiveChat as "interactive_auto_search.py"
    
    User->>LaunchChat: Execute with --model flag
    
    LaunchChat->>LaunchChat: "Parse args, resolve config path"
    LaunchChat->>LaunchChat: "Read YAML config"
    
    LaunchChat->>MCP: "check_mcp_server(port=8000)"
    alt MCP not running
        LaunchChat->>User: "Launch MCP server? (y/n)"
        User-->>LaunchChat: "y"
        LaunchChat->>MCP: "launch_mcp_server()"
        LaunchChat->>LaunchChat: "Wait for port check"
        MCP-->>LaunchChat: "Server ready"
    end
    
    LaunchChat->>VLLM1: "check_vllm_server(search_base_url)"
    alt Search vLLM not running
        LaunchChat->>VLLM1: "launch_vllm_server(model, port=30001, gpu=0)"
        LaunchChat->>LaunchChat: "Wait up to 5 minutes"
        VLLM1-->>LaunchChat: "Server ready"
    end
    
    LaunchChat->>VLLM2: "check_vllm_server(browse_base_url)"
    alt Browse vLLM not running
        LaunchChat->>VLLM2: "launch_vllm_server(model, port=30002, gpu=1)"
        LaunchChat->>LaunchChat: "Wait up to 5 minutes"
        VLLM2-->>LaunchChat: "Server ready"
    end
    
    LaunchChat->>InteractiveChat: "subprocess.run([..., 'interactive_auto_search.py', ...])"
    InteractiveChat->>InteractiveChat: "Initialize AutoReasonSearchWorkflow"
    InteractiveChat->>User: "Show prompt"
    
    User->>InteractiveChat: "Ask research question"
    InteractiveChat->>InteractiveChat: "Execute workflow"
    InteractiveChat->>User: "Display results"
    
    User->>InteractiveChat: "Exit"
    InteractiveChat-->>LaunchChat: "Exit"
    LaunchChat->>LaunchChat: "cleanup()"
    LaunchChat->>VLLM2: "Terminate process"
    LaunchChat->>VLLM1: "Terminate process"
    LaunchChat->>MCP: "Terminate process"
```

**Sources:** [agent/scripts/launch_chat.py:260-502](), [agent/scripts/launch_chat.py:39-96](), [agent/scripts/launch_chat.py:98-241]()

### Service Check and Launch Functions

The `launch_chat.py` script implements three core service management functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `check_port(port, timeout=1.0)` | Socket-level port availability check | Uses `socket.connect_ex()` to test TCP connection |
| `check_mcp_server(port=8000)` | MCP server health check | Calls `check_port()` for port 8000 |
| `check_vllm_server(base_url)` | vLLM server health check | Tries `/health` endpoint with requests, falls back to port check |
| `launch_mcp_server(port=8000)` | Spawn MCP background process | Launches `python -m dr_agent.mcp_backend.main`, logs to `/tmp/mcp_server_{port}.log` |
| `launch_vllm_server(model, port, gpu_id)` | Spawn vLLM background process | Launches `vllm serve` with CUDA_VISIBLE_DEVICES, logs to `/tmp/vllm_server_{port}.log` |

**Sources:** [agent/scripts/launch_chat.py:26-36](), [agent/scripts/launch_chat.py:39-96](), [agent/scripts/launch_chat.py:98-241]()

---

## Interactive Chat Interface

### Chat Loop Architecture

```mermaid
graph TB
    subgraph UserInput["User Input Layer"]
        Prompt["Prompt.ask()<br/>'You:'"]
    end
    
    subgraph WorkflowExecution["Workflow Execution"]
        Workflow["AutoReasonSearchWorkflow<br/>workflow(problem, step_callback)"]
        SearchAgent["SearchAgent<br/>DR-Tulu-8B"]
        BrowseAgent["BrowseAgent<br/>Qwen3-8B"]
        AnswerAgent["AnswerAgent<br/>Synthesis"]
    end
    
    subgraph DisplaySystem["Rich Display System"]
        Callback["print_step_update()<br/>step_callback function"]
        LiveDisplay["Live() display<br/>Auto-refresh 10 FPS"]
        
        subgraph Panels["Panel Rendering"]
            ThinkPanel["render_panel()<br/>title='Thinking'<br/>style='yellow'"]
            AnswerPanel["render_panel()<br/>title='Answer'<br/>style='green'"]
            ToolPanel["Panel()<br/>title='Output'<br/>style='green'"]
        end
        
        BibliographyPanel["Panel()<br/>title='Bibliography'<br/>style='cyan'"]
    end
    
    subgraph StateTracking["State Tracking"]
        TextBuffer["current_segment_text<br/>last_processed_text_len"]
        SnippetsDict["snippets_dict<br/>{snippet_id: snippet_info}"]
        CitationMapping["id_mapping<br/>{original_id: letter_id}"]
        AnswerFlag["is_answering<br/>boolean flag"]
    end
    
    Prompt --> Workflow
    Workflow --> SearchAgent
    Workflow --> BrowseAgent
    Workflow --> AnswerAgent
    
    SearchAgent -.->|"text, tool_calls"| Callback
    BrowseAgent -.->|"text, tool_calls"| Callback
    AnswerAgent -.->|"text, tool_calls"| Callback
    
    Callback --> TextBuffer
    Callback --> SnippetsDict
    Callback --> AnswerFlag
    
    TextBuffer --> ThinkPanel
    TextBuffer --> AnswerPanel
    ThinkPanel --> LiveDisplay
    AnswerPanel --> LiveDisplay
    
    Callback --> ToolPanel
    ToolPanel --> LiveDisplay
    
    SnippetsDict --> CitationMapping
    CitationMapping --> BibliographyPanel
    BibliographyPanel --> LiveDisplay
    
    LiveDisplay -.->|"Rendered UI"| Prompt
```

**Sources:** [agent/scripts/interactive_auto_search.py:77-567](), [agent/scripts/interactive_auto_search.py:183-363]()

### Chat Loop Implementation

The interactive chat loop is implemented in the `chat_loop()` async function, which manages the complete user interaction cycle:

```mermaid
stateDiagram-v2
    [*] --> Idle: "Initialize workflow"
    
    Idle --> CollectInput: "Prompt.ask()"
    CollectInput --> CheckExit: "User input"
    CheckExit --> Idle: "exit/quit/q"
    CheckExit --> [*]: "exit/quit/q"
    CheckExit --> InitState: "Valid question"
    
    InitState --> StartLive: "Reset state variables"
    note right of InitState
        last_processed_text_len = 0
        current_segment_text = ""
        snippets_dict.clear()
        active_live = None
    end note
    
    StartLive --> ExecuteWorkflow: "active_live.start()"
    
    state ExecuteWorkflow {
        [*] --> Thinking: "Default state"
        
        Thinking --> ToolCall: "tool_calls received"
        Thinking --> Thinking: "text update"
        Thinking --> Answering: "<answer> tag detected"
        
        ToolCall --> StoringSnippet: "DocumentToolOutput"
        StoringSnippet --> Thinking: "Reset segment"
        
        Answering --> Answering: "text update"
        Answering --> ToolCall: "tool_calls received"
    }
    
    ExecuteWorkflow --> ProcessCitations: "Workflow complete"
    
    state ProcessCitations {
        [*] --> ExtractIDs: "Regex citation_pattern"
        ExtractIDs --> MapToLetters: "cited_snippet_ids"
        MapToLetters --> RewriteText: "id_mapping"
        RewriteText --> [*]: "final_answer_text"
    }
    
    ProcessCitations --> DisplayBibliography
    DisplayBibliography --> Idle: "Show tool usage stats"
```

**Sources:** [agent/scripts/interactive_auto_search.py:365-567](), [agent/scripts/interactive_auto_search.py:183-363]()

---

## Display Components

### Real-Time Display Callback

The `print_step_update()` callback function is invoked by the workflow during execution to provide real-time updates. It manages three main display states:

| State | Trigger | Display | Implementation |
|-------|---------|---------|----------------|
| **Thinking** | Text generation without `<answer>` tag | Yellow panel with spinner | [interactive_auto_search.py:203-210]() |
| **Answering** | Detection of `<answer>` tag in text | Green panel with spinner | [interactive_auto_search.py:221-255]() |
| **Tool Call** | `tool_calls` parameter non-empty | Magenta header + green output panel | [interactive_auto_search.py:286-348]() |

### Text Streaming State Management

The callback tracks incremental text generation using stateful variables:

```mermaid
graph LR
    subgraph "State Variables"
        LastLen["last_processed_text_len<br/>Track processed length"]
        SegmentText["current_segment_text<br/>Accumulate new text"]
        ActiveLive["active_live<br/>Live display instance"]
        IsAnswering["is_answering<br/>Mode flag"]
    end
    
    subgraph "Text Processing"
        NewText["text parameter<br/>from workflow"]
        NewChunk["text[last_len:]<br/>Extract new portion"]
        AnswerMatch["re.search()<br/>detect &lt;answer&gt; tag"]
    end
    
    subgraph "Display Updates"
        ThinkingRender["render_panel('Thinking')"]
        AnswerRender["render_panel('Answer')"]
        LiveUpdate["active_live.update()"]
    end
    
    NewText --> NewChunk
    LastLen --> NewChunk
    NewChunk --> SegmentText
    SegmentText --> AnswerMatch
    
    AnswerMatch -->|"No match"| ThinkingRender
    AnswerMatch -->|"Match found"| IsAnswering
    IsAnswering -->|"Transition"| AnswerRender
    IsAnswering -->|"Already true"| AnswerRender
    
    ThinkingRender --> LiveUpdate
    AnswerRender --> LiveUpdate
    LiveUpdate --> ActiveLive
```

**Sources:** [agent/scripts/interactive_auto_search.py:183-283]()

### Tool Call Display

When tool calls are received, the callback finalizes the current panel and displays tool information:

```mermaid
graph TB
    ToolCalls["tool_calls parameter<br/>List of ToolOutput"]
    
    ToolCalls --> FinalizePanel["Finalize current panel<br/>active_live.stop()"]
    
    FinalizePanel --> IterateTools["for tool_call in tool_calls"]
    
    IterateTools --> ExtractMeta["tool_name, call_id<br/>from tool_call"]
    
    ExtractMeta --> CheckType{tool_call is<br/>DocumentToolOutput?}
    
    CheckType -->|Yes| ProcessDocs["for doc in tool_call.documents"]
    CheckType -->|No| ShowRaw["Show tool_call.output<br/>truncate if > 500 chars"]
    
    ProcessDocs --> BuildSnippet["snippet_id = call_id-idx<br/>doc.stringify()"]
    BuildSnippet --> StoreSnippet["snippets_dict[snippet_id]<br/>= snippet_info"]
    
    StoreSnippet --> DisplaySnippet["Panel with snippet content"]
    ShowRaw --> DisplayRaw["Panel with raw output"]
    
    DisplaySnippet --> NextTool
    DisplayRaw --> NextTool
    NextTool --> IterateTools
    
    IterateTools --> ResetState["current_segment_text = ''<br/>last_processed_text_len = 0<br/>is_answering = False"]
    
    ResetState --> NewLivePanel["Create new Live()<br/>for next thinking block"]
```

**Sources:** [agent/scripts/interactive_auto_search.py:285-363]()

### Citation Processing and Bibliography

After the workflow completes, the system processes citations to create a human-readable bibliography:

```mermaid
graph TB
    FinalAnswer["final_answer_text<br/>with &lt;cite&gt; tags"]
    
    FinalAnswer --> ExtractCites["re.findall()<br/>citation_pattern"]
    
    ExtractCites --> CitedIDs["cited_snippet_ids<br/>ordered list"]
    
    CitedIDs --> CreateMapping["for idx, original_id<br/>in enumerate(cited_ids)"]
    
    CreateMapping --> SplitID["Split by '-'<br/>prefix, suffix"]
    
    SplitID --> AssignLetter["number_to_letters(idx)<br/>A, B, ..., Z, AA, AB, ..."]
    
    AssignLetter --> BuildNewID["new_id = letter-suffix"]
    
    BuildNewID --> StoreMapping["id_mapping[original_id]<br/>= new_id"]
    
    StoreMapping --> RewriteCites["re.sub() replace<br/>citation IDs in text"]
    
    RewriteCites --> UpdatedAnswer["Updated final_answer_text<br/>with letter-based IDs"]
    
    UpdatedAnswer --> BuildBiblio["for original_id in cited_ids"]
    
    BuildBiblio --> LookupSnippet["snippets_dict[original_id]"]
    
    LookupSnippet --> FormatEntry["display_id, tool_name<br/>truncate after URL line"]
    
    FormatEntry --> BibPanel["Panel(bibliography_text)<br/>title='Bibliography'"]
```

**Sources:** [agent/scripts/interactive_auto_search.py:412-523]()

The citation ID mapping converts internal UUIDs (e.g., `36a93066-7`) to user-friendly letter-based IDs (e.g., `A-7`) while preserving the suffix to maintain snippet ordering within a tool call.

**Sources:** [agent/scripts/interactive_auto_search.py:435-454]()

---

## Configuration and Usage

### Command Line Interface

The `launch_chat.py` script provides the primary entry point with the following options:

| Argument | Default | Description |
|----------|---------|-------------|
| `--config`, `-c` | `workflows/auto_search_sft.yaml` | Path to workflow configuration file |
| `--model`, `-m` | (from config) | Main model name for search agent |
| `--dataset-name`, `-d` | None | Dataset-specific instructions |
| `--config-overrides` | None | Comma-separated overrides (e.g., `param1=value1,param2=value2`) |
| `--verbose`, `-v` | False | Enable verbose output with detailed tool information |
| `--show-full-tool-output` | False | Show full tool output instead of truncating |
| `--skip-checks` | False | Skip checking/launching services |
| `--mcp-port` | 8000 | MCP server port |
| `--gpu-id` | 0 | GPU ID for search agent (browse agent uses gpu_id+1) |
| `--no-auto-launch` | False | Don't automatically launch vLLM servers |

**Sources:** [agent/scripts/launch_chat.py:260-332]()

### Basic Usage Examples

**Minimal usage (auto-launches services):**
```bash
cd agent/
uv run --extra vllm python scripts/launch_chat.py --model rl-research/DR-Tulu-8B
```

**With custom configuration:**
```bash
python scripts/launch_chat.py \
    --config workflows/custom_config.yaml \
    --config-overrides "search_agent_max_tool_calls=15,use_browse_agent=true"
```

**Skip auto-launch (services already running):**
```bash
python scripts/launch_chat.py --skip-checks --model rl-research/DR-Tulu-8B
```

**Sources:** [README.md:36-62](), [agent/scripts/launch_chat.py:265-280]()

### Environment Variables

The demo requires three external API keys to be set as environment variables:

| Variable | Service | Purpose | Free Tier |
|----------|---------|---------|-----------|
| `SERPER_API_KEY` | [serper.dev](https://serper.dev/) | Google Search API access | 2,500 queries |
| `S2_API_KEY` | [semanticscholar.org](https://api.semanticscholar.org/) | Academic paper search | 100 req/5min |
| `JINA_API_KEY` | [jina.ai](https://jina.ai/reader/) | Web page content extraction | 1M tokens/month |

**Example setup:**
```bash
export SERPER_API_KEY="your_key"
export S2_API_KEY="your_key"
export JINA_API_KEY="your_key"
```

**Sources:** [README.md:48-53]()

### Configuration Overrides

The `interactive_auto_search.py` script applies default overrides for interactive use:

| Override | Value | Reason |
|----------|-------|--------|
| `browse_timeout` | 10 | Faster response in interactive mode (vs. 30s default) |
| `prompt_version` | `"cli"` | Optimized prompts for interactive chat |

Additional overrides are parsed from the `--config-overrides` argument with automatic type conversion (bool, int, float, string).

**Sources:** [agent/scripts/interactive_auto_search.py:612-618]()

---

## Display Format Reference

### Panel Types and Styling

The interactive demo uses the `rich` library for terminal rendering with the following panel types:

```mermaid
graph LR
    subgraph "Panel Types"
        Thinking["Thinking Panel<br/>Yellow border<br/>Spinner: 'Infodigging...'"]
        Answer["Answer Panel<br/>Green border<br/>Spinner: 'Generating Answer...'"]
        ToolCall["Tool Call Panel<br/>Magenta header<br/>Green output border"]
        Bibliography["Bibliography Panel<br/>Cyan border<br/>No spinner"]
    end
    
    subgraph "Content Formatting"
        CiteTags["&lt;cite id='X'&gt;...&lt;/cite&gt;<br/>Cyan bold text"]
        ThinkTags["&lt;think&gt;...&lt;/think&gt;<br/>Dimmed text"]
        Markdown["Rich.Markdown<br/>Format support"]
    end
    
    Thinking --> CiteTags
    Answer --> CiteTags
    Answer --> ThinkTags
    ToolCall --> Markdown
    Bibliography --> Markdown
```

**Sources:** [agent/scripts/interactive_auto_search.py:93-101](), [agent/scripts/interactive_auto_search.py:129-146](), [agent/scripts/interactive_auto_search.py:149-181]()

### Citation Tag Formatting

The `format_citations()` helper function applies Rich markup to citation and think tags:

| Tag Pattern | Rich Markup | Visual Effect |
|-------------|-------------|---------------|
| `<cite id="X">content</cite>` | `[dim]<cite id="[/dim][cyan]X[/cyan][dim]">[/dim][bold cyan]content[/bold cyan][dim]</cite>[/dim]` | ID in cyan, content in bold cyan |
| `<cite ids="X,Y">content</cite>` | Same as above | Handles comma-separated IDs |
| `` | `[dim][/dim]` | Entire block dimmed |

**Sources:** [agent/scripts/interactive_auto_search.py:129-146]()

### Loading Text Variations

The thinking panel spinner cycles through humorous loading texts every 10 seconds:

```python
LOADING_TEXTS = [
    "Infodigging", "Factgrabbing", "Knowledging", "Studifying", 
    "Learninating", "Wisdomizing", "Thoughtsifting", "Bookworming", 
    "Researching", "Cogitating", "Discoverifying", "Deepthinking", 
    "Sciencifying", "Scholarizing", "Ideahunting", "Thinkworking", 
    "Smartifying", "Conclusionizing", "Insightfarming", "Infohoovering", 
    "Factstacking", "Databinging", "Factsniffing", "Mindcooking", 
    "Factweaving", "Infopiling"
]
```

The random selection uses a time-bucketed seed for consistency within 10-second windows while providing variety over time.

**Sources:** [agent/scripts/interactive_auto_search.py:91-101](), [agent/scripts/interactive_auto_search.py:168-173]()

---

## Cleanup and Shutdown

### Process Lifecycle Management

The `launch_chat.py` script registers signal handlers to ensure clean shutdown:

```mermaid
graph TB
    SigHandler["signal.signal()<br/>SIGINT, SIGTERM"]
    
    SigHandler --> CleanupFunc["cleanup() function"]
    
    CleanupFunc --> CheckVLLM1{vllm_search<br/>still running?}
    CheckVLLM1 -->|Yes| KillVLLM1["os.killpg(SIGTERM)<br/>wait(timeout=10)"]
    KillVLLM1 --> ForceKill1{timeout?}
    ForceKill1 -->|Yes| KillVLLM1Force["os.killpg(SIGKILL)"]
    
    CheckVLLM1 -->|No| CheckVLLM2{vllm_browse<br/>still running?}
    ForceKill1 -->|No| CheckVLLM2
    KillVLLM1Force --> CheckVLLM2
    
    CheckVLLM2 -->|Yes| KillVLLM2["os.killpg(SIGTERM)<br/>wait(timeout=10)"]
    KillVLLM2 --> ForceKill2{timeout?}
    ForceKill2 -->|Yes| KillVLLM2Force["os.killpg(SIGKILL)"]
    
    CheckVLLM2 -->|No| CheckMCP{MCP server<br/>still running?}
    ForceKill2 -->|No| CheckMCP
    KillVLLM2Force --> CheckMCP
    
    CheckMCP -->|Yes| KillMCP["os.killpg(SIGTERM)<br/>wait(timeout=5)"]
    KillMCP --> ForceMCP{timeout?}
    ForceMCP -->|Yes| KillMCPForce["os.killpg(SIGKILL)"]
    
    CheckMCP -->|No| Done["Exit"]
    ForceMCP -->|No| Done
    KillMCPForce --> Done
```

The cleanup function uses process groups (`os.setpgid`) when available to ensure all child processes are terminated.

**Sources:** [agent/scripts/launch_chat.py:353-392](), [agent/scripts/launch_chat.py:68-74](), [agent/scripts/launch_chat.py:196-202]()

### Subprocess Management

Each launched service is stored in the `processes` dictionary and spawned with specific settings:

| Service | Log File | Environment | Timeout |
|---------|----------|-------------|---------|
| MCP Server | `/tmp/mcp_server_{port}.log` | `MCP_CACHE_DIR` set to `.cache-{hostname}` | 10s startup |
| vLLM Search | `/tmp/vllm_server_{port}.log` | `CUDA_VISIBLE_DEVICES={gpu_id}` | 300s startup |
| vLLM Browse | `/tmp/vllm_server_{port}.log` | `CUDA_VISIBLE_DEVICES={gpu_id+1}` | 300s startup |

All processes use `preexec_fn=os.setsid` on Unix systems to create new process groups for proper cleanup.

**Sources:** [agent/scripts/launch_chat.py:49-95](), [agent/scripts/launch_chat.py:139-241](), [agent/scripts/launch_chat.py:350-351]()

---

# Page: Setting Up Training

# Setting Up Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/README.md](rl/open-instruct/README.md)
- [rl/open-instruct/convert_rar_data.py](rl/open-instruct/convert_rar_data.py)
- [rl/open-instruct/train_dr_tulu.sh](rl/open-instruct/train_dr_tulu.sh)
- [rl/open-instruct/train_dr_tulu_mini_base.sh](rl/open-instruct/train_dr_tulu_mini_base.sh)

</details>



This page provides a practical guide for setting up and launching RL training jobs in the DR-Tulu system. It covers hardware requirements, Ray cluster configuration, environment setup, and launching training scripts using the GRPO algorithm.

For detailed information about training algorithms and their implementations, see [Training Algorithms](#3.2). For advanced configuration options and hyperparameter tuning, see [Training Configuration](#5.3). For multi-node scaling and optimization, see [Distributed Training and Scaling](#5.4).

## Overview

The DR-Tulu training system uses Ray for distributed computing across multiple nodes, with each node running multiple GPU workers. The primary training script is `open_instruct/grpo_fast.py`, which implements the GRPO (Group Relative Policy Optimization) algorithm. Training is typically launched using the `train_dr_tulu.sh` convenience script, which sets up all required environment variables and arguments.

## Hardware Requirements

The default training configuration requires substantial compute resources:

| Resource | Requirement | Purpose |
|----------|-------------|---------|
| GPU Nodes | 2 nodes | Distributed training |
| GPUs per Node | 8 GPUs | Model training and inference |
| Total GPUs | 16 GPUs | 8 learners + 8 vLLM engines |
| Network | High-bandwidth interconnect | Inter-node communication |
| Storage | Shared filesystem (optional) | Checkpoint storage |

The system uses 8 GPUs for policy training (via DeepSpeed ZeRO-3) and 8 GPUs for inference (via vLLM engines). Each node should have sufficient CPU and memory to support these workloads.

**Sources:** [rl/open-instruct/README.md:32-32](), [rl/open-instruct/train_dr_tulu.sh:55-56]()

## Installation and Setup

### Step 1: Clone and Install Dependencies

First, clone the repository and install the required packages:

```bash
git clone https://github.com/rlresearch/dr-tulu.git
cd dr-tulu/rl/open-instruct
uv sync
```

The `uv sync` command installs all Python dependencies specified in the project configuration.

Alternatively, you can build and use the provided Docker image:

```bash
docker build -t dr-tulu-rl .
```

The Dockerfile installs PyTorch 2.6.0, Flash Attention 2.7.2, and all other dependencies required for training.

**Sources:** [rl/open-instruct/README.md:13-27](), [rl/open-instruct/Dockerfile:1-60]()

### Step 2: Ray Cluster Setup

Training requires a Ray cluster with one head node and one or more worker nodes. The nodes must be able to communicate with each other over the network.

#### Ray Cluster Architecture

```mermaid
graph TB
    subgraph "Node 1 (Head Node)"
        RayHead["Ray Head Process<br/>Port 8888<br/>Dashboard: 8265"]
        PolicyTrainers1["8 Policy Trainer Processes<br/>PolicyTrainerRayProcess<br/>DeepSpeed ZeRO-3"]
        vLLMEngines1["8 vLLM Inference Engines<br/>vLLMInferenceEngine<br/>Tensor Parallel Size 1"]
    end
    
    subgraph "Node 2 (Worker Node)"
        RayWorker["Ray Worker Process<br/>Connects to Head:8888"]
        PolicyTrainers2["8 Policy Trainer Processes<br/>PolicyTrainerRayProcess<br/>DeepSpeed ZeRO-3"]
        vLLMEngines2["8 vLLM Inference Engines<br/>vLLMInferenceEngine<br/>Tensor Parallel Size 1"]
    end
    
    RayWorker -->|"Register with<br/>--address=HEAD_IP:8888"| RayHead
    
    RayHead -->|"Coordinate distributed<br/>training and inference"| PolicyTrainers1
    RayHead -->|"Coordinate distributed<br/>training and inference"| PolicyTrainers2
    
    PolicyTrainers1 -.->|"Model weights<br/>synchronization"| vLLMEngines1
    PolicyTrainers2 -.->|"Model weights<br/>synchronization"| vLLMEngines2
```

#### Starting the Head Node

On the first node (head node), start the Ray head process:

```bash
ray start --head --port=8888 --dashboard-host=0.0.0.0
```

This command:
- Starts Ray in head mode (`--head`)
- Listens on port 8888 for worker connections
- Exposes the dashboard on all network interfaces (port 8265 by default)

The head node coordinates all distributed operations and maintains the cluster state.

#### Starting Worker Nodes

On each additional node (worker nodes), connect to the head node:

```bash
ray start --address="{HEAD_IP}:8888" --block --dashboard-host=0.0.0.0
```

Replace `{HEAD_IP}` with the IP address of the head node. The `--block` flag keeps the Ray process running in the foreground.

#### Verifying Cluster Status

Check that all nodes are connected:

```bash
ray status
```

This displays the number of nodes, available resources (CPUs, GPUs), and any running tasks.

**Sources:** [rl/open-instruct/README.md:32-42](), [rl/open-instruct/train_dr_tulu.sh:17-19]()

## Environment Configuration

### Required Environment Variables

The training system requires several environment variables to be set before launching:

```bash
# Experiment tracking
export WANDB_API_KEY=xxx

# External API access for reward calculation
export OPENAI_API_KEY=xxx

# MCP backend configuration
export CRAWL4AI_BLOCKLIST_PATH=/path/to/crawl4ai_block_list.txt
export MCP_MAX_CONCURRENT_CALLS=512
export MCP_CACHE_DIR=.cache-${RANDOM}

# vLLM configuration
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1

# Rubric reward system
export RUBRIC_JUDGE_MODEL=gpt-4.1-mini
```

| Variable | Purpose | Default/Example |
|----------|---------|-----------------|
| `WANDB_API_KEY` | Weights & Biases API key for experiment tracking | Required |
| `OPENAI_API_KEY` | OpenAI API key for rubric evaluation | Required |
| `CRAWL4AI_BLOCKLIST_PATH` | Path to blocklist file for web crawling | `/stage/rl-rag-mcp/utils/crawl4ai_block_list.txt` |
| `MCP_MAX_CONCURRENT_CALLS` | Maximum concurrent MCP tool calls | `512` |
| `MCP_CACHE_DIR` | Cache directory for MCP tool results | `.cache-${RANDOM}` (unique per run) |
| `VLLM_ALLOW_LONG_MAX_MODEL_LEN` | Allow vLLM to handle long sequences | `1` |
| `RUBRIC_JUDGE_MODEL` | Model for rubric-based reward evaluation | `gpt-4.1-mini` |

**Note:** The `MCP_CACHE_DIR` should be unique per training run to avoid cache conflicts. Using `${RANDOM}` generates a unique directory name.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:6-15]()

### Optional API Keys

Depending on the tools configured, you may need additional API keys:

```bash
# For Semantic Scholar tool
export S2_API_KEY=xxx

# For Serper (Google Search) tool
export SERPER_API_KEY=xxx

# For MassiveServe search engine (if using internal deployment)
export MASSIVE_DS_URL=http://your-server:44177/search
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:90-93]()

## Dataset Configuration

### Training Datasets

Specify training datasets using the `--dataset_mixer_list` argument. Each dataset is followed by its sampling weight or absolute number of samples:

```bash
dataset_list="rl-research/dr-tulu-rl-data 1.0"
```

For multiple datasets with different sampling strategies:

```bash
dataset_list="rl-research/dr-tulu-rl-data 1.0 rl-rag/RaR-Medicine-20k-o3-mini-converted 3000 rl-rag/RaR-Science-20k-o3-mini-converted 1000"
```

In this example:
- `rl-research/dr-tulu-rl-data` is sampled with weight 1.0 (proportional sampling)
- `RaR-Medicine-20k-o3-mini-converted` provides 3000 samples per epoch
- `RaR-Science-20k-o3-mini-converted` provides 1000 samples per epoch

### Evaluation Datasets

Specify evaluation datasets similarly:

```bash
--dataset_mixer_eval_list rl-rag/healthbench_all_adaptive_rubric 16
```

This evaluates on 16 samples from the HealthBench dataset every `--num_evals` training steps.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:2-4](), [rl/open-instruct/train_dr_tulu.sh:34-37]()

## Launching Training

### Training Script Workflow

```mermaid
graph TD
    Start["Start Training"] --> SetEnv["Set Environment Variables<br/>WANDB_API_KEY, OPENAI_API_KEY, etc."]
    SetEnv --> SetupRay["Setup Ray Cluster<br/>ray start --head<br/>ray start --address=..."]
    SetupRay --> LaunchScript["Launch train_dr_tulu.sh<br/>or python open_instruct/grpo_fast.py"]
    
    LaunchScript --> InitRay["Initialize Ray<br/>ray.init()"]
    InitRay --> LoadModel["Load Base Model<br/>--model_name_or_path"]
    LoadModel --> CreateTrainers["Create Policy Trainers<br/>PolicyTrainerRayProcess.remote()<br/>8 per node, 16 total"]
    CreateTrainers --> CreateEngines["Create vLLM Engines<br/>vLLMInferenceEngine.remote()<br/>8 engines total"]
    
    CreateEngines --> StartMCP["Start MCP Backend Server<br/>--mcp_server_command<br/>Port 8000, /mcp endpoint"]
    StartMCP --> LoadData["Load Training Data<br/>DatasetMixer<br/>--dataset_mixer_list"]
    
    LoadData --> TrainLoop["Training Loop<br/>grpo_fast.py:main()"]
    
    TrainLoop --> Rollout["Rollout Phase<br/>32 prompts × 8 samples<br/>vLLM engines with tools"]
    Rollout --> Reward["Reward Calculation<br/>Adaptive + Verifiable + Format"]
    Reward --> PolicyUpdate["Policy Update<br/>DeepSpeed ZeRO-3<br/>--learning_rate=5e-7"]
    PolicyUpdate --> WeightSync["Weight Sync<br/>Training → vLLM engines"]
    
    WeightSync --> EvalCheck{"Evaluation<br/>Step?"}
    EvalCheck -->|"Yes<br/>(every --num_evals steps)"| RunEval["Run Evaluation<br/>--dataset_mixer_eval_list"]
    EvalCheck -->|No| CheckpointCheck{"Checkpoint<br/>Step?"}
    RunEval --> CheckpointCheck
    
    CheckpointCheck -->|"Yes<br/>(every --save_freq steps)"| SaveCheckpoint["Save Checkpoint<br/>Model weights + optimizer state"]
    CheckpointCheck -->|No| ContinueCheck{"Continue<br/>Training?"}
    SaveCheckpoint --> ContinueCheck
    
    ContinueCheck -->|"Yes<br/>(< --total_episodes)"| TrainLoop
    ContinueCheck -->|No| End["Training Complete"]
```

### Using train_dr_tulu.sh

The `train_dr_tulu.sh` script provides a convenient wrapper that sets all environment variables and arguments:

```bash
# Edit the script to set your model and dataset
model_name=rl-research/DR-Tulu-SFT-8B
dataset_list="rl-research/dr-tulu-rl-data 1.0"

# Run the script
bash train_dr_tulu.sh
```

The script automatically:
1. Sets required environment variables
2. Sources the Ray setup script (`configs/beaker_configs/ray_node_setup.sh`)
3. Launches `open_instruct/grpo_fast.py` with appropriate arguments

**Sources:** [rl/open-instruct/train_dr_tulu.sh:1-73]()

### Direct Python Invocation

You can also invoke the training script directly:

```bash
python open_instruct/grpo_fast.py \
    --exp_name my_experiment \
    --wandb_project_name rl-rag \
    --beta 0.001 \
    --num_samples_per_prompt_rollout 8 \
    --num_unique_prompts_rollout 32 \
    --learning_rate 5e-7 \
    --model_name_or_path rl-research/DR-Tulu-SFT-8B \
    --dataset_mixer_list rl-research/dr-tulu-rl-data 1.0 \
    --total_episodes 10000000 \
    --deepspeed_stage 3 \
    --num_learners_per_node 8 \
    --vllm_num_engines 8 \
    --tools mcp \
    --mcp_server_command "'python -m dr_agent.mcp_backend.main --transport http --port 8000 --host 0.0.0.0 --path /mcp'" \
    ...
```

**Sources:** [rl/open-instruct/README.md:44-48](), [rl/open-instruct/train_dr_tulu.sh:22-73]()

## Key Training Arguments

The following table describes the most important command-line arguments:

| Argument | Purpose | Default/Example Value |
|----------|---------|----------------------|
| `--exp_name` | Experiment name for tracking | Required |
| `--model_name_or_path` | Base model to fine-tune | `rl-research/DR-Tulu-SFT-8B` |
| `--output_dir` | Directory for checkpoints | `output` |
| `--dataset_mixer_list` | Training datasets and weights | Required |
| `--total_episodes` | Maximum training steps | `10000000` |
| `--learning_rate` | Learning rate | `5e-7` |
| `--beta` | KL penalty coefficient | `0.001` |
| `--num_learners_per_node` | Policy trainer processes per node | `8` |
| `--vllm_num_engines` | Number of vLLM inference engines | `8` |
| `--deepspeed_stage` | DeepSpeed ZeRO stage | `3` |
| `--save_freq` | Checkpoint save frequency (steps) | `50` |
| `--num_evals` | Evaluation frequency (steps) | `500` |
| `--tools` | Tool system to use | `mcp` |
| `--mcp_server_command` | Command to launch MCP server | See below |

### MCP Server Configuration

The `--mcp_server_command` argument specifies how to launch the MCP backend server:

```bash
--mcp_server_command "'python -m dr_agent.mcp_backend.main --transport http --port 8000 --host 0.0.0.0 --path /mcp'"
```

This command:
- Launches the MCP backend as a module (`python -m dr_agent.mcp_backend.main`)
- Uses HTTP transport on port 8000
- Exposes the endpoint at `/mcp`
- Binds to all network interfaces (`0.0.0.0`)

The training script starts one MCP server per Ray cluster, shared by all vLLM engines.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:22-73]()

## Monitoring Training Progress

### Weights & Biases Integration

The training script automatically logs metrics to Weights & Biases when `--with_tracking` is enabled:

```bash
--with_tracking \
--wandb_project_name rl-rag \
--exp_name my_experiment
```

Logged metrics include:
- Training loss and KL divergence
- Reward signals (adaptive rubric, verifiable, format)
- Policy statistics (entropy, advantage mean/std)
- Evaluation scores
- GPU utilization and memory usage

Access your experiment dashboard at: `https://wandb.ai/{your_username}/rl-rag/runs/{exp_name}`

### Ray Dashboard

The Ray dashboard provides real-time cluster monitoring:

```
http://{HEAD_IP}:8265
```

The dashboard shows:
- Node status and resource usage
- Active tasks and actors
- Task timelines and bottlenecks
- Logs from distributed workers

### Console Output

The training script prints progress information to stdout:

```
Episode 50/10000000 | Loss: 0.234 | Reward: 0.456 | KL: 0.012
Saved checkpoint to output/step_50
Episode 100/10000000 | Loss: 0.198 | Reward: 0.523 | KL: 0.011
...
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:65]()

## Checkpointing and Recovery

### Checkpoint Types

The training system saves two types of checkpoints:

1. **Model Checkpoints** (every `--save_freq` steps)
   - Model weights only
   - Used for inference and evaluation
   - Saved to `{output_dir}/step_{N}`

2. **State Checkpoints** (every `--checkpoint_state_freq` steps)
   - Full training state (model, optimizer, scheduler)
   - Used for resuming interrupted training
   - Includes rubric buffer and other stateful components
   - Saved to `{output_dir}/state_step_{N}`

### Resuming Training

To resume from a checkpoint:

```bash
python open_instruct/grpo_fast.py \
    --resume_from_checkpoint output/state_step_500 \
    ...
```

The script automatically restores:
- Model weights
- Optimizer state
- Learning rate scheduler state
- Training step counter
- Random seed state
- Rubric buffer contents

**Sources:** [rl/open-instruct/train_dr_tulu.sh:62-69]()

## Training Launch Process Details

```mermaid
graph TB
    subgraph "Pre-Launch (Host Machine)"
        EnvSetup["Set Environment Variables<br/>train_dr_tulu.sh:6-15"]
        RayCluster["Initialize Ray Cluster<br/>ray start --head (Node 1)<br/>ray start --address (Node 2)"]
    end
    
    subgraph "Training Initialization (grpo_fast.py)"
        ParseArgs["Parse Arguments<br/>grpo_fast.py:parse_args()"]
        RayInit["Initialize Ray Client<br/>ray.init()"]
        LoadTokenizer["Load Tokenizer<br/>AutoTokenizer.from_pretrained()"]
        SetupDataset["Setup Dataset Mixer<br/>DatasetMixer class"]
    end
    
    subgraph "Distributed Component Initialization"
        CreateTrainers["Create Policy Trainers<br/>PolicyTrainerRayProcess.remote()<br/>16 actors (2 nodes × 8)"]
        CreateEngines["Create vLLM Engines<br/>vLLMInferenceEngine.remote()<br/>8 actors total"]
        LaunchMCP["Launch MCP Server<br/>subprocess.Popen(mcp_server_command)<br/>Single shared server"]
    end
    
    subgraph "Training Execution"
        MainLoop["Main Training Loop<br/>for episode in range(total_episodes)"]
        DataThread["Data Preparation Thread<br/>Thread(target=data_preparation_loop)"]
        vLLMThread["vLLM Generation Thread<br/>Thread(target=vllm_generation_loop)"]
        TrainLogic["Training Logic<br/>Policy update + weight sync"]
    end
    
    EnvSetup --> RayCluster
    RayCluster --> ParseArgs
    ParseArgs --> RayInit
    RayInit --> LoadTokenizer
    LoadTokenizer --> SetupDataset
    
    SetupDataset --> CreateTrainers
    CreateTrainers --> CreateEngines
    CreateEngines --> LaunchMCP
    
    LaunchMCP --> MainLoop
    MainLoop --> DataThread
    MainLoop --> vLLMThread
    MainLoop --> TrainLogic
    
    DataThread -.->|"Async communication<br/>via queues"| TrainLogic
    vLLMThread -.->|"Async communication<br/>via queues"| DataThread
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:1-73](), [rl/open-instruct/README.md:29-48]()

## Common Issues and Troubleshooting

### Ray Cluster Connection Issues

**Symptom:** Worker nodes cannot connect to head node

**Solutions:**
- Verify network connectivity: `ping {HEAD_IP}`
- Check firewall rules allow port 8888
- Ensure Ray versions match on all nodes
- Verify head node is running: `ray status` on head node

### Out of Memory Errors

**Symptom:** CUDA out of memory during training

**Solutions:**
- Reduce `--per_device_train_batch_size` (default: 1)
- Reduce `--response_length` (default: 16384)
- Enable gradient checkpointing: `--gradient_checkpointing`
- Increase `--deepspeed_stage` to 3 for better memory efficiency
- Reduce `--num_learners_per_node` (default: 8)

### MCP Server Failures

**Symptom:** Tool calls fail during generation

**Solutions:**
- Check MCP server logs for errors
- Verify API keys are set correctly (S2_API_KEY, SERPER_API_KEY, etc.)
- Increase `--mcp_timeout` (default: 30 seconds)
- Check network access to external APIs
- Verify MCP server is listening: `curl http://localhost:8000/mcp/health`

### Checkpoint Loading Failures

**Symptom:** Cannot resume from checkpoint

**Solutions:**
- Verify checkpoint path exists and is readable
- Ensure sufficient disk space for checkpoint files
- Check DeepSpeed version matches checkpoint
- Use state checkpoints (not model checkpoints) for resuming

### Slow Training Performance

**Symptom:** Training steps take longer than expected

**Solutions:**
- Monitor GPU utilization in Ray dashboard
- Check if data loading is bottlenecked (increase `--num_workers`)
- Verify vLLM engines are not idle (increase `--num_unique_prompts_rollout`)
- Reduce `--max_tool_calls` if tool latency is high
- Monitor MCP server response times

**Sources:** Inferred from training configuration and distributed system architecture

## Next Steps

After successfully launching training:

1. **Monitor Progress**: Track metrics in WandB and Ray dashboard
2. **Evaluate Checkpoints**: Use saved models for inference and evaluation (see [Running Generation Scripts](#4.2))
3. **Tune Hyperparameters**: Adjust learning rate, KL penalty, and reward weights (see [Training Configuration](#5.3))
4. **Scale Up**: Add more nodes or increase batch size (see [Distributed Training and Scaling](#5.4))

**Sources:** Based on training workflow and related documentation pages

---

# Page: Advanced Topics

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

# Page: Customizing Workflows

# Customizing Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/dr_agent/dataset_utils/data_types.py](agent/dr_agent/dataset_utils/data_types.py)
- [agent/dr_agent/workflow.py](agent/dr_agent/workflow.py)
- [agent/workflows/auto_search_sft.py](agent/workflows/auto_search_sft.py)

</details>



This document provides technical guidance for creating custom workflows and agents in the DR-Tulu agent library. It covers the `BaseWorkflow` abstraction, configuration system, agent customization, and techniques for modifying the existing `AutoReasonSearchWorkflow`.

For information about adding custom tools to workflows, see [Extending the Tool System](#5.2). For basic workflow usage and the out-of-the-box workflow capabilities, see [Workflows and Agents](#2.2).

---

## BaseWorkflow Architecture

The `BaseWorkflow` class provides the foundation for all workflows in the agent library. It implements a configuration-driven architecture with support for parallel execution, dataset generation, and rejection sampling.

```mermaid
graph TB
    subgraph "Configuration Layer"
        YAMLFiles["YAML Config Files<br/>workflows/*.yaml"]
        CLIOverrides["CLI Arguments<br/>--config-overrides"]
        EnvVars["Environment Variables<br/>API Keys, Ports"]
    end
    
    subgraph "BaseWorkflow Class"
        BuildConfig["_build_configuration()<br/>Merge & Validate"]
        Configuration["Configuration<br/>(Pydantic Model)"]
        SetupComponents["setup_components()<br/>Abstract Method"]
        CallMethod["__call__()<br/>Abstract Method"]
    end
    
    subgraph "Execution Methods"
        Map["map()<br/>Parallel Execution"]
        GenerateDataset["generate_dataset()<br/>Batch Processing"]
        ShardDataset["_shard_dataset_for_worker()<br/>Multi-Worker Support"]
    end
    
    subgraph "Custom Workflow"
        AutoReasonSearch["AutoReasonSearchWorkflow"]
        CustomConfig["Configuration Class"]
        CustomSetup["setup_components()"]
        CustomCall["__call__()"]
    end
    
    YAMLFiles --> BuildConfig
    CLIOverrides --> BuildConfig
    EnvVars --> BuildConfig
    
    BuildConfig --> Configuration
    Configuration --> SetupComponents
    SetupComponents --> CallMethod
    
    CallMethod --> Map
    Map --> GenerateDataset
    GenerateDataset --> ShardDataset
    
    AutoReasonSearch -.->|extends| BaseWorkflow
    CustomConfig -.->|extends| Configuration
    CustomSetup -.->|implements| SetupComponents
    CustomCall -.->|implements| CallMethod
```

**Sources:** [agent/dr_agent/workflow.py:138-226]()

### Configuration System

The configuration system uses a three-tier merge strategy that prioritizes overrides in this order:

1. Base YAML configuration files (lowest priority)
2. CLI arguments via `--config-overrides`
3. Environment variables via `${oc.env:VAR_NAME}` syntax (highest priority)

The system uses Pydantic models for type safety and OmegaConf for environment variable interpolation.

| Configuration Method | Priority | Use Case |
|---------------------|----------|----------|
| YAML file | 1 (lowest) | Default settings, shared configurations |
| CLI overrides | 2 | Runtime parameter tuning, experiments |
| Environment variables | 3 (highest) | Secrets, deployment-specific settings |

**Key Methods:**

- `_build_configuration()` [agent/dr_agent/workflow.py:190-227](): Merges configuration from multiple sources
- `config()` [agent/dr_agent/workflow.py:229-276](): Runtime configuration updates
- `load_config()` [agent/dr_agent/workflow.py:98-113](): YAML loading with env var interpolation
- `_parse_overrides()` [agent/dr_agent/workflow.py:35-63](): CLI string parsing

**Sources:** [agent/dr_agent/workflow.py:134-289]()

### Lifecycle Hooks

Every workflow must implement two abstract methods:

1. **`setup_components()`**: Initializes agents, tools, and clients based on configuration
2. **`__call__()`**: Executes the workflow logic for a single input

```mermaid
sequenceDiagram
    participant Client
    participant Workflow as "BaseWorkflow"
    participant Components as "Agents/Tools"
    participant Config as "Configuration"
    
    Client->>Workflow: __init__(configuration)
    Workflow->>Workflow: _build_configuration()
    Workflow->>Config: Validate & merge
    Config-->>Workflow: Typed config object
    Workflow->>Workflow: setup_components()
    Workflow->>Components: Initialize agents & tools
    Components-->>Workflow: Ready
    
    Client->>Workflow: __call__(problem)
    Workflow->>Components: Execute workflow
    Components-->>Workflow: Results
    Workflow-->>Client: Output
    
    Client->>Workflow: config(overrides)
    Workflow->>Config: Merge updates
    Workflow->>Workflow: setup_components()
    Workflow->>Components: Reinitialize
```

**Sources:** [agent/dr_agent/workflow.py:156-186](), [agent/dr_agent/workflow.py:362-370]()

### Parallel Execution

`BaseWorkflow` provides built-in support for parallel execution via the `map()` method, which uses asyncio semaphores for concurrency control:

**Features:**
- Semaphore-based concurrency limiting
- Progress tracking with tqdm
- Exception handling with `return_exceptions` parameter
- Worker-based dataset sharding for distributed processing

**Sources:** [agent/dr_agent/workflow.py:314-358]()

---

## Creating Custom Workflows

To create a custom workflow, extend `BaseWorkflow` and implement the required abstract methods. Here's the structure:

```mermaid
graph LR
    subgraph "Step 1: Define Configuration"
        ConfigClass["class Configuration<br/>(BaseWorkflowConfiguration)"]
        ConfigFields["Declare typed fields<br/>with defaults"]
    end
    
    subgraph "Step 2: Implement Workflow"
        WorkflowClass["class CustomWorkflow<br/>(BaseWorkflow)"]
        SetupMethod["def setup_components()"]
        CallMethod["async def __call__()"]
        DefaultPath["_default_configuration_path"]
    end
    
    subgraph "Step 3: Add Components"
        Agents["Initialize agents"]
        Tools["Initialize tools"]
        Clients["Initialize LLM clients"]
    end
    
    ConfigClass --> ConfigFields
    ConfigFields --> WorkflowClass
    WorkflowClass --> DefaultPath
    WorkflowClass --> SetupMethod
    WorkflowClass --> CallMethod
    
    SetupMethod --> Agents
    SetupMethod --> Tools
    SetupMethod --> Clients
```

**Sources:** [agent/workflows/auto_search_sft.py:245-452]()

### Defining the Configuration Class

Create an inner `Configuration` class that extends `BaseWorkflowConfiguration`:

```python
class CustomWorkflow(BaseWorkflow):
    _default_configuration_path = "path/to/default/config.yaml"
    
    class Configuration(BaseWorkflowConfiguration):
        # Model configuration
        model_name: str = "meta-llama/Llama-3.1-8B"
        base_url: Optional[str] = None
        api_key: str = "dummy-key"
        max_tokens: int = 8192
        temperature: float = 0.7
        
        # Tool configuration
        tool_parser: str = "regex"
        max_tool_calls: int = 10
        
        # MCP configuration
        mcp_port: int = 8000
        mcp_transport_type: str = "StreamableHttpTransport"
```

**Key Points:**
- All fields should have default values (Pydantic requirement)
- Use type hints for all fields
- Group related configuration parameters
- Use `Optional[str]` for fields that can be None

**Sources:** [agent/workflows/auto_search_sft.py:250-292]()

### Implementing setup_components()

The `setup_components()` method initializes all agents, tools, and clients:

```python
def setup_components(self) -> None:
    cfg = self.configuration
    
    # Initialize tools with configuration
    self.search_tool = SerperSearchTool(
        tool_parser=cfg.tool_parser,
        number_documents_to_search=cfg.number_documents_to_search,
        timeout=cfg.search_timeout,
        transport_type=cfg.mcp_transport_type,
        mcp_port=cfg.mcp_port,
    )
    
    # Initialize LLM client and agents
    with LLMToolClient(
        model_name=cfg.model_name,
        tokenizer_name=cfg.tokenizer_name,
        base_url=cfg.base_url,
        api_key=cfg.api_key,
    ) as client:
        self.agent = CustomAgent(
            client=client,
            tools=[self.search_tool],
        )
```

**Common Patterns:**
1. **Conditional tool initialization** based on configuration [agent/workflows/auto_search_sft.py:313-374]()
2. **ChainedTool composition** for multi-stage processing [agent/workflows/auto_search_sft.py:428-433]()
3. **Shared client contexts** for multiple agents [agent/workflows/auto_search_sft.py:437-451]()

**Sources:** [agent/workflows/auto_search_sft.py:294-452]()

### Implementing __call__()

The `__call__()` method defines the workflow execution logic:

```python
async def __call__(
    self,
    problem: str,
    dataset_name: Optional[str] = None,
    verbose: bool = True,
) -> Dict[str, Any]:
    cfg = self.configuration
    
    # Execute agent with tool calls
    results = await self.agent(
        question=problem,
        max_tokens=cfg.max_tokens,
        temperature=cfg.temperature,
        max_tool_calls=cfg.max_tool_calls,
        verbose=verbose,
    )
    
    # Process results
    final_response = self.agent.postprocess_output(results)
    
    return {
        "final_response": final_response,
        "full_traces": results,
    }
```

**Required Return Format:**
- `final_response`: String containing the final answer
- `full_traces`: Complete execution trace for debugging/evaluation

**Sources:** [agent/workflows/auto_search_sft.py:453-568]()

---

## Creating Custom Agents

Agents are the core reasoning components that interact with LLMs and tools. The `BaseAgent` class provides the abstraction for creating custom agents.

```mermaid
graph TB
    subgraph "BaseAgent Structure"
        Prompt["prompt()<br/>Generate messages"]
        Preprocess["preprocess_input()<br/>Transform input"]
        Postprocess["postprocess_output()<br/>Extract answer"]
        Client["LLMToolClient<br/>LLM interface"]
        Tools["List of tools"]
    end
    
    subgraph "Execution Flow"
        Input["User Input"]
        PreProc["preprocess_input()"]
        PromptGen["prompt()"]
        LLMCall["Client.__call__()"]
        ToolCalls["Tool Execution Loop"]
        PostProc["postprocess_output()"]
        Output["Final Response"]
    end
    
    Client --> LLMCall
    Tools --> ToolCalls
    
    Input --> PreProc
    PreProc --> PromptGen
    PromptGen --> LLMCall
    LLMCall --> ToolCalls
    ToolCalls --> PostProc
    PostProc --> Output
```

**Sources:** [agent/workflows/auto_search_sft.py:29-214]()

### Example: SearchAgent

The `SearchAgent` demonstrates key patterns for custom agents:

```python
@dataclass
class SearchAgent(BaseAgent):
    prompt_version: str = "v20250907"
    
    def prompt(
        self,
        question: str,
        dataset_name: Optional[str] = None,
    ) -> str:
        PROMPT = UNIFIED_TOOL_CALLING_STRUCTURED_PROMPTS[self.prompt_version]
        
        # Dataset-specific instruction selection
        if dataset_name in ["2wiki", "simpleqa"]:
            instruction_field_name = "exact_answer"
        elif dataset_name in ["healthbench", "deep_research_bench"]:
            instruction_field_name = "short_form"
        else:
            instruction_field_name = None
        
        return [
            {"role": "system", "content": PROMPT["system_prompt"]},
            {"role": "user", "content": question + additional_instructions},
        ]
    
    def postprocess_output(self, result: Dict[str, Any]) -> str:
        output_string = result.generated_text
        
        # Extract from thinking tags
        if "</think>" in output_string:
            output_string = "".join(output_string.split("</think>")[1:]).strip()
        
        # Extract from answer tags
        if "<answer>" in output_string:
            output_string = output_string.split("<answer>")[1].split("</answer>")[0].strip()
        
        return output_string
```

**Key Customization Points:**

1. **Dataset-specific prompting** [agent/workflows/auto_search_sft.py:84-132]()
2. **Output parsing logic** [agent/workflows/auto_search_sft.py:134-150]()
3. **Tool integration** via `tools` parameter in constructor

**Sources:** [agent/workflows/auto_search_sft.py:72-151]()

### Example: WebPageReaderAgentV2

This agent demonstrates input preprocessing for document cleaning:

```python
@dataclass
class WebPageReaderAgentV2(BaseAgent):
    question: Optional[str] = None
    prompt = """Clean the raw webpage text..."""
    
    def preprocess_input(self, documents: Union[str, Any]) -> Dict[str, str]:
        # Handle multiple input formats
        if isinstance(documents, DocumentToolOutput):
            doc_str = "\n".join([
                document.simple_stringify()[:32000 * 4 // len(documents.documents)]
                for document in documents.documents
            ])
        elif hasattr(documents, "output"):
            doc_str = documents.output
        else:
            doc_str = str(documents)
        
        return {"question": self.question, "document": doc_str}
```

**Key Features:**
- Multi-format input handling [agent/workflows/auto_search_sft.py:40-58]()
- Dynamic context window management
- Parameter injection into prompt template

**Sources:** [agent/workflows/auto_search_sft.py:29-68]()

### Example: AnswerAgent

The `AnswerAgent` demonstrates multi-turn conversation patterns:

```python
@dataclass
class AnswerAgent(BaseAgent):
    def prompt(self, question: str, history: str, dataset_name: str) -> str:
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question + instructions},
            {"role": "assistant", "content": history},  # Previous search results
            {"role": "user", "content": "Generate an answer based on the search results."},
        ]
```

**Pattern:** Multi-turn conversation with history injection for answer synthesis.

**Sources:** [agent/workflows/auto_search_sft.py:154-214]()

---

## Modifying AutoReasonSearchWorkflow

The `AutoReasonSearchWorkflow` is the primary workflow in the agent library. Common modifications include:

### Configuration Override Patterns

```mermaid
graph LR
    subgraph "Override Methods"
        YAML["YAML File<br/>auto_search.yaml"]
        CLI["CLI Override<br/>--config-overrides"]
        Runtime["Runtime Update<br/>.config()"]
    end
    
    subgraph "Common Overrides"
        Model["search_agent_model_name<br/>search_agent_base_url"]
        Tools["search_tool_name<br/>browse_tool_name"]
        Limits["search_agent_max_tool_calls<br/>browse_timeout"]
        MCP["mcp_port<br/>mcp_transport_type"]
    end
    
    YAML --> Model
    YAML --> Tools
    YAML --> Limits
    YAML --> MCP
    
    CLI --> Model
    CLI --> Tools
    Runtime --> Limits
```

**Sources:** [agent/workflows/auto_search_sft.py:250-292](), [agent/dr_agent/workflow.py:229-276]()

### Adding Custom Tools

Modify `setup_components()` to add new tool implementations:

```python
def setup_components(self) -> None:
    cfg = self.configuration
    
    # Add custom tool
    self.custom_tool = CustomTool(
        tool_parser=cfg.tool_parser,
        timeout=cfg.custom_timeout,
        transport_type=cfg.mcp_transport_type,
        mcp_port=cfg.mcp_port,
    )
    
    # Add to agent tools list
    with LLMToolClient(...) as client:
        self.search_agent = SearchAgent(
            client=client,
            tools=[self.search_tool, self.custom_tool],  # Include custom tool
        )
```

**Sources:** [agent/workflows/auto_search_sft.py:294-452]()

### Modifying Search/Browse Behavior

The workflow supports conditional tool selection based on configuration:

**Search Tool Selection** [agent/workflows/auto_search_sft.py:313-374]():
- `serper`: Google search via SERPER API
- `s2`: Semantic Scholar academic search
- `s2-only`: Academic search only, no fallback

**Browse Tool Selection** [agent/workflows/auto_search_sft.py:376-414]():
- `serper`: SERPER browse API
- `crawl4ai`: Crawl4AI web scraping
- `jina`: Jina Reader API
- `None`: Disable browsing with `NoBrowseTool`

**Sources:** [agent/workflows/auto_search_sft.py:313-436]()

### Dynamic Browse Agent Configuration

The workflow supports dynamic runtime configuration of browse tools:

```python
async def __call__(self, problem: str, ...):
    # Dynamically set browse query based on current problem
    if isinstance(self.composed_browse_tool, ChainedTool):
        browse_tool = self.composed_browse_tool.tools[0]
        browse_tool.bm25_query = problem  # Set BM25 ranking query
        browse_agent = self.composed_browse_tool.tools[-1]
        browse_agent.agent.question = problem  # Set agent context
    else:
        self.composed_browse_tool.bm25_query = problem
```

**Pattern:** Runtime property injection for context-aware tool behavior.

**Sources:** [agent/workflows/auto_search_sft.py:469-478]()

---

## Dataset Generation and Evaluation

The `BaseWorkflow` provides sophisticated dataset generation capabilities with support for multi-worker processing and rejection sampling.

```mermaid
graph TB
    subgraph "Single Worker Mode"
        GenDataset["generate_dataset()<br/>or generate_dataset_batch()"]
        LoadDS["load_dataset()"]
        ShardCheck1["Worker sharding?<br/>No"]
        MapExec1["map() execution"]
        Output1["Single JSONL output"]
    end
    
    subgraph "Multi-Worker Mode"
        GenDatasetMW["generate_dataset()<br/>with worker params"]
        LoadDSMW["load_dataset()"]
        ShardCheck2["_shard_dataset_for_worker()"]
        MapExec2["map() execution<br/>on shard"]
        Output2["Worker-specific JSONL<br/>*_worker_N.jsonl"]
        Merge["_try_merge_worker_results()"]
        FinalOutput["Merged JSONL output"]
    end
    
    GenDataset --> LoadDS
    LoadDS --> ShardCheck1
    ShardCheck1 --> MapExec1
    MapExec1 --> Output1
    
    GenDatasetMW --> LoadDSMW
    LoadDSMW --> ShardCheck2
    ShardCheck2 --> MapExec2
    MapExec2 --> Output2
    Output2 --> Merge
    Merge --> FinalOutput
```

**Sources:** [agent/dr_agent/workflow.py:406-660]()

### generate_dataset Method

The `generate_dataset()` method processes entire datasets:

**Key Features:**
1. Automatic field filtering based on `__call__` signature [agent/dr_agent/workflow.py:437-447]()
2. Worker-based sharding for distributed processing [agent/dr_agent/workflow.py:373-404]()
3. Standardized output format with `EvalOutput` structure [agent/dr_agent/workflow.py:472-484]()

**Usage:**
```bash
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 100 \
    --max-concurrent 5 \
    --output results.jsonl
```

**Sources:** [agent/dr_agent/workflow.py:406-494]()

### generate_dataset_batch Method

The batch variant provides resumption support and incremental writing:

**Features:**
1. **Resumption**: Skips already-processed examples [agent/dr_agent/workflow.py:537-546]()
2. **Batch processing**: Processes in configurable batch sizes [agent/dr_agent/workflow.py:577-633]()
3. **Sorted output**: Maintains original dataset order [agent/dr_agent/workflow.py:634-657]()
4. **Rejection sampling**: Filters by `keep_instance_ids` [agent/dr_agent/workflow.py:529-535]()

**Usage:**
```bash
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 100 \
    --use-cache \
    --batch-size 20 \
    --output results.jsonl
```

**Sources:** [agent/dr_agent/workflow.py:496-659]()

### Multi-Worker Sharding

The workflow supports distributing dataset processing across multiple workers:

**Sharding Algorithm** [agent/dr_agent/workflow.py:373-404]():
```python
def _shard_dataset_for_worker(self, dataset, **kwargs):
    num_total_workers = kwargs.get('num_total_workers')
    worker_index = kwargs.get('worker_index')
    
    if num_total_workers and worker_index is not None:
        total_examples = len(dataset)
        examples_per_worker = total_examples // num_total_workers
        remainder = total_examples % num_total_workers
        
        # Distribute remainder across first N workers
        start_idx = worker_index * examples_per_worker + min(worker_index, remainder)
        end_idx = start_idx + examples_per_worker + (1 if worker_index < remainder else 0)
        
        dataset = dataset[start_idx:end_idx]
    
    return dataset
```

**Worker File Management:**
- Worker files: `{base}_worker_{N}.jsonl`
- Automatic merging via `_try_merge_worker_results()` [agent/dr_agent/workflow.py:1164-1225]()
- Sorted by `example_id` after merge

**Usage:**
```bash
# Worker 0 of 4
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num_total_workers 4 --worker_index 0 --output results.jsonl

# Worker 1 of 4
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num_total_workers 4 --worker_index 1 --output results.jsonl
```

**Sources:** [agent/dr_agent/workflow.py:373-404](), [agent/dr_agent/workflow.py:800-837](), [agent/dr_agent/workflow.py:1164-1225]()

### Rejection Sampling

The workflow provides built-in rejection sampling for iterative refinement:

**Workflow:**
1. Generate initial results (iteration 0)
2. Evaluate results with metrics
3. Filter examples with `score < threshold`
4. Regenerate filtered examples (iteration N)
5. Repeat until convergence

**CLI Commands:**

```bash
# Iteration 0
python workflows/auto_search_sft.py rejection-sampling simpleqa \
    --iteration 0 --output results.jsonl --threshold 1.0

# Iteration 1 (regenerate failures)
python workflows/auto_search_sft.py rejection-sampling simpleqa \
    --iteration 1 --output results.jsonl --threshold 1.0

# Collect final results
python workflows/auto_search_sft.py collect-rejection-sampling-data \
    results.jsonl --max-iterations 10
```

**File Structure:**
- Iteration files: `{base}-iter-{N}.jsonl`
- Evaluation files: `{base}-iter-{N}_eval_results.json`
- Final collection: `{base}.jsonl`

**Sources:** [agent/dr_agent/workflow.py:1003-1161](), [agent/dr_agent/workflow.py:870-1001]()

---

## CLI Integration with BaseWorkflow.app()

The `app()` class method provides automatic CLI generation using Typer:

**Available Commands:**
| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `debug` | Test configuration loading | `--config` |
| `generate-dataset` | Process evaluation datasets | `--num-examples`, `--max-concurrent`, `--use-cache` |
| `rejection-sampling` | Iterative refinement | `--iteration`, `--threshold` |
| `collect-rejection-sampling-data` | Merge iterations | `--max-iterations` |

**Usage Pattern:**
```python
class CustomWorkflow(BaseWorkflow):
    # ... implementation ...
    
if __name__ == "__main__":
    CustomWorkflow.app()
```

This automatically creates a CLI with all standard commands.

**Sources:** [agent/dr_agent/workflow.py:662-1162]()

---

## Complete Custom Workflow Example

Here's a minimal complete example:

```python
import os
from dataclasses import dataclass
from typing import Dict, Any, Optional
from dr_agent.workflow import BaseWorkflow, BaseWorkflowConfiguration
from dr_agent.agent_interface import BaseAgent
from dr_agent.client import LLMToolClient

@dataclass
class SimpleAgent(BaseAgent):
    def prompt(self, question: str) -> str:
        return [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": question},
        ]
    
    def postprocess_output(self, result: Dict[str, Any]) -> str:
        return result.generated_text.strip()

class SimpleWorkflow(BaseWorkflow):
    _default_configuration_path = os.path.join(
        os.path.dirname(__file__), "simple_workflow.yaml"
    )
    
    class Configuration(BaseWorkflowConfiguration):
        model_name: str = "meta-llama/Llama-3.1-8B"
        base_url: Optional[str] = None
        api_key: str = "dummy-key"
        max_tokens: int = 2048
        temperature: float = 0.7
    
    def setup_components(self) -> None:
        cfg = self.configuration
        with LLMToolClient(
            model_name=cfg.model_name,
            base_url=cfg.base_url,
            api_key=cfg.api_key,
        ) as client:
            self.agent = SimpleAgent(client=client)
    
    async def __call__(self, problem: str, **kwargs) -> Dict[str, Any]:
        cfg = self.configuration
        results = await self.agent(
            question=problem,
            max_tokens=cfg.max_tokens,
            temperature=cfg.temperature,
        )
        return {
            "final_response": self.agent.postprocess_output(results),
            "full_traces": results,
        }

if __name__ == "__main__":
    SimpleWorkflow.app()
```

This workflow can be used with all standard CLI commands and supports configuration overrides, parallel execution, and dataset generation.

**Sources:** [agent/workflows/auto_search_sft.py:245-573](), [agent/dr_agent/workflow.py:138-370]()

---

# Page: Extending the Tool System

# Extending the Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/README.md](agent/README.md)
- [agent/scripts/auto_search.sh](agent/scripts/auto_search.sh)
- [agent/workflows/auto_search_sft.py](agent/workflows/auto_search_sft.py)

</details>



## Purpose and Scope

This document explains how to extend the DR-Tulu tool system by implementing new tools, integrating external APIs, and creating custom tool parsers. It covers the technical details of tool development, registration, and integration with the MCP backend server.

For foundational concepts about the tool interface and existing tools, see [Tool Interface and Parsers](#2.3). For information about using tools within agents and workflows, see [Customizing Agents and Workflows](#5.1). For details about tool usage during RL training, see [Tool Integration in Training](#3.4).

---

## Tool System Architecture

The DR-Tulu tool system provides a plugin architecture that separates tool definition from execution. Tools can be implemented as simple `BaseTool` subclasses, MCP-integrated tools that communicate with the backend server, or agent-based tools that wrap other agents.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Tool Interface Layer"
        BaseTool["BaseTool<br/>(Base Class)"]
        ToolInput["ToolInput<br/>(Input Type)"]
        ToolOutput["ToolOutput<br/>(Output Type)"]
        DocumentToolOutput["DocumentToolOutput<br/>(Document Results)"]
    end
    
    subgraph "MCP Integration"
        MCPMixin["MCPMixin<br/>(MCP Transport)"]
        MCPTool["MCPTool<br/>(Training Wrapper)"]
        MCP_TOOL_REGISTRY["MCP_TOOL_REGISTRY<br/>(Dict[str, Type])"]
    end
    
    subgraph "Concrete Tools"
        SemanticScholarSnippetSearchTool["SemanticScholarSnippetSearchTool"]
        SerperSearchTool["SerperSearchTool"]
        MassiveServeSearchTool["MassiveServeSearchTool"]
        Crawl4AIBrowseTool["Crawl4AIBrowseTool"]
        VllmHostedRerankerTool["VllmHostedRerankerTool"]
    end
    
    subgraph "Tool Parsing"
        ToolCallParser["ToolCallParser<br/>(Parse Tool Calls)"]
        ToolCallInfo["ToolCallInfo<br/>(Parsed Data)"]
    end
    
    subgraph "Agent Tools"
        AgentAsTool["AgentAsTool<br/>(Agent Wrapper)"]
        ChainedTool["ChainedTool<br/>(Tool Chain)"]
    end
    
    BaseTool --> ToolInput
    BaseTool --> ToolOutput
    ToolOutput <|-- DocumentToolOutput
    
    BaseTool <|-- MCPMixin
    BaseTool <|-- AgentAsTool
    BaseTool <|-- ChainedTool
    
    MCPMixin <|-- SemanticScholarSnippetSearchTool
    MCPMixin <|-- SerperSearchTool
    MCPMixin <|-- MassiveServeSearchTool
    MCPMixin <|-- Crawl4AIBrowseTool
    MCPMixin <|-- VllmHostedRerankerTool
    
    MCP_TOOL_REGISTRY --> SemanticScholarSnippetSearchTool
    MCP_TOOL_REGISTRY --> SerperSearchTool
    MCP_TOOL_REGISTRY --> MassiveServeSearchTool
    MCP_TOOL_REGISTRY --> Crawl4AIBrowseTool
    
    MCPTool --> MCP_TOOL_REGISTRY
    MCPTool --> ToolCallParser
    
    ToolCallParser --> ToolCallInfo
```

**Sources:** [agent/dr_agent/__init__.py:1-60](), [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:21-27]()

### Tool Execution Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent/LLMToolClient"
    participant Parser as "ToolCallParser"
    participant Tool as "BaseTool/MCPMixin"
    participant MCP as "MCP Backend Server"
    participant API as "External API"
    
    Agent->>Parser: "Parse tool call from text"
    Parser->>Parser: "Extract tool name, parameters"
    Parser-->>Agent: "ToolCallInfo"
    
    Agent->>Tool: "__call__(input)"
    
    alt MCP Tool
        Tool->>MCP: "HTTP POST /invoke_tool"
        MCP->>MCP: "Check cache"
        
        alt Cache Miss
            MCP->>API: "API request"
            API-->>MCP: "API response"
            MCP->>MCP: "Store in cache"
        end
        
        MCP-->>Tool: "DocumentToolOutput"
    else Direct Tool
        Tool->>API: "Direct API call"
        API-->>Tool: "Response"
    end
    
    Tool->>Tool: "_format_output()"
    Tool-->>Agent: "ToolOutput/DocumentToolOutput"
    
    Agent->>Agent: "Inject result into context"
```

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:137-219]()

---

## Implementing a New Tool

### Creating a BaseTool Subclass

The `BaseTool` class provides the foundation for all tools. A minimal tool implementation requires:

1. **Constructor**: Initialize tool-specific parameters
2. **`__call__` method**: Execute the tool logic
3. **`_format_output` method**: Format results for agent consumption

**Example Structure:**
```python
from dr_agent.tool_interface import BaseTool, ToolInput, ToolOutput

class MyCustomTool(BaseTool):
    def __init__(
        self,
        name: str = "my_custom_tool",
        description: str = "Description of what this tool does",
        api_key: str | None = None,
        **kwargs
    ):
        super().__init__(name=name, description=description, **kwargs)
        self.api_key = api_key or os.environ.get("MY_API_KEY")
    
    async def __call__(self, input: ToolInput) -> ToolOutput:
        # Implement tool logic here
        result = self._execute_api_call(input)
        return self._format_output(result)
    
    def _format_output(self, result) -> ToolOutput:
        # Convert API result to ToolOutput format
        return ToolOutput(
            output=result["text"],
            called=True,
            error=None,
            timeout=False,
            runtime=result.get("duration", 0.0)
        )
```

**Key Attributes:**
- `name`: Tool identifier used in tool calls
- `description`: Human-readable description for LLM prompts
- `tool_parser`: Parser instance for extracting tool calls (see Custom Tool Parsers section)

**Sources:** [agent/dr_agent/__init__.py:39-42]()

### Implementing MCP-Integrated Tools

For tools that integrate with the MCP backend server, inherit from `MCPMixin`. This provides:
- Automatic transport configuration (HTTP, stdio, SSE)
- Request/response handling with the MCP server
- Timeout and retry logic
- Caching integration

**Example Structure:**
```python
from dr_agent.tool_interface import MCPMixin, DocumentToolOutput, Document

class MyMCPTool(MCPMixin):
    def __init__(
        self,
        name: str = "my_mcp_tool",
        transport_type: str = "StreamableHttpTransport",
        timeout: int = 60,
        **kwargs
    ):
        super().__init__(
            name=name,
            transport_type=transport_type,
            timeout=timeout,
            **kwargs
        )
    
    async def __call__(self, input: ToolInput) -> DocumentToolOutput:
        # Call MCP backend
        result = await self._invoke_mcp_tool(
            tool_name=self.name,
            arguments={"query": input.text}
        )
        return self._format_output(result)
    
    def _format_output(self, result) -> DocumentToolOutput:
        # Convert to document-based output
        documents = [
            Document(
                title=item["title"],
                content=item["content"],
                url=item["url"],
                metadata=item.get("metadata", {})
            )
            for item in result["items"]
        ]
        
        return DocumentToolOutput(
            documents=documents,
            called=True,
            error=None,
            timeout=False,
            runtime=result.get("runtime", 0.0)
        )
```

**MCP Transport Configuration:**
The `MCPMixin` supports multiple transport types:
- `StreamableHttpTransport`: HTTP POST requests (default)
- `StdioTransport`: Standard I/O communication
- `SSETransport`: Server-Sent Events

Transport configuration is controlled via:
- Constructor parameter: `transport_type`
- Environment variables: `MCP_TRANSPORT`, `MCP_TRANSPORT_HOST`, `MCP_TRANSPORT_PORT`

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:64-132](), [agent/dr_agent/__init__.py:48]()

---

## Integrating External APIs

### Defining API Data Models

Use Pydantic models to define structured API responses. This provides type safety and validation.

**Example from Semantic Scholar integration:**
```python
from pydantic import BaseModel
from typing import List, Optional

class MyApiResult(BaseModel):
    id: str
    title: str
    content: str
    metadata: Optional[dict] = None
    
class MyApiAuthor(BaseModel):
    name: str
    affiliation: Optional[str] = None
```

The codebase provides several API data models in [agent/dr_agent/mcp_backend/apis/data_model.py:1-116]():

| Model | Purpose |
|-------|---------|
| `SemanticScholarPaperData` | Paper metadata from Semantic Scholar API |
| `SemanticScholarAuthorData` | Author information |
| `PaperSnippet` | Snippet search results with annotations |
| `Crawl4aiApiResult` | Web page content from Crawl4AI |

**Sources:** [agent/dr_agent/mcp_backend/apis/data_model.py:8-48](), [agent/dr_agent/mcp_backend/apis/data_model.py:107-116]()

### API Client Implementation

When implementing API clients for the MCP backend:

1. **Error Handling**: Handle rate limits, timeouts, and transient failures
2. **Retry Logic**: Implement exponential backoff for network errors
3. **Caching**: Leverage the MCP backend's global cache
4. **Timeout Configuration**: Set appropriate timeouts for API calls

**Example Pattern from MCPTool:**
[rl/open-instruct/open_instruct/search_utils/mcp_tools.py:146-162]() shows retry logic for transient errors:

```python
# Retry on transient stream/network errors
last_exc: Exception | None = None
for attempt in range(self.max_retries):
    try:
        document_tool_output = asyncio.run(mcp_tool(trunc_prompt))
        break
    except (httpcore.RemoteProtocolError, httpx.ReadError, 
            ConnectionError, TimeoutError, asyncio.TimeoutError) as e:
        last_exc = e
        if attempt + 1 >= self.max_retries:
            raise
        time.sleep(self.retry_backoff * (2 ** attempt))
```

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:94-96](), [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:146-162]()

### Caching Considerations

The MCP backend provides host-specific caching. When implementing tools:

- **Cache Keys**: Ensure consistent parameter serialization
- **Cache Invalidation**: Consider when results should be invalidated
- **Cache Bypass**: Provide options to bypass cache for fresh data
- **Storage**: Cache is stored on disk, persistent across server restarts

---

## Adding Tools to the Registry

### MCP Tool Registry

The `MCP_TOOL_REGISTRY` maps tool names to tool classes. This registry is used by the `MCPTool` wrapper to instantiate tools dynamically during training.

**Current Registry:**
[rl/open-instruct/open_instruct/search_utils/mcp_tools.py:21-27]()

```python
MCP_TOOL_REGISTRY = {
    "snippet_search": SemanticScholarSnippetSearchTool,
    "google_search": SerperSearchTool,
    "massive_serve": MassiveServeSearchTool,
    "browse_webpage": Crawl4AIBrowseTool,
}
```

### Registering a New Tool

To add a new tool to the registry:

1. **Import the Tool Class:**
   ```python
   from dr_agent.tool_interface.mcp_tools import MyCustomTool
   ```

2. **Add to Registry:**
   ```python
   MCP_TOOL_REGISTRY = {
       # ... existing tools ...
       "my_custom_tool": MyCustomTool,
   }
   ```

3. **Use in Training:**
   The tool becomes available for use via the `MCPTool` wrapper:
   ```python
   mcp_tool = MCPTool(
       mcp_tool_names=["my_custom_tool", "snippet_search"],
       # ... other parameters ...
   )
   ```

**Dynamic Tool Loading:**
The `MCPTool` class [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:98-128]() supports:
- Comma-separated tool names as strings
- Automatic parameter filtering based on constructor signatures
- Tool-specific configuration via `**kwargs`

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:21-27](), [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:98-132]()

---

## Custom Tool Parsers

### ToolCallParser Interface

The `ToolCallParser` class extracts tool calls from model-generated text. Different models may use different formats for tool calling (XML tags, JSON, native formats).

**Key Methods:**
- `has_calls(text: str, tool_name: str) -> bool`: Check if text contains tool calls
- `parse(text: str) -> List[ToolCallInfo]`: Extract tool calls from text
- `format_result(result: str, output: ToolOutput) -> str`: Format tool results for injection

**Parser Configuration:**
Parsers define stop sequences that indicate tool call boundaries:
```python
class MyToolParser(ToolCallParser):
    def __init__(self):
        super().__init__(
            stop_sequences=["</tool>", "\n\n"]
        )
```

**Sources:** [agent/dr_agent/__init__.py:55-56](), [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:129-130]()

### Parser Implementation Example

The unified parser format uses XML-style tags:
```xml
<tool name="tool_name">
    tool_parameters
</tool>
```

**Implementation Pattern:**
```python
class UnifiedToolParser(ToolCallParser):
    def has_calls(self, text: str, tool_name: str) -> bool:
        pattern = f'<tool name="{tool_name}">'
        return pattern in text
    
    def parse(self, text: str) -> List[ToolCallInfo]:
        calls = []
        # Extract all <tool name="...">...</tool> blocks
        pattern = r'<tool name="([^"]+)">(.*?)</tool>'
        for match in re.finditer(pattern, text, re.DOTALL):
            calls.append(ToolCallInfo(
                tool_name=match.group(1),
                parameters=match.group(2).strip()
            ))
        return calls
    
    def format_result(self, result: str, output: ToolOutput) -> str:
        # Wrap result in tags for context injection
        return f"<tool_result>\n{result}\n</tool_result>"
```

### Stop Sequence Management

The `MCPTool` wrapper [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:129-135]() aggregates stop sequences from all registered tools:

```python
# Collect stop strings from all tool parsers
self.stop_strings = []
for mcp_tool in self.mcp_tools:
    self.stop_strings += mcp_tool.tool_parser.stop_sequences

def get_stop_strings(self) -> List[str]:
    return self.stop_strings
```

This ensures generation stops at appropriate boundaries for any enabled tool.

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:129-135]()

---

## Tool Configuration and Parameters

### Common Configuration Parameters

The following table summarizes common configuration parameters across tools:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `name` | str | Tool identifier | Tool-specific |
| `description` | str | Human-readable description | Tool-specific |
| `tool_parser` | str | Parser name ("unified", etc.) | "unified" |
| `transport_type` | str | MCP transport ("StreamableHttpTransport", etc.) | From `MCP_TRANSPORT` env var |
| `mcp_host` | str | MCP backend host | From `MCP_TRANSPORT_HOST` env var |
| `mcp_port` | int | MCP backend port | From `MCP_TRANSPORT_PORT` env var |
| `timeout` | int | API timeout in seconds | Tool-specific (60-180) |
| `max_retries` | int | Retry attempts for transient errors | 3 |
| `retry_backoff` | float | Backoff multiplier for retries | 0.5 |
| `base_url` | str | API base URL | Tool-specific |
| `number_documents_to_search` | int | Max documents to retrieve | 10 |

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:64-83]()

### Transport Configuration

MCP tools support multiple transport configurations via environment variables:

```bash
# HTTP Transport (default)
export MCP_TRANSPORT="StreamableHttpTransport"
export MCP_TRANSPORT_HOST="0.0.0.0"
export MCP_TRANSPORT_PORT="8000"

# Stdio Transport
export MCP_TRANSPORT="StdioTransport"
```

The `MCPTool` wrapper [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:87-93]() reads these environment variables and propagates them to tool instances:

```python
self.transport_type = transport_type or os.environ.get("MCP_TRANSPORT", "StreamableHttpTransport")
self.mcp_host = mcp_host or os.environ.get("MCP_TRANSPORT_HOST", "0.0.0.0")
if self.mcp_host is not None:
    os.environ["MCP_TRANSPORT_HOST"] = str(self.mcp_host)
self.mcp_port = mcp_port or os.environ.get("MCP_TRANSPORT_PORT", 8000)
if self.mcp_port is not None:
    os.environ["MCP_TRANSPORT_PORT"] = str(self.mcp_port)
```

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:87-93]()

### Tool-Specific Parameter Filtering

The `MCPTool` wrapper automatically filters parameters based on constructor signatures [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:102-128]():

```python
# Filter kwargs so we only pass ones the constructor understands
mcp_tool_cls = MCP_TOOL_REGISTRY[mcp_tool_name]
sig = inspect.signature(mcp_tool_cls.__init__)
valid_params = set(sig.parameters.keys())
filtered_kwargs = {
    k: v for k, v in kwargs.items() if k in valid_params
}

# Special handling for common parameters
if "base_url" in valid_params:
    filtered_kwargs["base_url"] = base_url
if "number_documents_to_search" in valid_params:
    filtered_kwargs["number_documents_to_search"] = number_documents_to_search
```

This allows passing a common set of parameters to `MCPTool`, with each tool receiving only the parameters it supports.

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:102-128]()

---

## Tool Output Handling

### Output Format Management

The `MCPTool` wrapper [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:163-219]() handles output formatting in two stages:

1. **Tool-specific formatting**: `_format_output()` converts API results to text
2. **Parser wrapping**: `tool_parser.format_result()` adds markup tags

```python
# First format the output
text_output = mcp_tool._format_output(document_tool_output)
# Wrap in the tags
text_output = mcp_tool.tool_parser.format_result(text_output, document_tool_output)
```

### Error Handling Strategy

The tool system provides multiple fallback levels [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:169-205]():

1. **Tool Execution Errors**: Caught and returned as `ToolOutput` with `error` field
2. **No Valid Tool Calls**: Returns error indicating no tool call found
3. **Unknown Errors**: Fallback error message with generic snippet ID

All error cases return a `ToolOutput` object with `called=False` to maintain consistent return types.

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:163-219]()

### Truncation Strategy

The `truncate_at_second_last_stop` function [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:29-54]() removes older tool calls from prompts:

```python
def truncate_at_second_last_stop(text: str, stops: list[str]) -> str:
    # Collect all stop occurrences
    positions = []
    for stop in stops:
        # Find all occurrences of this stop string
        start = 0
        while True:
            idx = text.find(stop, start)
            if idx == -1:
                break
            positions.append((idx, stop))
            start = idx + len(stop)
    
    # If fewer than 2 stops, return unchanged
    if len(positions) < 2:
        return text
    
    # Sort by position and take second-last
    positions.sort(key=lambda x: x[0])
    idx, stop = positions[-2]
    
    # Remove everything up to and including this occurrence
    return text[idx + len(stop):]
```

This ensures only the most recent tool call is processed, avoiding duplicate executions.

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:29-54](), [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:139]()

---

## Best Practices

### Tool Development Guidelines

1. **Inherit from Appropriate Base Classes**
   - Use `BaseTool` for simple, standalone tools
   - Use `MCPMixin` for tools integrated with MCP backend
   - Use `AgentAsTool` to wrap agents as tools

2. **Implement Async Methods**
   - Use `async def __call__()` for asynchronous execution
   - Leverage `asyncio` for concurrent operations
   - Handle timeouts appropriately

3. **Provide Clear Descriptions**
   - Include detailed tool descriptions for LLM context
   - Document expected input formats
   - Specify output structure

4. **Handle Errors Gracefully**
   - Catch API-specific exceptions
   - Implement retry logic for transient errors
   - Return `ToolOutput` with error information rather than raising exceptions

5. **Use Type Hints**
   - Annotate all method signatures
   - Use Pydantic models for structured data
   - Enable type checking for better reliability

### Performance Optimization

1. **Leverage Caching**
   - Use MCP backend's global cache for repeated queries
   - Implement tool-specific caching for expensive operations
   - Consider cache key design for optimal hit rates

2. **Manage Concurrency**
   - The MCP backend limits concurrent requests (max 512)
   - Design tools to be thread-safe
   - Use connection pooling for HTTP clients

3. **Optimize Data Transfer**
   - Minimize payload sizes where possible
   - Use pagination for large result sets
   - Compress data when appropriate

4. **Configure Timeouts Appropriately**
   - Set realistic timeouts based on API characteristics
   - Shorter timeouts for search APIs (30-60s)
   - Longer timeouts for browsing/scraping (120-180s)

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:64-132]()

### Testing and Validation

1. **Unit Testing**
   - Test tool initialization with various configurations
   - Validate input parsing and output formatting
   - Mock external API calls for reproducibility

2. **Integration Testing**
   - Launch MCP backend server for testing (see example at [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:222-232]())
   - Test tool execution with real API calls
   - Verify caching behavior

3. **Error Case Testing**
   - Test timeout handling
   - Verify retry logic
   - Validate error message formatting

**Example Test Setup:**
[rl/open-instruct/open_instruct/search_utils/mcp_tools.py:222-232]()

```python
if __name__ == "__main__":
    from open_instruct.grpo_fast import launch_mcp_subprocess
    import time
    
    # Launch MCP server
    launch_mcp_subprocess(
        "python -m dr_agent.mcp_backend.main --transport http --port 8000 --host 0.0.0.0 --path /mcp",
        "./mcp_logs"
    )
    time.sleep(10)  # Wait for server to start
    
    # Test tool
    mcp_tool = MCPTool(
        ["browse_webpage"],
        number_documents_to_search=10,
        api_endpoint="http://localhost:8000/mcp"
    )
    print(mcp_tool('<tool name="browse_webpage">https://www.google.com</tool>'))
```

**Sources:** [rl/open-instruct/open_instruct/search_utils/mcp_tools.py:222-232]()

---

# Page: Training Configuration and Hyperparameters

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/README.md](rl/open-instruct/README.md)
- [rl/open-instruct/convert_rar_data.py](rl/open-instruct/convert_rar_data.py)
- [rl/open-instruct/train_dr_tulu.sh](rl/open-instruct/train_dr_tulu.sh)
- [rl/open-instruct/train_dr_tulu_mini_base.sh](rl/open-instruct/train_dr_tulu_mini_base.sh)

</details>



This page provides a comprehensive reference for configuring training runs in the DR-Tulu RL training system. It covers all configuration parameters exposed through the `Args` dataclass, hyperparameter tuning strategies, and distributed training setup options.

For information about the training algorithms themselves (GRPO, PPO), see [Training Algorithms](#3.2). For dataset preparation and mixing, see [Data Pipeline and Evaluation](#3.5). For distributed training architecture details, see [Distributed Training and Scaling](#5.4).

## Configuration Architecture

The training system uses a centralized configuration approach via the `Args` dataclass, which contains all training parameters. This dataclass is defined in both `grpo_fast.py` and `grpo_fast_rubric.py` and is parsed from command-line arguments at runtime.

```mermaid
graph TB
    CLI["Command Line Arguments<br/>(train_dr_tulu.sh)"]
    Parser["ArgumentParserPlus"]
    ArgsDataclass["Args Dataclass<br/>(grpo_fast.py:144-493)"]
    
    subgraph "Configuration Categories"
        DatasetConfig["Dataset Config<br/>dataset_mixer_list<br/>max_token_length"]
        OptimizerConfig["Optimizer Config<br/>learning_rate<br/>lr_scheduler_type"]
        AlgorithmConfig["Algorithm Config<br/>beta, clip_lower<br/>kl_estimator"]
        RewardConfig["Reward Config<br/>verification_reward<br/>apply_adaptive_rubric_reward"]
        DistributedConfig["Distributed Config<br/>num_learners_per_node<br/>vllm_num_engines"]
    end
    
    PolicyTrainer["PolicyTrainerRayProcess"]
    VLLMEngines["vLLM Engines"]
    DataPipeline["Data Preparation Thread"]
    
    CLI --> Parser
    Parser --> ArgsDataclass
    ArgsDataclass --> DatasetConfig
    ArgsDataclass --> OptimizerConfig
    ArgsDataclass --> AlgorithmConfig
    ArgsDataclass --> RewardConfig
    ArgsDataclass --> DistributedConfig
    
    DatasetConfig --> DataPipeline
    OptimizerConfig --> PolicyTrainer
    AlgorithmConfig --> PolicyTrainer
    RewardConfig --> DataPipeline
    DistributedConfig --> PolicyTrainer
    DistributedConfig --> VLLMEngines
```

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:144-493](), [rl/open-instruct/train_dr_tulu.sh:1-152]()

## Dataset Configuration

Dataset configuration controls which datasets are used for training and evaluation, how they are sampled, and token length constraints.

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_mixer_list` | `List[str]` | `["ai2-adapt-dev/rlvr_gsm8k_zs", "1.0"]` | List of datasets and their sampling weights |
| `dataset_mixer_eval_list` | `List[str]` | `["ai2-adapt-dev/rlvr_gsm8k_zs", "1.0"]` | Evaluation datasets and weights |
| `dataset_mixer_list_splits` | `List[str]` | `["train"]` | Dataset splits for training |
| `dataset_mixer_eval_list_splits` | `List[str]` | `["test"]` | Dataset splits for evaluation |
| `max_token_length` | `int` | `512` | Maximum total token length (prompt + response) |
| `max_prompt_token_length` | `int` | `256` | Maximum prompt token length |
| `dataset_cache_mode` | `"hf"` or `"local"` | `"local"` | Dataset caching strategy |
| `dataset_local_cache_dir` | `str` | `"local_dataset_cache"` | Local cache directory path |
| `system_prompt_file` | `Optional[str]` | `None` | Path to YAML file with system prompts |

### Dataset Mixing

The dataset mixer allows combining multiple datasets with specified sampling weights. Weights are provided as alternating dataset names and weight values:

```bash
--dataset_mixer_list \
    rl-research/dr-tulu-rl-data 1.0 \
    rl-rag/RaR-Medicine-20k 3000 \
    rl-rag/RaR-Science-20k 1000
```

The `ShufflingIterator` class handles sampling from the mixed dataset with proper weight-based sampling logic.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:146-176](), [rl/open-instruct/open_instruct/grpo_fast.py:578-602]()

## Optimizer and Scheduler Configuration

Optimizer configuration controls the learning rate schedule, weight decay, and optimization algorithm parameters.

### Optimizer Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `learning_rate` | `float` | `2e-5` | Initial learning rate for AdamW |
| `lr_scheduler_type` | `str` | `"linear"` | Scheduler type: `linear`, `cosine`, `constant`, etc. |
| `warm_up_steps` | `int` | `0` | Number of warmup steps |
| `warmup_ratio` | `float` | `0.0` | Warmup ratio (overrides `warm_up_steps` if set) |
| `weight_decay` | `float` | `0.0` | Weight decay coefficient |
| `set_weight_decay_on_bias_and_norm` | `bool` | `True` | Whether to apply weight decay to bias/norm layers |
| `fused_optimizer` | `bool` | `False` | Use fused AdamW implementation |

### Scheduler Implementation

The learning rate scheduler is configured in `PolicyTrainerRayProcess.from_pretrained()`:

```mermaid
graph LR
    NumSteps["num_scheduler_steps<br/>=num_training_steps × num_epochs × num_mini_batches"]
    WarmupSteps["warm_up_steps<br/>(or warmup_ratio × num_scheduler_steps)"]
    SchedulerType["lr_scheduler_type<br/>(linear/cosine/constant)"]
    
    GetScheduler["get_scheduler()<br/>(transformers)"]
    Scheduler["LR Scheduler<br/>Applied at each optimizer step"]
    
    NumSteps --> GetScheduler
    WarmupSteps --> GetScheduler
    SchedulerType --> GetScheduler
    GetScheduler --> Scheduler
```

The scheduler is initialized at [rl/open-instruct/open_instruct/grpo_fast.py:674-683]() and stepped during training at [rl/open-instruct/open_instruct/grpo_fast.py:684-690]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:187-203](), [rl/open-instruct/open_instruct/grpo_fast.py:636-690]()

## Training Algorithm Parameters

These parameters control the core GRPO/PPO algorithm behavior, including KL divergence penalties, clipping, and advantage normalization.

### Core Algorithm Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `beta` | `float` | `0.05` | KL divergence coefficient |
| `clip_lower` | `float` | `0.2` | Lower bound for policy ratio clipping |
| `clip_higher` | `float` | `0.2` | Upper bound for policy ratio clipping |
| `kl_estimator` | `str` | `"kl3"` | KL estimator: `kl1`, `kl2`, `kl3`, or `kl4` |
| `alpha` | `float` | `0.6` | Polyak averaging coefficient for reference policy |
| `ref_policy_update_freq` | `Optional[int]` | `None` | Steps between reference policy updates |
| `advantage_normalization_type` | `str` | `"standard"` | Normalization: `standard`, `centered`, or `margin` |
| `mask_truncated_completions` | `bool` | `False` | Filter out truncated responses (DAPO-style) |

### KL Estimators

Four KL estimators are available, implemented in the training loop:

```mermaid
graph TD
    LogprobDiff["ref_logprobs_diff<br/>(new_logprob - ref_logprob)"]
    
    KL1["kl1<br/>ref_logprobs_diff"]
    KL2["kl2<br/>(ref_logprobs_diff)² / 2"]
    KL3["kl3<br/>expm1(-ref_logprobs_diff) + ref_logprobs_diff"]
    KL4["kl4<br/>ratio × ref_logprobs_diff"]
    
    Loss["Loss<br/>pg_loss_max + beta × kl"]
    
    LogprobDiff --> KL1
    LogprobDiff --> KL2
    LogprobDiff --> KL3
    LogprobDiff --> KL4
    
    KL1 --> Loss
    KL2 --> Loss
    KL3 --> Loss
    KL4 --> Loss
```

The KL estimator is selected via `args.kl_estimator` and computed at [rl/open-instruct/open_instruct/grpo_fast.py:968-981]().

### Reference Policy Updates

The reference policy is updated using Polyak averaging at frequency specified by `ref_policy_update_freq`:

```python
ref_param.data = (1 - alpha) * ref_param.data + alpha * param.data
```

Implementation: [rl/open-instruct/open_instruct/grpo_fast.py:848-859]()

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:244-269](), [rl/open-instruct/open_instruct/grpo_fast.py:916-1015]()

## Batch Size and Rollout Configuration

These parameters control the training batch composition, including the number of rollout samples and mini-batch structure.

### Batch Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `per_device_train_batch_size` | `int` | `1` | Forward batch size per device |
| `total_episodes` | `int` | `100000` | Total episodes to train on |
| `num_training_steps` | `Optional[int]` | `None` | Number of training steps (computed at runtime) |
| `num_evals` | `int` | `10` | Number of evaluation runs during training |
| `num_unique_prompts_rollout` | `int` | `16` | Number of unique prompts per rollout |
| `num_samples_per_prompt_rollout` | `int` | `4` | Samples generated per prompt (GRPO group size) |
| `num_mini_batches` | `int` | `1` | Number of mini-batches to split batch into |
| `num_epochs` | `int` | `1` | Epochs to train on each batch |

### Rollout Structure

The total number of samples per rollout is:

```
total_samples = num_unique_prompts_rollout × num_samples_per_prompt_rollout
```

For example, with default settings: `32 unique prompts × 8 samples = 256 total samples`

```mermaid
graph TB
    Prompts["32 Unique Prompts<br/>(num_unique_prompts_rollout)"]
    
    subgraph "GRPO Grouping"
        P1["Prompt 1"] --> S1_1["Sample 1"]
        P1 --> S1_2["Sample 2"]
        P1 --> S1_n["Sample 8"]
        
        P2["Prompt 2"] --> S2_1["Sample 1"]
        P2 --> S2_2["Sample 2"]
        P2 --> S2_n["Sample 8"]
    end
    
    Prompts --> P1
    Prompts --> P2
    
    GroupReward["Group-Relative<br/>Advantage Computation"]
    
    S1_n --> GroupReward
    S2_n --> GroupReward
    
    PackedSeq["Packed Sequences<br/>(pack_length=18500)"]
    
    GroupReward --> PackedSeq
```

The grouping structure enables GRPO's group-relative advantage computation at [rl/open-instruct/open_instruct/grpo_fast.py:1289-1300]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:204-221](), [rl/open-instruct/open_instruct/grpo_fast.py:227-230](), [rl/open-instruct/train_dr_tulu.sh:26-27]()

## Generation Configuration

Generation parameters control how responses are sampled during rollouts.

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `response_length` | `int` | `256` | Maximum response length in tokens |
| `temperature` | `float` | `0.7` | Sampling temperature |
| `vllm_top_p` | `float` | `1.0` | Top-p (nucleus) sampling parameter |
| `stop_strings` | `Optional[List[str]]` | `None` | Strings that stop generation |
| `pack_length` | `int` | `512` | Sequence packing length |

### Asynchronous Generation

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `async_mode` | `bool` | `True` | Enable async generation (Cleanba-style) |
| `async_steps` | `int` | `1` | Steps ahead for async generation |

When `async_mode=True`, the generation thread runs ahead of the training thread by `async_steps`, allowing generation and training to overlap.

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:222-234](), [rl/open-instruct/open_instruct/grpo_fast.py:236-239]()

## Reward Configuration

Reward configuration controls which reward signals are used and their coefficients. The system supports multiple reward types that can be combined.

### Core Reward Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `apply_verifiable_reward` | `bool` | `True` | Enable verifiable reward (ground truth checking) |
| `verification_reward` | `float` | `10.0` | Reward value for correct answers |
| `verifier_strategy` | `str` | `"judge"` | Verification strategy: `f1`, `em`, or `judge` |
| `apply_r1_style_format_reward` | `bool` | `False` | Enable R1-style format reward |
| `r1_style_format_reward` | `float` | `1.0` | Format reward value |
| `apply_rl_rag_format_reward` | `bool` | `False` | Enable RL-RAG format reward |
| `additive_format_reward` | `bool` | `False` | Add format reward to final score |
| `non_stop_penalty` | `bool` | `False` | Penalize non-stopped responses |
| `non_stop_penalty_value` | `float` | `0.0` | Penalty value for non-stopped responses |

### Adaptive Rubric Rewards

For GRPO with adaptive rubrics (`grpo_fast_rubric.py`), additional parameters control dynamic rubric generation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `apply_adaptive_rubric_reward` | `bool` | `False` | Enable adaptive rubric rewards |
| `use_rubric_buffer` | `bool` | `False` | Enable rubric buffer system |
| `max_active_rubrics` | `int` | `5` | Maximum rubrics in active buffer |
| `use_static_rubrics_as_persistent_rubrics` | `bool` | `True` | Keep static rubrics permanently |
| `normalize_rubric_scores` | `bool` | `False` | Normalize scores per rubric |
| `use_full_responses_for_adaptive_rubric` | `bool` | `True` | Use full responses for rubric generation |
| `answer_length_limit_in_words` | `Optional[int]` | `None` | Word limit for answer subsets |

### LLM Judge Configuration

When using LLM-based verification or adaptive rubrics:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm_judge_model` | `str` | `"azure/gpt-4o-mini-standard"` | Model for judging/rubric generation |
| `llm_judge_max_tokens` | `int` | `2048` | Max tokens for judge responses |
| `llm_judge_temperature` | `float` | `1.0` | Temperature for judge |
| `llm_judge_timeout` | `int` | `60` | Timeout in seconds |

```mermaid
graph TB
    Response["Model Response"]
    
    subgraph "Reward Components"
        VR["Verifiable Reward<br/>apply_verifiable_reward<br/>verification_reward=10.0"]
        FR["Format Reward<br/>apply_r1_style_format_reward<br/>r1_style_format_reward=1.0"]
        AR["Adaptive Rubric Reward<br/>apply_adaptive_rubric_reward<br/>LLM-based evaluation"]
        NSP["Non-Stop Penalty<br/>non_stop_penalty<br/>non_stop_penalty_value"]
    end
    
    GroundTruth["Ground Truth<br/>Verifier Strategy"]
    RubricBuffer["Rubric Buffer<br/>max_active_rubrics=5"]
    FinishReason["Finish Reason"]
    
    Response --> VR
    Response --> FR
    Response --> AR
    Response --> NSP
    
    GroundTruth --> VR
    RubricBuffer --> AR
    FinishReason --> NSP
    
    VR --> FinalScore["Final Score<br/>score = Σ rewards"]
    FR --> FinalScore
    AR --> FinalScore
    NSP --> FinalScore
```

The reward calculation is performed in the data preparation thread at [rl/open-instruct/open_instruct/grpo_fast.py:1320-1327]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:270-312](), [rl/open-instruct/open_instruct/grpo_fast_rubric.py:438-457](), [rl/open-instruct/train_dr_tulu.sh:38-42]()

## Distributed Training Configuration

Distributed training configuration controls Ray cluster setup, vLLM engine allocation, and DeepSpeed settings.

### Ray Cluster Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_learners_per_node` | `List[int]` | `[1]` | Number of learner processes per node |
| `single_gpu_mode` | `bool` | `False` | Collocate vLLM and learner on same GPU |
| `world_size` | `Optional[int]` | `None` | Total number of GPUs (computed at runtime) |

The `num_learners_per_node` parameter accepts a list to support heterogeneous cluster configurations:

```bash
# 2 learners on node 0, 4 learners on node 1
--num_learners_per_node 2 4
```

### vLLM Engine Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vllm_num_engines` | `int` | `1` | Number of vLLM inference engines |
| `vllm_tensor_parallel_size` | `int` | `1` | Tensor parallelism per engine |
| `vllm_enforce_eager` | `bool` | `False` | Force eager execution (required for multi-node) |
| `vllm_sync_backend` | `str` | `"nccl"` | Weight sync backend: `nccl` or `gloo` |
| `vllm_gpu_memory_utilization` | `float` | `0.9` | GPU memory utilization fraction |
| `vllm_enable_prefix_caching` | `bool` | `False` | Enable prefix caching |

### DeepSpeed Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `deepspeed_stage` | `int` | `0` | ZeRO stage: 0 (disabled), 2, or 3 |
| `gather_whole_model` | `bool` | `True` | Gather full model before broadcast (faster for 8B) |

```mermaid
graph TB
    subgraph "Ray Cluster<br/>(2 nodes × 8 GPUs)"
        subgraph "Node 0"
            L0_0["Learner 0<br/>DeepSpeed Rank 0"]
            L0_1["Learner 1<br/>DeepSpeed Rank 1"]
            L0_n["...<br/>Learners 2-7"]
            V0_0["vLLM Engine 0<br/>TP=1"]
            V0_1["vLLM Engine 1"]
            V0_n["...<br/>Engines 2-7"]
        end
        
        subgraph "Node 1"
            L1_0["Learner 8<br/>DeepSpeed Rank 8"]
            L1_1["Learner 9"]
            L1_n["...<br/>Learners 10-15"]
            V1_0["vLLM Engine 8"]
            V1_1["vLLM Engine 9"]
            V1_n["...<br/>Engines 10-15"]
        end
    end
    
    WeightSync["Weight Broadcast<br/>NCCL Backend"]
    
    L0_0 --> WeightSync
    L0_1 --> WeightSync
    L1_0 --> WeightSync
    L1_1 --> WeightSync
    
    WeightSync --> V0_0
    WeightSync --> V0_1
    WeightSync --> V1_0
    WeightSync --> V1_1
```

The ModelGroup class manages the Ray actor placement at [rl/open-instruct/open_instruct/grpo_fast.py:1115-1169](), and weight synchronization occurs at [rl/open-instruct/open_instruct/grpo_fast.py:800-847]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:313-337](), [rl/open-instruct/open_instruct/grpo_fast.py:1115-1169](), [rl/open-instruct/train_dr_tulu.sh:55-57]()

## Checkpointing and Model Saving

Checkpoint configuration controls how frequently models are saved and where they are stored.

### Checkpoint Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `output_dir` | `str` | `"output"` | Model output directory |
| `save_freq` | `int` | `-1` | Steps between model weight saves (-1 disables) |
| `checkpoint_state_freq` | `int` | `-1` | Steps between full checkpoint saves |
| `checkpoint_state_dir` | `Optional[str]` | `None` | Directory for checkpoint states |
| `keep_last_n_checkpoints` | `int` | `3` | Number of checkpoints to retain (-1 for all) |
| `gs_checkpoint_state_dir` | `Optional[str]` | `None` | GCS checkpoint directory (AI2 internal) |
| `gs_bucket_path` | `Optional[str]` | `None` | GCS bucket path (AI2 internal) |

### Checkpoint Types

The system maintains two types of saved artifacts:

**Model Weights** (`save_freq`):
- Saved via `PolicyTrainerRayProcess.save_model()` at [rl/open-instruct/open_instruct/grpo_fast.py:1044-1097]()
- Contains only model parameters
- Can be loaded for inference
- HuggingFace-compatible format

**Full Checkpoints** (`checkpoint_state_freq`):
- Saved via `PolicyTrainerRayProcess.save_checkpoint_state()` at [rl/open-instruct/open_instruct/grpo_fast.py:1030-1043]()
- Contains model, optimizer states, LR scheduler states
- Used for resuming training
- DeepSpeed checkpoint format

```mermaid
graph TB
    Training["Training Loop"]
    
    SaveFreq{{"save_freq<br/>reached?"}}
    CheckpointFreq{{"checkpoint_state_freq<br/>reached?"}}
    
    SaveWeights["save_model()<br/>Model weights only"]
    SaveCheckpoint["save_checkpoint_state()<br/>Full training state"]
    
    OutputDir["output_dir/<br/>HF format"]
    CheckpointDir["checkpoint_state_dir/<br/>DeepSpeed format"]
    
    CleanOld["clean_last_n_checkpoints_deepspeed()<br/>keep_last_n_checkpoints"]
    GCSSync["sync_gs_bucket()<br/>gs_checkpoint_state_dir"]
    
    Training --> SaveFreq
    Training --> CheckpointFreq
    
    SaveFreq -->|Yes| SaveWeights
    CheckpointFreq -->|Yes| SaveCheckpoint
    
    SaveWeights --> OutputDir
    SaveCheckpoint --> CheckpointDir
    
    CheckpointDir --> CleanOld
    CheckpointDir --> GCSSync
```

### Resuming from Checkpoints

When `checkpoint_state_dir` is provided and the directory exists, training automatically resumes from the latest checkpoint at [rl/open-instruct/open_instruct/grpo_fast.py:692-710]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:355-371](), [rl/open-instruct/open_instruct/grpo_fast.py:1030-1097](), [rl/open-instruct/train_dr_tulu.sh:62-69]()

## Experiment Tracking

Experiment tracking parameters configure WandB integration and model publishing.

### Tracking Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `with_tracking` | `bool` | `False` | Enable WandB tracking |
| `wandb_project_name` | `str` | `"open_instruct_internal"` | WandB project name |
| `wandb_entity` | `Optional[str]` | `None` | WandB team/user entity |
| `exp_name` | `str` | (filename) | Experiment name |
| `run_name` | `Optional[str]` | `None` | Unique run identifier (auto-generated) |
| `seed` | `int` | `1` | Random seed |

### Model Publishing

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `push_to_hub` | `bool` | `True` | Push model to HuggingFace Hub |
| `hf_entity` | `Optional[str]` | `None` | HF organization/user |
| `hf_repo_id` | `Optional[str]` | `None` | HF repository ID |
| `hf_repo_revision` | `Optional[str]` | `None` | HF repository revision/branch |

### Training Rollout Logging

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `log_training_rollouts` | `bool` | `False` | Log rollout samples to WandB |
| `log_training_rollouts_freq` | `int` | `10` | Steps between rollout logs |
| `num_training_rollouts_to_log` | `int` | `16` | Number of samples to log |
| `log_direction_agreement` | `bool` | `False` | Log reward direction agreement |

When enabled, training rollouts are logged as WandB tables containing prompts, responses, scores, advantages, and ground truths at [rl/open-instruct/open_instruct/grpo_fast.py:1301-1321]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:338-397](), [rl/open-instruct/train_dr_tulu.sh:64-65]()

## Tool Configuration

Tool configuration enables and configures tool-augmented generation during training.

### Tool Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tools` | `Optional[List[str]]` | `None` | List of tools to enable: `search`, `code`, `mcp` |
| `max_tool_calls` | `List[int]` | `[5]` | Max calls per tool (global or per-tool) |
| `mask_tool_use` | `bool` | `True` | Mask tool outputs from loss |
| `only_reward_good_outputs` | `bool` | `False` | Only reward responses with valid tool use |
| `tool_max_concurrency` | `int` | `512` | Max concurrent tool calls across rollouts |

### MCP Tool Settings

When `tools=["mcp"]`, additional MCP-specific parameters are available:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mcp_tool_names` | `Optional[str]` | `"snippet_search,google_search,browse_webpage"` | Comma-separated MCP tool names |
| `mcp_parser_name` | `Optional[str]` | `None` | Parser version (e.g., `v20250824`) |
| `mcp_server_command` | `Optional[str]` | `None` | Command to launch MCP server subprocess |
| `mcp_host` | `Optional[str]` | `None` | MCP server host |
| `mcp_port` | `Optional[int]` | `None` | MCP server port |
| `mcp_timeout` | `int` | `180` | Tool call timeout in seconds |

### Search Tool Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `number_documents_to_search` | `int` | `10` | Documents per search query |
| `search_api_endpoint` | `Optional[str]` | `None` | Search API endpoint URL |
| `use_massive_ds` | `bool` | `False` | Use MassiveDS for search |

```mermaid
graph TB
    VLLMGeneration["vLLM Generation Thread"]
    
    ToolCall["Tool Call Detected<br/>(Parser identifies tool use)"]
    
    subgraph "Tool Actors"
        MCPTool["MCPTool Actor<br/>mcp_tool_names"]
        SearchTool["SearchTool Actor<br/>search_api_endpoint"]
        CodeTool["CodeTool Actor<br/>code_tool_api_endpoint"]
    end
    
    ToolProxy["ToolProxy<br/>max_tool_calls<br/>tool_max_concurrency"]
    
    ToolOutput["Tool Output<br/>(masked if mask_tool_use=True)"]
    
    VLLMGeneration --> ToolCall
    ToolCall --> ToolProxy
    
    ToolProxy --> MCPTool
    ToolProxy --> SearchTool
    ToolProxy --> CodeTool
    
    MCPTool --> ToolOutput
    SearchTool --> ToolOutput
    CodeTool --> ToolOutput
    
    ToolOutput --> VLLMGeneration
```

The tool integration is managed by `ToolActor` and `ToolProxy` classes. Tool validation occurs at [rl/open-instruct/open_instruct/grpo_fast.py:518-532]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:398-443](), [rl/open-instruct/train_dr_tulu.sh:66-73]()

## Common Configuration Patterns

### Typical Training Configuration

A standard training run for DR-Tulu uses the following key settings:

```bash
python open_instruct/grpo_fast.py \
    --beta 0.001 \
    --num_samples_per_prompt_rollout 8 \
    --num_unique_prompts_rollout 32 \
    --learning_rate 5e-7 \
    --temperature 1.0 \
    --deepspeed_stage 3 \
    --num_learners_per_node 8 \
    --vllm_num_engines 8 \
    --response_length 16384 \
    --pack_length 18500 \
    --apply_verifiable_reward true \
    --tools mcp
```

### Configuration for Different Model Sizes

| Model Size | `num_learners_per_node` | `vllm_num_engines` | `deepspeed_stage` | `gather_whole_model` |
|------------|------------------------|-------------------|------------------|---------------------|
| 8B | 8 | 8 | 3 | `True` |
| 70B | 4 | 4 | 3 | `False` |

For larger models, set `gather_whole_model=False` to reduce memory overhead during weight synchronization.

### Hyperparameter Tuning Guidelines

**Learning Rate:**
- Start with `5e-7` for 8B models
- Use `lr_scheduler_type=constant` for stability
- Enable `warmup_ratio=0.1` if using cosine/linear schedules

**Beta (KL Coefficient):**
- Lower values (0.001-0.01) for more exploration
- Higher values (0.05-0.1) for staying closer to base policy
- Use `kl_estimator=kl3` for numerical stability

**GRPO Group Size:**
- `num_samples_per_prompt_rollout=8` is standard
- Lower values (4) for faster iteration
- Higher values (16) for more stable gradients

**Sources:** [rl/open-instruct/train_dr_tulu.sh:22-73]()

## Configuration Validation

The `Args.__post_init__()` method validates configuration consistency at startup:

- Ensures at least one reward type is enabled
- Validates `pack_length >= max_prompt_token_length + response_length`
- Checks checkpoint configuration consistency
- Validates tool names against registered tools
- Ensures no duplicate tools in tool list

Validation occurs at [rl/open-instruct/open_instruct/grpo_fast.py:494-532]().

**Sources:** [rl/open-instruct/open_instruct/grpo_fast.py:494-532]()

---

# Page: Multi-Worker Evaluation and Rejection Sampling

# Multi-Worker Evaluation and Rejection Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/dr_agent/dataset_utils/data_types.py](agent/dr_agent/dataset_utils/data_types.py)
- [agent/dr_agent/workflow.py](agent/dr_agent/workflow.py)
- [agent/scripts/auto_search-debug-oai.sh](agent/scripts/auto_search-debug-oai.sh)

</details>



## Purpose and Scope

This document covers advanced evaluation techniques in DR-Tulu for scaling evaluations across multiple workers and implementing iterative rejection sampling to improve response quality. Multi-worker evaluation enables parallel processing of evaluation datasets across multiple machines or processes, while rejection sampling provides an iterative refinement mechanism that regenerates low-quality responses until they meet quality thresholds.

For basic evaluation concepts and metrics, see [Evaluation Framework](#2.5). For training-time reward systems, see [Reward Systems](#3.3). For standard single-worker evaluation procedures, see [Running Evaluations](#2.5.1).

---

## Multi-Worker Evaluation

### Overview

Multi-worker evaluation distributes dataset processing across multiple parallel workers, each handling a disjoint shard of the full dataset. This enables significant speedup for large-scale evaluations by running workers simultaneously on different machines or GPU instances.

The system implements three key components:
1. **Dataset sharding** - dividing examples across workers
2. **Worker-specific output** - isolated result files per worker
3. **Automatic result merging** - combining worker outputs into final results

### Dataset Sharding

The `_shard_dataset_for_worker` method partitions datasets using a deterministic algorithm that ensures each example is assigned to exactly one worker.

```mermaid
graph TB
    Dataset["Full Dataset<br/>(N examples)"]
    Shard["_shard_dataset_for_worker()<br/>Sharding Algorithm"]
    
    Worker0["Worker 0<br/>Examples 0 to k0-1"]
    Worker1["Worker 1<br/>Examples k0 to k1-1"]
    Worker2["Worker 2<br/>Examples k1 to k2-1"]
    WorkerN["Worker N-1<br/>Examples k(N-1) to N-1"]
    
    Dataset --> Shard
    Shard --> Worker0
    Shard --> Worker1
    Shard --> Worker2
    Shard --> WorkerN
    
    Output0["output_worker_0.jsonl"]
    Output1["output_worker_1.jsonl"]
    Output2["output_worker_2.jsonl"]
    OutputN["output_worker_N-1.jsonl"]
    
    Worker0 --> Output0
    Worker1 --> Output1
    Worker2 --> Output2
    WorkerN --> OutputN
    
    Merge["_try_merge_worker_results()"]
    Output0 --> Merge
    Output1 --> Merge
    Output2 --> Merge
    OutputN --> Merge
    
    Final["final_output.jsonl<br/>(Sorted by example_id)"]
    Merge --> Final
```

**Sharding Algorithm**

The algorithm distributes examples evenly with remainder handling to ensure balanced workloads:

| Parameter | Description |
|-----------|-------------|
| `num_total_workers` | Total number of parallel workers |
| `worker_index` | Zero-based index of current worker |
| `total_examples` | Total dataset size |
| `examples_per_worker` | `total_examples // num_total_workers` |
| `remainder` | `total_examples % num_total_workers` |

Each worker receives `examples_per_worker` examples, with the first `remainder` workers receiving one additional example to handle the remainder.

**Sources:** [agent/dr_agent/workflow.py:373-404]()

### Worker Parameters and CLI Interface

Workers are configured via CLI parameters when invoking the `generate-dataset` command:

```bash
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 100 \
    --max-concurrent 5 \
    --output results.jsonl \
    --num_total_workers 4 \
    --worker_index 0
```

**Parameter Validation**

The system enforces the following constraints:
- `num_total_workers` and `worker_index` must be provided together or not at all
- `num_total_workers` must be positive
- `worker_index` must be in range `[0, num_total_workers)`

Invalid configurations raise `ValueError` exceptions before processing begins.

**Sources:** [agent/dr_agent/workflow.py:741-784]()

### Worker-Specific Output Files

When multi-worker mode is enabled, the system automatically generates worker-specific output file paths by modifying the base output path:

| Input | Output for Worker 2 (of 4) |
|-------|---------------------------|
| `results.jsonl` | `results_worker_2.jsonl` |
| `eval_output/model/task.jsonl` | `eval_output/model/task_worker_2.jsonl` |

This ensures isolated output files that prevent race conditions when multiple workers write simultaneously.

**Sources:** [agent/dr_agent/workflow.py:803-808]()

### Result Merging

After all workers complete, the `_try_merge_worker_results` method automatically combines worker outputs into the final result file.

```mermaid
sequenceDiagram
    participant W0 as "Worker 0"
    participant W1 as "Worker 1"
    participant WN as "Worker N-1"
    participant Merge as "_try_merge_worker_results()"
    participant Check as "File Existence Check"
    participant Output as "Final Output File"
    
    W0->>W0: Process shard 0
    W1->>W1: Process shard 1
    WN->>WN: Process shard N-1
    
    W0->>Check: Write results_worker_0.jsonl
    W0->>Merge: Attempt merge
    Merge->>Check: Check all worker files exist
    Check-->>Merge: Worker 1, N-1 missing
    Merge-->>W0: Return False (merge skipped)
    
    W1->>Check: Write results_worker_1.jsonl
    W1->>Merge: Attempt merge
    Merge->>Check: Check all worker files exist
    Check-->>Merge: Worker N-1 missing
    Merge-->>W1: Return False (merge skipped)
    
    WN->>Check: Write results_worker_N-1.jsonl
    WN->>Merge: Attempt merge
    Merge->>Check: Check all worker files exist
    Check-->>Merge: All workers complete!
    
    Merge->>Merge: Load all worker files
    Merge->>Merge: Sort by example_id
    Merge->>Output: Write merged results.jsonl
    Output-->>Merge: Success
    Merge-->>WN: Return True
```

**Merge Behavior**

The merge operation is safe to call multiple times:
- Returns `False` if any worker file is missing (merge skipped)
- Returns `True` when all worker files exist and merge succeeds
- Sorts results by `example_id` for deterministic ordering
- Handles both `.jsonl` and `.json` formats

**Sources:** [agent/dr_agent/workflow.py:1164-1225]()

### Integration with Workflow Methods

Multi-worker parameters flow through the workflow execution stack:

```mermaid
graph LR
    CLI["CLI: generate_dataset<br/>--num_total_workers=4<br/>--worker_index=0"]
    
    GenDataset["generate_dataset() or<br/>generate_dataset_batch()"]
    
    Shard["_shard_dataset_for_worker()<br/>Shards dataset"]
    
    Map["map()<br/>Parallel execution"]
    
    Filter["Filter worker params<br/>from kwargs"]
    
    CLI --> GenDataset
    GenDataset --> Shard
    Shard --> Filter
    Filter --> Map
    
    Note1["Worker params:<br/>num_total_workers<br/>worker_index"]
    Note2["Filtered params:<br/>Removed before<br/>passing to __call__()"]
    
    GenDataset -.-> Note1
    Filter -.-> Note2
```

Worker parameters are:
1. Passed to `_shard_dataset_for_worker` for sharding
2. Filtered out before calling the workflow's `__call__` method to avoid parameter conflicts
3. Used to construct worker-specific output file paths

**Sources:** [agent/dr_agent/workflow.py:406-462](), [agent/dr_agent/workflow.py:454-462](), [agent/dr_agent/workflow.py:588-596]()

---

## Rejection Sampling

### Overview

Rejection sampling is an iterative refinement technique that regenerates responses for examples that fail to meet quality thresholds. This enables production of higher-quality datasets by repeatedly sampling until acceptable responses are obtained.

The system provides three commands for rejection sampling workflows:
- `rejection-sampling` - Generate responses for a specific iteration
- `collect-rejection-sampling-data` - Aggregate successful results across iterations
- Standard evaluation commands to score iteration outputs

### Iteration Workflow

Each rejection sampling iteration follows a standard workflow:

```mermaid
graph TB
    Start["Iteration N"]
    
    subgraph "Generation Phase"
        CheckPrev{"N > 0?"}
        LoadEval["Load iteration N-1<br/>eval results"]
        FilterIDs["Filter examples with<br/>score < threshold"]
        Generate["generate_dataset_batch()<br/>keep_instance_ids=filtered"]
        GenerateAll["generate_dataset_batch()<br/>keep_instance_ids=None"]
    end
    
    subgraph "Evaluation Phase"
        SaveResults["Save to<br/>output-iter-N.jsonl"]
        Evaluate["Run evaluation:<br/>evaluate.py task<br/>output-iter-N.jsonl"]
        SaveEval["Save to<br/>output-iter-N_eval_results.json"]
    end
    
    subgraph "Decision Phase"
        CheckSuccess{"All examples<br/>score >= threshold?"}
        NextIter["Continue to<br/>iteration N+1"]
        Collect["collect_rejection_sampling_data<br/>to aggregate results"]
        End["Complete"]
    end
    
    Start --> CheckPrev
    CheckPrev -->|No| GenerateAll
    CheckPrev -->|Yes| LoadEval
    LoadEval --> FilterIDs
    FilterIDs --> Generate
    
    GenerateAll --> SaveResults
    Generate --> SaveResults
    SaveResults --> Evaluate
    Evaluate --> SaveEval
    
    SaveEval --> CheckSuccess
    CheckSuccess -->|No| NextIter
    CheckSuccess -->|Yes| Collect
    NextIter --> Start
    Collect --> End
```

**Sources:** [agent/dr_agent/workflow.py:1003-1161]()

### Rejection Sampling Command

The `rejection-sampling` command implements a single iteration of the rejection sampling process:

**Key Parameters**

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--iteration` | Current iteration number | `--iteration 0` |
| `--output` | Base output file path | `--output results.jsonl` |
| `--threshold` | Score threshold for acceptance | `--threshold 1.0` |
| `--batch-size` | Examples per batch | `--batch-size 20` |

**File Naming Convention**

The command automatically constructs iteration-specific file names:

| Base Name | Iteration | Generated File |
|-----------|-----------|----------------|
| `results.jsonl` | 0 | `results-iter-0.jsonl` |
| `results.jsonl` | 1 | `results-iter-1.jsonl` |
| `eval_output/task.jsonl` | 2 | `eval_output/task-iter-2.jsonl` |

**Example Usage**

```bash
# Iteration 0: Generate initial responses
python workflows/auto_search_sft.py rejection-sampling simpleqa \
    --iteration 0 \
    --output results.jsonl \
    --num-examples 100 \
    --threshold 1.0 \
    --batch-size 20

# Evaluate iteration 0
python scripts/evaluate.py simpleqa results-iter-0.jsonl

# Iteration 1: Regenerate failed examples
python workflows/auto_search_sft.py rejection-sampling simpleqa \
    --iteration 1 \
    --output results.jsonl \
    --num-examples 100 \
    --threshold 1.0 \
    --batch-size 20
```

**Sources:** [agent/dr_agent/workflow.py:1003-1161]()

### Score-Based Filtering

For iterations beyond the initial one, the system loads previous evaluation results and filters examples based on score thresholds:

```mermaid
graph LR
    PrevEval["Previous Eval File<br/>results-iter-N-1_eval_results.json"]
    
    LoadJSON["Load JSON<br/>per_example_results"]
    
    Filter{"score < threshold?"}
    
    Keep["Add to<br/>keep_instance_ids set"]
    
    Skip["Skip example<br/>(already successful)"]
    
    Generate["Pass keep_instance_ids<br/>to generate_dataset_batch()"]
    
    PrevEval --> LoadJSON
    LoadJSON --> Filter
    Filter -->|Yes| Keep
    Filter -->|No| Skip
    Keep --> Generate
```

**Evaluation File Structure**

The evaluation file must contain a `per_example_results` array with `id` and `score` fields:

```json
{
  "per_example_results": [
    {"id": "example_1", "score": 0.5},
    {"id": "example_2", "score": 1.0},
    {"id": "example_3", "score": 0.0}
  ]
}
```

For threshold `1.0`, examples `example_1` and `example_3` would be regenerated in the next iteration.

**Sources:** [agent/dr_agent/workflow.py:1116-1145]()

### Collecting Final Results

The `collect-rejection-sampling-data` command aggregates successful results across all iterations:

```mermaid
graph TB
    Start["Start Collection"]
    
    subgraph "Iteration Processing"
        ForEach["For each iteration 0 to max"]
        LoadIter["Load results-iter-N.jsonl"]
        LoadEval["Load results-iter-N_eval_results.json"]
        FindSuccess["Find examples with score == 1.0"]
        CheckNew{"Already in<br/>successful_results?"}
        Add["Add to successful_results<br/>with iteration metadata"]
        Skip["Skip (earlier iteration<br/>already succeeded)"]
    end
    
    subgraph "Output Generation"
        Sort["Sort by original dataset order"]
        WriteFile["Write to final output file"]
        Stats["Print statistics:<br/>- Per-iteration success count<br/>- Total successful<br/>- Success rate"]
    end
    
    Start --> ForEach
    ForEach --> LoadIter
    LoadIter --> LoadEval
    LoadEval --> FindSuccess
    FindSuccess --> CheckNew
    CheckNew -->|No| Add
    CheckNew -->|Yes| Skip
    Add --> ForEach
    Skip --> ForEach
    
    ForEach --> Sort
    Sort --> WriteFile
    WriteFile --> Stats
    Stats --> End["Complete"]
```

**Collection Strategy**

The collector implements a "first success wins" policy:
- Processes iterations in order (0, 1, 2, ...)
- For each example, keeps the result from the first iteration where it achieved score ≥ 1.0
- Later iterations cannot override earlier successful results

**Example Output**

```
Rejection Sampling Summary:
----------------------------------------
Iteration 0: 75/100 successful (75 new)
Iteration 1: 15/25 successful (15 new)
Iteration 2: 7/10 successful (7 new)
Iteration 3: 2/3 successful (2 new)
----------------------------------------
Total successful examples: 99
Collected 99 successful results
Results saved to final_results.jsonl
Overall success rate: 99.0%
```

**Sources:** [agent/dr_agent/workflow.py:871-1001]()

### Batch Processing with Keep IDs

The `generate_dataset_batch` method supports rejection sampling through the `keep_instance_ids` parameter:

```mermaid
graph TB
    LoadDataset["Load Full Dataset"]
    
    ShardDataset["Shard for worker<br/>(if multi-worker)"]
    
    FilterKeep{"keep_instance_ids<br/>provided?"}
    
    FilterDataset["Filter dataset:<br/>keep only IDs in set"]
    
    UseAll["Use all examples<br/>in shard"]
    
    CheckExisting["Check existing results<br/>in output file"]
    
    FilterExisting["Remove already<br/>processed examples"]
    
    ProcessBatches["Process in batches<br/>with resumption support"]
    
    LoadDataset --> ShardDataset
    ShardDataset --> FilterKeep
    FilterKeep -->|Yes| FilterDataset
    FilterKeep -->|No| UseAll
    FilterDataset --> CheckExisting
    UseAll --> CheckExisting
    CheckExisting --> FilterExisting
    FilterExisting --> ProcessBatches
```

This enables efficient regeneration by:
1. Loading the full dataset once
2. Filtering to only the examples that need regeneration
3. Skipping examples already processed in the current iteration
4. Processing remaining examples in resumable batches

**Sources:** [agent/dr_agent/workflow.py:496-659](), [agent/dr_agent/workflow.py:529-535]()

---

## Practical Usage Patterns

### Multi-Worker Evaluation Example

Distributing evaluation across 4 workers on different machines:

```bash
# Machine 1: Worker 0
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 400 \
    --max-concurrent 10 \
    --output results.jsonl \
    --num_total_workers 4 \
    --worker_index 0 \
    --use-cache

# Machine 2: Worker 1
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 400 \
    --max-concurrent 10 \
    --output results.jsonl \
    --num_total_workers 4 \
    --worker_index 1 \
    --use-cache

# Machine 3: Worker 2
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 400 \
    --max-concurrent 10 \
    --output results.jsonl \
    --num_total_workers 4 \
    --worker_index 2 \
    --use-cache

# Machine 4: Worker 3
python workflows/auto_search_sft.py generate-dataset simpleqa \
    --num-examples 400 \
    --max-concurrent 10 \
    --output results.jsonl \
    --num_total_workers 4 \
    --worker_index 3 \
    --use-cache
```

Each worker processes 100 examples (400 / 4). When all complete, the final `results.jsonl` is automatically generated.

### Rejection Sampling Example

Iterative improvement loop with 1.0 threshold (perfect score requirement):

```bash
# Iteration 0: Initial generation
python workflows/auto_search_sft.py rejection-sampling simpleqa \
    --iteration 0 \
    --output eval_output/simpleqa.jsonl \
    --num-examples 100 \
    --threshold 1.0 \
    --batch-size 50 \
    --use-cache

# Evaluate iteration 0
python scripts/evaluate.py simpleqa eval_output/simpleqa-iter-0.jsonl

# Iteration 1: Regenerate failures
python workflows/auto_search_sft.py rejection-sampling simpleqa \
    --iteration 1 \
    --output eval_output/simpleqa.jsonl \
    --num-examples 100 \
    --threshold 1.0 \
    --batch-size 50 \
    --use-cache

# Evaluate iteration 1
python scripts/evaluate.py simpleqa eval_output/simpleqa-iter-1.jsonl

# Continue until convergence...

# Collect final results
python workflows/auto_search_sft.py collect-rejection-sampling-data \
    eval_output/simpleqa-final.jsonl \
    --max-iterations 10
```

### Combined Multi-Worker and Rejection Sampling

Scaling rejection sampling across workers:

```bash
# Iteration 0, Worker 0 (on Machine 1)
python workflows/auto_search_sft.py rejection-sampling simpleqa \
    --iteration 0 \
    --output results.jsonl \
    --num-examples 400 \
    --num_total_workers 4 \
    --worker_index 0

# Iteration 0, Worker 1 (on Machine 2)
python workflows/auto_search_sft.py rejection-sampling simpleqa \
    --iteration 0 \
    --output results.jsonl \
    --num-examples 400 \
    --num_total_workers 4 \
    --worker_index 1

# ... Workers 2 and 3 ...

# After all workers complete, merged results-iter-0.jsonl exists
# Evaluate and continue to iteration 1 following same pattern
```

This combines both techniques for maximum throughput on large-scale rejection sampling workflows.

**Sources:** [agent/scripts/auto_search-debug-oai.sh:1-29]()

---

## Architecture Summary

The multi-worker and rejection sampling systems integrate cleanly with the existing evaluation infrastructure:

| Component | Single-Worker | Multi-Worker | Rejection Sampling |
|-----------|---------------|--------------|-------------------|
| Dataset Loading | `load_dataset()` | `load_dataset()` + sharding | `load_dataset()` + filtering |
| Output Format | Direct output file | Worker-specific files + merge | Iteration-specific files |
| Resumption | Via JSONL cache | Per-worker JSONL cache | Per-iteration JSONL cache |
| Result Collection | Single file | `_try_merge_worker_results()` | `collect_rejection_sampling_data` |

Both systems leverage the same underlying `generate_dataset_batch()` method with different parameter configurations, maintaining code reuse and consistency across evaluation modes.

**Sources:** [agent/dr_agent/workflow.py:406-659]()