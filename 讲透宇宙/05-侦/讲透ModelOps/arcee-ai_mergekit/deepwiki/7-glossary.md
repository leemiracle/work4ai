<!-- source: DeepWiki mcp.deepwiki.com · repo arcee-ai/mergekit · page 7 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mergekit/_data/architectures/afmoe_partial.json](mergekit/_data/architectures/afmoe_partial.json)
- [mergekit/_data/architectures/glm4moe.json](mergekit/_data/architectures/glm4moe.json)
- [mergekit/architecture/__init__.py](mergekit/architecture/__init__.py)
- [mergekit/architecture/auto.py](mergekit/architecture/auto.py)
- [mergekit/architecture/moe_defs.py](mergekit/architecture/moe_defs.py)
- [mergekit/card.py](mergekit/card.py)
- [mergekit/common.py](mergekit/common.py)
- [mergekit/evo/actors.py](mergekit/evo/actors.py)
- [mergekit/evo/strategy.py](mergekit/evo/strategy.py)
- [mergekit/graph.py](mergekit/graph.py)
- [mergekit/io/tensor_writer.py](mergekit/io/tensor_writer.py)
- [mergekit/merge_methods/__init__.py](mergekit/merge_methods/__init__.py)
- [mergekit/merge_methods/generalized_task_arithmetic.py](mergekit/merge_methods/generalized_task_arithmetic.py)
- [mergekit/merge_methods/sce.py](mergekit/merge_methods/sce.py)
- [mergekit/options.py](mergekit/options.py)
- [mergekit/scripts/evolve.py](mergekit/scripts/evolve.py)
- [mergekit/scripts/tokensurgeon.py](mergekit/scripts/tokensurgeon.py)
- [mergekit/sparsify.py](mergekit/sparsify.py)
- [mergekit/tokenizer/build.py](mergekit/tokenizer/build.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_sparsify.py](tests/test_sparsify.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and abbreviations used throughout MergeKit. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the toolkit.

## Merge Methods & Jargon

Terminology related to the mathematical algorithms used to combine model weights.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Task Vector** | The difference between a fine-tuned model's weights and its base model's weights ($W_{ft} - W_{base}$). | [mergekit/merge_methods/generalized_task_arithmetic.py:217-217]() |
| **Sparsification** | The process of removing (zeroing out) weights from a task vector based on a criteria (e.g., magnitude) to reduce interference. | [mergekit/sparsify.py:178-185]() |
| **Density** | A parameter (0.0 to 1.0) defining the fraction of weights to retain during sparsification. | [mergekit/merge_methods/generalized_task_arithmetic.py:63-63]() |
| **Consensus** | A method (e.g., `count`, `sum`) used to resolve conflicting signs in task vectors across multiple models. | [mergekit/merge_methods/generalized_task_arithmetic.py:23-26]() |
| **SLERP** | Spherical Linear Interpolation. Used to interpolate between two vectors while preserving the geometric properties of the hypersphere. | [mergekit/merge_methods/__init__.py:4-4]() |
| **Frankenmerging** | Informally used to describe "Passthrough" merges where layers from different models are stacked sequentially. | [README.md:53-53]() |

**Sources:** [mergekit/merge_methods/generalized_task_arithmetic.py:23-220](), [mergekit/sparsify.py:10-20](), [README.md:53-53]()

---

## Architecture Concepts

Terms used by the system to identify and map the internal structure of various LLM families.

*   **ModelArchitecture**: A high-level definition of a model's structure, mapping logical components to `ModuleDefinition` objects. [mergekit/architecture/base.py:14-18]()
*   **WeightInfo**: Metadata about a specific tensor, including its name, whether it is an embedding, and its tied/alias names. [mergekit/architecture/base.py:17-17]()
*   **JSON Architecture**: Static definitions stored in `mergekit/_data/architectures/` used to support model families like Llama, Mistral, and Qwen. [mergekit/architecture/json_definitions.py:19-19]()
*   **Architecture Crime**: A user-enabled state (`--allow-crimes`) that permits merging models with mismatched architectures. [mergekit/options.py:19-19]()

### Natural Language to Code Entity Space: Architecture
The following diagram illustrates how MergeKit translates a high-level model request into specific code objects.

```mermaid
graph TD
    subgraph "Natural Language / Config Space"
        UserConfig["'mistral' model_type in YAML"]
    end

    subgraph "Code Entity Space"
        arch_info_for_config["arch_info_for_config()"]
        NAME_TO_ARCH["NAME_TO_ARCH (registry)"]
        ModelArchitecture["ModelArchitecture (Class)"]
        ModuleArchitecture["ModuleArchitecture (Class)"]
        WeightInfo["WeightInfo (Class)"]
    end

    UserConfig --> arch_info_for_config
    arch_info_for_config --> NAME_TO_ARCH
    NAME_TO_ARCH --> ModelArchitecture
    ModelArchitecture --> ModuleArchitecture
    ModuleArchitecture --> WeightInfo
```
**Sources:** [mergekit/architecture/__init__.py:36-84](), [mergekit/architecture/base.py:11-18](), [mergekit/options.py:19-19]()

---

## IO & Execution System

Terms related to how MergeKit handles large tensors without exceeding system memory.

*   **Lazy Loading**: A technique where tensors are only read from disk when required for a specific task and flushed immediately after use. [README.md:51-51]()
*   **TensorWriter**: The class responsible for sharding and saving the final merged model to disk, supporting both `bin` and `safetensors` formats. [mergekit/io/tensor_writer.py:17-17]()
*   **Task Graph**: A Directed Acyclic Graph (DAG) where nodes are `Task` objects representing discrete operations (Load, Merge, Save). [mergekit/graph.py:14-14]()
*   **Shard**: A single file containing a subset of the model's weights. Controlled by `out_shard_size`. [mergekit/io/tensor_writer.py:20-20]()

### Natural Language to Code Entity Space: IO Flow
This diagram maps the process of weight manipulation to the specific classes handling the data.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Load["'Load Weight'"]
        Compute["'Merge Tensors'"]
        Save["'Save to Disk'"]
    end

    subgraph "Code Entity Space"
        LazyTensorLoader["LazyTensorLoader.get_tensor()"]
        GTATask["GTATask.execute()"]
        TensorWriter["TensorWriter.save_tensor()"]
        FinalizeModel["FinalizeModel (Task)"]
    end

    Load --> LazyTensorLoader
    LazyTensorLoader --> GTATask
    GTATask --> TensorWriter
    TensorWriter --> FinalizeModel
```
**Sources:** [mergekit/io/tensor_writer.py:17-133](), [mergekit/merge_methods/generalized_task_arithmetic.py:102-119](), [mergekit/common.py:188-191]()

---

## Tokenizer & Token Surgeon

Terminology for vocabulary manipulation and transplantation.

*   **Tokenizer Transplantation**: Replacing the tokenizer of a model with a donor's, often requiring embedding approximation. [README.md:29-29]()
*   **NormalizedToken**: A standardized representation of a token used to compare vocabularies across different tokenizer implementations. [mergekit/scripts/tokensurgeon.py:28-28]()
*   **Approximation Method**: Algorithms (e.g., `omp`, `landmark_pca`) used to estimate new embedding vectors for tokens not present in the original model. [mergekit/scripts/tokensurgeon.py:70-81]()
*   **Tied Weights**: Tensors where the input embedding and output (LM Head) weights are shared/aliased. [mergekit/scripts/tokensurgeon.py:132-137]()

**Sources:** [mergekit/scripts/tokensurgeon.py:27-81](), [mergekit/scripts/tokensurgeon.py:132-137]()

---

## Evolutionary Optimization

Vocabulary used in the `mergekit-evolve` workflow.

*   **Genome**: A set of merge parameters (weights, densities, etc.) being optimized.
*   **CMA-ES**: Covariance Matrix Adaptation Evolution Strategy; the primary algorithm used for finding optimal merge configurations. [pyproject.toml:35-35]()
*   **ActorPool**: A system for distributed evaluation of model performance across multiple processes or Ray nodes.
*   **Token Basis**: A reduced-rank representation of the embedding space used during evolutionary token surgery. [mergekit/scripts/tokensurgeon.py:38-38]()

**Sources:** [pyproject.toml:35-35](), [mergekit/scripts/tokensurgeon.py:38-38]()