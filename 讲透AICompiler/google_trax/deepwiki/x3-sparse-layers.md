<!-- source: DeepWiki mcp.deepwiki.com · repo google/trax · extra page Sparse Layers · fetched 2026-11-17 -->

# Sparse Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trax/layers/research/sparsity.py](trax/layers/research/sparsity.py)
- [trax/layers/research/sparsity_test.py](trax/layers/research/sparsity_test.py)
- [trax/models/research/configurable_transformer.py](trax/models/research/configurable_transformer.py)
- [trax/models/research/transformer2.py](trax/models/research/transformer2.py)
- [trax/models/research/transformer2_test.py](trax/models/research/transformer2_test.py)
- [trax/supervised/configs/reformer_addition.gin](trax/supervised/configs/reformer_addition.gin)

</details>



## Purpose and Scope

This document covers the sparse layer implementations in the Trax library, which are designed to reduce computational complexity and memory usage compared to traditional dense layers. These layers achieve efficiency by introducing various sparsity patterns in weight matrices and attention mechanisms, making them particularly valuable for large-scale transformer models where standard self-attention mechanisms and feed-forward networks can be computationally expensive.

The sparse layers are primarily found in the `trax.layers.research.sparsity` module and represent experimental implementations aimed at improving model efficiency while maintaining performance.

## Types of Sparse Layers

Trax implements several categories of sparse layers, each addressing different aspects of neural network efficiency:

```mermaid
graph TD
    SparseLayer["Sparse Layers"]
    
    SDenseLayer["Sparse Dense Layers"]
    RevLayer["Reversible Permutation Layers"]
    SAttLayer["Sparse Attention Mechanisms"]
    LCLayer["Local Connectivity Layers"]
    
    SparseLayer --> SDenseLayer
    SparseLayer --> RevLayer
    SparseLayer --> SAttLayer
    SparseLayer --> LCLayer
    
    SDenseLayer --> FactDense["FactoredDense"]
    SDenseLayer --> LRDense["LowRankDense"]
    SDenseLayer --> EDense["EinsumDense"]
    SDenseLayer --> SparseOpt["SparseDenseWithOptions"]
    
    RevLayer --> RevReshape["ReversibleReshapePermute"]
    RevLayer --> RevRandom["ReversibleRandomPermute"]
    
    SAttLayer --> ModCA["ModularCausalAttention"]
    SAttLayer --> ConvCA["ConvCausalAttention"]
    SAttLayer --> LRCA["LowRankCausalAttention"]
    SAttLayer --> MultCA["MultiplicativeCausalAttention"]
    SAttLayer --> MultModCA["MultiplicativeModularCausalAttention"]
    SAttLayer --> MultConvCA["MultiplicativeConvCausalAttention"]
    SAttLayer --> FavorAtt["FavorAttention"]
    
    LCLayer --> LCD["LocallyConnectedDense"]
    LCLayer --> LCVD["LocallyConvDense"]
```

Sources: [trax/layers/research/sparsity.py:1-533]()

### Sparse Dense Layer Options

The core implementation is the `SparseDenseWithOptions` layer, which serves as a configurable sparse alternative to the standard Dense layer:

```python
@assert_shape('...a->...b')
def SparseDenseWithOptions(n_units, d_input=None, sparsity_type=None,
                           sparsity=0, d_lowrank=None, prob_sparse=None,
                           mode=None, use_bias=True, use_bfloat16=False):
  """Configurable sparse version of Dense layer."""
  # ...implementation...
```

This layer supports multiple sparsity types that determine which sparse implementation to use:

| Sparsity Type | Implementation | Description |
|---------------|----------------|-------------|
| None or "None" | `Dense` | Regular dense layer if no sparsity specified |
| "mult" | `FactoredDense` | Factorizes weights to reduce parameter count |
| "lowrank" | `LowRankDense` | Low-rank approximation of weight matrix |
| "einsum" | `EinsumDense` | Efficient implementation using einsum operations |
| "local" | `LocallyConnectedDense` | Module-based local connectivity |
| "local3" | `LocallyConnectedDense` | Module-based with kernel_size=3 |

Sources: [trax/layers/research/sparsity.py:393-432]()

### Factored Dense Layers

The `FactoredDense` layer is one of the most important sparse implementations, which significantly reduces parameter count:

```mermaid
graph TD
    Input["Input Tensor\n(batch, ..., d_in)"]
    
    GatingVecs["Gating Vectors\n(n_modules, d_in)"]
    ProjMatrix["Projection Matrix\n(d_in, d_module)"]
    
    GateProj["Gate and Project\nOperation"]
    
    Output["Output Tensor\n(batch, ..., d_out)"]
    
    Input --> GateProj
    GatingVecs --> GateProj
    ProjMatrix --> GateProj
    
    GateProj --> MergeDims["Merge Dimensions"]
    MergeDims --> AddBias["Add Bias (Optional)"]
    AddBias --> Output
```

This layer treats an activation vector as divided into modules, using an element-wise multiplication (gating) followed by projection to reduce parameters by a factor of approximately `n_modules` compared to a standard Dense layer.

Sources: [trax/layers/research/sparsity.py:463-531]()

### Reversible Permutation Layers

Trax includes two reversible permutation layers that help mix information across different positions in the embedding space without dense connections:

1. `ReversibleReshapePermute`: Uses simple reshapes for fast, reversible permutations, but requires the last dimension to be a power of 2.
   ```python
   @assert_shape('...->...')
   class ReversibleReshapePermute(reversible.ReversibleLayer):
     """Simple and fast, reversible, random-looking permutation layer."""
   ```

2. `ReversibleRandomPermute`: Implements more general random permutations.
   ```python
   @assert_shape('...->...')
   class ReversibleRandomPermute(reversible.ReversibleLayer):
     """Reversible, random permutation layer."""
   ```

Sources: [trax/layers/research/sparsity.py:38-129]()

### Sparse Attention Mechanisms

Several sparse attention mechanisms are implemented to address the quadratic complexity of standard self-attention:

```mermaid
graph TD
    Input["Input Tensor (batch, seq_len, d_model)"]
    
    Projections["Projection Layers (Q, K, V)"]
    
    QHeads["Split into n_heads (Q)"]
    KHeads["Split into n_heads (K)"]
    VHeads["Split into n_heads (V)"]
    
    DotProdAtt["Dot-Product Causal Attention"]
    
    MergeHeads["Merge Attention Heads"]
    
    Output["Output (batch, seq_len, d_model)"]
    
    Input --> Projections
    
    Projections --> QHeads
    Projections --> KHeads
    Projections --> VHeads
    
    QHeads --> DotProdAtt
    KHeads --> DotProdAtt
    VHeads --> DotProdAtt
    
    DotProdAtt --> MergeHeads
    MergeHeads --> Output
    
    subgraph "Sparse Projection Options"
        LCD["LocallyConnectedDense"]
        LCVD["LocallyConvDense"]
        FD["FactoredDense"]
        LRD["LowRankDense"]
    end
    
    Projections -.-> LCD
    Projections -.-> LCVD
    Projections -.-> FD
    Projections -.-> LRD
```

The main sparse attention implementations include:

1. `ModularCausalAttention`: Uses `LocallyConnectedDense` for Q/K/V projections
2. `ConvCausalAttention`: Uses `LocallyConvDense` for projections
3. `LowRankCausalAttention`: Uses low-rank approximations for projections
4. `MultiplicativeCausalAttention`: Uses `FactoredDense` for efficient projections
5. `MultiplicativeModularCausalAttention`: Combines `FactoredDense` with locally connected patterns
6. `MultiplicativeConvCausalAttention`: The most sophisticated variant, combining factored projections with convolutions
7. `FavorAttention`: Implements the FAVOR+ algorithm for efficient linear-time attention

Sources: [trax/layers/research/sparsity.py:183-762]()

### Local Connectivity Layers

Instead of full connectivity between all units, local connectivity layers establish connections between subsets of inputs and outputs:

1. `LocallyConnectedDense`: Splits inputs into modules and processes each with separate weights
   ```python
   @assert_shape('...a->...b')
   def LocallyConnectedDense(n_modules, n_units, kernel_size=1,
                             kernel_initializer=init.GlorotUniformInitializer(),
                             bias_initializer=init.RandomNormalInitializer(1e-6),
                             use_bias=True):
     """Layer using LocallyConnected1d for approximation of Dense layer."""
   ```

2. `LocallyConvDense`: Similar to `LocallyConnectedDense` but uses shared weights (convolutions)
   ```python
   @assert_shape('...a->...b')
   def LocallyConvDense(n_modules, n_units, mode, kernel_size=1,
                        length_kernel_size=1):
     """Layer using local convolutions for approximation of Dense layer."""
   ```

These layers are inspired by convolutional networks and help reduce parameter count by exploiting locality in the data.

Sources: [trax/layers/research/sparsity.py:144-311]()

## Integration with Transformer Models

Sparse layers can be integrated into Transformer models through Trax's `ConfigurableTransformer` architecture:

```mermaid
graph TD
    subgraph "Transformer Architecture"
        InputEmb["Input Embeddings"]
        PosEnc["Positional Encoding"]
        AttLayers["Attention Layers"]
        FFLayers["Feed-Forward Layers"]
        OutLayer["Output Layer"]
        
        InputEmb --> PosEnc
        PosEnc --> AttLayers
        AttLayers --> FFLayers
        FFLayers --> AttLayers
        FFLayers --> OutLayer
    end
    
    subgraph "Sparse Layer Options"
        SparseFF["SparseFF"]
        BlockSparseFF["BlockSparseFF"]
        SwitchSparseFF["SwitchSparseFF"]
        
        SparseAttention["Sparse Attention Options"]
        ModCA["ModularCausalAttention"]
        ConvCA["ConvCausalAttention"]
        LRCA["LowRankCausalAttention"]
        MultCA["MultiplicativeCausalAttention"]
        
        SparseOutLayer["Sparse Output Options"]
        FactDense["FactoredDense"]
        LRDense["LowRankDense"]
        LocalDense["LocallyConnectedDense"]
    end
    
    FFLayers -.-> SparseFF
    FFLayers -.-> BlockSparseFF
    FFLayers -.-> SwitchSparseFF
    
    AttLayers -.-> SparseAttention
    SparseAttention --> ModCA
    SparseAttention --> ConvCA
    SparseAttention --> LRCA
    SparseAttention --> MultCA
    
    OutLayer -.-> SparseOutLayer
    SparseOutLayer --> FactDense
    SparseOutLayer --> LRDense
    SparseOutLayer --> LocalDense
```

The `FeedForwardWithOptions` function in `configurable_transformer.py` allows using sparse feed-forward networks:

```python
def FeedForwardWithOptions(d_model,
                          d_ff,
                          dropout,
                          dropout_shared_axes,
                          ff_activation,
                          ff_dropout,
                          ff_chunk_size,
                          ff_use_sru,
                          ff_sparsity,
                          center_layernorm,
                          mode,
                          use_bfloat16=False,
                          ff_sparsity_type='1inN'):
  """Feed-Forward block with all the options."""
  if ff_sparsity and ff_sparsity_type == '1inN':
    # Use SparseFF
    # ...
  elif ff_sparsity and ff_sparsity_type == 'Block':
    ff = tl.BlockSparseFF(d_ff, n_experts=ff_sparsity, mode=mode)
  elif ff_sparsity and ff_sparsity_type == 'Switch':
    ff = tl.SwitchSparseFF(d_ff, n_experts=ff_sparsity, mode=mode)
  else:
    ff = _FeedForward(d_model, d_ff, dropout, ff_activation, ff_dropout,
                     use_bfloat16, mode)
  # ...
```

The `ConfigurableTransformerLM` model can be configured with sparse layers through parameters like `loss_sparsity_type` and `loss_sparsity` for the output layer:

```python
return tl.Serial(
    # ...
    tl.SparseDenseWithOptions(
        vocab_size, d_input=d_model, sparsity_type=loss_sparsity_type,
        sparsity=loss_sparsity, d_lowrank=loss_d_lowrank,
        prob_sparse=loss_sparsity_prob, mode=mode),
)
```

Sources: [trax/models/research/configurable_transformer.py:37-133](), [trax/models/research/configurable_transformer.py:442-567]()

## Performance and Memory Benefits

The primary benefits of sparse layers are:

1. **Reduced Parameter Count**: Sparse layers have fewer parameters than dense counterparts, reducing memory usage
2. **Improved Computational Efficiency**: Many sparse techniques reduce computational complexity, especially for attention mechanisms
3. **Scalability to Longer Sequences**: Sparse attention mechanisms can handle longer sequences than standard self-attention

For example, `FactoredDense` with a factorization of `n_modules` reduces the parameter count by approximately a factor of `n_modules` compared to a standard Dense layer, while the FAVOR+ attention algorithm reduces the attention complexity from quadratic to linear in sequence length.

## Usage Examples

Here's an example configuration for a Transformer language model with sparse layers:

```python
# Configuration for a Transformer language model with sparse layers
ConfigurableTransformerLM.d_model = 256
ConfigurableTransformerLM.d_ff = 512
ConfigurableTransformerLM.n_heads = 4
ConfigurableTransformerLM.n_layers = 4

# Use sparse feed-forward layer
ConfigurableTransformerLM.ff_sparsity = 8  # 8 modules
ConfigurableTransformerLM.ff_sparsity_type = '1inN'  # Use SparseFF

# Use sparse output layer
ConfigurableTransformerLM.loss_sparsity_type = 'mult'  # Use FactoredDense
ConfigurableTransformerLM.loss_sparsity = 2  # Factor of 2 reduction in parameters

# Use multiplicative causal attention
ConfigurableTransformerLM.attention_type = @MultiplicativeCausalAttention
```

The Gin configuration format can also be used to specify these options, as seen in the reformer addition example:

```python
# Parameters for ConfigurableTransformerLM:
ConfigurableTransformerLM.d_model = 256
ConfigurableTransformerLM.d_ff = 512
ConfigurableTransformerLM.dropout = 0.2
ConfigurableTransformerLM.max_len = 2048
ConfigurableTransformerLM.n_heads = 4
ConfigurableTransformerLM.n_layers = 4
ConfigurableTransformerLM.ff_use_sru = 1
ConfigurableTransformerLM.attention_type = @CausalAttention
```

Sources: [trax/supervised/configs/reformer_addition.gin:98-126]()

## Conclusion

Sparse layers in Trax offer a flexible way to experiment with different sparsity patterns in neural networks, particularly for Transformer models. They provide a trade-off between model capacity and computational efficiency, allowing for larger models and longer sequences to be processed with limited computational resources.

These sparse implementations are particularly valuable for research into more efficient architectures for natural language processing and other sequence-based tasks.

---

