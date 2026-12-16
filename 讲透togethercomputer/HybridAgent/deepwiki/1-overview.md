<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/HybridAgent · page 1 Overview · fetched 2026-12-02 -->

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

