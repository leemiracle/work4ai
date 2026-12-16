<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/SwissArmyTransformer · page 6 Position Embeddings and Attention · fetched 2026-11-19 -->

# Position Embeddings and Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sat/model/position_embedding/__init__.py](sat/model/position_embedding/__init__.py)
- [sat/model/position_embedding/triton_rotary.py](sat/model/position_embedding/triton_rotary.py)
- [sat/model/position_embedding/triton_rotary_embeddings.py](sat/model/position_embedding/triton_rotary_embeddings.py)
- [tests/test_triton_rotary_embedding.py](tests/test_triton_rotary_embedding.py)

</details>



This page documents the position embedding implementations in SwissArmyTransformer (SAT), with a special focus on Rotary Position Embeddings (RoPE), which is a key technique used in many state-of-the-art transformer models. Position embeddings are crucial for transformer architectures as they provide information about token positions, allowing the model to understand sequence order.

## Position Embeddings in Transformers

Position embeddings provide sequence order information to transformer models, which otherwise would be invariant to token permutation due to their self-attention mechanism.

```mermaid
flowchart TD
    subgraph "Transformer Architecture"
        input["Input Tokens"] --> emb["Token Embeddings"]
        emb --> add1["Add"]
        pos["Position Embeddings"] --> add1
        add1 --> transformer["Transformer Layers"]
        transformer --> output["Output"]
    end
```

Sources: [sat/model/position_embedding/__init__.py]()

SAT implements several types of position embeddings:

1. **Sinusoidal Embeddings**: Traditional absolute position encodings from the original Transformer paper
2. **Learned Embeddings**: Trainable position embeddings
3. **2D Sinusoidal Embeddings**: For handling 2D inputs like images
4. **Rotary Position Embeddings (RoPE)**: Relative position encodings implemented efficiently

## Rotary Position Embeddings (RoPE)

Rotary Position Embeddings (RoPE) is a technique that encodes relative position information by rotating pairs of elements in query and key vectors. This approach provides several advantages:

- Preserves sequence length extrapolation capabilities
- Naturally captures relative position dependencies
- Allows for efficient implementation

```mermaid
flowchart LR
    subgraph "RoPE Application Process"
        q["Query (q)"] --> rotate["Apply Rotation"]
        k["Key (k)"] --> rotate
        cos["Cos Cache"] --> rotate
        sin["Sin Cache"] --> rotate
        position_id["Position IDs"] --> rotate
        rotate --> q_out["Rotated Query"]
        rotate --> k_out["Rotated Key"]
    end
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:74-105]()

### Mathematical Formulation

In RoPE, each element in the query/key vectors is rotated based on its position and frequency:

- For each position `m` and dimension `i`
- Rotation is applied using sine and cosine values
- The rotation matrices are a function of frequency and position

## FastRotaryEmbedding Implementation

SAT implements an efficient version of RoPE using the `FastRotaryEmbedding` class with Triton optimizations:

```mermaid
classDiagram
    class FastRotaryEmbedding {
        +int dim
        +float base
        +bool interleaved
        +float scale_base
        +bool pos_idx_in_fp32
        +int shift
        +_compute_inv_freq()
        +_update_cos_sin_cache()
        +forward(q, k, position_id, max_seqlen, layer_id)
    }
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:115-267]()

The `FastRotaryEmbedding` class handles both GPT-NeoX style (non-interleaved) and GPT-J style (interleaved) rotary embeddings:

1. **Non-interleaved mode**: Rotates the first half and second half of the embedding dimensions separately.
2. **Interleaved mode**: Rotates pairs of even and odd dimensions.

Key components of the implementation:

- **Inverse Frequency Calculation**: Computes the frequency to be used for rotation based on the dimension and base parameters.
- **Cos/Sin Cache**: Pre-computes and caches cos and sin values for efficiency.
- **XPos Support**: Optionally implements XPos (Sun et al.) with scale base for improved performance on longer sequences.

```mermaid
flowchart TD
    subgraph "FastRotaryEmbedding Workflow"
        init["Initialize with dim, base, interleaved"]
        compute["Compute inverse frequencies"]
        cache["Cache cos/sin values"]
        rotate["Apply rotation to q/k"]
        
        init --> compute
        compute --> cache
        cache --> rotate
    end
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:133-180]()

## Optimized Implementation with Triton

SAT uses Triton to optimize the rotary embedding computation for better performance:

```mermaid
flowchart LR
    subgraph "Rotary Application Flow"
        direction LR
        apply_func["apply_rotary_emb_func"] --> ApplyRotaryEmb["ApplyRotaryEmb autograd.Function"]
        ApplyRotaryEmb --> triton_kernel["triton rotary_kernel"]
        triton_kernel --> memory["GPU Memory"]
    end
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:12-71](), [sat/model/position_embedding/triton_rotary.py:10-140]()

The implementation uses a custom CUDA kernel via Triton that:

1. Efficiently handles both interleaved and non-interleaved cases
2. Implements proper backward pass for autograd
3. Supports sequence length offsets for use with KV caching in inference
4. Achieves significant speedups compared to PyTorch implementations

### Core function: apply_rotary

The `apply_rotary` function is the low-level implementation that directly uses the Triton kernel:

```
apply_rotary(
    x,                  # Input tensor (batch, nheads, seqlen, headdim)
    cos,                # Cosine values (seqlen_ro, rotary_dim/2)
    sin,                # Sine values (seqlen_ro, rotary_dim/2)
    position_ids,       # Position IDs (batch, seqlen)
    seqlen_offsets,     # Integer or tensor of size (batch,)
    cu_seqlens,         # Optional (batch+1,) tensor for variable lengths
    max_seqlen,         # Maximum sequence length
    interleaved,        # Whether to use interleaved rotation
    inplace,            # Whether to perform operation in-place
    conjugate           # Whether to use conjugate (for backward pass)
)
```

Sources: [sat/model/position_embedding/triton_rotary.py:141-241]()

## Performance Comparison

The Triton-based implementation provides significant speedups compared to the reference implementations:

| Implementation | Model Type | Speedup |
|----------------|------------|---------|
| FastRotaryEmbedding | LLaMA-style | 2-4x |
| FastRotaryEmbedding | ChatGLM-style | 2-5x |

The implementation maintains numerical accuracy while providing these performance improvements.

Sources: [tests/test_triton_rotary_embedding.py:180-231]()

## Usage in SAT Models

To use rotary embeddings in a model:

1. Initialize the `FastRotaryEmbedding` with the appropriate dimension:

```python
rotary = FastRotaryEmbedding(
    dim=head_dim,           # For non-interleaved (LLaMA style) this is head_dim
                            # For interleaved (ChatGLM style) this is head_dim/2
    interleaved=False,      # Set to True for GPT-J/ChatGLM style
    base=10000,             # Base for frequency calculation
    device=device
)
```

2. In the forward pass, apply rotary embeddings to queries and keys:

```python
q_rot, k_rot = rotary(
    q,                      # Query tensor
    k,                      # Key tensor
    position_ids,           # Position IDs
    max_seqlen=max_seqlen   # Maximum sequence length
)
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:226-267](), [tests/test_triton_rotary_embedding.py:97-118](), [tests/test_triton_rotary_embedding.py:160-162]()

## Integration with Attention Mechanism

After applying rotary position embeddings, the rotated query and key tensors are used in the standard attention mechanism:

```mermaid
flowchart TD
    subgraph "Attention with RoPE"
        q["Query Matrix"] --> rotary["FastRotaryEmbedding"]
        k["Key Matrix"] --> rotary
        position_ids["Position IDs"] --> rotary
        
        rotary --> q_rotated["Rotated Query"]
        rotary --> k_rotated["Rotated Key"]
        
        q_rotated --> attn["Q·K^T / sqrt(d_k)"]
        k_rotated --> attn
        
        attn --> softmax["Softmax"]
        v["Value Matrix"] --> dot["Matrix Multiplication"]
        softmax --> dot
        
        dot --> output["Attention Output"]
    end
```

Sources: [sat/model/position_embedding/triton_rotary_embeddings.py:226-267]()

## Conclusion

SAT provides an efficient implementation of rotary position embeddings that can be used with various transformer architectures. The implementation is highly optimized using Triton kernels, resulting in significant performance improvements while maintaining numerical accuracy. The flexibility of the implementation supports both interleaved and non-interleaved rotary embeddings, making it compatible with different model types like LLaMA and ChatGLM.

---

