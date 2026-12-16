<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [analysis.ipynb](analysis.ipynb)
- [prepare.py](prepare.py)
- [program.md](program.md)
- [train.py](train.py)

</details>



This page provides a high-level overview of the specialized terminology, quantitative metrics, and architectural concepts used within the `autoresearch` codebase. It serves as a bridge between natural language research goals and the underlying Python implementation.

## Overview of the Research Environment

The `autoresearch` system operates as an autonomous loop where an AI agent modifies a training script, executes it, and decides whether to keep or discard the changes based on a fixed set of criteria.

### System Interaction Diagram

This diagram illustrates how high-level research concepts map to specific files and functions within the codebase.

**Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Research Goal"]
        B["Experiment Idea"]
        C["Success Metric"]
        D["Research History"]
    end

    subgraph "Code Entity Space"
        A --> E["program.md"]
        B --> F["train.py"]
        C --> G["prepare.py:evaluate_bpb()"]
        D --> H["results.tsv"]
        
        F -- "modifies" --> I["GPT class"]
        F -- "modifies" --> J["MuonAdamW optimizer"]
        G -- "outputs" --> K["val_bpb"]
    end
```
Sources: [README.md:11-17](), [program.md:21-33](), [prepare.py:280-310](), [train.py:381-420]()

---

## Metrics and Optimization Terms

Quantitative evaluation is the core of the autonomous decision-making process. The system relies on a single ground-truth metric and a set of performance indicators to determine if an architectural change is beneficial.

*   **val_bpb**: Validation Bits Per Byte. The primary success metric defined in `prepare.py` [prepare.py:280-310](). It measures how efficiently the model compresses validation data, independent of the vocabulary size.
*   **Frontier**: The "Running best" result achieved so far [analysis.ipynb:112-114](). In Git terms, this is the head of the active research branch [program.md:103-104]().
*   **Keep Rate**: The ratio of `KEEP` status experiments to total decided experiments (`KEEP` + `DISCARD`) [analysis.ipynb:46-51]().
*   **Time Budget**: A strictly enforced 5-minute wall-clock limit for training, ensuring that improvements are measured by their efficiency within a fixed compute window [prepare.py:31]().
*   **MFU**: Model Flops Utilization. A measure of hardware efficiency calculated during the training loop [train.py:560-575]().

For detailed definitions and the mathematical basis of these terms, see **[Metrics and Optimization Terms](#10.1)**.

### Performance Tracking Mapping

**Metric Space to Code Implementation**
```mermaid
graph LR
    subgraph "Metric Concepts"
        M1["val_bpb"]
        M2["Peak VRAM"]
        M3["MFU"]
        M4["Time Budget"]
    end

    subgraph "Code Implementation"
        M1 --- C1["prepare.py:evaluate_bpb"]
        M2 --- C2["train.py:torch.cuda.max_memory_allocated"]
        M3 --- C3["train.py:mfu_percent logic"]
        M4 --- C4["prepare.py:TIME_BUDGET"]
    end
```
Sources: [prepare.py:30-32](), [train.py:560-580](), [analysis.ipynb:75-78]()

---

## Architecture and System Terms

The `autoresearch` codebase utilizes a modern transformer architecture with several non-standard components designed for high-efficiency training on single GPUs.

*   **Muon**: A specialized optimizer used for internal matrix parameters, implemented within the `MuonAdamW` class [train.py:381-420]().
*   **ResFormer / Value Embedding**: An architectural feature where values are mixed with input-dependent gates, appearing in `CausalSelfAttention` [train.py:84-87]() and the `value_embeds` dictionary in the `GPT` class [train.py:139-142]().
*   **Window Pattern**: A configuration for attention masks (e.g., "SSSL" for Sliding/Sliding/Sliding/Long) defined in `GPTConfig` [train.py:40]() and computed via `_compute_window_sizes` [train.py:202-210]().
*   **Simplicity Criterion**: A human-provided heuristic in `program.md` [program.md:37-38]() that instructs the agent to favor cleaner code over marginal performance gains.
*   **Agent Lifecycle**: The state transitions an experiment undergoes: `commit` -> `run` -> `extract` -> `keep`/`discard`/`crash` [program.md:94-104]().

For a deep dive into the transformer implementation and the specific research jargon used in `program.md`, see **[Architecture and System Terms](#10.2)**.

### Architectural Component Reference

| Term | Code Pointer | Role |
| :--- | :--- | :--- |
| **MuonAdamW** | [train.py:381-420]() | Hybrid optimizer for matrices and other parameters |
| **RoPE** | [train.py:183-200]() | Rotary Positional Embeddings precomputation |
| **Window Pattern** | [train.py:40]() | Attention span configuration in `GPTConfig` |
| **Best-fit Packing** | [prepare.py:257-278]() | Dataloader logic to minimize padding tokens |
| **rustbpe** | [prepare.py:161-163]() | Fast BPE tokenizer training backend |
| **Q/K Norm** | [train.py:91]() | RMS normalization applied to Query and Key tensors |

Sources: [train.py:33-142](), [prepare.py:161-278](), [program.md:37-40]()

---

