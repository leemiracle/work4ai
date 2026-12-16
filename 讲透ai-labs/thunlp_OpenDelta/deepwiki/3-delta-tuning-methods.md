<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenDelta · page 3 Delta Tuning Methods · fetched 2026-11-19 -->

# Delta Tuning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/notes/deltacenter.md](docs/source/notes/deltacenter.md)
- [docs/source/notes/update.md](docs/source/notes/update.md)
- [opendelta/basemodel.py](opendelta/basemodel.py)
- [opendelta/delta_models/adapter.py](opendelta/delta_models/adapter.py)
- [opendelta/delta_models/compacter.py](opendelta/delta_models/compacter.py)
- [opendelta/delta_models/lora.py](opendelta/delta_models/lora.py)
- [opendelta/delta_models/low_rank_adapter.py](opendelta/delta_models/low_rank_adapter.py)
- [opendelta/delta_models/prefix.py](opendelta/delta_models/prefix.py)

</details>



This page provides a comprehensive overview of parameter-efficient fine-tuning techniques (delta tuning methods) implemented in OpenDelta. Delta tuning methods allow for adapting pre-trained language models (PLMs) to downstream tasks using only a small subset of trainable parameters while keeping most of the original model frozen.

For information about specific delta tuning methods like LoRA or Adapter Models, see the subsections below. For implementing these methods in your own code, see [Basic Usage](#6.1).

## What is Delta Tuning?

Delta tuning refers to a family of parameter-efficient fine-tuning techniques that modify or add a small number of parameters to a pre-trained model, rather than updating all parameters as in traditional fine-tuning. This approach significantly reduces memory requirements, computation costs, and storage needs while achieving comparable performance to full fine-tuning.

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Traditional Fine-tuning"]
    A --> C["Delta Tuning"]
    
    B --> D["Update All Parameters\n(100% parameters)"]
    C --> E["Update/Add Small Parameter Set\n(<1% parameters)"]
    
    D --> F["Task-specific Model 1"]
    D --> G["Task-specific Model 2"]
    D --> H["Task-specific Model 3"]
    
    E --> I["Pre-trained Model + Delta 1"]
    E --> J["Pre-trained Model + Delta 2"]
    E --> K["Pre-trained Model + Delta 3"]
    
    classDef default font-size:14px;
    class A,B,C,D,E,F,G,H,I,J,K font-size:14px;
```

Sources: [README.md:25-27](), [opendelta/basemodel.py:11-17]()

## Categories of Delta Tuning Methods

OpenDelta implements various delta tuning methods that can be broadly categorized into two types:

```mermaid
flowchart LR
    DT["Delta Tuning Methods"] --> PA["Parameter Addition"]
    DT --> PM["Parameter Modification"]
    
    PA --> AD["Adapter"]
    PA --> PT["Prefix Tuning"]
    PA --> SP["Soft Prompt"]
    PA --> PR["Parallel Adapter"]
    
    PM --> LR["LoRA"]
    PM --> BF["BitFit"]
    PM --> CO["Compacter"]
    PM --> LA["Low-Rank Adapter"]
    
    AD --> AD1["Add bottleneck layers\nbetween existing layers"]
    PT --> PT1["Add prefix vectors\nto attention layers"]
    SP --> SP1["Add trainable tokens\nto input embeddings"]
    
    LR --> LR1["Low-rank decomposition\nof weight matrices"]
    BF --> BF1["Only update bias terms"]
    CO --> CO1["Hypercomplex multiplication\nfor parameter efficiency"]
    LA --> LA1["Low-rank bottleneck\nadapter architecture"]
    
    classDef default font-size:12px;
```

Sources: [opendelta/delta_models/lora.py:67-88](), [opendelta/delta_models/adapter.py:180-203](), [opendelta/delta_models/prefix.py:484-516](), [opendelta/delta_models/compacter.py:173-218](), [opendelta/delta_models/low_rank_adapter.py:119-154]()

### Parameter Addition Methods

These methods introduce new trainable parameters to the model while keeping the original parameters frozen:

1. **Adapter**: Inserts small bottleneck modules with down-projection and up-projection layers after certain transformer layers.
2. **Prefix Tuning**: Adds trainable prefix vectors to the keys and values in attention layers.
3. **Soft Prompt**: Adds trainable tokens to the input embedding layer.

### Parameter Modification Methods

These methods modify a subset of the original model parameters:

1. **LoRA (Low-Rank Adaptation)**: Approximates weight updates using low-rank decomposition matrices.
2. **BitFit**: Only updates the bias terms of the model.
3. **Compacter**: Uses hypercomplex multiplication to create parameter-efficient adapter modules.
4. **Low-Rank Adapter**: Combines adapter architecture with low-rank parameterization.

## Implementation Architecture

All delta tuning methods in OpenDelta are implemented as subclasses of the `DeltaBase` class, with a consistent interface for applying modifications to backbone models.

```mermaid
classDiagram
    DeltaBase <|-- LoraModel
    DeltaBase <|-- AdapterModel
    DeltaBase <|-- PrefixModel
    DeltaBase <|-- CompacterModel
    DeltaBase <|-- LowRankAdapterModel
    DeltaBase <|-- BitFitModel
    
    class DeltaBase {
        +delta_type: str
        +default_modified_modules: List[str]
        +backbone_model: nn.Module
        +modified_modules: List[str]
        +add_all_delta_to_backbone()
        +update_module()
        +freeze_module()
        +mark_as_delta()
    }
    
    class LoraModel {
        +delta_type = "lora"
        +default_modified_modules = ["attn@.q@", "attn@.v@"]
        +update_module()
        +new_module_like()
    }
    
    class AdapterModel {
        +delta_type = "adapter"
        +default_modified_modules = ["attn@.proj@", "ff@.w2@"]
        +update_module()
        +new_module_like()
    }
    
    class PrefixModel {
        +delta_type = "prefix"
        +default_modified_modules = ["attn@"]
        +update_module()
        +new_module_like()
    }
```

Sources: [opendelta/basemodel.py:52-214](), [opendelta/delta_models/lora.py:68-96](), [opendelta/delta_models/adapter.py:180-196](), [opendelta/delta_models/prefix.py:484-520]()

## Detailed Explanation of Major Delta Methods

### LoRA (Low-Rank Adaptation)

LoRA reduces the number of trainable parameters by representing weight updates with low-rank decomposition. Instead of directly modifying a weight matrix W, LoRA parameterizes its update with two low-rank matrices A and B:

```mermaid
flowchart LR
    subgraph "LoRA Structure"
        direction TB
        X["Input (x)"] --> W["Original Weight\n(frozen)"]
        X --> AB["Low-Rank Path"]
        AB --> A["Matrix A\n(r × d)"]
        A --> B["Matrix B\n(d' × r)"]
        W --> WX["W·x"]
        B --> ABX["(BA)·x"]
        WX --> ADD["+ (scaled)"]
        ABX --> ADD
        ADD --> OUT["Output"]
    end
```

In OpenDelta, LoRA is implemented as a parallel module that computes `(A^T·B)·x` and adds it to the output of the original module. By default, LoRA is applied to the query and value projections in attention layers.

Key features:
- Rank `r` controls the parameter efficiency (smaller r = fewer parameters)
- Scaling factor `alpha` adjusts the impact of the low-rank update
- No additional inference latency when merged with original weights
- Default applies to attention query and value projections

Sources: [opendelta/delta_models/lora.py:68-96](), [opendelta/delta_models/lora.py:140-163]()

### Adapter

Adapters insert small bottleneck modules after specific layers in the transformer. Each adapter consists of a down-projection to a lower dimension, a non-linearity (activation function), and an up-projection back to the original dimension, followed by a residual connection.

```mermaid
flowchart TB
    subgraph "Adapter Module"
        direction TB
        H["Hidden States\n(dimension d)"] --> DP["Down Projection\n(d → bottleneck_dim)"]
        DP --> ACT["Non-linearity\n(GELU, ReLU, etc.)"]
        ACT --> UP["Up Projection\n(bottleneck_dim → d)"]
        H --> RES["Residual Connection"]
        UP --> ADD["Add"]
        RES --> ADD
        ADD --> OUT["Output\n(dimension d)"]
    end
```

In OpenDelta, adapters are inserted after the attention projection and feed-forward layers by default. The bottleneck dimension controls the parameter efficiency.

Key features:
- `bottleneck_dim` controls the parameter efficiency (smaller = fewer parameters)
- `non_linearity` determines the activation function
- Default applies after attention projection and second feed-forward layers
- Adds residual connection for stability

Sources: [opendelta/delta_models/adapter.py:180-203](), [opendelta/delta_models/adapter.py:50-158]()

### Prefix Tuning

Prefix Tuning adds trainable vectors (prefixes) to the keys and values in each attention layer. These prefixes act as task-specific prompts that modify the attention computation.

```mermaid
flowchart LR
    subgraph "Prefix Tuning Structure"
        direction TB
        KV["Original Key-Value\nPairs"] --> CONCAT["Concatenate"]
        PKV["Trainable Prefix\nKey-Value Pairs"] --> CONCAT
        CONCAT --> ATT["Attention\nComputation"]
        Q["Query"] --> ATT
        ATT --> OUT["Output"]
    end
```

In OpenDelta, Prefix Tuning supports multiple backbone architectures (T5, GPT2, BART, BERT, RoBERTa) and can use reparameterization for better performance.

Key features:
- `prefix_token_num` determines the number of prefix vectors
- `reparameterize` option for using an MLP to generate prefixes (recommended)
- Requires modification to attention mask
- Model-specific implementations for different architectures

Sources: [opendelta/delta_models/prefix.py:484-516](), [opendelta/delta_models/prefix.py:22-383]()

### Compacter

Compacter is an extension of the adapter approach that uses hypercomplex multiplication to reduce parameters further. It parameterizes the adapter weights using PHM (Parameterized Hypercomplex Multiplication) layers.

```mermaid
flowchart TB
    subgraph "Compacter Module"
        direction TB
        H["Hidden States\n(dimension d)"] --> DP["PHM Down Projection\n(d → bottleneck_dim)"]
        DP --> ACT["Non-linearity"]
        ACT --> UP["PHM Up Projection\n(bottleneck_dim → d)"]
        H --> RES["Residual Connection"]
        UP --> ADD["Add"]
        RES --> ADD
        ADD --> OUT["Output\n(dimension d)"]
    end
```

Key features:
- Hypercomplex division factor controls parameter efficiency
- Significantly fewer parameters than standard adapters
- PHM layer parameterization for efficiency
- Similar placement to adapters within the network

Sources: [opendelta/delta_models/compacter.py:173-218](), [opendelta/delta_models/compacter.py:16-138]()

### Low-Rank Adapter

Low-Rank Adapter combines the adapter architecture with low-rank parameterization of the adapter weights. This provides a middle ground between adapters and more parameter-efficient methods.

```mermaid
flowchart TB
    subgraph "Low-Rank Adapter Module"
        direction TB
        H["Hidden States\n(dimension d)"] --> LRD["Low-Rank Down Projection\n(d → bottleneck_dim)"]
        LRD --> ACT["Non-linearity"]
        ACT --> LRU["Low-Rank Up Projection\n(bottleneck_dim → d)"]
        H --> RES["Residual Connection"]
        LRU --> ADD["Add"]
        RES --> ADD
        ADD --> OUT["Output\n(dimension d)"]
    end
```

Key features:
- Combines adapter architecture with low-rank parameterization
- `reduction_factor` controls the bottleneck dimension
- `low_rank_rank` determines the rank of the factorization
- Fewer parameters than standard adapters

Sources: [opendelta/delta_models/low_rank_adapter.py:119-154](), [opendelta/delta_models/low_rank_adapter.py:42-112]()

## Module Addressing in Delta Tuning

OpenDelta uses a name-based addressing system to target specific modules in the backbone model. This allows for flexible application of delta tuning methods to different architectures.

```mermaid
flowchart TB
    subgraph "Module Addressing System"
        direction TB
        MB["Backbone Model"] --> MA["Name-based Module\nAddressing"]
        MA --> SM["Selected Modules\nfor Modification"]
        SM --> |"Adapter"| M1["attn@.proj@"]
        SM --> |"Adapter"| M2["ff@.w2@"]
        SM --> |"LoRA"| M3["attn@.q@"]
        SM --> |"LoRA"| M4["attn@.v@"]
        SM --> |"Prefix"| M5["attn@"]
    end
```

Each delta tuning method has default module selections that work well based on research findings:

| Delta Method | Default Modified Modules | Description |
|--------------|--------------------------|-------------|
| LoRA | `["attn@.q@", "attn@.v@"]` | Query and value projections in attention |
| Adapter | `["attn@.proj@", "ff@.w2@"]` | Attention output and feed-forward output |
| Prefix Tuning | `["attn@"]` | All attention modules |
| Compacter | `["attn@.proj@", "ff@.w2@"]` | Same as adapter |
| Low-Rank Adapter | `["attn@.proj@", "ff@.w2@"]` | Same as adapter |

The `@` symbol is a wildcard that helps match modules across different model architectures.

Sources: [opendelta/delta_models/lora.py:106](), [opendelta/delta_models/adapter.py:208](), [opendelta/delta_models/prefix.py:519](), [opendelta/delta_models/compacter.py:223](), [opendelta/delta_models/low_rank_adapter.py:159]()

## Comparison of Delta Tuning Methods

Different delta tuning methods offer various trade-offs between parameter efficiency, performance, and implementation complexity:

| Method | Parameter Efficiency | Performance | Implementation Complexity | Inference Overhead |
|--------|---------------------|-------------|---------------------------|-------------------|
| LoRA | High | High | Low | Low (can be merged) |
| Adapter | Medium | High | Low | Medium |
| Prefix Tuning | Very High | High | High | Low |
| BitFit | Very High | Medium | Low | None |
| Compacter | Very High | High | High | Medium |
| Low-Rank Adapter | High | High | Medium | Medium |

Sources: [README.md:25-27](), [opendelta/delta_models/lora.py:68-96](), [opendelta/delta_models/adapter.py:180-203](), [opendelta/delta_models/prefix.py:484-516](), [opendelta/delta_models/compacter.py:173-218](), [opendelta/delta_models/low_rank_adapter.py:119-154]()

## Applying Delta Tuning in OpenDelta

The general workflow for applying delta tuning methods in OpenDelta is as follows:

```mermaid
sequenceDiagram
    participant User
    participant BackboneModel
    participant AutoDeltaModel
    participant DeltaModel
    
    User->>BackboneModel: Load pre-trained model
    User->>AutoDeltaModel: from_config(config, backbone_model)
    AutoDeltaModel->>DeltaModel: Initialize appropriate delta model
    DeltaModel->>BackboneModel: Update specified modules
    DeltaModel->>BackboneModel: Freeze modules except delta parameters
    User->>BackboneModel: Fine-tune (only delta parameters updated)
    User->>DeltaModel: Save delta parameters only
```

Example usage:

1. Load a pre-trained model
2. Create a delta configuration
3. Apply the delta model to the backbone
4. Freeze the backbone except delta parameters
5. Fine-tune
6. Save only the delta parameters

This workflow saves significant storage space and computational resources compared to full fine-tuning.

Sources: [README.md:68-114](), [opendelta/basemodel.py:186-214](), [opendelta/basemodel.py:248-268]()

## Conclusion

Delta tuning methods provide an efficient alternative to full fine-tuning of large pre-trained models. OpenDelta offers a unified framework for implementing and experimenting with these methods, making it easy to adapt state-of-the-art language models to downstream tasks with minimal resources.

The various methods differ in their approach, parameter efficiency, and performance characteristics, allowing users to choose the most appropriate method for their specific use case, hardware constraints, and performance requirements.

For more information on specific implementations of these methods, refer to the subsections on individual methods ([LoRA](#3.1), [Adapter Models](#3.2), [Prefix Tuning](#3.3), etc.).

---

