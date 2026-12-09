<!-- source: DeepWiki mcp.deepwiki.com · repo arcee-ai/mergekit · page 6 Advanced Usage · fetched 2026-11-28 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)
- [mergekit/multigpu_executor.py](mergekit/multigpu_executor.py)

</details>



This page covers advanced usage scenarios and capabilities of MergeKit that go beyond basic model merging. These features enable more sophisticated workflows, specialized model transformations, and high-performance execution. For basic usage, refer to [Quick Start Guide](#1.2).

## Performance and Resource Optimization

MergeKit is designed to handle "unreasonably elaborate merges" in resource-constrained situations [README.md:7-7](). It uses an out-of-core approach with lazy loading of tensors to minimize memory footprint [README.md:51-51]().

### Multi-GPU Execution
For large-scale merges, the `MultiGPUExecutor` class allows distributing computational tasks across multiple accelerators [mergekit/multigpu_executor.py:40-58](). It analyzes the task graph and partitions it into leading (main thread), parallel (GPU-distributed), and trailing tasks [mergekit/multigpu_executor.py:51-52]().

Key performance flags for `mergekit-yaml`:
- `--multi-gpu`: Enables parallel execution across available GPUs [mergekit/multigpu_executor.py:86-86]().
- `--low-cpu-memory`: Reduces RAM usage during the merge process.
- `--write-threads`: Controls the number of threads used for writing output shards [mergekit/options.py:46-46]().

For detailed tuning, see [Multi-GPU and Performance Tuning](#6.1).

## Advanced Command-Line Tools

MergeKit provides several specialized entry points for complex model surgery and optimization.

### Mixture of Experts (MoE)
The `mergekit-moe` tool allows for "sparse upcycling" of dense models into a MoE architecture [README.md:54-54](). It supports various gating modes, including `hidden_states` (computed from positive prompts), `random`, and `cheap_embed` [mergekit/scripts/moe.py:20-85]().

### LoRA Extraction
The `mergekit-extract-lora` script performs SVD-based low-rank decomposition to extract the difference between a fine-tuned model and its base as a PEFT adapter [README.md:357-364]().

### Evolutionary Optimization
The `mergekit-evolve` command implements evolutionary algorithms (like CMA-ES) to search for optimal merge parameters (weights, densities) based on evaluation scores [README.md:370-371]().

### Multi-Stage Merging
For workflows where the output of one merge is the input to another, `mergekit-multi` (and the `mergekit-multimerge` script) handles complex dependency graphs between multiple merge YAMLs [mergekit/scripts/multimerge.py:28-61]().

## Integration with Code Entities

The following diagrams illustrate how high-level advanced features map to specific classes and modules within the MergeKit codebase.

### Task Execution Architecture
Title: Multi-GPU Task Distribution Flow
```mermaid
graph TD
    subgraph "User Space"
        YAML["YAML Config"]
    end

    subgraph "Planning Phase"
        MP["MergePlanner"]
        TG["Task Graph (graph.py)"]
    end

    subgraph "Execution Phase (multigpu_executor.py)"
        MGE["MultiGPUExecutor"]
        LMT["Leading Main Tasks"]
        PT["Parallel Tasks (Islands)"]
        TMT["Trailing Main Tasks"]
    end

    subgraph "Hardware"
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        CPU["System RAM / Disk"]
    end

    YAML --> MP
    MP --> TG
    TG --> MGE
    MGE --> LMT
    LMT --> CPU
    MGE --> PT
    PT --> GPU0
    PT --> GPU1
    MGE --> TMT
    TMT --> CPU
```
Sources: [mergekit/multigpu_executor.py:40-130](), [mergekit/graph.py:29-35]()

### Model Card Generation Flow
Title: Metadata and Documentation Logic
```mermaid
graph LR
    subgraph "Code Entities (card.py)"
        GC["generate_card()"]
        GCL["generate_card_lora()"]
        ISHF["is_hf()"]
    end

    subgraph "Inputs"
        MC["MergeConfiguration"]
        MR["ModelReference"]
    end

    subgraph "Outputs"
        RM["README.md"]
    end

    MC --> GC
    MR --> ISHF
    ISHF --> GC
    GC --> RM
    GCL --> RM
```
Sources: [mergekit/card.py:140-185](), [mergekit/card.py:62-77]()

## Integration with Hugging Face

MergeKit is tightly integrated with the Hugging Face ecosystem. It uses `huggingface_hub` for repository detection and `transformers` for architecture handling [mergekit/card.py:7-9]().

- **Model Loading**: Automatically handles `trust_remote_code` and downloads models from the Hub.
- **Documentation**: The `card.py` module generates standardized `README.md` files including the YAML configuration used for the merge [mergekit/card.py:32-39]().
- **Safety**: Supports `safe_serialization` (Safetensors) for all outputs [mergekit/options.py:38-38]().

For details, see [Integration with Hugging Face](#6.3).

## Testing and Contributions

MergeKit maintains a robust test suite to ensure merge method correctness and tokenizer compatibility.

- **Pytest Suite**: Includes `test_basic_merges`, `test_tokenizer`, and `test_graph` to validate the execution engine.
- **CI Pipeline**: Uses GitHub Actions for pre-commit hooks and testing across multiple Python versions [README.md:4-4]().
- **Contribution**: Developers are encouraged to add new merge methods using the `@merge_method` decorator API [mergekit/merge_methods/sce.py:14-18]().

For details, see [Testing and Contributions](#6.4).

## Examples and Recipes

Practical applications of these advanced features—such as "Frankenmerging" (layer slicing) and complex TIES/DARE configurations—are documented with annotated YAML examples.

For details, see [Examples and Recipes](#6.2).

Sources: [README.md:1-118](), [mergekit/card.py:1-222](), [mergekit/multigpu_executor.py:1-186](), [mergekit/merge_methods/sce.py:1-73]()

---

