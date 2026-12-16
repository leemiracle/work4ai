<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hardware-aware-transformers · page 2 Core Architecture: SuperTransformer · fetched 2026-11-22 -->

# Core Architecture: SuperTransformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/iwslt14.de-en/supertransformer/space1.yml](configs/iwslt14.de-en/supertransformer/space1.yml)
- [configs/wmt14.en-de/supertransformer/space0.yml](configs/wmt14.en-de/supertransformer/space0.yml)
- [configs/wmt14.en-fr/supertransformer/space0.yml](configs/wmt14.en-fr/supertransformer/space0.yml)
- [configs/wmt19.en-de/supertransformer/space0.yml](configs/wmt19.en-de/supertransformer/space0.yml)

</details>



The **SuperTransformer** is the foundational weight-sharing supernet of the Hardware-Aware Transformer (HAT) framework. It is designed to encapsulate a vast search space of potential Transformer architectures within a single set of "super-weights." This design allows for the extraction of thousands of different **SubTransformers**—each with unique dimensions and layer counts—without requiring individual retraining for each configuration [README.md:19-21]().

### Concept: Weight-Sharing Supernet

The SuperTransformer contains the maximum possible dimensions for every component (embeddings, hidden layers, attention heads). During training, different SubTransformers are sampled, and only the relevant "slices" of these super-weights are updated. Once the SuperTransformer is trained, any SubTransformer within the defined search space can be evaluated for performance (e.g., BLEU score) by simply loading the corresponding weights from the supernet.

#### High-Level System Flow
The diagram below illustrates how the SuperTransformer acts as the parent container for the hardware-aware search process.

**SuperTransformer to SubTransformer Extraction**
```mermaid
graph TD
    subgraph "SuperTransformer (Supernet)"
        A["SuperWeights (Max Dimensions)"]
        B["Search Space Config (YAML)"]
    end

    subgraph "Sampling Logic"
        C["set_sample_config()"]
    end

    subgraph "SubTransformer (Sampled)"
        D["Sliced Weights"]
        E["Specific Architecture"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
```
**Sources:** [README.md:23-25](), [configs/wmt14.en-de/supertransformer/space0.yml:35-67]()

---

### TransformerSuper Model
The implementation of the supernet is centered around the `TransformerSuperModel` class. This model extends the standard Transformer architecture to support dynamic resizing. It consists of a `TransformerSuperEncoder` and a `TransformerSuperDecoder`, which are capable of reconfiguring their internal dimensions on-the-fly via a configuration dictionary.

A key feature of this model is the **Arbitrary Encoder-Decoder Attention**, which allows the decoder to attend to a variable number of encoder layers, rather than just the final one [configs/wmt14.en-de/supertransformer/space0.yml:64-66]().

For details, see [TransformerSuper Model](#2.1).

**Sources:** [configs/iwslt14.de-en/supertransformer/space1.yml:1-63]()

---

### Super Modules
To enable weight sharing, standard PyTorch layers are replaced with "Super" variants. These modules (found in `fairseq/modules/`) manage the weight slicing logic:
*   **`EmbeddingSuper`**: Handles elastic embedding dimensions.
*   **`LinearSuper`**: Supports elastic input and output features.
*   **`MultiheadAttentionSuper`**: Supports elastic query/key/value dimensions and a variable number of attention heads.
*   **`LayerNormSuper`**: Adapts to the current embedding dimension.

These modules store the full-sized weight tensors but only use a subset of the indices during the forward pass based on the sampled configuration.

For details, see [Super Modules](#2.2).

**Super Module Weight Slicing**
```mermaid
graph LR
    subgraph "SuperModule Storage"
        W["Full Weight Matrix [Max_Out, Max_In]"]
    end

    subgraph "Runtime Execution"
        S["Slicing Operation"]
        subgraph "SubTransformer View"
            SW["Sub-Weight [Target_Out, Target_In]"]
        end
    end

    W --> S
    S --> SW
```
**Sources:** [README.md:19-21]()

---

### Search Space Configuration
The dimensions of the SuperTransformer and the boundaries of the SubTransformer search space are defined in YAML configuration files (e.g., `space0.yml`, `space1.yml`). These files specify:
*   **Super Dimensions**: The maximum size of the model (e.g., `encoder-embed-dim: 640`) [configs/wmt14.en-de/supertransformer/space0.yml:36-48]().
*   **Choice Sets**: The available options for SubTransformers (e.g., `encoder-ffn-embed-dim-choice: [3072, 2048, 1024]`) [configs/wmt14.en-de/supertransformer/space0.yml:54-62]().

The combination of these choices defines a search space that can contain upwards of $10^{15}$ possible architectures.

For details, see [Search Space Configuration](#2.3).

**Sources:** [configs/wmt14.en-de/supertransformer/space0.yml:1-67](), [configs/iwslt14.de-en/supertransformer/space1.yml:1-63]()

---

