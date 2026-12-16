<!-- source: DeepWiki mcp.deepwiki.com · repo labmlai/annotated_deep_learning_paper_implementations · page 3 Fine-tuning Techniques · fetched 2026-11-19 -->

# Fine-tuning Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RWKV/configs.html](docs/RWKV/configs.html)
- [docs/RWKV/experiment.html](docs/RWKV/experiment.html)
- [docs/RWKV/index.html](docs/RWKV/index.html)
- [docs/gan/wasserstein/index.html](docs/gan/wasserstein/index.html)
- [docs/lora/experiment.html](docs/lora/experiment.html)
- [docs/lora/gpt2.html](docs/lora/gpt2.html)
- [docs/lora/index.html](docs/lora/index.html)
- [labml_nn/lora/__init__.py](labml_nn/lora/__init__.py)
- [labml_nn/lora/experiment.ipynb](labml_nn/lora/experiment.ipynb)
- [labml_nn/lora/experiment.py](labml_nn/lora/experiment.py)
- [labml_nn/lora/gpt2.py](labml_nn/lora/gpt2.py)
- [labml_nn/rwkv/__init__.py](labml_nn/rwkv/__init__.py)
- [labml_nn/rwkv/configs.py](labml_nn/rwkv/configs.py)
- [labml_nn/rwkv/experiment.py](labml_nn/rwkv/experiment.py)

</details>



Fine-tuning techniques allow adapting pre-trained language models to specific tasks or domains with minimal computational resources. This page focuses on the implementation of Low-Rank Adaptation (LoRA), a parameter-efficient fine-tuning method in the `labml_nn` repository.

## Overview

Fine-tuning large language models traditionally requires significant computational resources as all model parameters need to be updated. Parameter-efficient fine-tuning methods like LoRA reduce this computational burden by training only a small subset of parameters while keeping most of the original model weights frozen.

```mermaid
flowchart TD
    subgraph "NaturalLanguageConcepts"
        LowRankAdapt["Low-Rank Adaptation (LoRA)"]
        LowRankMatrix["Low-Rank Matrices"]
        FreezingWeights["Freezing Pre-trained Weights"]
        ParameterEfficient["Parameter-Efficient Fine-tuning"]
    end
    
    subgraph "CodeEntities"
        LoRALinear["Linear class in lora/__init__.py"]
        LoRAEmbedding["Embedding class in lora/__init__.py"]
        LoRAParams["lora_a and lora_b parameters"]
        FrozenParams["requires_grad = False on weight"]
        ScalingFactor["self.scaling = alpha / r"]
    end
    
    LowRankAdapt --> LoRALinear
    LowRankAdapt --> LoRAEmbedding
    LowRankMatrix --> LoRAParams
    FreezingWeights --> FrozenParams
    ParameterEfficient --> ScalingFactor
```

Sources: [labml_nn/lora/__init__.py:1-22](). [labml_nn/lora/experiment.py:1-12]()

## Low-Rank Adaptation (LoRA)

LoRA, introduced in the paper [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685), adds trainable low-rank matrices to the frozen pre-trained weights.

### Mathematical Formulation

If we have a pre-trained weight matrix $W_0 \in \mathbb{R}^{d \times k}$, LoRA parameterizes the update as:

$W_0 + \Delta W = W_0 + BA$

Where:
- $B \in \mathbb{R}^{d \times r}$ and $A \in \mathbb{R}^{r \times k}$
- The rank $r \ll \min(d, k)$
- Only parameters $A$ and $B$ are trained; $W_0$ remains frozen
- $\Delta W$ is initialized to zero at the beginning of training
- The output is scaled by a factor $\alpha/r$

```mermaid
graph LR
    X["Input (x)"] --> W0["Pre-trained Weights (W₀)"]
    X --> LoRA["LoRA Path"]
    W0 --> Add["Addition"]
    LoRA --> A["Matrix A (r×k)"]
    A --> B["Matrix B (d×r)"]
    B --> Scale["Scale by α/r"]
    Scale --> Add
    Add --> Y["Output (y)"]
```

Sources: [labml_nn/lora/__init__.py:28-45]()

### Key Components

The implementation includes two main LoRA module types:

1. **LoRA Linear Layer**: Replaces standard linear layers with LoRA-augmented versions
2. **LoRA Embedding Layer**: Applies the same concept to embedding layers

Both modules maintain the original frozen weights while adding trainable low-rank matrices.

Sources: [labml_nn/lora/__init__.py:28-151]()

## Implementation Details

### LoRA Linear Layer

The `Linear` class replaces a standard linear layer by adding the low-rank adaptation:

```mermaid
graph TD
    Input["Input Vector"] --> Original["Original Linear Layer (frozen)"]
    Input --> LoRAPath["LoRA Path"]
    LoRAPath --> LoRAA["Matrix A (r×input_size)"]
    LoRAA --> LoRAB["Matrix B (output_size×r)"]
    LoRAB --> Scale["Scale by α/r"]
    Original --> Addition["Addition"]
    Scale --> Addition
    Addition --> Output["Output Vector"]
```

Key implementation details:

1. The original weight matrix (`self.weight`) is frozen with `requires_grad = False`
2. Two trainable matrices, `lora_a` and `lora_b`, form the low-rank decomposition
3. During initialization, `lora_b` is set to zero so that $\Delta W = BA$ is initially zero
4. The forward pass computes: `result = nn.functional.linear(x, self.weight) + (x @ self.lora_a.T @ self.lora_b.T) * self.scaling`

Sources: [labml_nn/lora/__init__.py:28-98]()

### LoRA Embedding Layer

The `Embedding` class applies the same concept to embedding layers:

```mermaid
graph TD
    Input["Token IDs"] --> Original["Original Embedding (frozen)"]
    Input --> LoRAPath["LoRA Path"]
    LoRAPath --> LoRAA["Matrix A (r×vocab_size)"]
    LoRAA --> LoRAB["Matrix B (embed_dim×r)"]
    LoRAB --> Scale["Scale by α/r"]
    Original --> Addition["Addition"]
    Scale --> Addition
    Addition --> Output["Embeddings"]
```

Key implementation details:

1. The original embedding weights are frozen
2. During the forward pass, it computes: `result = nn.functional.embedding(x, self.weight) + (nn.functional.embedding(x, self.lora_a.T) @ self.lora_b.T) * self.scaling`

Sources: [labml_nn/lora/__init__.py:101-151]()

## Integration with Models: GPT-2 Example

The repository demonstrates LoRA integration with GPT-2 in the `GPTModel` class:

```mermaid
graph TD
    subgraph "GPT2_Model_with_LoRA"
        Embed["token_embedding (LoRA)"]
        PosEmbed["position_embedding (LoRA)"]
        Blocks["transformer blocks"]
        LMHead["lm_head (LoRA)"]
        
        subgraph "Transformer_Block"
            AttentionNorm["attn_norm"]
            Attention["Attention"]
            FFNNorm["ffn_norm"]
            FFN["Feed-Forward Network"]
            
            subgraph "Attention_with_LoRA"
                QKVProj["qkv_projection (LoRA)"]
                OutProj["output_projection (LoRA)"]
            end
            
            subgraph "FFN_with_LoRA"
                LinearIn["linear_in (LoRA)"]
                LinearOut["linear_out (LoRA)"]
            end
        end
    end
    
    Embed --> PosEmbed
    PosEmbed --> Blocks
    Blocks --> LMHead
    
    AttentionNorm --> Attention
    Attention --> Add1["Addition"]
    FFNNorm --> FFN
    FFN --> Add2["Addition"]
    
    QKVProj --> OutProj
    LinearIn --> Act["GELU Activation"]
    Act --> LinearOut
```

The integration replaces standard PyTorch layers with LoRA-enabled versions:

1. Token and position embeddings use `Embedding` with LoRA
2. All linear projections in attention mechanisms use `Linear` with LoRA
3. Feed-forward network layers use `Linear` with LoRA 
4. The final language model head uses `Linear` with LoRA

Sources: [labml_nn/lora/gpt2.py:19-192]()

## Fine-tuning Process

```mermaid
graph TD
    subgraph "FineTuningProcess"
        LoadModel["Loading Pre-trained Model"]
        InitLoRA["Initializing LoRA Layers"]
        LoadWeights["Loading Pre-trained Weights"]
        TrainLoRA["Training LoRA Parameters"]
    end
    
    subgraph "CodeImplementation"
        Trainer["Trainer class in experiment.py"]
        LoadPretrainedWeights["_load_pretrained_weights method"]
        TrainerRun["run method in Trainer"]
        GPTModelClass["GPTModel class in gpt2.py"]
        LoRALinear["Linear class in __init__.py"]
    end
    
    LoadModel --> Trainer
    InitLoRA --> GPTModelClass
    LoadWeights --> LoadPretrainedWeights
    TrainLoRA --> TrainerRun
    
    GPTModelClass --> LoRALinear
```

The fine-tuning process involves several steps:

### 1. Model Initialization

The `Trainer` class initializes a GPT-2 model with LoRA layers:

```python
self.model = GPTModel(
    layer_norm_epsilon=self.layer_norm_epsilon,
    d_model=self.d_model,
    n_layers=self.n_layers,
    n_heads=self.n_heads,
    n_positions=self.n_positions,
    vocab_size=self.vocab_size,
    r=self.lora_r,  # LoRA rank parameter
)
```

Sources: [labml_nn/lora/experiment.py:119-136]()

### 2. Loading Pre-trained Weights

The `_load_pretrained_weights` method loads pre-trained GPT-2 weights from HuggingFace:

1. Loads the original model using `AutoModelForCausalLM.from_pretrained("gpt2")`
2. Maps parameters from HuggingFace format to the custom implementation
3. Loads weights with `strict=False` to allow missing LoRA parameters
4. Verifies that only LoRA weights are not loaded from the pre-trained model

Sources: [labml_nn/lora/experiment.py:64-117]()

### 3. Training Loop

The `run` method in the `Trainer` class handles the training loop:

1. For each batch, processes input tokens through the model
2. Computes the cross-entropy loss
3. Performs backpropagation and optimizer steps
4. Only LoRA parameters receive gradient updates since original weights are frozen

Sources: [labml_nn/lora/experiment.py:143-169]()

### 4. Optimizer Configuration

The Adam optimizer is used with a configurable learning rate, optimizing only the trainable LoRA parameters:

```python
self.optimizer = Adam(self.model.parameters(), lr=self.learning_rate)
```

Sources: [labml_nn/lora/experiment.py:138]()

## Configuration Options

The implementation provides several configurable parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `lora_r` | Rank of LoRA matrices | 32 |
| `d_model` | Model embedding dimension | 768 (GPT-2) |
| `n_layers` | Number of transformer layers | 12 (GPT-2) |
| `n_heads` | Number of attention heads | 12 (GPT-2) |
| `learning_rate` | Learning rate for optimizer | 1e-4 |
| `batch_size` | Batch size for training | 32 |
| `epochs` | Number of training epochs | 10 |

Sources: [labml_nn/lora/experiment.py:32-49]()

## Example Usage

A complete example of fine-tuning GPT-2 with LoRA is provided in the `experiment.ipynb` notebook:

1. Install the library: `pip install labml-nn`
2. Import the `Trainer` class
3. Create and configure the experiment
4. Initialize the model and train

```python
from labml_nn.lora.experiment import Trainer
from labml import experiment

experiment.create(name="lora_gpt2")
trainer = Trainer()
experiment.configs(trainer)
trainer.initialize()

with experiment.start():
    trainer.run()
```

Sources: [labml_nn/lora/experiment.ipynb:1-74]()

## Advantages of LoRA

1. **Parameter Efficiency**: Significantly reduces the number of trainable parameters
   - For GPT-2 (124M params), with r=32, LoRA adds only ~4M trainable parameters
   
2. **Memory Efficiency**: Requires less GPU memory during training
   - Original weights don't need gradient storage
   
3. **Training Stability**: Often leads to more stable fine-tuning

4. **Model Composition**: Multiple LoRA adaptations can be combined or switched

Sources: [labml_nn/lora/__init__.py:1-22](), [labml_nn/lora/experiment.py:1-12]()

## Comparison with Other Fine-tuning Techniques

LoRA offers several advantages over other fine-tuning approaches:

| Technique | Parameter Efficiency | Training Stability | Implementation Complexity |
|-----------|---------------------|-------------------|---------------------------|
| Full Fine-tuning | Low | Medium | Low |
| LoRA | High | High | Medium |
| Adapter Layers | Medium | Medium | Medium |
| Prompt Tuning | Very High | Low | High |

The repository currently focuses on LoRA, but adaptation to other techniques would be possible within the same architecture.

## Conclusion

The LoRA implementation in this repository provides an efficient way to fine-tune large language models like GPT-2. By adding trainable low-rank matrices while keeping the original weights frozen, it significantly reduces computational requirements while maintaining model performance.

Future extensions could include additional parameter-efficient fine-tuning techniques or integration with more model architectures.

Sources: [labml_nn/lora/__init__.py](), [labml_nn/lora/experiment.py](), [labml_nn/lora/gpt2.py]()

---

