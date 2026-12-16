<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hardware-aware-transformers · page 7 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [average_checkpoints.py](average_checkpoints.py)
- [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml](configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml)
- [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml](configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml)
- [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml](configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml)
- [configs/wmt14.en-de/subtransformer/common.yml](configs/wmt14.en-de/subtransformer/common.yml)
- [configs/wmt14.en-de/supertransformer/space0.yml](configs/wmt14.en-de/supertransformer/space0.yml)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the Hardware-Aware Transformer (HAT) project. It serves as a reference for onboarding engineers to understand the mapping between the HAT research paper and the actual implementation.

## Core Concepts

### SuperTransformer
The **SuperTransformer** is a weight-sharing supernet that encapsulates the entire architectural search space. It is defined by the maximum possible dimensions for every layer (embedding, FFN, attention). During training, different SubTransformers are sampled from this supernet, and their weights are updated.
*   **Implementation**: Defined in `TransformerSuperModel` [fairseq/models/transformer_super.py:108-112]().
*   **Configuration**: Parameters like `encoder-embed-dim` and `encoder-layers` in YAML files define the supernet boundaries [configs/wmt14.en-de/supertransformer/space0.yml:36-42]().

### SubTransformer
A **SubTransformer** is a specific architectural instance sampled from the SuperTransformer. It is defined by a configuration of active dimensions (e.g., specific number of layers, hidden dims, and heads). 
*   **Implementation**: Sampled via `set_sample_config()` [fairseq/models/transformer_super.py:183-186]().
*   **Deployment**: Final searched models are stored as standalone configurations [configs/wmt14.en-de/subtransformer/HAT_wmt14ende_titanxp@208.1ms_bleu@28.5.yml:1-12]().

### Search Space
The combinatorial set of all possible SubTransformers. The search space is defined in the SuperTransformer YAML by "choice" parameters.
*   **Example**: `encoder-ffn-embed-dim-choice: [3072, 2048, 1024]` defines the allowed widths for the Feed-Forward Network [configs/wmt14.en-de/supertransformer/space0.yml:54-54]().

### Sandwich Rule
A training strategy used to stabilize the SuperTransformer. In each training step, the "Largest" SubTransformer, the "Smallest" SubTransformer, and several "Random" SubTransformers are sampled and trained together to ensure all weights in the supernet are well-optimized.

---

## Technical Terminology

| Term | Definition | Key File/Class |
| :--- | :--- | :--- |
| **Elastic Modules** | Custom layers that support variable input/output dimensions by slicing a large weight matrix. | `fairseq/modules/` |
| **LinearSuper** | An elastic linear layer that can change its `out_features` and `in_features` at runtime. | `LinearSuper` [fairseq/modules/linear_super.py:10-14]() |
| **Arbitrary Encoder-Decoder Attention** | A mechanism where a decoder layer can attend to a variable number of the last encoder layers (e.g., last 1, 2, or 3 layers). | `decoder-arbitrary-ende-attn-choice` [configs/wmt14.en-de/supertransformer/space0.yml:66-66]() |
| **Latency Predictor** | A multi-layer perceptron (MLP) trained to estimate the hardware latency of a SubTransformer config without running it on hardware. | `LatencyPredictor` [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:5-7]() |
| **Evolutionary Search** | The process of finding the best SubTransformer under a latency constraint using genetic algorithms (mutation/crossover). | `Evolution` [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:1-6]() |

**Sources:** [fairseq/models/transformer_super.py:108-186](), [configs/wmt14.en-de/supertransformer/space0.yml:36-66](), [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:1-7]()

---

## System Data Flow

The following diagram illustrates how architectural configurations flow from the search space definition into the code entities that execute training and search.

### Configuration to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language / YAML Space"
        A["Search Space Definition (space0.yml)"]
        B["SubTransformer Config (subtransformer.yml)"]
        C["Latency Constraint (200ms)"]
    end

    subgraph "Code Entity Space"
        D["TransformerSuperModel"]
        E["set_sample_config()"]
        F["LinearSuper / EmbeddingSuper"]
        G["LatencyPredictor (Net)"]
        H["Evolution Search Loop"]
    end

    A -- "Defines choices for" --> D
    B -- "Passed into" --> E
    E -- "Slices weights in" --> F
    C -- "Threshold for" --> H
    H -- "Queries" --> G
    G -- "Estimates for" --> B
```
**Sources:** [fairseq/models/transformer_super.py:183-186](), [configs/wmt14.en-de/supertransformer/space0.yml:50-66](), [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:20-22]()

---

## Codebase Modules

### Elastic Layers (fairseq/modules/)
Unlike standard PyTorch modules, these "Super" modules maintain a `super_weight` and `super_bias`. When a SubTransformer is sampled, the module uses indices to slice these tensors.

*   **MultiheadAttentionSuper**: Supports elastic embedding dimensions and elastic number of heads [configs/wmt14.en-de/supertransformer/space0.yml:60-62]().
*   **LayerNormSuper**: Adjusts to the sampled embedding dimension.

### Checkpoint Averaging
A utility to improve model robustness by averaging the weights of the last $N$ saved checkpoints.
*   **Function**: `average_checkpoints(inputs)` [average_checkpoints.py:14-24]().
*   **Logic**: Iterates through state dicts, sums parameters, and divides by the number of models [average_checkpoints.py:52-65]().

### Latency Modeling Pipeline
1.  **Dataset Generation**: `latency_dataset.py` profiles thousands of random configs on target hardware.
2.  **Feature Normalization**: Architecture parameters are normalized using `feature-norm` constants [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:2-2]().
3.  **Predictor Training**: A small MLP is trained to map these features to a latency value [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:5-10]().

### Evolutionary Search Flow
The evolution process bridges the SuperTransformer weights with the Latency Predictor.

```mermaid
graph LR
    subgraph "Evolutionary Search (evo_search.py)"
        Pop["Population (Configs)"]
        Mut["Mutation / Crossover"]
        Filter["Latency Filter"]
        Eval["Fitness Evaluation"]
    end

    subgraph "Models"
        LP["LatencyPredictor (.pt)"]
        ST["SuperTransformer Weights"]
    end

    Pop --> Mut
    Mut --> Filter
    Filter -- "Query" --> LP
    Filter --> Eval
    Eval -- "Inference with" --> ST
    Eval --> Pop
```
**Sources:** [configs/wmt14.en-de/evo_search/wmt14ende_titanxp.yml:1-16](), [average_checkpoints.py:14-67](), [configs/iwslt14.de-en/latency_predictor/gpu_titanxp.yml:1-10]()