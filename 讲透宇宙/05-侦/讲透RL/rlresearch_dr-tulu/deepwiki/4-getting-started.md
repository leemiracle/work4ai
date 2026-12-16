<!-- source: DeepWiki mcp.deepwiki.com · repo rlresearch/dr-tulu · page 4 Getting Started · fetched 2026-11-13 -->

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

