<!-- source: DeepWiki mcp.deepwiki.com · repo rlresearch/dr-tulu · page 1 Overview · fetched 2026-11-13 -->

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

