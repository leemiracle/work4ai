# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/hybrid_agent_overview.png](assets/hybrid_agent_overview.png)

</details>



This page serves as the high-level parent overview for the **HybridAgent** codebase. HybridAgent is an agentic Large Language Model framework designed to dynamically switch between fast, internal latent reasoning and explicit text-based execution (such as tool calls and final answers) within a single generation loop [README.md:20-20](). 

This overview introduces the core architectural pillars, repository layout, and primary subsystems. For in-depth technical guides, configuration instructions, and conceptual breakdowns, please refer to the child pages:
- **Getting Started & Installation**: See [Getting Started & Installation](#1.1) for setup instructions, environment variables, and quickstart commands.
- **Concepts**: See [Concepts: Latent Mode, Text Mode and Working Memory](#1.2) for theoretical details on hybrid generation, latent spans, and working memory persistence.

Sources: [README.md:20-20]()

---

## 1.1. Getting Started & Installation

To initialize and run HybridAgent locally, the repository provides standard installation scripts using a dedicated Python environment, PyTorch, and a local editable install (`pip install -e .`) [README.md:24-33](). Configuration requires setting up environment keys like `TAVILY_API_KEY` in a local `.env` file for external search tool integration [README.md:32-32](). 

For comprehensive instructions on dependency management (`requirements.txt`, `pyproject.toml`), downloading model checkpoints and datasets from Hugging Face (`togethercomputer/HybridAgent-8B-Agentic`, `togethercomputer/HybridAgent-14B-Agentic`), and executing quickstart validation commands, refer to the child page:
- **Getting Started & Installation** ([#1.1]())

Sources: [README.md:24-33]()

---

## 1.2. Concepts: Latent Mode, Text Mode and Working Memory

HybridAgent operates by interspersing explicit token generation with continuous hidden-state transitions. The lightweight **HybridLink** module maps last-layer hidden states back into the input-embedding space, allowing the model to enter **latent mode** for internal reasoning steps and return to **text mode** for tool execution and user communication [README.md:20-20](). 

To understand how latent spans, entry/exit anchors, pseudo-text readout mechanisms, and multi-turn working memory interact across generation steps, refer to the child page:
- **Concepts: Latent Mode, Text Mode and Working Memory** ([#1.2]())

Sources: [README.md:20-20]()

---

## Repository Layout and the Four Subsystems

The codebase is organized into distinct packages corresponding to the model core, post-training pipelines, batch inference, and latent inspection tools [README.md:35-45](). 

### Architecture to Code Mapping

Title: System Component to Code Entity Mapping

```mermaid
graph TD
    A["NaturalLanguage_LatentMode"] -->|MappedTo| B["hybrid_agent/model.py:HybridAgentModel"]
    C["NaturalLanguage_HybridLinkAdapter"] -->|MappedTo| D["hybrid_agent/model.py:HybridLink"]
    E["NaturalLanguage_GenerationEngine"] -->|MappedTo| F["hybrid_agent/engine.py:HybridGenerationEngine"]
    G["NaturalLanguage_ToolExecutor"] -->|MappedTo| H["hybrid_agent/tools.py:ToolExecutor"]

    subgraph "Code Entity Space"
        B
        D
        F
        H
    end
```
Sources: [README.md:35-45]()

### Subsystem Overview

Title: Repository Subsystem Architecture

```mermaid
graph TD
    Root["HybridAgent Repository"] --> Core["hybrid_agent/"]
    Root --> SFT["hybrid_sft/"]
    Root --> RL["hybrid_rl/"]
    Root --> Inf["hybrid_inference/"]
    Root --> Insp["interpretable_latent_mode/"]

    Core --> CoreDesc["HybridLink, Model Wrapper, Generation Engine, Tools"]
    SFT --> SFTDesc["Supervised Fine-Tuning Pipeline & Dataset Tokenization"]
    RL --> RLDesc["GRPO-style Reinforcement Learning & Exact Rollout Replay"]
    Inf --> InfDesc["Batch JSONL Inference & Multi-GPU Sharding"]
    Insp --> InspDesc["Pseudo-Text Inspection, HTML & Terminal Rendering"]

    subgraph "Subsystems"
        Core
        SFT
        RL
        Inf
        Insp
    end
```
Sources: [README.md:35-45]()

The repository is partitioned into the following primary subsystems:
1. **Core Package (`hybrid_agent/`)**: Houses the `HybridAgentModel` backbone, the `HybridLink` projection adapter, the lockstep `HybridGenerationEngine`, sampling logic, readout mechanisms, and built-in Python and search tools [README.md:39-39]().
2. **HybridSFT (`hybrid_sft/`)**: Implements the multi-stage supervised fine-tuning pipeline, custom tokenizers, data collators, and loss masking strategies required to bootstrap hybrid trajectories [README.md:40-40]().
3. **HybridRL (`hybrid_rl/`)**: Manages GRPO-style reinforcement learning over hybrid trajectories, reward computation (`r_correct`, `r_format`, `r_tool`), advantage normalization, and embedding-space exact rollout replay [README.md:41-41]().
4. **Batch Inference (`hybrid_inference/`)**: Provides CLI utilities and distributed shell scripts (`scripts/run_batch_inference.sh`) for running large-scale batch evaluations over JSONL question sets [README.md:42-42]().
5. **Interpretable Latent Mode (`interpretable_latent_mode/`)**: Translates hidden-state sequences into readable pseudo-text, generating interactive HTML reports and formatted terminal outputs [README.md:43-43]().

Sources: [README.md:35-45]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page covers the initial setup, dependency installation, environment variable configuration, Hugging Face artifact acquisition, and quickstart verification for the `HybridAgent` codebase. It establishes the foundational software environment required to run hybrid reasoning models, batch inference pipelines, interpretable latent inspectors, and supervised fine-tuning scripts.

Sources: [README.md:24-34](), [pyproject.toml:1-29]()

---

## 1. Environment Setup & Python Dependencies

`HybridAgent` requires Python 3.11 or higher and PyTorch configured with CUDA support [README.md:28](), [pyproject.toml:6](). The repository defines core dependencies in both `pyproject.toml` and a locked `requirements.txt` file.

### Installation Steps

1. Clone the repository and create a dedicated Conda environment [README.md:27-28]():
   ```bash
   git clone https://github.com/togethercomputer/HybridAgent.git && cd HybridAgent
   conda create -n hybridagent python=3.11 -y && conda activate hybridagent
   ```
2. Install PyTorch with CUDA 12.8 support [README.md:29]() (or match your cluster's driver configuration):
   ```bash
   pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
   ```
3. Install package dependencies and editable project sources [README.md:30-31]() via `requirements.txt` [requirements.txt:1-19]() and `pyproject.toml` [pyproject.toml:8-25]():
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

### Dependency Configuration Diagram

```mermaid
graph TD
    sub5["Environment Setup"]
    sub5 --> nodeConda["conda_create_python_311"]
    sub5 --> nodeTorch["pip_install_torch_cu128"]
    
    sub6["Package Manifests"]
    sub6 --> nodeReq["requirements.txt"]
    sub6 --> nodeToml["pyproject.toml"]
    
    nodeConda --> nodeInstall["pip_install_editable"]
    nodeTorch --> nodeInstall
    nodeReq --> nodeInstall
    nodeToml --> nodeInstall
```
Sources: [README.md:27-33](), [pyproject.toml:1-29](), [requirements.txt:1-19]()

---

## 2. API Keys & Environment Configuration

The repository uses `python-dotenv` [pyproject.toml:19](), [requirements.txt:14]() to manage runtime secrets. The search tool relies on Tavily web searches, which require an active API key [.env.example:1-2]().

### Configuration Steps

1. Copy the template environment file to `.env` [README.md:32]() [.env.example:1-4]():
   ```bash
   cp .env.example .env
   ```
2. Populate the required keys in `.env`:
   * `TAVILY_API_KEY`: Required for executing tool-based web searches [.env.example:2]().
   * `OPENAI_API_KEY`: Optional fallback or auxiliary API integration [.env.example:3]().
   * `TOGETHER_API_KEY`: Optional key for remote Together AI inference endpoints [.env.example:4]().

Sources: [README.md:32](), [.env.example:1-4]()

---

## 3. Model Checkpoints and Datasets on Hugging Face

`HybridAgent` models and datasets are distributed directly via the Hugging Face Hub [README.md:46-48](). Each model checkpoint directory bundles the base backbone weights in Hugging Face format alongside the lightweight `HybridLink` projection weights (`adapter.pt` and `adapter_config.json`) [README.md:57]().

### Released Artifact Registry

| Artifact Identifier | Type | Hugging Face Repository | Description |
| :--- | :--- | :--- | :--- |
| `HybridAgent-8B-Agentic` | Model | [`togethercomputer/HybridAgent-8B-Agentic`](https://huggingface.co/togethercomputer/HybridAgent-8B-Agentic) [README.md:52]() | Qwen3-8B-Base fine-tuned via HybridSFT and HybridRL [README.md:52]() |
| `HybridAgent-14B-Agentic` | Model | [`togethercomputer/HybridAgent-14B-Agentic`](https://huggingface.co/togethercomputer/HybridAgent-14B-Agentic) [README.md:53]() | Qwen3-14B-Base fine-tuned for agentic reasoning [README.md:53]() |
| `HybridAgent-HybridSFT-v2` | Dataset | [`togethercomputer/HybridAgent-HybridSFT-v2`](https://huggingface.co/datasets/togethercomputer/HybridAgent-HybridSFT-v2) [README.md:54]() | Upgraded SFT training trajectories (`train.jsonl`) [README.md:54]() |
| `HybridAgent-HybridRL` | Dataset | [`togethercomputer/HybridAgent-HybridRL`](https://huggingface.co/datasets/togethercomputer/HybridAgent-HybridRL) [README.md:55]() | Deep reasoning (`math.parquet`) and search (`search.parquet`) RL tasks [README.md:55]() |

Sources: [README.md:46-57]()

---

## 4. Quickstart Execution Flow

Once dependencies and environment variables are active, verify the installation using the quickstart scripts for batch inference, interpretable latent inspection, or supervised fine-tuning.

### Quickstart Execution Pipeline

```mermaid
graph TD
    sub7["User Command"]
    sub7 --> nodeBatch["python_-m_hybrid_inference.run_batch"]
    sub7 --> nodeInspect["python_-m_interpretable_latent_mode"]
    sub7 --> nodeSft["bash_scripts/run_hybrid_sft.sh"]

    sub8["Execution Modules"]
    nodeBatch --> nodeInferenceEngine["hybrid_inference/run_batch.py"]
    nodeInspect --> nodeInterpEngine["interpretable_latent_mode/__main__.py"]
    nodeSft --> nodeSftTrainer["hybrid_sft/train.py"]

    sub9["Outputs"]
    nodeInferenceEngine --> nodeOutJsonl["outputs/results.jsonl"]
    nodeInterpEngine --> nodeOutHtml["report.html"]
    nodeSftTrainer --> nodeCheckpoints["outputs/hybrid_sft"]
```
Sources: [README.md:59-112]()

### Verification Commands

* **Batch Hybrid Inference:** Run batch generation over structured JSONL question sets [README.md:61-68]():
  ```bash
  python -m hybrid_inference.run_batch --model togethercomputer/HybridAgent-8B-Agentic \
      --input examples/questions.jsonl --output outputs/results.jsonl --num_samples 4
  ```
* **Interpretable Latent Mode:** Inspect latent thinking blocks rendered as readable pseudo-text [README.md:72-77]():
  ```bash
  python -m interpretable_latent_mode --model togethercomputer/HybridAgent-14B-Agentic \
      --question "How many trailing zeros does 100! have?" --output report.html
  ```
* **HybridSFT Training Launcher:** Launch supervised fine-tuning stages [README.md:106-111]():
  ```bash
  MODEL=Qwen/Qwen3-8B-Base DATA=togethercomputer/HybridAgent-HybridSFT-v2 OUT=outputs/hybrid_sft \
      bash scripts/run_hybrid_sft.sh all
  ```

Sources: [README.md:59-112]()

---

# Page: Concepts: Latent Mode, Text Mode and Working Memory

# Concepts: Latent Mode, Text Mode and Working Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/working_memory.png](assets/working_memory.png)
- [hybrid_agent/constants.py](hybrid_agent/constants.py)
- [hybrid_agent/prompts.py](hybrid_agent/prompts.py)

</details>



This section provides a detailed conceptual and technical explanation of the hybrid generation mechanism in **HybridAgent**, focusing on the interplay between latent mode and text mode, anchor tokens, pseudo-text readout via `HybridLink`, and the maintenance of working memory across multi-turn interactions.

---

## 1. Hybrid Generation and Dual-Mode Architecture

**HybridAgent** dynamically switches between two operational modes during a single generation sequence:
- **Text Mode**: The standard autoregressive language modeling mode where tokens correspond directly to natural language words, code, or tool invocation tags (e.g., ``: Delimit the agent's reasoning block for each round [hybrid_agent/prompts.py:11-11]()
- `<latent>` and `</latent>`: Contain internal routine planning and latent thoughts [hybrid_agent/prompts.py:12-12]()
- `<search>` and `<python>`: Invoke external tools (`TOOL_TAGS = ("search", "python")`) [hybrid_agent/constants.py:20-20](), [hybrid_agent/prompts.py:13-14]()
- `<result>` and `</result>`: Injected by the system to provide tool outputs [hybrid_agent/prompts.py:15-15]()
- `<answer>` and `</answer>`: Enclose the final response with a LaTeX `\boxed{}` answer [hybrid_agent/prompts.py:16-16]()

```mermaid
graph TD
    sub9["Natural Language Space"]
    sub10["Code Entity Space"]
    
    UserQuery["UserQuestion"] -->|"SystemPrompt"| WorkingMemory["WorkingMemoryBuffer: README.md:20"]
    WorkingMemory -->|"ThinkBlock"| ThinkOpen["THINK_OPEN: hybrid_agent/constants.py:12"]
    ThinkOpen -->|"LatentSpan"| LatentBlock["ENTRY_ANCHOR: hybrid_agent/constants.py:8"]
    LatentBlock -->|"ToolCall"| ToolExecution["TOOL_TAGS: hybrid_agent/constants.py:20"]
    ToolExecution -->|"SystemResult"| ResultBlock["RESULT_OPEN: hybrid_agent/constants.py:14"]
    ResultBlock -->|"FinalAnswer"| AnswerBlock["ANSWER_OPEN: hybrid_agent/constants.py:16"]

    style WorkingMemory fill:none,stroke:#000,stroke-width:1px
    style ToolExecution fill:none,stroke:#000,stroke-width:1px
```

*Sources: [README.md:20-23](), [hybrid_agent/constants.py:12-22](), [hybrid_agent/prompts.py:8-25]()*

---

# Page: hybrid_agent Core Package

# hybrid_agent Core Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_agent/README.md](hybrid_agent/README.md)
- [hybrid_agent/__init__.py](hybrid_agent/__init__.py)

</details>



The `hybrid_agent` core package provides the shared foundational components for HybridAgent, encompassing the model backbone, the `HybridLink` adapter, the hybrid generation engine, sampling utilities, latent-space readout mechanisms, and the tooling subsystem.

For details on each subsystem, see the respective child pages:
- Model and HybridLink: [Model and HybridLink](#2.1)
- Hybrid Generation Engine: [Hybrid Generation Engine](#2.2)
- Tooling Subsystem: [Tooling Subsystem](#2.3)
- System Prompt and Trajectory Format: [System Prompt and Trajectory Format](#2.4)

## Architecture and Shared Core Overview

The core package unifies discrete text-mode reasoning, execution tools, and continuous latent-space thinking via `HybridAgentModel` and `HybridGenerationEngine`. 

```mermaid
graph TD
    A["hybrid_agent/__init__.py"] --> B["hybrid_agent/model.py: HybridAgentModel"]
    A --> C["hybrid_agent/hybridlink.py: HybridLink"]
    A --> D["hybrid_agent/engine.py: HybridGenerationEngine"]
    A --> E["hybrid_agent/sampling.py"]
    A --> F["hybrid_agent/readout.py"]
    A --> G["hybrid_agent/tools/"]
    
    B -->|Backbone + Adapter| C
    D -->|Manages Rollouts| B
    D -->|Fan-out & KV Cache| E
    D -->|Interprets Latent Spans| F
    D -->|Concurrent Execution| G
```
Sources: [hybrid_agent/__init__.py:1-22](), [hybrid_agent/README.md:5-13]()

## 2.1 Model and HybridLink

The model subsystem bridges standard causal language model backbones with continuous latent trajectory spaces. `HybridLink` provides a residual adapter mapping last-layer hidden states to the input-embedding space [hybrid_agent/README.md:7](). `HybridAgentModel` wraps the base backbone and manages anchor-token registrations, checkpoint serialization, and initialization via `load_hybrid_agent` [hybrid_agent/README.md:8]().

For deep technical details, see [Model and HybridLink](#2.1).

Sources: [hybrid_agent/README.md:7-8](), [hybrid_agent/__init__.py:9-10]()

## 2.2 Hybrid Generation Engine

The `HybridGenerationEngine` executes lockstep multi-row generation over a shared working memory [hybrid_agent/README.md:9,19-23](). Prompts are prefilled once, and their KV caches are fanned out across batch rows [hybrid_agent/README.md:19-20](). Rows dynamically switch between text generation mode and latent mode—where `HybridLink` outputs are fed back iteratively until an exit anchor closes the span—and pause for concurrent tool executions [hybrid_agent/README.md:21-23]().

```mermaid
graph LR
    P["Prompt Prefill"] --> K["KV Cache Fan-out"]
    K --> R1["Row 1: Text / Latent / Tool"]
    K --> R2["Row 2: Text / Latent / Tool"]
    R1 --> S["Synchronized Working Memory"]
    R2 --> S
```
Sources: [hybrid_agent/README.md:19-23]()

For deep technical details, sampling parameters, and answer extraction, see [Hybrid Generation Engine](#2.2).

Sources: [hybrid_agent/README.md:9,15-43](), [hybrid_agent/__init__.py:8]()

### 2.2.1 Sampling and KV-Cache Fan-out
Sampling handles lockstep forward passes across rows under mode-dependent token masks, maintaining temperatures, top-p, top-k, and repetition penalties [hybrid_agent/README.md:10](). 

Sources: [hybrid_agent/README.md:10]()

### 2.2.2 Latent Readout and Answer Extraction
Latent representations are mapped back into pseudo-text via nearest-token readout mechanisms for interpretability, while answer parsers isolate final solutions from target blocks [hybrid_agent/README.md:11]().

Sources: [hybrid_agent/README.md:11]()

## 2.3 Tooling Subsystem

The tooling infrastructure provides execution environments for agentic workflows [hybrid_agent/README.md:13](). It includes a sandboxed Python interpreter subprocess and a Tavily-backed web search tool, coordinated via a unified `ToolExecutor` [hybrid_agent/README.md:46-49]().

| Tool Module | Description | Configuration / Caching |
|---|---|---|
| Python Interpreter | `<python>` execution sandbox | Timeouts, address-space limits, output caps [hybrid_agent/README.md:46]() |
| Tavily Search | `<search>` web lookup | Requires `TAVILY_API_KEY`, disk caching via `HYBRID_SEARCH_CACHE_DIR` [hybrid_agent/README.md:47]() |

For deep technical details, see [Tooling Subsystem](#2.3).

Sources: [hybrid_agent/README.md:13,44-49](), [hybrid_agent/__init__.py:13]()

## 2.4 System Prompt and Trajectory Format

HybridAgent trajectories are structured using specific XML-like tags (`<think>`, `<latent>`, `<python>`, `<search>`, `<result>`, `<answer>`) defined in the system prompt [hybrid_agent/README.md:12](). These tags govern model switching behavior between text reasoning, latent-space contemplation, and external tool interactions.

For deep technical details, see [System Prompt and Trajectory Format](#2.4).

Sources: [hybrid_agent/README.md:12](), [hybrid_agent/__init__.py:11]()

---

# Page: Model and HybridLink

# Model and HybridLink

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_agent/constants.py](hybrid_agent/constants.py)
- [hybrid_agent/hybridlink.py](hybrid_agent/hybridlink.py)
- [hybrid_agent/model.py](hybrid_agent/model.py)

</details>



## Purpose and Scope

This page documents the core architecture of the `HybridAgent` model backbone and the `HybridLink` adapter layer. It covers the mathematical formulation and implementation of `HybridLink` [hybrid_agent/hybridlink.py:17-28](), the composition of `HybridAgentModel` [hybrid_agent/model.py:43-90](), special anchor token registration for latent mode transitions [hybrid_agent/constants.py:1-10](), [hybrid_agent/model.py:34-40](), and checkpoint serialization/deserialization utilities including `load_hybrid_agent` [hybrid_agent/model.py:111-135]().

---

## 1. HybridLink Adapter Architecture

The `HybridLink` module is a lightweight residual adapter that maps the last-layer hidden state of a causal language model back into the input embedding space. This allows the agent to continue generating in latent mode without decoding explicit tokens. 

The transformation is defined as:
$$R(h) = \text{post\_ln}\left(h + W_2 \, \sigma\left(W_1 \, \text{pre\_ln}(h)\right)\right)$$

where $\sigma$ is the GELU activation function, $W_1$ and $W_2$ are linear projection layers matching the backbone's hidden dimension, and LayerNorm (`pre_ln`, `post_ln`) stabilizes training and generation across latent steps [hybrid_agent/hybridlink.py:1-28]().

### Code Structure

* `HybridLink.__init__`: Initializes `pre_ln`, `proj1` ($W_1$), `act` (GELU), `proj2` ($W_2$), and `post_ln` using the backbone's hidden size [hybrid_agent/hybridlink.py:17-25]().
* `HybridLink.forward`: Computes the adapter residual mapping given a hidden state tensor `h` [hybrid_agent/hybridlink.py:26-28]().
* `HYBRIDLINK_CONFIG`: Configuration dictionary containing `{"adapter_type": "ln_res_adapter"}` stored alongside adapter weights [hybrid_agent/hybridlink.py:13-15]().

```mermaid
graph TD
    sub5["Natural Language Space: Hidden States"]
    sub6["Code Entity Space: HybridLink Module"]
    
    H["h (Hidden State Tensor)"] --> PreLN["pre_ln (LayerNorm)"]
    PreLN --> Proj1["proj1 (Linear W1)"]
    Proj1 --> Act["act (GELU)"]
    Act --> Proj2["proj2 (Linear W2)"]
    Proj2 --> Add["Addition (h + out)"]
    H --> Add
    Add --> PostLN["post_ln (LayerNorm)"]
    PostLN --> Out["Output Hidden State R(h)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `hybrid_agent/hybridlink.py:1-29`

---

## 2. HybridAgentModel Backbone Integration

`HybridAgentModel` encapsulates an underlying causal language model (`backbone`) and a `HybridLink` instance (`hybridlink`) [hybrid_agent/model.py:43-50]().

### Key Methods

* `HybridAgentModel.__init__`: Instantiates or accepts a backbone and `HybridLink`, aligning the adapter's dtype with the backbone parameters [hybrid_agent/model.py:43-50]().
* `HybridAgentModel.run_hybridlink`: Executes the adapter on input hidden states with automatic dtype casting to match internal parameter dtypes [hybrid_agent/model.py:80-89]().
* `HybridAgentModel.resize_to_tokenizer`: Resizes the backbone's embedding table when new special tokens are added [hybrid_agent/model.py:91-95]().
* `HybridAgentModel.save_pretrained`: Serializes the backbone in Hugging Face format, saves the tokenizer, and writes `adapter.pt` and `adapter_config.json` [hybrid_agent/model.py:96-108]().

```mermaid
graph TD
    sub1["Natural Language Space: Model Wrapper"]
    sub2["Code Entity Space: HybridAgentModel"]

    Input["Input Hidden States"] --> RunLink["HybridAgentModel.run_hybridlink"]
    RunLink --> Cast["Dtype Alignment"]
    Cast --> LinkFwd["HybridLink.forward"]
    LinkFwd --> Output["Latent Step Embeddings"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `hybrid_agent/model.py:43-110`

---

## 3. Anchor Tokens and Tokenizer Configuration

Latent mode generation is bounded by special entry and exit anchor tokens defined in `hybrid_agent/constants.py`:
* `ENTRY_ANCHOR`: `"<latent>"` [hybrid_agent/constants.py:8]()
* `EXIT_ANCHOR`: `"</latent>"` [hybrid_agent/constants.py:9]()

The `add_anchor_tokens` function inspects a tokenizer, registers missing anchor tokens under `additional_special_tokens`, and returns the count of newly added tokens [hybrid_agent/model.py:34-40](). Additionally, `special_token_id` validates that specific anchor or control tokens are recognized by the tokenizer, raising an explicit `ValueError` if absent [hybrid_agent/constants.py:24-33]().

Sources: `hybrid_agent/constants.py:1-34`, `hybrid_agent/model.py:34-40`

---

## 4. Checkpoint Serialization and Model Loading

Loading and saving hybrid agent checkpoints requires coordinating the base causal LM weights, tokenizer configurations, and adapter weights (`adapter.pt`) [hybrid_agent/model.py:20-22]().

### Checkpoint Functions

* `resolve_model_dir`: Resolves a local directory path or downloads snapshot artifacts from the Hugging Face Hub using `snapshot_download` [hybrid_agent/model.py:24-32]().
* `HybridAgentModel.from_pretrained`: Loads the causal language model via `AutoModelForCausalLM.from_pretrained`, validates adapter configs, and loads `adapter.pt` into `HybridLink` [hybrid_agent/model.py:51-78]().
* `load_hybrid_agent`: High-level loader that initializes the tokenizer, registers anchor tokens, sets left-padding, instantiates `HybridAgentModel`, resizes token embeddings, applies device placement, and sets evaluation mode [hybrid_agent/model.py:111-135]().

```mermaid
graph TD
    sub3["Natural Language Space: Checkpoint Loader"]
    sub4["Code Entity Space: load_hybrid_agent Pipeline"]

    Path["path_or_repo"] --> Resolve["resolve_model_dir"]
    Resolve --> LoadTok["AutoTokenizer.from_pretrained"]
    LoadTok --> AddAnchor["add_anchor_tokens"]
    AddAnchor --> LoadModel["HybridAgentModel.from_pretrained"]
    LoadModel --> LoadWeights["adapter.pt + adapter_config.json"]
    LoadWeights --> Resize["resize_to_tokenizer"]
    Resize --> Device["model.to(device) & eval()"]
    Device --> Ready["Ready Model & Tokenizer"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `hybrid_agent/model.py:24-32`, `hybrid_agent/model.py:51-78`, `hybrid_agent/model.py:111-135`

---

# Page: Hybrid Generation Engine

# Hybrid Generation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_agent/README.md](hybrid_agent/README.md)
- [hybrid_agent/engine.py](hybrid_agent/engine.py)

</details>



The Hybrid Generation Engine coordinates multi-turn generation that dynamically switches between standard text-mode token sampling and latent-mode continuous propagation via `HybridLink`. It runs multiple trajectories ($B$ rollouts) in lockstep over a shared KV cache (the agent's working memory), coordinates concurrent tool execution at completion boundaries, and enforces response budgets and tool caps.

For deep technical details on specific subsystems, see the child pages:
- [Sampling and KV-Cache Fan-out](#2.2.1) — KV-cache fan-out, lockstep forward passes, mode-dependent token masks, temperature/top_p/top_k/repetition penalty.
- [Latent Readout and Answer Extraction](#2.2.2) — Nearest-token readout of latent inputs, exit-anchor detection, answer parsing from `\boxed{}`.

---

## 1. High-Level Architecture and Flow

The generation engine manages state across a batch of $B$ rollouts. The prompt is prefilled once, and its KV cache is fanned out to all batch rows. Each row independently transitions between text generation (`DECODE`), latent propagation (`LATENT`), observation injection (`FEED`), and termination (`DONE`).

```mermaid
graph TD
    sub5["Code Entity Space"]
    direction TB
    Engine["HybridGenerationEngine (hybrid_agent/engine.py)"] --> State["RowState (hybrid_agent/engine.py)"]
    State --> ModeDECODE["DECODE Mode"]
    ModeDECODE -->|Emits ENTRY_ANCHOR '<latent>'| ModeLATENT["LATENT Mode"]
    ModeLATENT -->|Exit Anchor / Max Latent Steps| ModeFEED["FEED Mode (Tools)"]
    ModeFEED -->|Observations Appended| ModeDECODE
    Engine --> Sampling["sampling.py (forward_step, sample_rows)"]
    Engine --> Readout["readout.py (LatentSpanReadout)"]
    Engine --> Tools["tools/ (ToolExecutor)"]

    sub4["Natural Language Space"]
    direction TB
    NLPrompt["Prompt Prefill"] --> NLWorkMem["Working Memory (KV Cache Ledger)"]
    NLWorkMem --> NLText["Text Generation & Think Tags"]
    NLText --> NLLatent["Latent Steps (HybridLink)"]
    NLLatent --> NLTool["Tool Execution & Observation"]
    NLTool --> NLText
```
*Sources: `hybrid_agent/README.md:19-24`, `hybrid_agent/engine.py:30-61`, `hybrid_agent/engine.py:67-128`*

---

## 2. Core Engine Components and State Management

The engine is encapsulated by `HybridGenerationEngine`, which initializes parameters, token IDs, block masks, and the lockstep batch rows (`hybrid_agent/engine.py:67-167`).

Each row in the batch is tracked by a `RowState` dataclass instance (`hybrid_agent/engine.py:33-61`), which monitors:
- **Generation Mode**: `DECODE`, `LATENT`, `FEED`, `IDLE`, or `DONE` (`hybrid_agent/engine.py:30`).
- **Working Memory Ledger**: `kv_ledger`, mapping every cache slot to a token ID or `None` for latent inputs (`hybrid_agent/engine.py:42`).
- **Counters & Budgets**: `generation_steps`, `latent_steps`, `turn_count`, `python_calls`, `search_calls`, and `tool_requests` (`hybrid_agent/engine.py:43-51`).
- **Termination Control**: `end_reason`, recording whether a row stopped due to EOS, budget exhaustion, tool caps, or max turns (`hybrid_agent/engine.py:59`).

| Parameter / Field | Code Symbol | Description |
|---|---|---|
| Engine Class | `HybridGenerationEngine` | Manages batch prompt prefill, lockstep stepping, and tool barriers (`hybrid_agent/engine.py:67`) |
| Row State | `RowState` | Tracks per-trajectory mode, ledger, and step metrics (`hybrid_agent/engine.py:33`) |
| Modes | `DECODE`, `LATENT`, `FEED`, `DONE` | State machine phases for each row (`hybrid_agent/engine.py:30`) |
| Tool Executor | `ToolExecutor` | Executes Python code or Tavily searches concurrently (`hybrid_agent/engine.py:28`) |

*Sources: `hybrid_agent/README.md:19-43`, `hybrid_agent/engine.py:30-167`*

---

## 3. Mode Switching and Execution Lifecycle

During each generation step, rows advance synchronously:
1. **Text Mode (`DECODE`)**: The model samples standard text tokens. If the model emits the entry anchor (`<latent>`), the row transitions to latent mode.
2. **Latent Mode (`LATENT`)**: The output of the `HybridLink` adapter is fed directly back into the backbone embedding space without sampling discrete tokens. This continues until an exit anchor is detected or `max_latent_steps` is reached.
3. **Tool Execution (`FEED`)**: When a row encounters a tool stop tag (e.g., `</python>` or `</search>`), it pauses. Once all active rows reach a tool or termination barrier, the `ToolExecutor` runs pending tool calls concurrently across threads (`hybrid_agent/README.md:19-23`, `hybrid_agent/engine.py:10-11`).
4. **Resumption**: Tool observations are formatted as text, tokenized, and appended to the row's KV ledger, resuming text generation.

```mermaid
graph LR
    subgraph "Code-Level State Machine"
    S1["DECODE"] -->|Emits ENTRY_ANCHOR| S2["LATENT"]
    S2 -->|Exit Anchor Readout| S3["DECODE"]
    S1 -->|Tool Stop Tag| S4["FEED"]
    S4 -->|Tool Observation Appended| S1
    S1 -->|EOS / Budget Exceeded| S5["DONE"]
    end
```
*Sources: `hybrid_agent/README.md:19-24`, `hybrid_agent/engine.py:30-59`*

---

## 4. Budgets, Caps, and End Reasons

`HybridGenerationEngine` enforces strict stopping conditions to control compute and agent behavior:
- **Response Token Budget**: `max_response_tokens` limits total text tokens plus latent steps (and optionally tool tokens if `count_tool_tokens=True`) (`hybrid_agent/engine.py:108-111`).
- **Tool Caps**: `max_tool_calls`, `max_search_calls`, and `max_python_calls` bound specific resource usages. Setting `terminate_on_tool_cap=True` immediately terminates rows exceeding limits (`hybrid_agent/engine.py:83-86`).
- **Turn Limits**: `max_turns` restricts multi-turn reasoning loops (`hybrid_agent/engine.py:87`).
- **End Reasons**: Recorded in `row.end_reason`, with standard values including `"eos"`, `"budget"`, `"tool_cap"`, and `"max_turns"` (`hybrid_agent/engine.py:59`).

*Sources: `hybrid_agent/README.md:40-42`, `hybrid_agent/engine.py:108-126`*

---

## 5. Row Results and Output Formatting

After generation completes, `engine.row_result(row)` compiles statistics and decoded text for each trajectory. 

```python
for row in engine.rows:
    result = engine.row_result(row)
    print(result["output_rendered"], result["latent_steps"], result["end_reason"])
```
*(Source: `hybrid_agent/README.md:35-37`)*

The returned dictionary includes:
- Decoded full output string (with optional latent span pseudo-text integration).
- Turn counts, tool call breakdowns, and generation step metrics.
- Latent span statistics (number of spans opened, anchor exits vs. forced exits).
- Final `end_reason`.

*Sources: `hybrid_agent/README.md:42`, `hybrid_agent/engine.py:33-61`*

---

# Page: Sampling and KV-Cache Fan-out

# Sampling and KV-Cache Fan-out

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_agent/sampling.py](hybrid_agent/sampling.py)

</details>



This page details the implementation of batched decoding primitives in `hybrid_agent/sampling.py`, which supports the hybrid generation engine [hybrid_agent/sampling.py:1-4](). The module handles KV-cache replication (fan-out) from a single prefilled context to multiple parallel generation rows, executes lockstep language model forward passes with custom attention masks and positional IDs, applies mode-dependent token masks, and computes filtered sampling probabilities (temperature, top-$k$, top-$p$, and repetition penalty blocks).

---

## 1. KV-Cache Fan-Out Architecture

During hybrid generation, a single prompt is prefilled to produce a batch-1 KV-cache. To explore multiple paths or evaluate parallel hypotheses, the generation engine fans out this cache to a batch size of $B$ rows in place [hybrid_agent/sampling.py:26-37]().

### Cache Layer Introspection and Expansion
The helper functions `_cache_layers` [hybrid_agent/sampling.py:10-15]() and `_layer_tensor_attrs` [hybrid_agent/sampling.py:17-24]() inspect the cache object to locate layer containers and tensor attributes containing a batch dimension. `expand_cache_batch` [hybrid_agent/sampling.py:26-37]() then performs `repeat_interleave` across the batch dimension.

```mermaid
graph TD
    A["Input KV-Cache (Batch 1)"] --> B["_cache_layers(past_kv)"]
    B --> C["_layer_tensor_attrs(layer)"]
    C --> D{"Tensor shape[0] == 1?"}
    D -- "Yes" --> E["tensor.repeat_interleave(batch_size, dim=0).contiguous()"]
    D -- "No / Match" --> F["Skip or Raise ValueError"]
    E --> G["Updated In-Place KV-Cache (Batch B)"]
    F --> G

    sub:Bridge["Natural Language to Code Bridge"]
    H["Conceptual Fan-out"] -.->|Implemented by| E
    I["Cache Layers"] -.->|Introspected by| B
```
*Figure 1: KV-Cache Fan-Out Data Flow and Code Mapping.*

**Sources:** `hybrid_agent/sampling.py:10-37`

---

## 2. Lockstep Forward Passes

Once the KV-cache is expanded, the generation engine runs lockstep forward passes where all $B$ rows advance by a single token simultaneously [hybrid_agent/sampling.py:39-63](). 

The function `forward_step` [hybrid_agent/sampling.py:39-63]() takes embedding inputs of shape `[B, 1, D]`, the shared `past_key_values`, attention masks of shape `[B, L_total]`, position IDs, and cache positions, querying the underlying language model `lm` with `use_cache=True` and `output_hidden_states=True` [hybrid_agent/sampling.py:49-58]().

```mermaid
graph TD
    A["Generation Engine Loop"] -->|inputs_embeds [B, 1, D]| B["forward_step(...)"]
    B --> C["lm(...)"]
    C --> D["outputs.past_key_values"]
    C --> E["outputs.logits[:, -1, :] [B, V]"]
    C --> F["outputs.hidden_states[-1][:, -1, :] [B, D]"]

    sub:Code["Code Entities"]
    B -.->|"Calls"| C
    E -.->|"Next Logits"| G["token_log_probs(...)"]
```
*Figure 2: Lockstep Forward Pass Execution.*

**Sources:** `hybrid_agent/sampling.py:39-63`

---

## 3. Mode-Dependent Token Masks & Log-Probability Computation

After logits are extracted, `token_log_probs` [hybrid_agent/sampling.py:66-97]() computes filtered log-probabilities across the vocabulary space for each row, incorporating blocked tokens, temperature scaling, top-$k$ filtering, and top-$p$ (nucleus) sampling [hybrid_agent/sampling.py:73-74]().

### Transformation Pipeline Table

| Step | Operation | Code Implementation |
| :--- | :--- | :--- |
| **1. Masking** | Fill blocked tokens (e.g., disallowed modes or punctuation) with $-\infty$. | `x = logits.float().masked_fill(blocked_rows, float("-inf"))` [hybrid_agent/sampling.py:75]() |
| **2. Temperature** | Scale logits by $T$, or take argmax if $T = 0$. | `scaled = x / max(temperature, 1e-5)` [hybrid_agent/sampling.py:82]() |
| **3. Top-$k$** | Zero out tokens outside the top $k$ highest scores. | `kth = torch.topk(scaled, top_k, dim=-1).values[..., -1, None]` [hybrid_agent/sampling.py:84]() |
| **4. Softmax** | Convert filtered logits to probabilities. | `probs = torch.softmax(scaled, dim=-1)` [hybrid_agent/sampling.py:86]() |
| **5. Top-$p$ (Nucleus)**| Retain cumulative probability mass up to threshold $p$. | `keep = (cumulative - sorted_probs) <= top_p` [hybrid_agent/sampling.py:91]() |
| **6. Renormalization** | Normalize remaining probabilities and return log-probabilities. | `torch.log(probs.clamp_min(1e-45))` [hybrid_agent/sampling.py:97]() |

**Sources:** `hybrid_agent/sampling.py:66-98`

---

## 4. Row Sampling

The function `sample_rows` [hybrid_agent/sampling.py:100-110]() draws discrete token IDs for specified active rows using multinomial sampling over exponentiated log-probabilities [hybrid_agent/sampling.py:108-109](), consuming the provided PyTorch random number generator in ascending row order [hybrid_agent/sampling.py:107]().

```mermaid
graph TD
    A["log_probs [B, V]"] --> B["sample_rows(...)"]
    B --> C["Sort active rows ascending"]
    C --> D["Extract row log_probs and exponentiate"]
    D --> E["torch.multinomial(probs, 1, generator=rng)"]
    E --> F["Return dict[int, int] mapping row -> token_id"]
```
*Figure 3: Row Sampling Flow.*

**Sources:** `hybrid_agent/sampling.py:100-111`

---

# Page: Latent Readout and Answer Extraction

# Latent Readout and Answer Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_agent/answer.py](hybrid_agent/answer.py)
- [hybrid_agent/readout.py](hybrid_agent/readout.py)

</details>



## Purpose and Scope

This page covers the technical implementation of interpretable latent mode readout and final answer parsing within the `HybridAgent` codebase. Specifically, it details how continuous latent vectors generated by the `HybridLink` model are mapped back into readable pseudo-text using nearest-token cosine similarity, how latent spans manage exit conditions, and how final answers are parsed and unboxed from `<answer>` blocks using `\boxed{}` latex notation.

---

## 1. Nearest-Token Latent Readout

To inspect hidden thoughts generated in latent space without decoding them via the standard language model head, `HybridAgent` maps each latent step's output vector to its nearest vocabulary token embedding using cosine similarity [hybrid_agent/readout.py:1-4]().

### Embedding Table Normalization and Caching
The unit-norm float32 embedding table is cached per weight pointer to accelerate repeated similarity lookups via `normalized_embeddings` [hybrid_agent/readout.py:15-23]():
* Computes unit-norm representations using `F.normalize()` on detached float representations.
* Caches results based on tensor data pointers, shape, and device.

### Readout Functions
* `nearest_token_ids(latent_inputs, bank)`: Computes matrix multiplication between normalized latent vectors and the normalized embedding bank (`bank.T`), returning the argument maximum along the vocabulary dimension [hybrid_agent/readout.py:26-29]().
* `latent_readout(latent_inputs, embed_weight, tokenizer, top_k)`: Returns the top-$k$ tokens, token IDs, and cosine similarity scores for each latent step [hybrid_agent/readout.py:32-45]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    A["latent_inputs Tensor [n, D]"] --> B["normalized_embeddings(embed_weight)"]
    B --> C["nearest_token_ids() / latent_readout()"]
    C --> D["Cosine Similarity Matrix (z @ bank.T)"]
    D --> E["Top-K Argmax Indices"]
    E --> F["Tokenizer Decode -> Pseudo-Text"]
    
    sub6["Natural Language Space"]
    F --> G["Latent Span Inspection Output"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub6 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [hybrid_agent/readout.py:1-45]()*

---

## 2. Latent Span Readout and Exit-Anchor Management

Latent spans are structured data containers holding the sequence of latent steps, their termination condition (`"anchor"` or `"max_steps"`), and their synthesized pseudo-text [hybrid_agent/readout.py:48-61]().

### Data Structures
* `LatentSpanReadout`: Dataclass storing `steps`, `exit` condition, `token_ids`, and `pseudo_text` [hybrid_agent/readout.py:48-57]().
* `pseudo_text(token_ids, tokenizer)`: Concatenates decoded token strings into a contiguous pseudo-text string [hybrid_agent/readout.py:60-61]().
* `render_with_readout(output, spans)`: Inserts generated pseudo-text back into placeholder `<latent></latent>` XML markers in rendered trajectories [hybrid_agent/readout.py:64-73]().

```mermaid
graph TD
    sub7["Code Entity Space"]
    H["LatentSpanReadout Class"] --> I["pseudo_text() function"]
    I --> J["render_with_readout() function"]
    J --> K["Marker Replacement '<latent></latent>'"]

    sub8["Natural Language Space"]
    K --> L["Final Rendered Trajectory with Readable Latent Steps"]

    style sub7 fill:none,stroke:#000,stroke-width:2px
    style sub8 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [hybrid_agent/readout.py:48-73]()*

---

## 3. Answer Extraction and Post-Processing

The final outputs of hybrid agent trajectories require robust parsing to extract mathematical or factual answers from LaTeX formatting [hybrid_agent/answer.py:1-3]().

### LaTeX Box Parsing (`last_boxed_only_string`)
The function `last_boxed_only_string(string)` scans backwards for `\boxed` or `\fbox` commands and tracks brace matching to extract the exact enclosing substring [hybrid_agent/answer.py:11-31]():
* Finds the rightmost occurrence index of `\boxed` or `\fbox` [hybrid_agent/answer.py:12-16]().
* Iterates forward, tracking nested opening `{` and closing `}` braces to locate the matching terminal brace index [hybrid_agent/answer.py:17-28]().

### Unboxing and Extraction Pipeline
* `_unbox(boxed)`: Strips outer `\boxed{...}` and inner `\text{...}` wrappers from the string [hybrid_agent/answer.py:34-39]().
* `extract_answer(full_text)`: Isolates the final `<answer>` block using `ANSWER_OPEN` and `ANSWER_CLOSE` constants, applies `last_boxed_only_string`, and unboxes the result [hybrid_agent/answer.py:42-54]().
* `strip_latent_spans(text)`: Removes `<latent>...</latent>` and `<result>...</result>` blocks to leave only clean visible natural language text [hybrid_agent/answer.py:57-64]().

```mermaid
graph TD
    sub9["Code Entity Space"]
    M["extract_full_text"] --> N["extract_answer()"]
    N --> O["ANSWER_OPEN / ANSWER_CLOSE Check"]
    O --> P["last_boxed_only_string()"]
    P --> Q["_unbox()"]

    sub10["Natural Language Space"]
    Q --> R["Extracted Final Answer Value"]

    style sub9 fill:none,stroke:#000,stroke-width:2px
    style sub10 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [hybrid_agent/answer.py:1-64]()*

---

# Page: Tooling Subsystem

# Tooling Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_agent/tools/__init__.py](hybrid_agent/tools/__init__.py)
- [hybrid_agent/tools/base.py](hybrid_agent/tools/base.py)
- [hybrid_agent/tools/executor.py](hybrid_agent/tools/executor.py)
- [hybrid_agent/tools/python_tool.py](hybrid_agent/tools/python_tool.py)
- [hybrid_agent/tools/search_cache.py](hybrid_agent/tools/search_cache.py)
- [hybrid_agent/tools/search_tool.py](hybrid_agent/tools/search_tool.py)

</details>



## Purpose and Scope

The tooling subsystem of `HybridAgent` provides external execution capabilities—specifically a Python interpreter sandbox and a live web search engine—triggered by specialized text tags (such as `<python>...</python>` and `<search>...</search>`) embedded within the agent's generation stream [hybrid_agent/tools/__init__.py:1-3](). The subsystem parses tool calls from generated text, routes them through a tool registry, enforces strict resource limits and error recovery mechanisms, and caches search responses to ensure reproducibility and efficiency.

Sources: `hybrid_agent/tools/__init__.py:1-3`

---

## 1. Tool Base Interface and Registry

The tooling infrastructure centers around the `BaseTool` abstract base class and the `ToolExecutor` class, which manages tool registration, tag identification, argument extraction, and safe execution.

### `BaseTool` Interface
Every tool must inherit from `BaseTool` and implement three core members:
* `name`: A string identifier for the tool (e.g., `"python_interpreter"`, `"tavily_search"`) [hybrid_agent/tools/base.py:9-12]().
* `trigger_tag`: The XML-style tag used in model outputs (`<tag>content</tag>`) [hybrid_agent/tools/base.py:14-18]().
* `execute(content, **kwargs)`: Executes the tool logic given the extracted string content and returns an observation string [hybrid_agent/tools/base.py:20-22]().

### `ToolExecutor` Registry
`ToolExecutor` maintains a dictionary mapping trigger tags to `BaseTool` instances [hybrid_agent/tools/executor.py:20-27](). It exposes methods to register tools, retrieve them, identify active tool calls in text streams via `identify_tool`, and extract content between closing tags via `extract_content` [hybrid_agent/tools/executor.py:26-60]().

### Diagram: Tool Resolution and Execution Flow
```mermaid
graph TD
    A["Model Output Text"] --> B["ToolExecutor.identify_tool"]
    B -->|"{tag}"| C["ToolExecutor.get_tool"]
    A --> D["ToolExecutor.extract_content"]
    C --> E["BaseTool.execute"]
    D --> E
    E --> F["Observation String in <result>"]

    subclass["Code Entities"]
    subclass --> G["hybrid_agent/tools/executor.py:ToolExecutor"]
    subclass --> H["hybrid_agent/tools/base.py:BaseTool"]
```
Sources: `hybrid_agent/tools/base.py:7-22`, `hybrid_agent/tools/executor.py:20-60`

---

## 2. Python Interpreter Sandbox

The Python tool executes arbitrary Python snippets generated by the agent within a secure subprocess framework [hybrid_agent/tools/python_tool.py:1-87]().

### Subprocess Execution and Guardrails
`PythonTool` runs user code via `subprocess.Popen` using the current Python executable [hybrid_agent/tools/python_tool.py:89-176](). Key guardrails include:
* **Memory Limits**: Bounded address-space limits (`resource.RLIMIT_AS`) are enforced using a bootstrap script (`_MEMORY_LIMIT_BOOTSTRAP`) rather than unsafe `preexec_fn` calls in multithreaded callers [hybrid_agent/tools/python_tool.py:23-49](). Default memory limit is set to `16.0` GB (`DEFAULT_MEMORY_LIMIT_GB`) [hybrid_agent/tools/python_tool.py:20]().
* **Timeouts**: Execution is bounded by a configurable timeout (default 120 seconds) [hybrid_agent/tools/python_tool.py:93]().
* **Output Capping**: Standard output and error streams are decoded using incremental UTF-8 decoders with replacement errors and capped at `DEFAULT_MAX_OUTPUT_CHARS` (2,000 characters) to prevent context window pollution [hybrid_agent/tools/python_tool.py:19, 181-196]().

Sources: `hybrid_agent/tools/python_tool.py:1-196`

---

## 3. Tavily Search Tool and Retrying Wrapper

Live web search is implemented via `TavilySearchTool` and wrapped with robustness layers in `RetryingSearchTool` [hybrid_agent/tools/__init__.py:5-7]().

### `TavilySearchTool`
`TavilySearchTool` communicates with the Tavily API using `TavilyClient` [hybrid_agent/tools/search_tool.py:31-35](). 
* It intercepts empty queries and checks an internal cache [hybrid_agent/tools/search_tool.py:50-56]().
* If missing from the internal cache, it queries the on-disk search cache (`search_cache.py`) [hybrid_agent/tools/search_tool.py:58-65]().
* On a cache miss, it invokes `client.search` with retries and exponential delays, formatting results into numbered snippet lines (`Page i: ...`) expected by the agent's training format [hybrid_agent/tools/search_tool.py:67-100]().

### `RetryingSearchTool`
`RetryingSearchTool` decorates any underlying search tool to add request jitter (`time.sleep(random.uniform(0.0, 0.75))`) and multiple backoff retries specifically tailored for batched parallel rollouts [hybrid_agent/tools/executor.py:62-91]().

### Diagram: Search Tool Request Lifecycle
```mermaid
graph TD
    A["Search Query Input"] --> B["TavilySearchTool.execute"]
    B --> C["search_cache.get"]
    C -->|Hit| D["Format Results"]
    C -->|Miss| E["TavilyClient.search"]
    E -->|Success| F["search_cache.put"]
    F --> D
    E -->|Failure| G["Retry with Backoff"]
    G --> E

    subclass["Code Entities"]
    subclass --> H["hybrid_agent/tools/search_tool.py:TavilySearchTool"]
    subclass --> I["hybrid_agent/tools/search_cache.py"]
    subclass --> J["hybrid_agent/tools/executor.py:RetryingSearchTool"]
```
Sources: `hybrid_agent/tools/search_tool.py:15-101`, `hybrid_agent/tools/executor.py:62-91`

---

## 4. On-Disk Search Cache

To avoid redundant external API calls and ensure deterministic rollouts during training and batch inference, `hybrid_agent/tools/search_cache.py` provides an on-disk, content-addressed search cache [hybrid_agent/tools/search_cache.py:1-5]().

### Cache Mechanism
* **Activation**: Enabled via the environment variable `HYBRID_SEARCH_CACHE_DIR` [hybrid_agent/tools/search_cache.py:21-26]().
* **Key Derivation**: Cache keys are SHA-256 hashes combining a schema version, the exact query string, search depth, and maximum results [hybrid_agent/tools/search_cache.py:20-35]().
* **In-Memory LRU Front-End**: An in-memory `OrderedDict` (`_mem`) bounds frequent lookups up to `HYBRID_SEARCH_CACHE_MEM` entries (default 2048) [hybrid_agent/tools/search_cache.py:22, 63-65]().
* **Atomic File Writes**: Responses are written atomically using temporary files (`tempfile.mkstemp`) followed by `os.replace` to prevent partial reads by concurrent workers [hybrid_agent/tools/search_cache.py:102-133](). Any cache read or write error falls back gracefully to the live API [hybrid_agent/tools/search_cache.py:96-99, 130-133]().

Sources: `hybrid_agent/tools/search_cache.py:1-137`

---

## 5. Tool Executor Construction

The helper function `build_tool_executor` instantiates and configures the complete tool set for a `HybridAgent` session [hybrid_agent/tools/executor.py:93-114]().

```python
# Conceptual usage referenced from codebase
executor = build_tool_executor(python_timeout=120, search_max_results=10)
```

It performs the following setup:
1. Instantiates `ToolExecutor` [hybrid_agent/tools/executor.py:101]().
2. Registers a `PythonTool` configured with `sys.executable` and the specified timeout [hybrid_agent/tools/executor.py:102]().
3. Checks for `TAVILY_API_KEY` in the environment; if present, wraps and registers a `TavilySearchTool` inside a `RetryingSearchTool` [hybrid_agent/tools/executor.py:103-111]().
4. Raises a `RuntimeError` if search is required (`require_search=True`) but `TAVILY_API_KEY` is missing [hybrid_agent/tools/executor.py:112-113]().

Sources: `hybrid_agent/tools/executor.py:93-114`

---

# Page: System Prompt and Trajectory Format

# System Prompt and Trajectory Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_agent/constants.py](hybrid_agent/constants.py)
- [hybrid_agent/prompts.py](hybrid_agent/prompts.py)

</details>



## Purpose and Scope

This page details the system prompt, trajectory markup tags, and formatting rules that govern generation in `HybridAgent`. It covers the core system prompt specification, latent mode entry/exit anchors, tool interaction tags, and parsing conventions used across supervised fine-tuning (SFT), reinforcement learning (RL), and inference subsystems.

Sources: `hybrid_agent/prompts.py:1-6` [hybrid_agent/prompts.py:1-6](), `hybrid_agent/constants.py:1-5` [hybrid_agent/constants.py:1-5]()

---

## 1. System Prompt Specification

The global system prompt for HybridAgent is defined by `SYSTEM_PROMPT` in `hybrid_agent/prompts.py` [hybrid_agent/prompts.py:8-25](). It establishes the agent persona as an assistant that solves problems step-by-step using a Wikipedia search tool and a Python interpreter tool.

The prompt imposes strict structural constraints on generated outputs:
1. Every reasoning round starts with `` [hybrid_agent/prompts.py:11]().
2. Closing `</think>` must be immediately followed by exactly one action: a `<search>` call, a `<python>` call, or the final `<answer>` [hybrid_agent/prompts.py:11]().
3. Routine internal reasoning (planning, recalling, restating) is encapsulated within `<latent> ... </latent>` spans, which are strictly restricted to appear inside `` blocks [hybrid_agent/prompts.py:12]().
4. Plain text outside `<latent>` is reserved for decisive steps (key facts, decisions, and conclusions) [hybrid_agent/prompts.py:12]().
5. Tool observations are inserted by the system via `<result> ... </result>` and must never be written manually by the model [hybrid_agent/prompts.py:15]().
6. The final answer must be enclosed in `<answer> ... </answer>` with the exact solution formatted inside a LaTeX `\boxed{}` block [hybrid_agent/prompts.py:16]().

### Diagram: Natural Language Space to Code Entity Space (Prompt & Constants)

```mermaid
graph TD
    subgraph "Natural Language Space"
        SP["SYSTEM_PROMPT Instructions"]
        AT["Anchor & Tag Definitions"]
    end

    subgraph "Code Entity Space"
        PFILE["hybrid_agent/prompts.py"]
        SP_VAR["SYSTEM_PROMPT (lines 8-25)"]
        
        CFILE["hybrid_agent/constants.py"]
        ENT["ENTRY_ANCHOR = '<latent>' (line 8)"]
        EXT["EXIT_ANCHOR = '</latent>' (line 9)"]
        THK["THINK_OPEN / THINK_CLOSE (lines 12-13)"]
        RES["RESULT_OPEN / RESULT_CLOSE (lines 14-15)"]
        ANS["ANSWER_OPEN / ANSWER_CLOSE (lines 16-17)"]
        TT["TOOL_TAGS = ('search', 'python') (line 20)"]
        STI["special_token_id() (lines 24-33)"]
    end

    SP --> PFILE
    PFILE --> SP_VAR
    AT --> CFILE
    CFILE --> ENT
    CFILE --> EXT
    CFILE --> THK
    CFILE --> RES
    CFILE --> ANS
    CFILE --> TT
    CFILE --> STI
```

Sources: `hybrid_agent/prompts.py:8-25` [hybrid_agent/prompts.py:8-25](), `hybrid_agent/constants.py:8-33` [hybrid_agent/constants.py:8-33]()

---

## 2. Trajectory Tags and Constants

The syntactic markers of the hybrid trajectory format are defined in `hybrid_agent/constants.py` [hybrid_agent/constants.py:1-33](). These constants are registered as special tokens or recognized during generation, tokenization, and parsing.

| Constant Name | Value | Role in Trajectory |
| :--- | :--- | :--- |
| `ENTRY_ANCHOR` | `"<latent>"` | Signals entry into latent mode where hidden state transitions occur [hybrid_agent/constants.py:8]() |
| `EXIT_ANCHOR` | `"</latent>"` | Signals exit from latent mode back to text mode [hybrid_agent/constants.py:9]() |
| `THINK_OPEN` / `THINK_CLOSE` | `""` | Delimits a reasoning round [hybrid_agent/constants.py:12-13]() |
| `RESULT_OPEN` / `RESULT_CLOSE` | `"<result>"`, `</result>"` | Delimits system-provided tool execution output [hybrid_agent/constants.py:14-15]() |
| `ANSWER_OPEN` / `ANSWER_CLOSE` | `"<answer>"`, `</answer>"` | Delimits the final response block [hybrid_agent/constants.py:16-17]() |
| `TOOL_TAGS` | `("search", "python")` | Identifies supported tool invocation namespaces [hybrid_agent/constants.py:20]() |
| `TOOL_STOP_TAGS` | `("</search>", "</python>")` | Closing tool tags that terminate the current turn and trigger tool execution [hybrid_agent/constants.py:21-22]() |

The helper function `special_token_id(tokenizer, token)` validates and retrieves the vocabulary identifier for any anchor or special token, raising a `ValueError` if the tokenizer lacks the token [hybrid_agent/constants.py:24-33]().

### Diagram: Trajectory Turn State Machine

```mermaid
graph TD
    Start["Question Input"] --> ThinkOpen[""]
    
    ThinkClose --> ActionChoice{Select Action}
    
    ActionChoice -->|Search| SearchCall["<search> query </search>"]
    ActionChoice -->|Python| PythonCall["<python> code </python>"]
    ActionChoice -->|Answer| AnswerCall["<answer> \\boxed{ans} </answer>"]
    
    SearchCall --> Result["<result> output </result>"]
    PythonCall --> Result
    Result --> ThinkOpen
    
    AnswerCall --> End["End Generation"]
```

Sources: `hybrid_agent/constants.py:1-34` [hybrid_agent/constants.py:1-33]()

---

## 3. Formatting Rules and Constraints

To ensure reliable parsing and execution across inference and training pipelines, the trajectory format enforces strict rules regarding sequencing and placement:

- **Anchor Nesting**: `<latent>` and `</latent>` anchors must appear exclusively within `` blocks [hybrid_agent/prompts.py:12]().
- **Turn Boundaries**: Every round must begin with plain text following `` [hybrid_agent/prompts.py:12]().
- **Tool Execution Interleaving**: Following a tool call (e.g., `<search>query</search>`), the system automatically appends the `<result>...</result>` block [hybrid_agent/prompts.py:15](). The model must never output `<result>` tags directly [hybrid_agent/prompts.py:15]().
- **Error Handling**: If a tool returns an empty result, error, or tool-limit notice, the agent is instructed not to repeat the identical call, but rather to adjust its strategy or finalize its answer [hybrid_agent/prompts.py:15]().

Sources: `hybrid_agent/prompts.py:10-16` [hybrid_agent/prompts.py:10-16]()

---

# Page: Batch Inference

# Batch Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_inference/README.md](hybrid_inference/README.md)
- [hybrid_inference/__init__.py](hybrid_inference/__init__.py)

</details>



The `hybrid_inference` package provides utilities for running HybridAgent over large question sets stored in JSONL format, supporting both single-GPU execution and multi-GPU round-robin sharding with resume capabilities `[hybrid_inference/README.md:1-21]()`.

```mermaid
graph TD
    A["Question Dataset" / "examples/questions.jsonl"] --> B["Batch Runner" / "hybrid_inference.run_batch"]
    B --> C["Multi-GPU Sharder" / "scripts/run_batch_inference.sh"]
    C --> D["Inference Output" / "outputs/results.jsonl"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
Sources: `hybrid_inference/README.md:3-21`

---

## 3.1 run_batch CLI and Options

The `run_batch` module acts as the command-line interface for executing batch inference. It processes input records containing a `question` field (along with any carried-through metadata such as `id`), sharing a single prefill of the working memory for multiple samples of the same question `[hybrid_inference/README.md:3-13]()`. 

The CLI exposes extensive configuration flags governing token generation budgets, tool-call caps, latent-step bounds, sampling parameters, and resume logic. For full details on flags, input record schemas, and sampling options, see [run_batch CLI and Options](#3.1).

Sources: `hybrid_inference/README.md:3-34`

---

## 3.2 Multi-GPU Sharding and Output Records

To scale inference across multiple accelerators, `scripts/run_batch_inference.sh` spawns parallel worker processes that partition the input dataset using a round-robin sharding scheme and subsequently merge the resulting shard outputs [hybrid_inference/README.md:15-19](). 

Each generated record captures comprehensive metadata including the raw trajectory, rendered text with latent pseudo-text readouts, token counts, execution metrics, and termination reasons (`end_reason`).

```mermaid
graph TD
    Sub["Multi-GPU Shell Script" / "scripts/run_batch_inference.sh"] --> W1["GPU 0 Worker" / "hybrid_inference.run_batch"]
    Sub --> W2["GPU N Worker" / "hybrid_inference.run_batch"]
    W1 --> M["Shard Merger"]
    W2 --> M
    M --> Out["Output Results" / "outputs/results.jsonl"]

    style Sub fill:none,stroke:#000,stroke-width:2px
    style W1 fill:none,stroke:#000,stroke-width:2px
    style W2 fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style Out fill:none,stroke:#000,stroke-width:2px
```
Sources: `hybrid_inference/README.md:15-49`, `hybrid_inference/__init__.py:1-2`

For complete details on multi-GPU sharding scripts, output JSONL schema fields, and `end_reason` semantics, see [Multi-GPU Sharding and Output Records](#3.2).

---

# Page: run_batch CLI and Options

# run_batch CLI and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/questions.jsonl](examples/questions.jsonl)
- [hybrid_inference/README.md](hybrid_inference/README.md)
- [hybrid_inference/run_batch.py](hybrid_inference/run_batch.py)

</details>



## Purpose and Scope
This page details the batch inference command-line interface (`hybrid_inference.run_batch`) and its associated configuration options [hybrid_inference/README.md:3](). The module executes `HybridAgent` over JSONL datasets containing questions, orchestrating working-memory prefills, multi-sample generation, tool execution (Python and search), latent-span readouts, and resume-safe result logging [hybrid_inference/run_batch.py:1-8]().

Sources: `[hybrid_inference/README.md:1-5]()`, `[hybrid_inference/run_batch.py:1-8]()`

---

## CLI Flags and Configuration Options

The `parse_args` function processes command-line arguments to control model loading, sampling behavior, generation budgets, tool caps, latent span bounds, and distributed sharding [hybrid_inference/run_batch.py:22-59](). 

### Summary of Configuration Parameters

| Option / Flag | Default | Code Variable | Meaning |
|---|---|---|---|
| `--model` | Required | `args.model` | HybridAgent checkpoint directory or Hugging Face model ID [hybrid_inference/run_batch.py:24]() |
| `--input` | Required | `args.input` | Path to JSONL file containing input questions [hybrid_inference/run_batch.py:25]() |
| `--output` | Required | `args.output` | Path to JSONL output file where generated records are appended [hybrid_inference/run_batch.py:26]() |
| `--num_samples` | `1` | `args.num_samples` | Number of parallel samples generated per question [hybrid_inference/run_batch.py:27]() |
| `--batch_size` | `None` (uses `num_samples`) | `args.batch_size` | Number of samples processed concurrently in the generation engine [hybrid_inference/run_batch.py:28](), `[hybrid_inference/run_batch.py:53-54]()` |
| `--temperature` | `0.6` | `args.temperature` | Sampling temperature for text mode generation [hybrid_inference/README.md:26](), `[hybrid_inference/run_batch.py:29]()` |
| `--top_p` | `0.95` | `args.top_p` | Nucleus sampling probability threshold [hybrid_inference/README.md:26](), `[hybrid_inference/run_batch.py:30]()` |
| `--top_k` | `20` | `args.top_k` | Top-$k$ filtering for text-mode token selection [hybrid_inference/README.md:26](), `[hybrid_inference/run_batch.py:31]()` |
| `--repetition_penalty` | `1.1` | `args.repetition_penalty` | Penalty multiplier applied to previously generated tokens [hybrid_inference/README.md:30](), `[hybrid_inference/run_batch.py:32]()` |
| `--max_response_tokens` | `4096` | `args.max_response_tokens` | Per-sample budget combining text tokens and latent steps [hybrid_inference/README.md:27](), `[hybrid_inference/run_batch.py:33]()` |
| `--count_tool_tokens` | `False` | `args.count_tool_tokens` | Whether tool observation tokens count toward the response budget [hybrid_inference/run_batch.py:34]() |
| `--max_tool_calls` | `5` | `args.max_tool_calls` | Aggregate cap on tool calls per sample [hybrid_inference/README.md:28](), `[hybrid_inference/run_batch.py:35]()` |
| `--max_search_calls` | `5` | `args.max_search_calls` | Cap on web search tool invocations [hybrid_inference/README.md:28](), `[hybrid_inference/run_batch.py:36]()` |
| `--max_python_calls` | `5` | `args.max_python_calls` | Cap on Python interpreter tool invocations [hybrid_inference/README.md:28](), `[hybrid_inference/run_batch.py:37]()` |
| `--continue_on_tool_cap` | `False` | `args.continue_on_tool_cap` | Keep generating after reaching tool caps instead of terminating early [hybrid_inference/README.md:28](), `[hybrid_inference/run_batch.py:38-39]()` |
| `--max_turns` | `30` | `args.max_turns` | Maximum conversation turns allowed per sample [hybrid_inference/run_batch.py:40]() |
| `--min_latent_steps` | `4` | `args.min_latent_steps` | Lower bound of steps per latent span [hybrid_inference/README.md:29](), `[hybrid_inference/run_batch.py:41]()` |
| `--max_latent_steps` | `200` | `args.max_latent_steps` | Upper bound of steps per latent span [hybrid_inference/README.md:29](), `[hybrid_inference/run_batch.py:42]()` |
| `--no_latent_readout` | `False` | `args.no_latent_readout` | Skip pseudo-text readout generation for latent spans [hybrid_inference/run_batch.py:43]() |
| `--search_max_results` | `10` | `args.search_max_results` | Maximum search snippets returned per query [hybrid_inference/README.md:31](), `[hybrid_inference/run_batch.py:44]()` |
| `--search_result_length` | `500` | `args.search_result_length` | Character truncation length per search snippet [hybrid_inference/README.md:31](), `[hybrid_inference/run_batch.py:45]()` |
| `--python_timeout` | `120` | `args.python_timeout` | Execution timeout limit (in seconds) for Python interpreter calls [hybrid_inference/run_batch.py:46]() |
| `--seed` | `0` | `args.seed` | Random seed for deterministic generation across samples [hybrid_inference/run_batch.py:47]() |
| `--shard_id` | `RANK` env | `args.shard_id` | Shard index for parallel multi-GPU execution [hybrid_inference/run_batch.py:48](), `[hybrid_inference/run_batch.py:55-56]()` |
| `--num_shards` | `WORLD_SIZE` env | `args.num_shards` | Total number of parallel shards [hybrid_inference/run_batch.py:49](), `[hybrid_inference/run_batch.py:57-58]()` |
| `--resume` | `False` | `args.resume` | Skip `(id, sample_idx)` pairs already logged in `--output` [hybrid_inference/README.md:20](), `[hybrid_inference/run_batch.py:50]()` |
| `--limit` | `0` | `args.limit` | Stop after processing $N$ questions (`0` processes all) [hybrid_inference/run_batch.py:51]() |

Sources: `[hybrid_inference/README.md:22-32]`, `[hybrid_inference/run_batch.py:22-59]()`

---

## Input Record Schema and Resume Logic

### Input Record Schema
Input datasets must be supplied in JSONL format. Each line requires a JSON object containing at least a `question` field [hybrid_inference/README.md:11](), `[hybrid_inference/run_batch.py:25]()`, `[hybrid_inference/run_batch.py:70-71]()`. An optional `id` field can be provided; if absent, an auto-incrementing integer index is assigned [hybrid_inference/README.md:11](), `[hybrid_inference/run_batch.py:72]()`. All auxiliary keys in the input record are preserved and carried through to the output records [hybrid_inference/README.md:11](), `[hybrid_inference/run_batch.py:117]()`.

The helper function `read_questions` parses the JSONL file and validates schema compliance:
```python
def read_questions(path: str) -> list[dict]:
    ...
```
Sources: `[hybrid_inference/README.md:11]`, `[hybrid_inference/run_batch.py:62-74]()`

### Resume Logic
When the `--resume` flag is active, `read_done` scans the specified output file and extracts a set of completed `(id, sample_idx)` pairs [hybrid_inference/README.md:20](), `[hybrid_inference/run_batch.py:77-87]()`:
```python
def read_done(path: str) -> set[tuple]:
    done = set()
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    rec = json.loads(line)
                    done.add((rec["id"], rec["sample_idx"]))
                except Exception:
                    continue
    return done
```
During execution, `main()` filters out pending generation tasks where `(rec["id"], s)` already exists in `done` [hybrid_inference/run_batch.py:108](), `[hybrid_inference/run_batch.py:114]()`.

Sources: `[hybrid_inference/README.md:20]`, `[hybrid_inference/run_batch.py:77-87]`, `[hybrid_inference/run_batch.py:108]`, `[hybrid_inference/run_batch.py:114]()`

---

## Execution Flow and Dataflow Architecture

The batch inference script initializes argument parsing, reads input records, configures distributed sharding via environment variables (`RANK` and `WORLD_SIZE`), and instantiates `HybridGenerationEngine` for batch processing.

### Diagram: Command Line and Input Ingestion Architecture

```mermaid
graph TD
    UserCLI["CLIInvocation"] -->|passes arguments| ParseArgs[parse_args]
    InputJSONL["examples/questions.jsonl"] -->|read_questions| QuestionList[read_questions]
    OutputJSONL["ResultsJSONLFile"] -->|read_done if resume| DoneSet[read_done]
    
    ParseArgs --> MainFunc[main]
    QuestionList --> MainFunc
    DoneSet --> MainFunc
    
    MainFunc --> ShardFilter["Filter mine [(i, q)]"]
    ShardFilter --> EngineLoop["Batch Processing Loop"]
```
Sources: `[hybrid_inference/run_batch.py:22-87]`, `[hybrid_inference/run_batch.py:104-114]()`

### Diagram: Generation Engine Initialization and Execution

```mermaid
graph TD
    MainFunc[main] -->|loads model & tokenizer| LoadAgent[load_hybrid_agent]
    MainFunc -->|builds tool executor| ToolExec[build_tool_executor]
    MainFunc -->|iterates pending samples| InstEngine[HybridGenerationEngine]
    
    InstEngine -->|sets hyperparameters| EngineRun[engine.run]
    EngineRun -->|generates lockstep rows| ToolCall["Tool Execution & Observation"]
    ToolCall -->|appends output| OutputFile["results.jsonl"]
```
Sources: `[hybrid_inference/run_batch.py:100-142]()`

---

# Page: Multi-GPU Sharding and Output Records

# Multi-GPU Sharding and Output Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_inference/README.md](hybrid_inference/README.md)
- [scripts/run_batch_inference.sh](scripts/run_batch_inference.sh)

</details>



This page details the multi-GPU batch inference execution architecture powered by `scripts/run_batch_inference.sh`, round-robin dataset sharding, shard merging, and the comprehensive schema and semantics of output JSONL records generated by `hybrid_inference.run_batch`.

Sources: `scripts/run_batch_inference.sh:1-28`, `hybrid_inference/README.md:1-49`

---

## 1. Multi-GPU Round-Robin Sharding Architecture

The script `scripts/run_batch_inference.sh` orchestrates parallel inference runs across $N$ GPUs. It accepts command-line arguments identical to `hybrid_inference.run_batch`, intercepts the `--output` path to construct temporary shard files (`$OUTPUT.shard$g`), isolates execution using `CUDA_VISIBLE_DEVICES`, and coordinates asynchronous background processes before merging the final results.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User CLI Command"] --> B["Multi-GPU Batch Orchestrator"]
        B --> C["Round-Robin Dataset Sharding"]
        C --> D["Parallel GPU Worker Execution"]
        D --> E["Shard File Concatenation & Cleanup"]
    end

    subgraph "CodeEntitySpace"
        A --> F["scripts/run_batch_inference.sh:4-13"]
        F --> G["scripts/run_batch_inference.sh:17-24"]
        G --> H["hybrid_inference.run_batch:__main__"]
        H --> I["scripts/run_batch_inference.sh:25-27"]
    end
```
*Figure 1: Mapping natural language multi-gpu requirements to `scripts/run_batch_inference.sh` code entities.*

Sources: `scripts/run_batch_inference.sh:1-28`

---

## 2. Shard Execution & Resume Logic

During shard execution, each parallel worker process receives specific shard identifiers via CLI flags (`--shard_id "$g"` and `--num_shards "$N"`), which partitions the incoming JSONL dataset round-robin. 

### Resume Handling
When `--resume` is supplied, each worker inspects its corresponding output shard file (`$OUTPUT.shard$g`) and filters out any input records whose `id` (or sample index) is already present. This ensures interrupted batch jobs can resume without redundant compute.

Sources: `hybrid_inference/README.md:19-20`, `scripts/run_batch_inference.sh:17-24`

---

## 3. Output Record Schema and Fields

Each processed sample yields a structured JSON object containing execution metrics, raw trajectories, pseudo-text readouts, and final parsed answers. 

### JSONL Record Schema Table

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `id` | String | Unique identifier carried through from the input record. |
| `sample_idx` | Integer | Index of the sample within multiple generations per question. |
| `question` | String | The input prompt or question text. |
| `output` | String | Raw generated trajectory string (latent spans decode to empty anchors). |
| `output_rendered` | String | Trajectory string with latent spans populated by pseudo-text readouts. |
| `prediction` | String | Extracted final answer value (e.g., contents parsed from `\boxed{}`). |
| `latent_readouts` | List[Dict] | Array containing readout metadata (`steps`, `exit`, `pseudo_text`). |
| `num_tool_calls` | Integer | Total count of tool invocations during the sample trajectory. |
| `num_search_calls` | Integer | Total count of search tool calls. |
| `num_python_calls` | Integer | Total count of Python interpreter tool calls. |
| `generation_steps` | Integer | Total token generation steps taken. |
| `latent_steps` | Integer | Total accumulated latent-mode steps executed. |
| `latent_spans` | Integer | Number of distinct latent activation spans encountered. |
| `end_reason` | String | Termination condition (`eos`, `budget`, `tool_cap`, `max_turns`). |
| `wall_time_s` | Float | Wall-clock execution time in seconds. |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J["Raw Model Generation Stream"] --> K["Latent Readout & Pseudo-text Injection"]
        K --> L["Answer Parsing & Tool Counting"]
        L --> M["JSONL Record Serialization"]
    end

    subgraph "CodeEntitySpace"
        J --> N["hybrid_inference.run_batch:generate_sample"]
        N --> O["hybrid_inference.run_batch:latent_readouts"]
        O --> P["hybrid_inference.run_batch:prediction"]
        P --> Q["hybrid_inference.run_batch:write_jsonl_record"]
    end
```
*Figure 2: Data flow mapping from raw token generation streams to structured JSONL output record fields.*

Sources: `hybrid_inference/README.md:35-48`

---

## 4. End-Reason Semantics

The `end_reason` field specifies why the generation loop terminated for a given sample. The recognized semantics are:

* `eos`: Normal termination triggered by emitting an end-of-sequence token or reaching a concluding `<answer>` tag.
* `budget`: The sample exhausted its token or step allocation (`--max_response_tokens`).
* `tool_cap`: The sample hit the maximum allowable tool-call limit (`--max_tool_calls`, `--max_search_calls`, or `--max_python_calls`) without `--continue_on_tool_cap` enabled.
* `max_turns`: The multi-turn interaction loop exceeded the maximum permitted turn count.

Sources: `hybrid_inference/README.md:27-28,45,48`

---

# Page: HybridSFT Training

# HybridSFT Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/hybrid_sft.png](assets/hybrid_sft.png)
- [hybrid_sft/README.md](hybrid_sft/README.md)
- [hybrid_sft/__init__.py](hybrid_sft/__init__.py)

</details>



The purpose of HybridSFT (Supervised Fine-Tuning) is to transform a pre-trained base language model into a functional `HybridAgent` by coordinating its backbone with the `HybridLink` adapter for stable, tool-integrated hybrid generation [hybrid_sft/README.md:1-5](). 

The training pipeline consists of three sequential stages: format activation, HybridLink activation, and self-conditioned HybridSFT [hybrid_sft/README.md:8-15](). This parent page provides a high-level architectural overview of these subsystems. For comprehensive technical details, consult the child pages linked below.

Sources: [hybrid_sft/README.md:1-5](), [hybrid_sft/__init__.py:1-3]()

---

## 4.1 Data Pipeline and Tokenization

The data subsystem processes hybrid trajectory records containing system prompts, user questions, assistant conversational turns, latent thought spans enclosed in entry/exit anchors (`<latent>` / `</latent>`), and tool invocation/observation results (`tool_result`) [hybrid_sft/README.md:16-32](). 

Datasets are parsed via the data module, supporting both local JSONL files and Hugging Face dataset repositories such as `togethercomputer/HybridAgent-HybridSFT-v1` and `togethercomputer/HybridAgent-HybridSFT-v2` [hybrid_sft/README.md:31](). The pipeline handles trajectory tokenization, constructs loss masks and latent masks, applies exit-anchor weighting, and collates batches using `collate_batch` [hybrid_sft/README.md:16-32]().

```mermaid
graph TD
    A["RawJSONLOrHFData"] -->|DatasetId| B["HybridSFTDataset"]
    B -->|TokenizeTrajectory| C["TokenizedSequence"]
    C -->|GenerateMasks| D["LossAndLatentMasks"]
    D -->|CollateBatch| E["collate_batch"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.1: Data ingestion and tokenization flow mapping raw dataset entities to batch tensors.*

For details, see [Data Pipeline and Tokenization](#4.1).

Sources: [hybrid_sft/README.md:16-32]()

---

## 4.2 Training Stages and Trainer

The HybridSFT training pipeline is structured around three distinct stages defined in `hybrid_sft/model.py` and orchestrated via `hybrid_sft/train.py` [hybrid_sft/README.md:8-15](), [hybrid_sft/__init__.py:4-4](). 

| Stage | Identifier | Trainable Parameters | Objective |
|---|---|---|---|
| Format activation | `format_activation` | Backbone | Cross-entropy on hybrid trajectories to learn entry and exit anchor placement [hybrid_sft/README.md:10-12]() |
| HybridLink activation | `hybridlink_activation` | `HybridLink` | Regression of adapter outputs at latent positions onto target input embeddings [hybrid_sft/README.md:10-13]() |
| Self-conditioned SFT | `self_conditioned` | Backbone + `HybridLink` | Joint training on the model's own latent inputs to close the train-inference gap [hybrid_sft/README.md:10-14]() |

```mermaid
graph TD
    Sub1["format_activation"] -->|InitModel| Sub2["hybridlink_activation"]
    Sub2 -->|InitWeights| Sub3["self_conditioned"]
    
    Sub1 -->|TrainBackbone| Code1["HybridSFTModel"]
    Sub2 -->|TrainHybridLink| Code2["adapter.pt"]
    Sub3 -->|JointTraining| Code3["train.py"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.2: Progression of training stages from backbone format activation to joint self-conditioned training.*

For details, see [Training Stages and Trainer](#4.2).

Sources: [hybrid_sft/README.md:8-15](), [hybrid_sft/__init__.py:4-4]()

---

## 4.3 Distributed Configs and Launcher

Scaling the multi-stage training across accelerator hardware is managed through Accelerate and DeepSpeed ZeRO-2 configuration files (`hybrid_sft/configs/accelerate_zero2.yaml`, `accelerate_zero2_offload.yaml`) [hybrid_sft/README.md:39](). 

The launcher script `scripts/run_hybrid_sft.sh` orchestrates the sequential execution of all three stages, handling hardware topology adjustments (e.g., gradient accumulation steps and CPU offloading for larger model variants like 14B) [hybrid_sft/README.md:33-48](). Each output checkpoint packages the Hugging Face backbone, tokenizer with registered anchor tokens, and `HybridLink` weights (`adapter.pt`, `adapter_config.json`) ready for downstream reinforcement learning [hybrid_sft/README.md:51]().

```mermaid
graph TD
    Script["scripts/run_hybrid_sft.sh"] -->|Stage1| Launch1["accelerate_zero2.yaml"]
    Script -->|Stage2| Launch2["accelerate_zero2.yaml"]
    Script -->|Stage3| Launch3["accelerate_zero2_offload.yaml"]
    Launch1 --> Out1["outputs/hybrid_sft/format_activation"]
    Launch2 --> Out2["outputs/hybrid_sft/hybridlink_activation"]
    Launch3 --> Out3["outputs/hybrid_sft/self_conditioned"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.3: Launcher orchestration script mapping execution targets to distributed configuration profiles.*

For details, see [Distributed Configs and Launcher](#4.3).

Sources: [hybrid_sft/README.md:33-51]()

---

# Page: Data Pipeline and Tokenization

# Data Pipeline and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_sft/data.py](hybrid_sft/data.py)

</details>



The data pipeline and tokenization subsystem (`hybrid_sft/data.py`) converts raw multi-turn hybrid trajectories into tokenized PyTorch tensors. It constructs precise cross-entropy loss masks, latent representation masks, handles exit-anchor up-weighting, and resolves datasets from local storage or Hugging Face repositories.

---

## 1. Dataset Resolution and `HybridSFTDataset`

Raw training data is supplied as newline-delimited JSON objects (`.jsonl`), where each record defines a system prompt, a question, and a sequence of interaction rounds containing assistant text blocks, tool selections, and tool execution results [hybrid_sft/data.py:6-11]().

The utility function `resolve_data_file` inspects whether a data path points to a local file; otherwise, it downloads the specified file from a Hugging Face dataset repository using `hf_hub_download` [hybrid_sft/data.py:33-41]().

```mermaid
graph TD
    A["RawJSONLRecord"] --> B["resolve_data_file"]
    B --> C{IsLocalFile}
    C -- Yes --> D["LocalPath"]
    C -- No --> E["hf_hub_download"]
    D --> F["HybridSFTDataset"]
    E --> F
    F --> G["tokenize_trajectory"]

    subgraph "NaturalLanguageSpace"
        A
    end

    subgraph "CodeEntitySpace"
        B
        F
        G
    end
```
*Sources: [hybrid_sft/data.py:6-41](), [hybrid_sft/data.py:105-181]()*

The `HybridSFTDataset` class inherits from PyTorch's `Dataset` abstraction and orchestrates tokenization across all records in the loaded JSONL source [hybrid_sft/data.py:166-181]().

---

## 2. Trajectory Tokenization and Special Tags

Trajectories are tokenized segment by segment to preserve exact alignment with multi-turn generation dynamics [hybrid_sft/data.py:105-116](). 

### Trajectory Parsing Pipeline
1. **Prompt Construction**: `build_prompt` invokes the tokenizer's chat template with system and user messages, enforcing that the prompt terminates with the thinking prefill (`<think>\n`) or the assistant header [hybrid_sft/data.py:51-64]() [hybrid_sft/data.py:120]().
2. **Round Validation**: `_first_round_ok` verifies that the first interaction round opens with `<think>\n` [hybrid_sft/data.py:67-72]().
3. **Assistant Chunk Tokenization**: `_tokenize_assistant_text` parses plain text segments, latent spans bounded by `ENTRY_ANCHOR` and `EXIT_ANCHOR`, and maps them to respective token IDs and mask flags [hybrid_sft/data.py:74-102]().
4. **Tool Results**: Tool result strings are appended to the input sequence but assigned a loss mask value of `0` so the model does not compute cross-entropy loss on tool output tokens [hybrid_sft/data.py:142-147]().

```mermaid
graph TD
    A["ChatMessages"] --> B["build_prompt"]
    B --> C["tokenize_trajectory"]
    C --> D["_tokenize_assistant_text"]
    D --> E["_LATENT_SPAN_RE"]
    E --> F["TokenizerInputIDs"]

    subgraph "NaturalLanguageSpace"
        A
    end

    subgraph "CodeEntitySpace"
        B
        C
        D
        E
        F
    end
```
*Sources: [hybrid_sft/data.py:43-102](), [hybrid_sft/data.py:105-164]()*

---

## 3. Loss Masks, Latent Masks, and Exit-Anchor Weighting

Each token in a trajectory is accompanied by two parallel mask vectors that dictate training behavior:
- **Loss Mask (`loss_mask`)**: Indicates which token positions contribute to the cross-entropy loss [hybrid_sft/data.py:1-3](). Prompt tokens, tool outputs, and latent content tokens receive a mask value of `0` (ignored), while standard text tokens receive `1` [hybrid_sft/data.py:124]() [hybrid_sft/data.py:136]() [hybrid_sft/data.py:146]().
- **Latent Mask (`latent_mask`)**: Identifies positions where the `HybridLink` output vector is regressed onto the subsequent input embedding [hybrid_sft/data.py:1-3](). Latent spans bounded inside `ENTRY_ANCHOR` and `EXIT_ANCHOR` have their latent mask set to `1` [hybrid_sft/data.py:98-100]().
- **Exit-Anchor Up-Weighting**: The `EXIT_ANCHOR` token marks the transition out of latent mode and carries an increased loss weight of `EXIT_ANCHOR_CE_WEIGHT = 2.0` to stabilize mode-switching dynamics [hybrid_sft/data.py:27]() [hybrid_sft/data.py:99]().
- **Format Activation Mode (`text_only`)**: When `text_only=True`, latent masks are disabled (`0` across all tokens) and all assistant tokens receive a loss mask value of `1`, forcing pure text pretraining [hybrid_sft/data.py:111-116]() [hybrid_sft/data.py:135-137]().

---

## 4. Batch Collation (`collate_batch`)

The data pipeline provides a batch collation function to pad variable-length tokenized trajectories into uniform tensors suitable for batched GPU training [hybrid_sft/data.py:166-239](). It handles right- or left-padding for `input_ids`, `loss_mask`, and `latent_mask`, packing them into contiguous batched tensors alongside prompt length tracking metadata.

*Sources: [hybrid_sft/data.py:166-239]()*

---

# Page: Training Stages and Trainer

# Training Stages and Trainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_sft/README.md](hybrid_sft/README.md)
- [hybrid_sft/model.py](hybrid_sft/model.py)
- [hybrid_sft/train.py](hybrid_sft/train.py)

</details>



## Purpose and Scope
This page details the implementation of the three-stage Supervised Fine-Tuning (SFT) pipeline defined in `hybrid_sft/model.py` and `hybrid_sft/train.py`, which transforms a pre-trained base model into a HybridAgent capable of coordinating its backbone with `HybridLink` [hybrid_sft/README.md:3-4]. It covers stage orchestration, trainable parameter configurations, loss functions (cross-entropy and latent regression), two-pass self-conditioning, and optimizer setup.

Sources: `hybrid_sft/README.md:1-5`, `hybrid_sft/model.py:1-5`, `hybrid_sft/train.py:1-8`

---

## 1. Overview of the Three Training Stages

The HybridSFT training pipeline progresses sequentially through three distinct stages, each targeting specific components of the model and optimizing different objectives [hybrid_sft/README.md:8-15]:

1. **Format Activation (`format_activation`)**: Trains the backbone model using standard cross-entropy loss over hybrid trajectories (`hybrid_sft/model.py:36`). The backbone learns when to emit entry and exit anchors (`<latent>` / `</latent>`) and format tags (`hybrid_sft/README.md:10-12`). `HybridLink` weights are frozen and inactive during this stage (`hybrid_sft/model.py:129-132`).
2. **HybridLink Activation (`hybridlink_activation`)**: Freezes the backbone parameters and trains only the `HybridLink` module (`hybrid_sft/model.py:37`). The objective minimizes regression error (cosine similarity and MSE) between `HybridLink` outputs at latent positions and their target input embeddings (`hybrid_sft/README.md:13`, `hybrid_sft/model.py:133-149`).
3. **Self-Conditioned HybridSFT (`self_conditioned`)**: Jointly trains both the backbone and `HybridLink` (`hybrid_sft/model.py:36-37`). This stage utilizes a two-pass mechanism where the model's own generated latent inputs replace ground-truth embeddings, effectively closing the train–inference distribution gap (`hybrid_sft/README.md:14`, `hybrid_sft/model.py:96-114`).

### Stage-to-Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["FormatActivationStage"]
        S2["HybridLinkActivationStage"]
        S3["SelfConditionedStage"]
    end

    subgraph "CodeEntitySpace"
        C1["HybridSftModelSetTrainableFormat[hybrid_sft/model.py:33-42]"]
        C2["HybridSftModelSetTrainableLink[hybrid_sft/model.py:33-42]"]
        C3["HybridSftModelForwardSelfCond[hybrid_sft/model.py:96-114]"]
    end

    S1 --> C1
    S2 --> C2
    S3 --> C3
```
*Figure 1: Conceptual mapping from natural language training stages to `HybridSFTModel` execution paths.*

Sources: `hybrid_sft/README.md:8-15`, `hybrid_sft/model.py:31-42`, `hybrid_sft/model.py:96-114`

---

## 2. Model Architecture and Trainable Parameters

The training implementation is rooted in `HybridSftModel`, which extends `HybridAgentModel` (`hybrid_sft/model.py:31`). Depending on the active training stage, `set_trainable()` dynamically updates the `requires_grad` flags for the backbone and `HybridLink` parameters (`hybrid_sft/model.py:33-42`).

| Stage (`--stage`) | Trainable Parameters | Backbone (`self.backbone`) | HybridLink (`self.hybridlink`) |
| :--- | :--- | :--- | :--- |
| `format_activation` | Backbone only | `requires_grad = True` [hybrid_sft/model.py:39] | `requires_grad = False` [hybrid_sft/model.py:40] |
| `hybridlink_activation` | HybridLink only | `requires_grad = False` [hybrid_sft/model.py:39] | `requires_grad = True` [hybrid_sft/model.py:40] |
| `self_conditioned` | Backbone + HybridLink | `requires_grad = True` [hybrid_sft/model.py:39] | `requires_grad = True` [hybrid_sft/model.py:40] |

Sources: `hybrid_sft/model.py:31-42`

---

## 3. Loss Functions and Forward Pass Implementation

`HybridSftModel.forward()` handles the forward computation, loss calculation, and multi-pass unrolling for the `self_conditioned` stage (`hybrid_sft/model.py:79-161`).

### Loss Components

1. **Backbone Cross-Entropy Loss (`backbone_loss`)**: Calculated via chunked sequence processing (`_chunked_ce`) using `CE_CHUNK_SIZE = 2048` to prevent full-sequence logits from exhausting GPU memory (`hybrid_sft/model.py:27-28`, `hybrid_sft/model.py:49-77`).
2. **HybridLink Regression Loss (`hybridlink_loss`)**: Computed at latent positions as a combination of cosine similarity loss and Mean Squared Error (`hybrid_sft/model.py:133-148`):
   $$\mathcal{L}_{\text{link}} = \lambda_{\text{cos}} \mathcal{L}_{\text{cos}} + \lambda_{\text{mse}} \mathcal{L}_{\text{mse}}$$
   Where:
   * `LAMBDA_COS = 1.0` (`hybrid_sft/model.py:23`)
   * `LAMBDA_MSE = 0.2` (`hybrid_sft/model.py:24`)
   * Exit anchor positions receive extra weighting (`EXIT_ANCHOR_HYBRIDLINK_WEIGHT = 1.0`, `hybrid_sft/model.py:25,146-148`).

```mermaid
graph TD
    Input["InputIdsAndMasks[hybrid_sft/model.py:79-86]"] --> Embed["GetInputEmbeddings[hybrid_sft/model.py:92-93]"]
    Embed --> CheckStage{"StageType[hybrid_sft/model.py:96]"}
    
    CheckStage -->|SelfConditioned| Pass1["Pass1TeacherForcedAndHybridLinkPrediction[hybrid_sft/model.py:97-107]"]
    Pass1 --> Pass2["Pass2ReplaceEmbeddingsWithLatentPredictions[hybrid_sft/model.py:108-113]"]
    CheckStage -->|FormatActivationOrLinkActivation| SinglePass["StandardDecoderForward[hybrid_sft/model.py:115-119]"]
    
    Pass2 --> ComputeLoss["ComputeLosses[hybrid_sft/model.py:121-148]"]
    SinglePass --> ComputeLoss
    
    ComputeLoss --> CE["ChunkedCrossEntropy[hybrid_sft/model.py:121]"]
    ComputeLoss --> LinkReg["CosineAndMSELatentRegression[hybrid_sft/model.py:134-148]"]
    CE --> Total["TotalLossDictionary[hybrid_sft/model.py:155-161]"]
    LinkReg --> Total
```
*Figure 2: Data flow and computation steps inside `HybridSftModel.forward()`.*

Sources: `hybrid_sft/model.py:21-28`, `hybrid_sft/model.py:79-161`

---

## 4. Trainer, Optimization, and Launcher Flow

The training script `hybrid_sft/train.py` initializes the environment, orchestrates distributed runs via Hugging Face `Accelerate`, and configures optimizers and learning rate schedulers.

### Trainer Initialization and Execution Flow

* **CLI Argument Parsing**: `parse_args()` establishes default stage epochs (`STAGE_EPOCHS`: 1 for format activation, 2 for link activation, 1 for self-conditioned) and learning rates (`STAGE_HYBRIDLINK_LR`: `2e-4` for activation, `5e-5` for self-conditioning) (`hybrid_sft/train.py:31-32,43-66`).
* **Tokenizer and Model Setup**: `main()` loads the model via `resolve_model_dir()`, appends anchor tokens using `add_anchor_tokens()`, and instantiates `HybridSftModel` (`hybrid_sft/train.py:92-104`).
* **Optimizer Configuration**: Constructs separate parameter groups for backbone and `HybridLink` modules with `AdamW` (`betas=(0.9, 0.95)`, `weight_decay=0.0`) (`hybrid_sft/train.py:123-133`).
* **Scheduler**: Utilizes `cosine_schedule_with_warmup()` with linear warmup (`WARMUP_RATIO = 0.1`) followed by cosine decay (`hybrid_sft/train.py:36,69-83,146-147`).

Sources: `hybrid_sft/train.py:31-83`, `hybrid_sft/train.py:86-147`

---

# Page: Distributed Configs and Launcher

# Distributed Configs and Launcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_sft/configs/accelerate_zero2.yaml](hybrid_sft/configs/accelerate_zero2.yaml)
- [hybrid_sft/configs/accelerate_zero2_offload.yaml](hybrid_sft/configs/accelerate_zero2_offload.yaml)
- [hybrid_sft/configs/deepspeed_zero2_offload.json](hybrid_sft/configs/deepspeed_zero2_offload.json)
- [scripts/run_hybrid_sft.sh](scripts/run_hybrid_sft.sh)

</details>



## Purpose and Scope

This page details the distributed training configurations and shell automation scripts used for the HybridSFT training pipeline. Specifically, it covers Hugging Face Accelerate integration with DeepSpeed ZeRO-2, CPU optimizer offload configurations for larger model variants (such as 14B parameters), and stage-by-stage orchestration via `scripts/run_hybrid_sft.sh`.

---

## 1. Accelerate and DeepSpeed ZeRO-2 Configurations

HybridSFT relies on Hugging Face Accelerate combined with DeepSpeed ZeRO-2 to distribute memory overhead across multi-GPU nodes (optimized for 8-GPU setups). Two primary acceleration profiles are provided: standard ZeRO-2 and CPU-offloaded ZeRO-2.

### Standard ZeRO-2 Configuration
The standard configuration (`hybrid_sft/configs/accelerate_zero2.yaml`) sets up 8 GPUs utilizing DeepSpeed ZeRO Stage 2 with `bfloat16` mixed precision `[hybrid_sft/configs/accelerate_zero2.yaml:1-17]()`:
* `distributed_type: DEEPSPEED`
* `zero_stage: 2`
* `gradient_accumulation_steps: 2`
* `gradient_clipping: 1.0`
* `mixed_precision: bf16`

### Offload Variant Configuration
For larger model scales (e.g., 14B parameter models), the self-conditioned training stage employs optimizer offloading to host CPU memory. This is configured via `hybrid_sft/configs/accelerate_zero2_offload.yaml` `[hybrid_sft/configs/accelerate_zero2_offload.yaml:1-14]()` which delegates deepspeed parameters to an external JSON configuration `hybrid_sft/configs/deepspeed_zero2_offload.json` `[hybrid_sft/configs/deepspeed_zero2_offload.json:1-16]`:
* `train_micro_batch_size_per_gpu: 1`
* `gradient_accumulation_steps: 2`
* `offload_optimizer: { "device": "cpu", "pin_memory": true }`
* Communication optimizations: `overlap_comm: true`, `contiguous_gradients: true`, `reduce_bucket_size: 500000000`.

Sources: `hybrid_sft/configs/accelerate_zero2.yaml`, `hybrid_sft/configs/accelerate_zero2_offload.yaml`, `hybrid_sft/configs/deepspeed_zero2_offload.json`

---

## 2. Stage Orchestration and Launcher (`scripts/run_hybrid_sft.sh`)

The bash script `scripts/run_hybrid_sft.sh` coordinates the three-stage supervised fine-tuning pipeline (`format_activation`, `hybridlink_activation`, and `self_conditioned`) `[scripts/run_hybrid_sft.sh:1-40]()`. 

### Execution Flow and Parameter Chaining
The script parses stage inputs, configures environment flags like PyTorch CUDA allocator segments (`PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"`), and invokes `accelerate launch` targeting `hybrid_sft.train` `[scripts/run_hybrid_sft.sh:9-28]`:

```bash
run_stage() {  # config stage init_model
  accelerate launch --config_file "$1" -m hybrid_sft.train \
    --stage "$2" --model "$3" --data "$DATA" --data_file "$DATA_FILE" \
    --output_dir "$OUT/$2" "${EXTRA[@]}"
}
```

Depending on the targeted stage argument, output directories from previous stages are passed as input model paths to subsequent stages `[scripts/run_hybrid_sft.sh:30-40]`:
1. `format_activation`: Runs against the base model (`MODEL`), outputting to `$OUT/format_activation`.
2. `hybridlink_activation`: Takes `$OUT/format_activation` as the model source.
3. `self_conditioned`: Takes `$OUT/hybridlink_activation` as the model source, using the offloaded configuration file (`CONFIG_SELF_CONDITIONED`).
4. `all`: Executes all three stages sequentially.

Sources: `scripts/run_hybrid_sft.sh`

---

## 3. Architecture Diagrams

### Diagram 1: Stage Orchestration and Path Chaining (Code Entity Space)

```mermaid
graph TD
    sub5["scripts/run_hybrid_sft.sh"] -->|"STAGE=format_activation"| AC1["accelerate_zero2.yaml"]
    sub5 -->|"STAGE=hybridlink_activation"| AC2["accelerate_zero2.yaml"]
    sub5 -->|"STAGE=self_conditioned"| AC3["accelerate_zero2_offload.yaml"]
    
    AC1 --> T1["hybrid_sft.train (format_activation)"]
    AC2 --> T2["hybrid_sft.train (hybridlink_activation)"]
    AC3 --> T3["hybrid_sft.train (self_conditioned)"]
    
    T1 --> O1["outputs/hybrid_sft/format_activation"]
    O1 --> T2
    T2 --> O2["outputs/hybrid_sft/hybridlink_activation"]
    O2 --> T3
    T3 --> O3["outputs/hybrid_sft/self_conditioned"]
```

Sources: `scripts/run_hybrid_sft.sh`, `hybrid_sft/configs/accelerate_zero2.yaml`, `hybrid_sft/configs/accelerate_zero2_offload.yaml`

### Diagram 2: Distributed Memory & Optimization Flow (ZeRO-2 & CPU Offload)

```mermaid
graph TD
    DS2["hybrid_sft/configs/deepspeed_zero2_offload.json"] -->|ZeroStage2| Z2Engine["DeepSpeed Engine"]
    Z2Engine -->|OffloadOptimizer| CPU["CPU Memory (pin_memory=True)"]
    Z2Engine -->|ParameterSharding| GPUs["GPU Devices (bf16)"]
    
    sub52["scripts/run_hybrid_sft.sh"] -->|Export Env| Alloc["PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True"]
    Alloc --> GPUs
```

Sources: `hybrid_sft/configs/deepspeed_zero2_offload.json`, `scripts/run_hybrid_sft.sh`

---

# Page: HybridRL Training

# HybridRL Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_rl/README.md](hybrid_rl/README.md)
- [hybrid_rl/__init__.py](hybrid_rl/__init__.py)
- [hybrid_rl/config.py](hybrid_rl/config.py)

</details>



This page provides an overview of HybridRL, a reinforcement learning subsystem that scales agentic reasoning by learning when to think in latent space and when to act via text. Using group-relative policy optimization (GRPO) over hybrid trajectories with live tools and exact rollout replay, HybridRL trains models to balance computational depth and external API interactions [hybrid_rl/README.md:1-9](). 

For technical details, see the child pages:
- [Rollout and Trajectory Collection](#5.1) — Hybrid policy rollout, trajectory representation, data loading of math/qa parquet tasks.
- [Rewards and Advantages](#5.2) — `r_correct` / `r_format` / `r_tool` reward terms, group normalization, GRPO objective and clipping.
- [Policy Update: Exact Rollout Replay](#5.3) — Replaying trajectories in embedding space, policy forward, minibatching, optimizer setup, frozen HybridLink.
- [Distributed Training Loop and Launch](#5.4) — `hybrid_rl/train.py` step loop, `dist.py` process-group utilities, `scripts/run_hybrid_rl.sh` env vars, logs/metrics/checkpoints.

Sources:
- `hybrid_rl/README.md:1-9`
- `hybrid_rl/__init__.py:1-4`

---

## 5.1 Rollout and Trajectory Collection

During training, each step samples a group of hybrid trajectories per question via hybrid policy rollout [hybrid_rl/README.md:3-8](). Data loading handles parquet files with abilities like `math` or `qa`, ground truth dictionaries, and extra info [hybrid_rl/README.md:18-20](). Presets and task parameters govern the rollout length, tool-call caps, and latent step bounds [hybrid_rl/config.py:8-27, hybrid_rl/README.md:33]().

For detailed information on hybrid policy rollout, trajectory representation, and parquet data loading, see [Rollout and Trajectory Collection](#5.1).

Sources:
- `hybrid_rl/README.md:3-8`
- `hybrid_rl/README.md:18-20`
- `hybrid_rl/config.py:8-27`
- `hybrid_rl/README.md:33`

---

## 5.2 Rewards and Advantages

Trajectory scoring combines correctness, format validation, and tool usage bonuses into a composite reward: $r = r_{\text{correct}} + r_{\text{format}} + r_{\text{tool}}$ [hybrid_rl/README.md:5-8](). 

| Term | Math Task | Search / QA Task |
|---|---|---|
| `r_correct` | Math-Verify equivalence of boxed answer, `0` or `1` [hybrid_rl/README.md:14]() | Token-level F1 of boxed answer, in `[0, 1]` [hybrid_rl/README.md:14]() |
| `r_format` | `0` or penalty (`-1.0`) for malformed tags or missing answers [hybrid_rl/config.py:41, hybrid_rl/README.md:15]() | Same format validation rules [hybrid_rl/README.md:15]() |
| `r_tool` | Small bonus (`0.1`) when correct and tools are used [hybrid_rl/config.py:40, hybrid_rl/README.md:16]() | Same tool bonus [hybrid_rl/README.md:16]() |

Group-normalized advantages feed into the GRPO objective with clipping parameters (`CLIP_EPS = 0.2`) [hybrid_rl/README.md:6]().

```mermaid
graph TD
    A["RawTrajectory"] --> B["ComputeCorrectness r_correct"]
    A --> C["ValidateFormat r_format"]
    A --> D["EvaluateToolUsage r_tool"]
    B --> E["CombinedReward r_total"]
    C --> E
    D --> E
    E --> F["GroupNormalization"]
    F --> G["AdvantageComputation"]
```
*Figure 5.1: Reward and advantage mapping from natural language trajectories to code-level evaluation structures.*

For details on reward terms, group normalization, and the GRPO objective, see [Rewards and Advantages](#5.2).

Sources:
- `hybrid_rl/README.md:5-16`
- `hybrid_rl/config.py:40-48`

---

## 5.3 Policy Update: Exact Rollout Replay

Policy updates re-evaluate sampled text positions by replaying recorded trajectories in embedding space, while `HybridLink` remains frozen [hybrid_rl/README.md:6-8](). Minibatching, gradient clipping (`MAX_GRAD_NORM = 1.0`), and Adam optimization update the model weights [hybrid_rl/config.py:44-53, hybrid_rl/README.md:7]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        T1["Hybrid Trajectory Collection"]
        T2["Embedding Space Replay"]
    end
    subgraph CodeEntitySpace
        C1["HybridAgentModel"]
        C2["HybridLink (Frozen)"]
        C3["Adam Optimizer Step"]
    end
    T1 --> T2
    T2 --> C1
    C1 --> C2
    C1 --> C3
```
*Figure 5.2: Bridging natural language trajectory space to code execution entities in `HybridAgentModel` during exact rollout replay.*

For details on embedding space replay, policy forward passes, and optimizer configurations, see [Policy Update: Exact Rollout Replay](#5.3).

Sources:
- `hybrid_rl/README.md:6-8`
- `hybrid_rl/config.py:44-53`

---

## 5.4 Distributed Training Loop and Launch

Distributed training relies on data parallelism across nodes and GPUs, configured via environment variables and launch scripts [hybrid_rl/README.md:25-31](). The training loop coordinates step execution, logging to `train.log`, `metrics.jsonl`, `rollouts.jsonl`, and periodic checkpointing [hybrid_rl/README.md:37](). Configuration is managed via `HybridRLConfig` and command-line arguments [hybrid_rl/config.py:60-106]().

For details on the `hybrid_rl/train.py` step loop, process-group utilities, and launch scripts, see [Distributed Training Loop and Launch](#5.4).

Sources:
- `hybrid_rl/README.md:25-37`
- `hybrid_rl/config.py:60-107`

---

# Page: Rollout and Trajectory Collection

# Rollout and Trajectory Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_rl/data.py](hybrid_rl/data.py)
- [hybrid_rl/rollout.py](hybrid_rl/rollout.py)
- [hybrid_rl/trajectory.py](hybrid_rl/trajectory.py)

</details>



This section covers the data pipeline for loading math and question-answering tasks, the execution of hybrid policy rollouts via `HybridPolicyRollout`, and the formal representation and validation of trajectories $\tau = (z, y, o)$ within the HybridRL training framework.

---

## 1. Parquet Task Data Loading

HybridRL tasks are sourced from parquet files containing benchmark datasets (such as math or QA tasks). The data loading module resolves local files or remote Hugging Face dataset repositories, extracts questions and ground truth answers, and yields deterministic shuffled batches.

The main components in `hybrid_rl/data.py` are:
- `resolve_data_path(spec: str)`: Inspects the dataset specification string. If it starts with `hf://`, it downloads the target file from the Hugging Face Hub using `huggingface_hub.hf_hub_download`; otherwise, it treats the string as a local path [hybrid_rl/data.py:24-34]().
- `Prompt`: An immutable dataclass storing an integer index `idx`, the question string `question`, and the ground truth `gold` [hybrid_rl/data.py:14-22]().
- `load_prompts(path: str | Path, ability: str)`: Reads a parquet file via `pandas`, verifies the presence of required columns (`ability`, `reward_model`, `extra_info`), filters rows matching the specified task ability, and extracts questions and ground truths into a list of `Prompt` objects [hybrid_rl/data.py:48-67]().
- `epoch_batches(prompts: list[Prompt], prompts_per_step: int, seed: int)`: Generates an endless stream of complete prompt batches, reshuffled at every epoch using a seeded random number generator [hybrid_rl/data.py:70-81]().

### Diagram: Parquet Task Loading to Prompt Batching

```mermaid
graph TD
    A["ParquetTaskSpec('hf://repo/file')"] -->|resolve_data_path| B["PathObject"]
    B -->|load_prompts| C["DataFrame['ability','reward_model','extra_info']"]
    C -->|ExtractQuestionAndGold| D["Prompt(idx,question,gold)"]
    D -->|epoch_batches| E["BatchedPromptStream"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```

Sources: `hybrid_rl/data.py` [hybrid_rl/data.py:1-81]()

---

## 2. Hybrid Policy Rollout Engine

The `HybridPolicyRollout` class inherits from `HybridGenerationEngine` and augments lockstep multi-row generation with trajectory recording [hybrid_rl/rollout.py:15-16](). For each row in the generation batch, a `HybridTrajectory` instance is maintained [hybrid_rl/rollout.py:23]().

### Key Rollout and Recording Hooks
- **Prompt and Sequence Limits**: `_prompt_length_ok`, `_sequence_cap_ok`, and `_env_tokens_fit` enforce sequence length boundaries (`max_sequence_tokens`), marking rows as invalid or terminating them with budget-truncation reasons if limits are exceeded [hybrid_rl/rollout.py:30-58]().
- **Text Action Logging**: `_record_text_action` records sampled text actions, capturing the token index position, `token_id`, detached rollout log-probabilities (`logp`), and the hard support mask (`blocked_ids`) [hybrid_rl/rollout.py:60-68]().
- **Latent Vector Recording**: `_record_latent_vec` stores the injected latent vector $z = R(h)$ at the appropriate sequence position [hybrid_rl/rollout.py:71-72]().
- **Span and Observation Tracking**: `_on_latent_span_opened` and `_on_env_token_fed` update span counts and observation slot registers [hybrid_rl/rollout.py:74-78]().

Sources: `hybrid_rl/rollout.py` [hybrid_rl/rollout.py:1-87]()

---

## 3. Trajectory Data Model and Invalidation Rules

Trajectories are represented by the `HybridTrajectory` and `TextAction` data structures defined in `hybrid_rl/trajectory.py`. A recorded trajectory $\tau$ consists of latent inputs $z$ at latent slots, sampled text tokens $y$ with rollout log-probabilities and support masks, and tool observations $o$.

### Trajectory Representation Classes
- `TextAction`: Records `pos`, `token_id`, `logp`, and `blocked_ids` (hard sampling support tuple) [hybrid_rl/trajectory.py:12-18]().
- `HybridTrajectory`: Stores prompt length, `slot_tokens` (where `None` denotes a latent slot), `latent_inputs` mapping position to tensor, `observation_slots`, `text_actions`, and metadata such as token counts, turn counts, reward, and advantage [hybrid_rl/trajectory.py:20-41]().

### Finalization and Invariant Verification
The `finish_row` method packs the recorded trajectory, performs device-to-host transfers for tensors, and validates structural integrity before a trajectory is marked valid [hybrid_rl/rollout.py:89-142]().

### Diagram: Rollout Execution to Trajectory Validation Pipeline

```mermaid
graph TD
    A["HybridPolicyRollout"] -->|run_generation_step| B["RowState"]
    B -->|_record_text_action| C["TextAction(pos,token_id,logp,blocked_ids)"]
    B -->|_record_latent_vec| D["LatentInputsDict"]
    B -->|finish_row| E["HybridTrajectory"]
    E -->|CheckInvariants| F{"ValidTrajectory?"}
    F -->|Passes| G["ReadyForAdvantageComputation"]
    F -->|Fails| H["MarkInvalid(invalid_reason)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```

Sources: `hybrid_rl/rollout.py` [hybrid_rl/rollout.py:89-147](), `hybrid_rl/trajectory.py` [hybrid_rl/trajectory.py:1-43]()

---

# Page: Rewards and Advantages

# Rewards and Advantages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_rl/grpo.py](hybrid_rl/grpo.py)
- [hybrid_rl/reward.py](hybrid_rl/reward.py)

</details>



## Purpose and Scope
This page details the reward formulation and advantage calculation mechanics for HybridRL training in `HybridAgent`. It covers trajectory evaluation via the reward function $r(\tau) = r_{\text{correct}} + r_{\text{format}} + r_{\text{tool}}$, format grammar checking, mathematical and text-based answer verification, group normalization (GRPO), importance sampling ratios, and the clipped PPO surrogate objective.

Sources: `[hybrid_rl/reward.py:1-4]()`, `[hybrid_rl/grpo.py:1-3]()`

---

## 1. Trajectory Reward Components ($r(\tau)$)
The total reward for a sampled trajectory $\tau$ is defined as the sum of three distinct components: answer correctness ($r_{\text{correct}}$), structural grammar formatting ($r_{\text{format}}$), and tool utilization ($r_{\text{tool}}$). These are packaged into the `Reward` dataclass.

```python
@dataclass
class Reward:
    total: float
    r_correct: float
    r_format: float
    r_tool: float
    pred: str | None
    format_reason: str = ""
```
*Source: `[hybrid_rl/reward.py:19-27]()`*

### Format Validation (`r_format`)
The function `validate_format(text: str)` checks the strict grammar of the hybrid trajectory, ensuring proper nesting of thought tags, latent spans, search/python tool blocks with corresponding `<result>` tags, and a valid `\boxed{}` answer block [hybrid_rl/reward.py:33-70](). If validation fails, `r_format` is set to `R_FORMAT_FAIL`; otherwise, it is `0.0` [hybrid_rl/reward.py:140]().

### Correctness Verification (`r_correct`)
Answer verification depends on the task type:
* **Math tasks**: Uses `math_verify` library via `math_verify_equal(pred, gold)` to parse and mathematically verify equivalence between the extracted answer and the gold standard [hybrid_rl/reward.py:98-107]().
* **QA/Search tasks**: Uses token-level F1 scoring via `token_f1(prediction, golds)` against target strings [hybrid_rl/reward.py:116-134]().

### Tool Bonus (`r_tool`)
A bonus `R_TOOL` is awarded if the answer is correct (`r_correct > 0.0`) and the trajectory successfully executed both search (`</search>`) and python (`</python>`) tools [hybrid_rl/reward.py:150]().

```mermaid
graph TD
    A["compute_reward"] --> B["validate_format"]
    A --> C["extract_boxed_answer"]
    C --> D{"task == math?"}
    D -->|Yes| E["math_verify_equal"]
    D -->|No| F["token_f1"]
    E --> G["r_correct"]
    F --> G
    B --> H["r_format"]
    G --> I{"r_correct > 0 and tools used"}
    I -->|Yes| J["r_tool"]
    I -->|No| K["r_tool = 0"]
    H --> L["Reward"]
    G --> L
    J --> L
    K --> L
```
*Figure 1: Reward computation data flow bridging natural language evaluation to code execution.*

Sources: `[hybrid_rl/reward.py:19-158]()`

---

## 2. Group-Normalized Advantages (GRPO)
Group Relative Policy Optimization (GRPO) normalizes rewards across a group of sampled trajectories for the same prompt to compute relative advantages without a value network.

The function `group_advantages(rewards, eps)` computes the mean and standard deviation of rewards within a prompt group and standardizes them:

$$\hat{A}_i = \frac{r_i - \mu}{\sigma + \epsilon}$$

```python
def group_advantages(rewards: list[float], eps: float = ADV_EPS) -> tuple[list[float], bool]:
    values = torch.tensor(rewards, dtype=torch.float32)
    if values.numel() == 0:
        return [], True
    if values.numel() < 2:
        return [0.0] * int(values.numel()), True
    mean, std = float(values.mean()), float(values.std())
    advantages = (values - mean) / (std + eps)
    return advantages.tolist(), bool(std < eps)
```
*Source: `[hybrid_rl/grpo.py:11-20]()`*

```mermaid
graph TD
    A["group_advantages"] --> B["torch.tensor(rewards)"]
    B --> C{"numel < 2?"}
    C -->|Yes| D["Return zero advantages"]
    C -->|No| E["Compute mean and std"]
    E --> F["advantages = (values - mean) / (std + eps)"]
    F --> G["Return list and zero-variance flag"]
```
*Figure 2: Group advantage normalization control flow.*

Sources: `[hybrid_rl/grpo.py:11-21]()`

---

## 3. Clipped Policy Objective and Loss
HybridRL utilizes replayed log-probabilities and importance sampling ratios to update the policy within a PPO-style clipped surrogate objective.

### Importance Sampling Ratio
The ratio $\rho_t = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{\text{old}}}(a_t|s_t)}$ is computed from new and recorded old log-probabilities, clamped to a stable range `LOG_RATIO_CLIP`:

```python
def importance_ratio(new_logp: torch.Tensor, old_logp: torch.Tensor) -> torch.Tensor:
    if new_logp.shape != old_logp.shape:
        raise ValueError(f"log-prob shape mismatch: {new_logp.shape} vs {old_logp.shape}")
    log_ratio = (new_logp - old_logp).clamp(-LOG_RATIO_CLIP, LOG_RATIO_CLIP)
    return log_ratio.exp()
```
*Source: `[hybrid_rl/grpo.py:23-28]()`*

### PPO Clip Surrogate and Dual Clipping
The function `ppo_clip_surrogate` implements the clipped surrogate objective, incorporating dual-clip constraints for negative advantages [hybrid_rl/grpo.py:30-41]():

```python
def ppo_clip_surrogate(
    new_logp: torch.Tensor, old_logp: torch.Tensor, advantage: float,
) -> tuple[torch.Tensor, torch.Tensor]:
    ratio = importance_ratio(new_logp, old_logp)
    adv = torch.as_tensor(float(advantage), device=ratio.device, dtype=ratio.dtype)
    unclipped = ratio * adv
    clipped = ratio.clamp(1.0 - CLIP_EPS, 1.0 + CLIP_EPS) * adv
    surrogate = torch.minimum(unclipped, clipped)
    if advantage < 0:
        surrogate = torch.maximum(surrogate, torch.full_like(surrogate, DUAL_CLIP_C * float(advantage)))
    return surrogate, ratio
```
*Source: `[hybrid_rl/grpo.py:30-41]()`*

### Policy Loss Function
The final token-level loss is normalized by the global token count of the minibatch to ensure summed gradients match the gradient of the global token mean [hybrid_rl/grpo.py:44-59]():

```python
def policy_loss(
    text_logp: torch.Tensor, old_text_logp: torch.Tensor, advantage: float, n_tokens_global: int,
) -> tuple[torch.Tensor, dict]:
    if text_logp.numel() == 0:
        return text_logp.sum() * 0.0, {"n_text": 0, "clip_count": 0, "ratio_sum": 0.0}
    surrogate, ratio = ppo_clip_surrogate(text_logp, old_text_logp, advantage)
    loss = -surrogate.sum() / max(int(n_tokens_global), 1)
    with torch.no_grad():
        stats = {
            "n_text": int(text_logp.numel()),
            "clip_count": int(((ratio - 1.0).abs() > CLIP_EPS).sum()),
            "ratio_sum": float(ratio.sum()),
        }
    return loss, stats
```
*Source: `[hybrid_rl/grpo.py:44-59]()`*

Sources: `[hybrid_rl/grpo.py:1-59]()`

---

# Page: Policy Update: Exact Rollout Replay

# Policy Update: Exact Rollout Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_rl/minibatch.py](hybrid_rl/minibatch.py)
- [hybrid_rl/optimizer.py](hybrid_rl/optimizer.py)
- [hybrid_rl/policy.py](hybrid_rl/policy.py)
- [hybrid_rl/replay.py](hybrid_rl/replay.py)

</details>



### Purpose and Scope
This section covers the mechanics of exact rollout replay within the HybridRL training pipeline. Specifically, it details how recorded hybrid trajectories (containing text actions, latent vector inputs, and tool observations) are reconstructed in embedding space for a single differentiable forward pass. It also explains trajectory structural validation, minibatch slot assignment across distributed ranks, the custom `ZeroOneAdamW` optimizer setup for sharded optimizer states, and policy initialization safeguards including zeroed-out dropout and frozen HybridLink modules.

---

### 1. Trajectory Validation and Structural Checks
Before replaying a trajectory for policy gradient updates, structural and semantic integrity must be verified to ensure alignment between recorded actions, token sequences, and latent input positions.

The function `_check_trajectory` performs these validations:
- Asserts that `traj.valid` is true, rejecting failed or invalid trajectories [hybrid_rl/replay.py:20-21]().
- Validates sequence lengths against `prompt_len` and `max_sequence_tokens` [hybrid_rl/replay.py:22-27]().
- Inspects observation slots and latent input dictionary entries to guarantee that latent positions fall inside the response span and correspond to valid float tensors [hybrid_rl/replay.py:29-39]().
- Verifies that text action positions are strictly increasing, lie within the response, match the corresponding slot token ID, avoid observation slots, and possess a valid canonical support mask (`blocked_ids`) [hybrid_rl/replay.py:47-68]().

```mermaid
graph TD
    A["HybridTrajectory"] --> B["_check_trajectory"]
    B --> C["ValidatePromptAndSequenceLengths"]
    B --> D["VerifyLatentInputsAndObservations"]
    B --> E["CheckTextActionMasksAndSupport"]
    E --> F["ReturnActionsAndReplayLength"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [hybrid_rl/replay.py:18-70]()*

---

### 2. Exact Rollout Replay and Hybrid Policy Factorization
The core mechanism of policy updates under HybridRL is implemented in `exact_rollout_replay`. Under Hybrid Policy Factorization, latent slots and tool observations act as conditioning context and are never treated as likelihood targets.

Key implementation details within `exact_rollout_replay`:
- Embeds input tokens using `lm.get_input_embeddings()` [hybrid_rl/replay.py:88-105]().
- Overwrites latent positions in the embedding tensor using recorded constant latent vectors via `inputs_embeds.index_copy(...)`, detached from gradient flow [hybrid_rl/replay.py:106-112]().
- Passes the hybrid embedding sequence through the transformer decoder with `use_cache=False` to obtain hidden states [hybrid_rl/replay.py:113-118]().
- Scores text actions via `output_head`, applies canonical support masks using `_apply_support_masks`, and computes log probabilities via `torch.log_softmax` [hybrid_rl/replay.py:124-135]().

```mermaid
graph TD
    A["HybridTrajectory"] --> B["exact_rollout_replay"]
    B --> C["embedding"]
    C --> D["index_copy with latent_inputs"]
    D --> E["decoder last_hidden_state"]
    E --> F["output_head logits"]
    F --> G["_apply_support_masks"]
    G --> H["ComputeLogProbs"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [hybrid_rl/replay.py:73-136]()*

---

### 3. Prompt Group Minibatching
To distribute prompt groups evenly across data-parallel ranks and minibatches, `build_minibatches` organizes rollouts using a deterministic global slot plan.

- Accepts sequence of prompt groups and total minibatches [hybrid_rl/minibatch.py:12-14]().
- Establishes global slots equal to `groups_per_rank * world_size` [hybrid_rl/minibatch.py:38]().
- Shuffles global slots using a deterministic random seed shared across ranks (`random.Random(seed).shuffle(order)`) [hybrid_rl/minibatch.py:42-44]().
- Assigns slots to minibatches in a round-robin offset fashion (`slot_to_minibatch`) so that all distributed ranks agree on batch construction [hybrid_rl/minibatch.py:45-48]().

```mermaid
graph TD
    A["build_minibatches"] --> B["ComputeGlobalSlots"]
    B --> C["DeterministicShuffle with seed"]
    C --> D["MapSlotToMinibatch"]
    D --> E["DistributeToRankMinibatches"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [hybrid_rl/minibatch.py:12-49]()*

---

### 4. Optimizer Setup and ZeRO-1 Sharding
Data-parallel training of large policy models uses `ZeroOneAdamW`, a custom ZeRO-stage-1 optimizer that shards fp32 master weights and optimizer momentum states across ranks based on parameter ownership [hybrid_rl/optimizer.py:1-68]().

- **Parameter Ownership (`ZeroOneAdamW.__init__`)**: Flattens trainable parameters, sorts them by parameter size (`numel`) in descending order, and greedily assigns them to ranks to balance memory load [hybrid_rl/optimizer.py:34-49]().
- **Gradient Synchronization (`all_reduce_grads`)**: Detects active parameters, groups them into flat buckets (64MB chunks), and performs `dist.reduce(..., dst=owner, op=ReduceOp.SUM)` to aggregate gradients directly on their respective owner ranks [hybrid_rl/optimizer.py:77-125]().
- **Gradient Clipping (`clip_grad_norm`)**: Computes global gradient norms across sharded owners via `dist.all_reduce`, scaling gradients in-place when thresholds are exceeded [hybrid_rl/optimizer.py:127-141]().
- **Parameter Update (`step`)**: Updates local master parameters using AdamW moments exclusively on the ranks owning each parameter index [hybrid_rl/optimizer.py:144-155]().

```mermaid
graph TD
    A["ZeroOneAdamW.step"] --> B["all_reduce_grads"]
    B --> C["BucketFlatGradients"]
    C --> D["ReduceSumToOwner"]
    D --> E["clip_grad_norm"]
    E --> F["ApplyAdamWUpdateOnOwner"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [hybrid_rl/optimizer.py:12-155]()*

---

### 5. Policy Initialization and Dropout Disabling
To guarantee reproducibility and identical computations between rollout generation and exact rollout replay, the policy model requires specific initialization steps implemented in `load_policy` [hybrid_rl/policy.py:60-83]().

- **Dropout Deactivation (`disable_dropout`)**: Iterates through all submodules and configuration attributes, zeroing out all dropout probabilities (`p = 0.0`) to eliminate stochastic divergence between rollout and replay passes [hybrid_rl/policy.py:20-57]().
- **Gradient Checkpointing**: Enables gradient checkpointing with `use_reentrant=False` on the backbone [hybrid_rl/policy.py:79]().
- **Module Freezing**: Sets `requires_grad_(True)` on the backbone parameters while freezing `model.hybridlink` (`requires_grad_(False)`) [hybrid_rl/policy.py:74-77]().

```mermaid
graph TD
    A["load_policy"] --> B["LoadPretrainedModelAndTokenizer"]
    B --> C["disable_dropout"]
    C --> D["EnableGradientCheckpointing"]
    D --> E["Freeze HybridLink"]
    E --> F["SetBackboneTrainEvalModes"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [hybrid_rl/policy.py:20-83]()*

---

# Page: Distributed Training Loop and Launch

# Distributed Training Loop and Launch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_rl/dist.py](hybrid_rl/dist.py)
- [hybrid_rl/train.py](hybrid_rl/train.py)
- [scripts/run_hybrid_rl.sh](scripts/run_hybrid_rl.sh)

</details>



### Purpose and Scope
This page details the distributed infrastructure, process-group management, configuration, and execution loop for HybridRL training. It covers process-group utilities in `hybrid_rl/dist.py`, shell orchestration via `scripts/run_hybrid_rl.sh`, and the main execution flow and setup defined in `hybrid_rl/train.py`.

---

## 1. Process-Group Utilities (`hybrid_rl/dist.py`)

Data-parallel operations and rank coordination across multiple GPUs are handled by utilities in `hybrid_rl/dist.py`. Because rollout phases can desynchronize ranks due to varying tool-call counts, the process group timeout is extended to 6 hours [hybrid_rl/dist.py:1-29]().

Key functions provided by `hybrid_rl/dist.py`:
- `init() -> tuple[int, int, int]`: Detects environment variables (`RANK`, `WORLD_SIZE`, `LOCAL_RANK`), configures the active CUDA device, and initializes the `nccl` backend (or `gloo` if CUDA is unavailable). Returns `(rank, world_size, local_rank)` [hybrid_rl/dist.py:14-30]().
- `barrier()`: Synchronizes all processes via `dist.barrier()` [hybrid_rl/dist.py:33-35]().
- `all_sum_vec(values: list[float], device)`: Performs an `all_reduce` sum across ranks over a fixed-length vector [hybrid_rl/dist.py:38-44]().
- `all_any(flag: bool, device)`: Computes an `all_reduce` maximum to check if any rank evaluates to true [hybrid_rl/dist.py:47-53]().
- `gather_objects(obj, world: int)`: Gathers arbitrary Python objects across all ranks using `all_gather_object` [hybrid_rl/dist.py:56-61]().
- `shard_batch(batch: list, rank: int, world: int)`: Slices a globally identical prompt batch deterministically per rank (`batch[rank::world]`) [hybrid_rl/dist.py:64-66]().
- `cleanup()`: Destroys the PyTorch distributed process group [hybrid_rl/dist.py:69-71]().

```mermaid
graph TD
    subg ["Process-Group Initialization"]
    A["dist.init()"] --> B{"RANK in os.environ?"}
    B -- "No" --> C["Return rank=0, world=1, local_rank=0"]
    B -- "Yes" --> D["Read RANK, WORLD_SIZE, LOCAL_RANK"]
    D --> E{"CUDA Available?"}
    E -- "Yes" --> F["torch.cuda.set_device(local) and backend=nccl"]
    E -- "No" --> G["backend=gloo"]
    F --> H["dist.init_process_group(backend=backend, timeout=6 hours)"]
    G --> H
    H --> I["Return (rank, world, local_rank)"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Process group initialization flow in `hybrid_rl/dist.py`.*

Sources: `hybrid_rl/dist.py` [hybrid_rl/dist.py:1-71]()

---

## 2. Training Launcher and Environment Variables (`scripts/run_hybrid_rl.sh`)

The launcher shell script configures distributed multi-node/multi-GPU training using PyTorch's `torchrun` with a `c10d` rendezvous backend [scripts/run_hybrid_rl.sh:1-27]().

### Environment Variables and Parameters
- `TASK`: The target dataset/task type (`math` or search) [scripts/run_hybrid_rl.sh:4-15]().
- `MODEL`: Path to a HybridSFT checkpoint directory or a Hugging Face model ID [scripts/run_hybrid_rl.sh:4-16]().
- `DATA`: Path to a prompts parquet file or an `hf://` dataset reference [scripts/run_hybrid_rl.sh:4-17]().
- `OUT`: Output directory for checkpoints and logs (default: `outputs/hybrid_rl/$TASK`) [scripts/run_hybrid_rl.sh:18]().
- `NNODES`: Total number of nodes (default: 4) [scripts/run_hybrid_rl.sh:19]().
- `NODE_RANK`: Zero-indexed rank of the current node [scripts/run_hybrid_rl.sh:20]().
- `NPROC_PER_NODE`: Number of GPUs per node (default: 8) [scripts/run_hybrid_rl.sh:21]().
- `MASTER_ADDR` and `MASTER_PORT`: Rendezvous endpoint for rank 0 [scripts/run_hybrid_rl.sh:22-23]().

The script automatically sources `.env` files for secrets such as `TAVILY_API_KEY` and sets `PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"` before launching `-m hybrid_rl.train` [scripts/run_hybrid_rl.sh:9-27]().

Sources: `scripts/run_hybrid_rl.sh` [scripts/run_hybrid_rl.sh:1-27]()

---

## 3. Training Loop Implementation and Initialization (`hybrid_rl/train.py`)

The training entry point `main()` in `hybrid_rl/train.py` parses arguments via `parse_args()`, establishes task presets, initializes the distributed process group, sets random seeds per rank, and prepares logging handles [hybrid_rl/train.py:44-123]().

```mermaid
graph TD
    subg2 ["Main Initialization and Setup"]
    J["parse_args()"] --> K["D.init() -> rank, world, local_rank"]
    K --> L["Set torch and random seeds: cfg.seed + rank"]
    L --> M["Validate prompts_per_step divisible by world"]
    M --> N["Create output_dir and write rl_config.json"]
    N --> O["Open train.log, metrics.jsonl, rollouts.jsonl"]
    O --> P["load_prompts() & load_policy()"]
    P --> Q["build_tool_executor()"]
    Q --> R["Extract trainable backbone params & init ZeroOneAdamW"]

    style J fill:#fff,stroke:#000,stroke-width:1px
    style R fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Initialization sequence in `hybrid_rl/train.py::main`.*

### Key Setup Operations
- **Argument Parsing**: Applies task-specific presets from `TASK_PRESETS` for steps, tool call limits, token budgets, and latent step thresholds if unspecified [hybrid_rl/train.py:44-72]().
- **Batch Divisibility**: Verifies that `prompts_per_step` is evenly divisible by the world size, computing `prompts_per_rank = cfg.prompts_per_step // world` [hybrid_rl/train.py:105-107]().
- **Model and Optimizer**: Loads the policy model and tokenizer via `load_policy()`, configures tool execution via `build_tool_executor()`, freezes `HybridLink` while keeping backbone parameters trainable, and instantiates `ZeroOneAdamW` [hybrid_rl/train.py:131-137]().

Sources: `hybrid_rl/train.py` [hybrid_rl/train.py:1-137]()

---

## 4. Logging, Metrics, and Checkpointing Architecture

During training execution, rank 0 manages synchronized logging and state persistence across several files within `output_dir`:
- `rl_config.json`: A complete serialized record of the active `HybridRLConfig` parameters [hybrid_rl/train.py:112]().
- `train.log`: Console stdout mirrored to disk for job monitoring [hybrid_rl/train.py:114]().
- `metrics.jsonl`: Structured JSON records logging step-level rewards, losses, and environment statistics [hybrid_rl/train.py:115]().
- `rollouts.jsonl`: Detailed logging stream of sampled hybrid rollouts per training step [hybrid_rl/train.py:116]().

Group advantages are attached using `attach_group_advantages()`, which filters out incomplete or invalid groups where rollout generation failed or group size constraints were violated [hybrid_rl/train.py:79-95]().

Sources: `hybrid_rl/train.py` [hybrid_rl/train.py:79-116]()

---

# Page: Interpretable Latent Mode

# Interpretable Latent Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interpretable_latent_mode/README.md](interpretable_latent_mode/README.md)
- [interpretable_latent_mode/__init__.py](interpretable_latent_mode/__init__.py)

</details>



## Purpose and Scope

HybridAgent's latent mode operates in a decoding-free space, maintaining thoughts and multi-step reasoning internally via continuous representations [interpretable_latent_mode/README.md:3-5](). The `interpretable_latent_mode` package maps these latent steps to nearest-token embeddings, translating latent spans into readable pseudo-text aligned with standard text reasoning, tool calls, and observations [interpretable_latent_mode/README.md:3-6](). 

This parent page provides a high-level overview of the latent inspection subsystem, including how traces are captured and rendered. For deep technical implementation details, refer to the child pages:
- [Trace Capture API](#6.1) — covers `inspect()`, `LatentRecordingEngine`, the `HybridTrace`/`Segment`/`LatentStep` data model, and `trace_from_record()`.
- [HTML and Terminal Rendering](#6.2) — covers `render_html()`, `render_text()`, readability shading, candidate hovers, and CLI execution flags in `__main__.py`.

---

## High-Level Architecture

The latent inspection subsystem bridges raw latent generation states with human-readable representations. During generation, the recording engine intercepts latent states, performs nearest-token lookups against the tokenizer embedding matrix, and computes cosine similarities (readability scores). 

```mermaid
graph TD
    A["Raw Model Latent States"] -->|Intercepted by| B["LatentRecordingEngine\ninterpretable_latent_mode/trace.py"]
    B -->|Produces| C["HybridTrace Data Model\ninterpretable_latent_mode/trace.py"]
    C -->|Rendered via| D["render_text / render_html\ninterpretable_latent_mode/render.py"]
    D -->|Outputs| E["Terminal View / Self-Contained HTML Report"]
```
*Sources: [interpretable_latent_mode/__init__.py:1-11](), [interpretable_latent_mode/README.md:1-126]()*

---

## Core Components Overview

The package exposes a compact Python API and command-line interface for running inspections, parsing traces, and exporting inspection reports [interpretable_latent_mode/__init__.py:1-11]().

```mermaid
graph TD
    subgraph "CLI & Python Entrypoints"
    CLI["interpretable_latent_mode.__main__"] -->|Calls| INS["inspect()\ninterpretable_latent_mode/trace.py"]
    API["Python Script API"] -->|Calls| INS
    end
    subgraph "Data Representation"
    INS -->|Generates| TRACE["HybridTrace\ninterpretable_latent_mode/trace.py"]
    TRACE -->|Contains| SEG["Segment\ninterpretable_latent_mode/trace.py"]
    TRACE -->|Contains| STEP["LatentStep\ninterpretable_latent_mode/trace.py"]
    end
    subgraph "Renderers"
    TRACE -->|Rendered by| RT["render_text()\ninterpretable_latent_mode/render.py"]
    TRACE -->|Rendered by| RH["render_html()\ninterpretable_latent_mode/render.py"]
    end
```
*Sources: [interpretable_latent_mode/__init__.py:1-11](), [interpretable_latent_mode/README.md:110-126]()*

---

## Trace Capture

The trace capture mechanism hooks directly into the generation loop. Rather than executing standard text decoding during latent spans, `LatentRecordingEngine` records activation vectors, evaluates their proximity to vocabulary embeddings, and tracks step-level metrics such as cosine similarity and top-$k$ candidate tokens.

For complete implementation details, data models (`HybridTrace`, `Segment`, `LatentStep`), and extraction workflows, see [Trace Capture API](#6.1).

*Sources: [interpretable_latent_mode/README.md:110-126](), [interpretable_latent_mode/__init__.py:5-7]()*

---

## Rendering and Output Formats

Once a `HybridTrace` is captured, it can be rendered into terminal-friendly text or fully self-contained HTML reports featuring dark/light themes, readability heatmaps, hover candidate inspection, and collapsible step tables [interpretable_latent_mode/README.md:26-33](). 

For complete documentation on terminal formatting, HTML templates, readability shading, and CLI flags, see [HTML and Terminal Rendering](#6.2).

*Sources: [interpretable_latent_mode/README.md:20-33](), [interpretable_latent_mode/__init__.py:5-7]()*

---

# Page: Trace Capture API

# Trace Capture API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interpretable_latent_mode/trace.py](interpretable_latent_mode/trace.py)

</details>



The Trace Capture API bridges the opaque latent reasoning steps of a `HybridAgent` with human-readable token space. Located in `interpretable_latent_mode/trace.py`, this subsystem executes questions through a specialized generation engine, records every latent input vector, maps latent representations to nearest-token embeddings via nearest-neighbor lookup, and structures the trajectory into interleaved text, latent, tool-call, observation, and answer segments.

Sources: [interpretable_latent_mode/trace.py:1-5]()

---

## 1. Data Model (`HybridTrace`, `Segment`, `LatentStep`)

The trace data model represents hybrid generation outputs as a hierarchical collection of typed segments and steps.

- **`LatentStep`**: Represents a single step within a latent span, storing its index, nearest token string, vocabulary token id, cosine similarity score, and a list of alternative candidate tokens (`interpretable_latent_mode/trace.py:40-47`).
- **`Segment`**: Represents a distinct block in the trajectory. Its `kind` attribute can be `"text"`, `"latent"`, `"tool_call"`, `"tool_result"`, or `"answer"`. Latent segments store a list of `LatentStep` items alongside exit-anchor metadata (`exit`) and aggregated pseudo-text (`pseudo_text`) (`interpretable_latent_mode/trace.py:49-57`).
- **`HybridTrace`**: The top-level container for a complete execution sample. It holds the `question`, list of `Segment` objects, final `prediction`, execution `stats`, generation `settings`, `model` identifier, and `sample_idx` (`interpretable_latent_mode/trace.py:59-74`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["HybridTraceOutput"]
        B["LatentThoughtSpans"]
        C["NearestTokenCandidates"]
    end
    subgraph "CodeEntitySpace"
    direction TB
        HT["HybridTrace\n(interpretable_latent_mode/trace.py:59)"] -->|contains| SG["Segment\n(interpretable_latent_mode/trace.py:49)"]
        SG -->|contains| LS["LatentStep\n(interpretable_latent_mode/trace.py:40)"]
        LS -->|stores| CD["candidates\n(list[tuple[str, int, float]])"]
    end
    A --> HT
    B --> SG
    C --> LS

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping natural language tracing concepts to `HybridTrace`, `Segment`, and `LatentStep` classes.*

Sources: [interpretable_latent_mode/trace.py:40-74]()

---

## 2. Latent Recording Engine (`LatentRecordingEngine`)

To capture latent activations during inference, the `LatentRecordingEngine` subclasses `HybridGenerationEngine` with `record_latent_readout=True` enabled (`interpretable_latent_mode/trace.py:77-81`).

It maintains a per-row tracking structure (`self.spans`) that records incoming latent vectors whenever a latent span is opened or stepped through:
- `_on_latent_span_opened(row: RowState)`: Initializes a new tensor list for a newly opened latent span at `row.idx` (`interpretable_latent_mode/trace.py:84-85`).
- `_record_latent_vec(row: RowState, injected_row: torch.Tensor)`: Detaches, flattens, and clones each injected latent vector, appending it to the active span container (`interpretable_latent_mode/trace.py:87-89`).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    direction TB
        HGE["HybridGenerationEngine\n(hybrid_agent/engine.py)"] -->|subclassed by| LRE["LatentRecordingEngine\n(interpretable_latent_mode/trace.py:77)"]
        LRE -->|_on_latent_span_opened| RS["RowState\n(hybrid_agent/engine.py)"]
        LRE -->|_record_latent_vec| IV["torch.Tensor\n(injected_latent_vector)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Inheritance and vector capture in `LatentRecordingEngine`.*

Sources: [interpretable_latent_mode/trace.py:77-89]()

---

## 3. Parsing and Inspection (`inspect()` and `parse_segments()`)

The primary entry point for live debugging and tracing is the `inspect()` function. It initializes a `LatentRecordingEngine`, executes generation across one or more samples, performs latent readout over recorded vector tensors, and constructs `HybridTrace` instances.

```python
from interpretable_latent_mode.trace import inspect, GENERATION_DEFAULTS

traces = inspect(
    model,
    tokenizer,
    question="Solve 2x + 5 = 15",
    device=device,
    tool_executor=executor,
    num_samples=1,
)
```

### Key Functions
- **`parse_segments(output: str, spans: list[Segment] | None)`**: Uses regular expressions (`_SEGMENT_RE`) to parse raw text tokens and markup tags (`<latent>`, `<search>`, `<python>`, `<result>`, `<answer>`), interleaving them with recorded latent spans (`interpretable_latent_mode/trace.py:91-115`).
- **`inspect(...)`**: Sets up generation defaults (`GENERATION_DEFAULTS`, `interpretable_latent_mode/trace.py:24-37`), runs the engine, extracts input embeddings from `model.backbone.get_input_embeddings().weight`, invokes `latent_readout()` for vector translation, and returns a list of `HybridTrace` objects (`interpretable_latent_mode/trace.py:130-172`).

Sources: [interpretable_latent_mode/trace.py:17-172]()

---

## 4. Offline Reconstruction (`trace_from_record()`)

When inspecting traces from pre-computed batch inference outputs (such as those generated by `hybrid_inference.run_batch`), full continuous tensor activations are unavailable, but span pseudo-text summaries remain accessible.

The `trace_from_record(record: dict)` function reconstructs a lightweight `HybridTrace` directly from a JSON record dictionary:
- Extracts latent readouts from `record.get("latent_readouts", [])` (`interpretable_latent_mode/trace.py:177-180`).
- Parses raw output text via `parse_segments()` (`interpretable_latent_mode/trace.py:184`).
- Extracts final predictions and builds execution statistics (`interpretable_latent_mode/trace.py:182-186`).

Sources: [interpretable_latent_mode/trace.py:175-186]()

---

# Page: HTML and Terminal Rendering

# HTML and Constitution / Rendering (Section 6.2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interpretable_latent_mode/__main__.py](interpretable_latent_mode/__main__.py)
- [interpretable_latent_mode/render.py](interpretable_latent_mode/render.py)

</details>



### Purpose and Scope
This page details the rendering subsystem of `interpretable_latent_mode`, which transforms raw `HybridTrace` and `Segment` execution telemetry into user-facing formats: a fully interactive, responsive HTML report (`render_html`) and a color-coded terminal view (`render_text`). It covers command-line interface (CLI) argument parsing, configuration defaults, theme toggles, readability shading via cosine similarity, nearest-token candidate hovers, and execution paths managed by `interpretable_latent_mode/__main__.py`.

---

## 1. CLI Flags and Execution Flow (`__main__.py`)

The entry point for Interpretable Latent Mode is defined in `interpretable_latent_mode/__main__.py`. It provides a CLI that can either execute questions through a live `HybridAgentModel` checkpoint or process pre-computed batch inference JSONL records.

```
graph TD
    A["UserCommand"] --> B["parse_args() [interpretable_latent_mode/__main__.py:24-47]"]
    B --> C{"Model Provided?"}
    C -->|Yes| D["load_hybrid_agent() [interpretable_latent_mode/__main__.py:63]"]
    C -->|No| E["Load JSONL Records [interpretable_latent_mode/__main__.py:80-84]"]
    D --> F["inspect() [interpretable_latent_mode/__main__.py:74]"]
    E --> G["trace_from_record() [interpretable_latent_mode/__main__.py:84]"]
    F --> H{"Output Path Set?"}
    G --> H
    H -->|Yes| I["render_html() [interpretable_latent_mode/__main__.py:89]"]
    H -->|No| J["render_text() [interpretable_latent_mode/__main__.py:97]"]
```
Sources: `interpretable_latent_mode/__main__.py:24-102`

The CLI parses several key options using `argparse.ArgumentParser` [interpretable_latent_mode/__main__.py:25]:
- `--model`: Path to a local checkpoint or Hugging Face model identifier. If omitted, `--input` must point to pre-computed JSONL records [interpretable_latent_mode/__main__.py:26].
- `--question`: A single natural language prompt for interactive inspection [interpretable_latent_mode/__main__.py:27].
- `--input`: Path to a JSONL file containing questions or batch inference outputs [interpretable_latent_mode/__main__.py:28].
- `--output`: File path for the generated HTML report. If omitted, terminal rendering is used [interpretable_latent_mode/__main__.py:29].
- `--readout_top_k`: Number of nearest-token candidates retained per latent step (default: 5) [interpretable_latent_mode/__main__.py:31].
- `--show_steps`: Terminal flag to list the nearest token for every latent step [interpretable_latent_mode/__main__.py:34].
- `--no_color`: Disables ANSI color escapes in terminal output [interpretable_latent_mode/__main__.py:35].
- `--open`: Automatically opens the generated HTML report in a web browser [interpretable_latent_mode/__main__.py:36].

Sources: `interpretable_latent_mode/__main__.py:24-47`

---

## 2. HTML Report Generation (`render.py`)

When an `--output` path is specified, `render_html()` generates a self-contained, responsive HTML file comprising CSS variables, embedded JavaScript for theme toggling and collapsible steps, and trace cards [interpretable_latent_mode/render.py:1-105].

```
graph TD
    A["HybridTrace List"] --> B["render_html() [interpretable_latent_mode/render.py]"]
    B --> C["_CSS & _JS Ingestion [interpretable_latent_mode/render.py:23-105]"]
    B --> D["Trace Card Generation [interpretable_latent_mode/render.py:65-66]"]
    D --> E["Modebar & Chips [interpretable_latent_mode/render.py:69-75]"]
    D --> F["Segment Rendering _latent_html() [interpretable_latent_mode/render.py:122]"]
    F --> G["Candidate Tables & Tool Call Blocks [interpretable_latent_mode/render.py:84-93]"]
    G --> H["Self-Contained HTML Output"]
```
Sources: `interpretable_latent_mode/render.py:1-123`

The HTML template supports both light and dark themes using native CSS media queries (`prefers-color-scheme`) and manual `data-theme` attribute toggling (`toggleTheme()`) [interpretable_latent_mode/render.py:32-45, 100-104]. Each trace is rendered inside a styled `.trace` card containing question metadata, model configuration chips, mode proportion bars (`.modebar`), and sequential execution segments (`.seg`) [interpretable_latent_mode/render.py:65-87].

Sources: `interpretable_latent_mode/render.py:23-96`

---

## 3. Readability Shading and Candidate Hovers

Latent segments are visualized as pseudo-text streams where individual tokens feature dynamic visual styling based on readability metrics [interpretable_latent_mode/render.py:1, 80-83]. 

- **Readability Computation**: The helper `_readability(seg)` computes the average cosine similarity score across all steps in a segment:
  $$\text{readability} = \frac{1}{|S|} \sum_{s \in S} s.\text{cosine}$$
  If no steps are present, it returns `None` [interpretable_latent_mode/render.py:116-119].
- **Shading Variables**: In the HTML output, individual tokens (`.tok`) are styled with an inline background opacity derived from the step cosine value via CSS custom properties (`--c`), mapped to an RGBA latent token color (`--latent-tok`) [interpretable_latent_mode/render.py:83]:
  ```css
  .tok { border-radius: 3px; padding: 1px 0; background: rgba(var(--latent-tok), calc(var(--c, 0) * 0.35)); cursor: help; }
  ```
- **Candidate Hovers & Tables**: Each latent step stores alternative nearest-token candidates retrieved during readout. Users can inspect these candidates via expandable details (`details.steps`) containing a structured `.steps` table that lists candidates, probabilities, and similarity scores [interpretable_latent_mode/render.py:88-94].

Sources: `interpretable_latent_mode/render.py:80-94, 116-123`

---

## 4. Terminal Text Rendering (`render_text`)

When `--output` is omitted, `main()` iterates through traces and passes each to `render_text()` [interpretable_latent_mode/__main__.py:96-98]. 

- **Color Support**: Controlled via the `color` parameter (negated by `--no_color`), utilizing ANSI escape sequences to delineate text modes, latent reasoning steps, tool invocations, observations, and final answers.
- **Step Expansion**: Controlled via the `show_steps` flag, which prints the nearest token decomposition for every latent step directly to the terminal standard output [interpretable_latent_mode/__main__.py:34, 97].

Sources: `interpretable_latent_mode/__main__.py:34-35, 96-98`

---

## Sources
- `interpretable_latent_mode/__main__.py`
- `interpretable_latent_mode/render.py`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hybrid_agent/README.md](hybrid_agent/README.md)
- [hybrid_rl/README.md](hybrid_rl/README.md)
- [hybrid_sft/README.md](hybrid_sft/README.md)
- [interpretable_latent_mode/README.md](interpretable_latent_mode/README.md)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions, conceptual explanations, and codebase mappings for HybridAgent-specific terminology. It covers core architectural components, generation mechanics, inspection utilities, training stages, and execution control parameters utilized across `hybrid_agent/`, `hybrid_sft/`, `hybrid_rl/`, and `interpretable_latent_mode/`.

Sources: [README.md:20-23](), [hybrid_agent/README.md:5-14]()

---

## 1. Core Architectural Concepts

### HybridLink
A lightweight residual adapter module that maps last-layer hidden states of the LLM backbone back into the input-embedding space. This enables the model to transition seamlessly from text generation to internal latent reasoning without decoding discrete tokens.
* **Code Entity**: `HybridLink` class defined in `hybrid_agent/hybridlink.py` (referenced via `hybrid_agent/model.py`).

### Latent Mode
A decoding-free operational state where the model performs multi-step internal reasoning. Instead of sampling discrete tokens from a vocabulary distribution, the hidden states produced by the backbone are transformed via `HybridLink` and fed directly back as continuous input embeddings for subsequent forward passes.
* **Code Entity**: Managed by `HybridGenerationEngine` in `hybrid_agent/engine.py`.

### Entry and Exit Anchors
Special syntactic tokens (`<latent>` and `</latent>`) that signal the boundaries of a latent reasoning span. The backbone learns to emit the entry anchor to switch into latent mode and emits or triggers the exit anchor to terminate latent execution and resume text mode.
* **Code Entity**: Anchor registration and handling implemented in `hybrid_agent/model.py` and prompted via `hybrid_agent/prompts.py`.

### Working Memory
The complete contextual accumulator carrying multi-turn histories consisting of interleaved text tokens, latent thought spans, tool execution blocks, and external tool observations (`<result>`). Working memory ensures cross-turn persistence of the hybrid agent's complete state.
* **Code Entity**: Integrated state tracking in `HybridGenerationEngine` (`hybrid_agent/engine.py`).

```mermaid
graph TD
    sub5[""Natural_Language_Space: Hybrid Core Components""]
    A[""HybridLink Adapter""] -->|Maps hidden states| B[""Input-Embedding Space""]
    C[""Latent Mode""] -->|Continuous feed| A
    D[""Entry/Exit Anchors""] -->|Controls switch| C
    E[""Working Memory""] -->|Persists across turns| C

    sub6[""Code_Entity_Space: Module Mapping""]
    F[""hybrid_agent/hybridlink.py:HybridLink""] -->|Implements| A
    G[""hybrid_agent/engine.py:HybridGenerationEngine""] -->|Manages| C
    H[""hybrid_agent/model.py:AnchorRegistration""] -->|Handles| D
    I[""hybrid_agent/engine.py:WorkingMemory""] -->|Stores| E
```
*Sources: [README.md:20-22](), [hybrid_agent/README.md:5-13](), [hybrid_sft/README.md:12-14]()*

---

## 2. Readout and Inspection Mechanics

### Pseudo-Text Readout
An interpretable visualization mechanism where continuous latent hidden states are projected onto the nearest token embeddings in the vocabulary using cosine similarity or Euclidean distance, rendering latent thoughts human-readable without running actual text decoding.
* **Code Entity**: Implemented via `readout.py` and `LatentRecordingEngine` (`interpretable_latent_mode/`).

### Readability
A numerical metric (ranging from $0$ to $1$) calculated as the cosine similarity between a latent step's projected hidden state and its nearest vocabulary token embedding. High readability indicates that the latent representation is sharply clustered around coherent language concepts.
* **Code Entity**: Computed during inspection routines in `interpretable_latent_mode/README.md`.

Sources: [README.md:20-21](), [interpretable_latent_mode/README.md:3-6]()

---

## 3. Training and Optimization Paradigms

### Exact Rollout Replay
An optimization technique used during reinforcement learning where trajectories sampled during the rollout phase are replayed exactly in embedding space during policy updates, calculating log-probabilities without re-running full generation steps.
* **Code Entity**: Implemented in `hybrid_rl/` training loops (`hybrid_rl/train.py`).

### Format Activation
The first stage of supervised fine-tuning where the pre-trained backbone is trained via cross-entropy loss on hybrid trajectories to learn correct syntax placement, specifically when to emit entry and exit anchors (`<latent>` / `</latent>`).
* **Code Entity**: Training stage configuration (`format_activation`) in `hybrid_sft/` (`hybrid_sft/README.md`).

### Self-Conditioned SFT
The third and final stage of supervised fine-tuning where both the backbone and `HybridLink` are trained jointly on the model's own generated latent inputs, effectively closing the train-inference distribution gap.
* **Code Entity**: Training stage configuration (`self_conditioned`) in `hybrid_sft/` (`hybrid_sft/model.py`).

```mermaid
graph TD
    sub7[""Natural_Language_Space: Training Paradigms""]
    J[""Format Activation""] -->|Learns anchor placement| K[""Backbone Cross-Entropy""]
    L[""Self-Conditioned SFT""] -->|Joint optimization| M[""Backbone plus HybridLink""]
    N[""Exact Rollout Replay""] -->|Embedding re-evaluation| O[""Policy Gradient Update""]

    sub8[""Code_Entity_Space: Training Modules""]
    P[""hybrid_sft/train.py:format_activation""] -->|Executes| K
    Q[""hybrid_sft/train.py:self_conditioned""] -->|Executes| M
    R[""hybrid_rl/train.py:ExactRolloutReplay""] -->|Executes| O
```
*Sources: [hybrid_sft/README.md:10-15](), [hybrid_rl/README.md:3-8]()`

---

## 4. Execution Control and Diagnostics

### End Reason (`end_reason`)
A diagnostic string field returned by a generation row indicating why a particular rollout terminated. Common values include `eos` (natural end-of-sequence), step limits reached, or tool constraint caps triggered.
* **Code Entity**: `row_result()` reporting methods in `hybrid_agent/engine.py`.

### Tool Caps
Resource limitation parameters (`max_tool_calls`, `max_search_calls`, `max_python_calls`) that restrict the total number of tool invocations an agent can execute per trajectory or turn, preventing infinite loops or excessive API usage.
* **Code Entity**: Engine configuration constraints in `hybrid_agent/README.md` and `hybrid_rl/config.py`.

Sources: [hybrid_agent/README.md:40-42](), [hybrid_rl/README.md:33-37]()