<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · extra page Recurrent Mixers and State Space · fetched 2026-11-28 -->

# Recurrent Mixers and State Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/recurrent-mixer-internals.md](docs/developing/recurrent-mixer-internals.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [docs/usage/delta-net.md](docs/usage/delta-net.md)
- [docs/usage/selective-scan.md](docs/usage/selective-scan.md)
- [docs/usage/state-space.md](docs/usage/state-space.md)
- [nnterp/components/recurrent.py](nnterp/components/recurrent.py)
- [nnterp/components/tokens.py](nnterp/components/tokens.py)
- [site/docs/guide/architectures/delta-net.md](site/docs/guide/architectures/delta-net.md)
- [site/docs/guide/architectures/mamba-2.md](site/docs/guide/architectures/mamba-2.md)
- [site/docs/guide/architectures/mamba.md](site/docs/guide/architectures/mamba.md)
- [site/docs/guide/architectures/mixture-of-experts.md](site/docs/guide/architectures/mixture-of-experts.md)
- [tests/test_base.py](tests/test_base.py)

</details>



This page details the standardization of Recurrent Mixers and State Space Models within `nnterp`, focusing on Mamba, Mamba-2 (SSD), and DeltaNet architectures. It covers the implementation of `recurrent.py`, `linear_attention.py`, `selective_scan.py`, and `state_space.py`, explaining how `nnterp` standardizes concepts like decays, betas, and recurrent state across these diverse models. The page delves into the underlying mechanisms for kernel routing, handling of per-token state, and the specific values exposed for each mixer type.

## RecurrentMixer Base Class

The `RecurrentMixer` class [nnterp/components/recurrent.py:257-446]() serves as the foundational component for all recurrent mixers in `nnterp`. It abstracts the common mechanisms for interacting with recurrent state-space models, regardless of their specific architecture (e.g., DeltaNet, Mamba-1, Mamba-2). This includes handling kernel selection, managing `attention_output`, defining availability predicates, and providing machinery for per-token state and kernel routing.

A key challenge with recurrent mixers is that they often use different kernel functions for processing a full prompt versus a single token during generation (decode steps). Furthermore, these kernels can be module-global functions that `transformers` may rebind to optimized, compiled implementations (e.g., `mamba_ssm`) which lack Python source code for introspection. `RecurrentMixer` addresses this by providing a standardized way to route these kernels to their pure-torch equivalents when detailed introspection is required.

### Kernel Routing with `route_kernels`

The `route_kernels` function [nnterp/components/recurrent.py:95-130]() is crucial for enabling introspection into recurrent mixers. When optimized kernels (like those from `mamba_ssm`) are installed, they often lack Python source code, making it impossible for `nnsight` to trace their internal operations. `route_kernels` allows users to force the model to use `transformers`' pure-torch implementations of these kernels.

```python
import nnterp
from nnterp import StandardizedTransformer, route_kernels

# Route Mamba-2 kernels to their pure-torch implementations
route_kernels(nnterp.families.mamba2, "torch")
model = StandardizedTransformer("AntonV/mamba2-130m-hf", device="cpu")
mix = model.layers[0].linear_attn

with model.trace("The Eiffel Tower is in the city of"):
    # Now internal values like decays and betas can be accessed
    decays = mix.decays.save()
    betas = mix.betas.save()
```

Sources: [site/docs/guide/architectures/mamba-2.md:10-11](), [site/docs/guide/architectures/mamba-2.md:16-19]()

Calling `route_kernels(family, "torch")` binds the prompt's and decode step's kernel names in the family's modeling module to their pure-torch counterparts. This is a process-wide change, similar to installing a kernel, and must be called *before* the first trace of a layer that uses these kernels. `route_kernels(family, "default")` restores the original bindings.

For Gated DeltaNet models, a convenience function `route_delta_rule` [nnterp/components/recurrent.py:133-144]() is provided, mapping `"recurrent"` to `"torch"` and `"chunked"` to `"default"`.

### Per-Token State Management

Recurrent mixers maintain a hidden state that evolves with each token. Accessing this state at every token position is essential for interpretability. However, many optimized kernels (especially "chunked" kernels) only materialize the state at chunk boundaries, not after every token.

The `RecurrentMixer` class, in conjunction with `route_kernels`, enables access to the per-token state. When a family's kernels are routed to their pure-torch, token-by-token implementations, the `states` EProperty becomes available, providing the state after every token in a prompt.

- `state_input`: The state at the beginning of the current call (e.g., the cached state for a decode step). [site/docs/guide/architectures/mamba-2.md:44]()
- `state_output`: The state after the last token of the current call. [site/docs/guide/architectures/mamba-2.md:45]()
- `states`: The state after *every* token in the sequence for the current call. This typically requires routing to a token-by-token kernel. [site/docs/guide/architectures/mamba-2.md:100]()

The `_token_op` method [nnterp/components/recurrent.py:360-370]() helps track the occurrence of the state operation and the sequence length for the current call, which is crucial for correctly indexing into the `states` tensor.

#### Diagram: Recurrent Mixer Kernel Routing and State Access

```mermaid
graph TD
    subgraph "User Code"
        A[StandardizedTransformer("model")] --> B{route_kernels(family, "torch")}
        B --> C[model.trace("prompt")]
        C --> D[mix.states.save()]
    end

    subgraph "nnterp/components/recurrent.py"
        B --> E[route_kernels(family, "torch")]
        E --> F{_mixer(family)}
        F --> G[Identify modeling module and RecurrentMixer subclass]
        G --> H[Bind kernel names to pure-torch functions]
        H --> I[Update module.__dict__]
    end

    subgraph "Transformers Modeling Module"
        J[Original Kernel Bindings]
        I -- Overwrites --> J
        K[Pure-torch Kernel (e.g., torch_recurrent_gated_delta_rule)]
        L[Optimized Kernel (e.g., mamba_ssm)]
        J -- Dispatches to --> K
        J -- Dispatches to --> L
    end

    subgraph "Trace Execution"
        C --> M[Mixer forward pass]
        M --> N{Kernel call (now pure-torch)}
        N --> O[Internal operations materialize per-token state]
        O --> P[nnsight captures state via EProperty]
        P --> D
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [nnterp/components/recurrent.py:95-130](), [nnterp/components/recurrent.py:65-92](), [nnterp/components/recurrent.py:360-370]()

### `TokenEProperty` for Flattened Tensors

Some models, particularly MoE and recurrent mixers, may flatten token-level tensors (e.g., `[batch, seq, ...]`) into `[batch * seq, ...]`. The `TokenEProperty` [nnterp/components/tokens.py:59-88]() handles this by automatically reshaping these tensors to the `[batch, seq, ...]` format for the user and splicing assignments back into the flattened representation. This ensures a consistent interface for token-level values.

Sources: [nnterp/components/tokens.py:59-88]()

## Gated DeltaNet (`LinearAttention`)

The `LinearAttention` class [nnterp/components/linear_attention.py:23-96]() represents the Gated DeltaNet mixer, found in models like Qwen3-Next, Qwen3.5, OLMo-Hybrid, and Kimi-Linear. This mixer projects queries, keys, and values similar to attention but mixes them through a recurrent state.

The core update rule for a Gated DeltaNet involves:
1. Decaying the state by a learned gate (`exp(decays)`).
2. Writing a key/value pair into the state, scaled by a strength (`betas`).
3. Reading the state with a query.

Unlike Mamba, `decays` and `betas` are separate kernel arguments and can be written independently.

### Key Values for `LinearAttention`

| Value | Description | Shape |
|---|---|---|
| `attention_output` | What the mixer adds to the residual stream. | `[batch, seq, hidden_size]` |
| `attention_queries` | What the delta rule receives (before kernel's l2-norm and scaling). | `[batch, seq, heads, key_dim]` |
| `attention_keys` | What the delta rule receives (before kernel's l2-norm). | `[batch, seq, heads, key_dim]` |
| `attention_values` | The values the delta rule receives. | `[batch, seq, heads, value_dim]` |
| `decays` | The log of how much of the state each token keeps (non-positive). | `[batch, seq, heads]` (or `[batch, seq, heads, key_dim]` for Kimi-Linear) |
| `betas` | How strongly each token's pair is written into the state. | `[batch, seq, heads]` |
| `state_input` | The state the call starts from. | `[batch, heads, key_dim, value_dim]` |
| `state_output` | The state after the call's last token. | `[batch, heads, key_dim, value_dim]` |
| `attention_head_outputs` | Each head's read of the state, before gated norm and output projection. | `[batch, seq, heads, value_dim]` |

Sources: [site/docs/usage/delta-net.md:75-85]()

`attention_queries`, `attention_keys`, and `attention_values` are views that PyTorch may refuse to edit in-place under autograd. It is recommended to assign new tensors or edit in-place under `torch.no_grad()`. `attention_head_outputs`, `decays`, and `betas` generally support in-place edits.

#### Diagram: Gated DeltaNet (`LinearAttention`) Data Flow

```mermaid
graph TD
    subgraph "Gated DeltaNet Mixer (LinearAttention)"
        A[Input Token Embeddings] --> B[Linear Projections]
        B --> C[attention_queries]
        B --> D[attention_keys]
        B --> E[attention_values]

        F[Previous State (state_input)] --> G{Delta Rule Kernel}
        C --> G
        D --> G
        E --> G
        H[decays] --> G
        I[betas] --> G

        G --> J[attention_head_outputs]
        G --> K[Next State (state_output)]

        J --> L[Gated Norm & Output Projection]
        L --> M[attention_output]
    end

    subgraph "nnterp Components"
        C -- EProperty --> "mix.attention_queries"
        D -- EProperty --> "mix.attention_keys"
        E -- EProperty --> "mix.attention_values"
        H -- EProperty --> "mix.decays"
        I -- EProperty --> "mix.betas"
        F -- EProperty --> "mix.state_input"
        K -- EProperty --> "mix.state_output"
        J -- EProperty --> "mix.attention_head_outputs"
        M -- EProperty --> "mix.attention_output"
    end
```
Sources: [nnterp/components/linear_attention.py:23-96](), [site/docs/usage/delta-net.md:75-85]()

## Mamba-2 State-Space Mixers (`StateSpace`)

The `StateSpace` class [nnterp/components/state_space.py:23-100]() standardizes the Mamba-2 (SSD) mixer, found in models like Mamba-2, Nemotron-H, Bamba, and Falcon-H1. SSD is a form of linear attention with a scalar decay per head.

The update rule for Mamba-2 is:
`h = exp(dt * A) * h + dt * x B^T`
`y = h C + D * x`

Here, `C` is `attention_queries`, `B` is `attention_keys`, `x` is `attention_values`, `dt` is `betas`, `A * dt` is `decays`, and `y` is `attention_head_outputs`. A key distinction from DeltaNet is that `betas` and `decays` are two views of a single underlying `dt` argument in the kernel; writing to one rewrites both.

### Key Values for `StateSpace`

| Value | SSD Variable | Description | Shape |
|---|---|---|---|
| `attention_output` | | What the mixer adds to the residual stream. | `[batch, seq, hidden_size]` |
| `attention_queries` | `C` | What reads the state. | `[batch, seq, groups, state_dim]` |
| `attention_keys` | `B` | Where each token writes into the state. | `[batch, seq, groups, state_dim]` |
| `attention_values` | `x` | What each token writes. | `[batch, seq, heads, head_dim]` |
| `betas` | `dt` | `softplus(dt + dt_bias)`, the write strength. | `[batch, seq, heads]` |
| `decays` | `A * dt` | The log of how much of the state each token keeps (non-positive). | `[batch, seq, heads]` |
| `state_input` | `h` in | The state the call starts from. | `[batch, heads, state_dim, head_dim]` |
| `state_output` | `h` out | The state after the call's last token. | `[batch, heads, state_dim, head_dim]` |
| `attention_head_outputs` | `y` | Each head's read of the state plus the `D` skip. | `[batch, seq, heads, head_dim]` |
| `states` | `h` per token | The state after every token (requires `chunk_per_token`). | `[batch, seq, heads, state_dim, head_dim]` |

Sources: [site/docs/usage/state-space.md:94-104]()

`state` and `set_state_after` are unavailable for Mamba-2 mixers because the underlying kernel does not expose per-token write access to the state in the same way as DeltaNet or Mamba-1.

### `chunk_per_token` for Mamba-2 `states`

For Mamba-2, the `states` value (per-token state) is only materialized if the kernel is forced to run in a token-by-token manner. This is achieved by calling `nnterp.chunk_per_token(model)` [site/docs/guide/architectures/mamba-2.md:92](), which sets the `chunk_size` of every mixer to 1. This can be slower for long prompts.

Sources: [site/docs/guide/architectures/mamba-2.md:92]()

## Mamba-1 Selective Scan (`SelectiveScan`)

The `SelectiveScan` class [nnterp/components/selective_scan.py:23-117]() handles the Mamba-1 mixer, found in Mamba, Falcon-Mamba, and Jamba models. This mixer maintains a state per channel of its inner width.

The update rule for Mamba-1 is:
`h_t = exp(dt_t * A) * h_{t-1} + dt_t * B_t * x_t`
`y_t = C_t . h_t + D * x_t`

Here, `dt` is `betas`, `B` is `attention_keys`, `x` is `attention_values`, `C` is `attention_queries`, and `dt * A` is `decays`. Unlike DeltaNet, `betas` and `decays` are derived and read-only. The pure-torch Mamba-1 scan is inherently a token loop, so `states` and `state_after` are available once kernels are routed.

### Key Values for `SelectiveScan`

| Value | Description | Shape |
|---|---|---|
| `attention_output` | What the mixer adds to the residual stream. | `[batch, seq, hidden_size]` |
| `attention_queries` | `C`, what each token reads the state with. | `[batch, seq, groups, state_dim]` |
| `attention_keys` | `B`, what each token writes into the state along. | `[batch, seq, groups, state_dim]` |
| `attention_values` | `x`, the input each channel writes. | `[batch, seq, channels]` |
| `betas` | `softplus(dt + dt_bias)`, the step size (derived, read-only). | `[batch, seq, channels]` |
| `decays` | `dt * A`, the log decay per channel and state dimension (derived, read-only). | `[batch, seq, channels, state_dim]` |
| `state_input` | A decode step's cached state. | `[batch, channels, state_dim]` |
| `attention_head_outputs` | `y = C . h + D * x`, before the gate and output projection. | `[batch, seq, channels]` |
| `state_output` | The state after the call's last token. | `[batch, channels, state_dim]` |
| `states` | The state after every token. | `[batch, seq, channels, state_dim]` |

Sources: [site/docs/usage/selective-scan.md:111-117](), [site/docs/guide/architectures/mamba.md:36-45]()

Similar to DeltaNet, `attention_queries` and `attention_keys` are views that may require assignment or `torch.no_grad()` for in-place edits.

#### Diagram: Recurrent Mixer Class Hierarchy

```mermaid
classDiagram
    class Envoy {
        +input
        +output
        +source
        +skip()
    }
    class RecurrentMixer {
        <<abstract>>
        +CHUNK_KERNEL
        +RECURRENT_KERNEL
        +STATE_OP
        +SEQ_OP
        +BRANCH
        +attention_output
        +state_input
        +state_output
        +states
        +state_after(t)
        +set_state_after(t, value)
        +route_kernels(family, kernel)
    }
    class LinearAttention {
        +attention_queries
        +attention_keys
        +attention_values
        +decays
        +betas
        +attention_head_outputs
    }
    class SelectiveScan {
        +attention_queries
        +attention_keys
        +attention_values
        +betas
        +decays
        +attention_head_outputs
    }
    class StateSpace {
        +attention_queries
        +attention_keys
        +attention_values
        +betas
        +decays
        +attention_head_outputs
    }

    Envoy <|-- RecurrentMixer
    RecurrentMixer <|-- LinearAttention
    RecurrentMixer <|-- SelectiveScan
    RecurrentMixer <|-- StateSpace
```
Sources: [nnterp/components/recurrent.py:257-446](), [nnterp/components/linear_attention.py:23-96](), [nnterp/components/selective_scan.py:23-117](), [nnterp/components/state_space.py:23-100]()

## Hybrid Architectures

Many modern models combine different types of blocks. For example, Qwen3-Next, Qwen3.5, OLMo-Hybrid, and Kimi-Linear interleave Gated DeltaNet blocks with traditional attention blocks. Falcon-H1 mixes Mamba-2 and attention side-by-side in every block. Jamba mixes Mamba-1 blocks with attention and MoE blocks.

`nnterp` handles these hybrid architectures by allowing `StandardizedTransformer` to resolve the correct component type (`LinearAttention`, `StateSpace`, `SelectiveScan`, `Attention`, `Mlp`, `Moe`) for each layer based on the model's configuration (`config.layer_types`) or by inspecting the module tree. The `support()` method will accurately report the availability of values for each specific block type.

Sources: [site/docs/guide/architectures/delta-net.md:61-64](), [site/docs/guide/architectures/mamba-2.md:71-85](), [site/docs/guide/architectures/mamba.md:65-70]()

---

