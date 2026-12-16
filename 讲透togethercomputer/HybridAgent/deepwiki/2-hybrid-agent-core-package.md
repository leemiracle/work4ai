<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/HybridAgent · page 2 hybrid_agent Core Package · fetched 2026-12-02 -->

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

