<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · extra page Attention, MLP and MoE Components · fetched 2026-11-28 -->

# Attention, MLP and MoE Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extending/overriding-values.md](docs/extending/overriding-values.md)
- [docs/usage/mixture-of-experts.md](docs/usage/mixture-of-experts.md)
- [nnterp/components/attention.py](nnterp/components/attention.py)
- [nnterp/components/moe.py](nnterp/components/moe.py)
- [nnterp/families/bloom.py](nnterp/families/bloom.py)
- [nnterp/families/dbrx.py](nnterp/families/dbrx.py)
- [nnterp/families/doge.py](nnterp/families/doge.py)
- [nnterp/families/granitemoe.py](nnterp/families/granitemoe.py)
- [nnterp/families/granitemoe_swa.py](nnterp/families/granitemoe_swa.py)
- [nnterp/families/granitemoehybrid.py](nnterp/families/granitemoehybrid.py)
- [nnterp/families/granitemoeshared.py](nnterp/families/granitemoeshared.py)
- [nnterp/families/minimax_m2.py](nnterp/families/minimax_m2.py)
- [nnterp/families/olmo_hybrid.py](nnterp/families/olmo_hybrid.py)
- [nnterp/families/qwen2_moe.py](nnterp/families/qwen2_moe.py)
- [nnterp/families/qwen3_moe.py](nnterp/families/qwen3_moe.py)
- [nnterp/families/zaya.py](nnterp/families/zaya.py)
- [tests/families/test_doge.py](tests/families/test_doge.py)
- [tests/families/test_mamba.py](tests/families/test_mamba.py)
- [tests/families/test_mamba2.py](tests/families/test_mamba2.py)
- [tests/families/test_minimax_m2.py](tests/families/test_minimax_m2.py)
- [tests/families/test_olmo3.py](tests/families/test_olmo3.py)

</details>



This page details the implementation of standard values within the `Attention`, `Mlp`, and `Moe` components. It covers how interior values like query, key, value (q/k/v) tensors, attention scores, probabilities, head outputs, and Mixture-of-Experts (MoE) routing values are exposed and managed by `nnterp`.

## Attention Component

The `Attention` component standardizes access to the internal workings of a transformer's attention mechanism. It provides `EProperty` descriptors for various tensors involved in the attention computation.

### Key Values and Their Locations

The `Attention` component exposes several key values:

*   `attention_input`: The input to the attention sublayer [nnterp/components/attention.py:39-41]().
*   `attention_queries`: The queries tensor, typically after projection and rotary embeddings [nnterp/components/attention.py:45-47]().
*   `attention_keys`: The keys tensor, typically after projection and rotary embeddings [nnterp/components/attention.py:51-53]().
*   `attention_values`: The values tensor, typically after projection [nnterp/components/attention.py:57-59]().
*   `attention_scores`: The raw attention scores (logits) before softmax [nnterp/components/attention.py:63-65]().
*   `attention_probabilities`: The attention probabilities after softmax [nnterp/components/attention.py:69-71]().
*   `attention_head_outputs`: The output of each attention head before concatenation [nnterp/components/attention.py:75-77]().
*   `attention_output`: The final output of the attention sublayer, added to the residual stream [nnterp/components/attention.py:81-83]().

These values are typically sourced from specific operations within the native attention module's forward pass. For example, `attention_queries` often points to the output of the query projection or a subsequent operation like rotary embedding [nnterp/components/attention.py:45-47]().

### Data Flow in Attention

The following diagram illustrates the typical data flow within an attention mechanism and how `nnterp` components map to these stages.

```mermaid
graph TD
    A[Input to Attention Sublayer] --> B{Query Projection}
    A --> C{Key Projection}
    A --> D{Value Projection}

    B --> B1[attention_queries]
    C --> C1[attention_keys]
    D --> D1[attention_values]

    B1 -- "Dot Product" --> E[attention_scores]
    C1 -- "Dot Product" --> E

    E -- "Softmax" --> F[attention_probabilities]

    F -- "Weighted Sum" --> G[attention_head_outputs]
    D1 -- "Weighted Sum" --> G

    G -- "Concatenate & Output Projection" --> H[attention_output]

    subgraph nnterp Attention Component
        B1
        C1
        D1
        E
        F
        G
        H
    end
```
Sources: [nnterp/components/attention.py:39-83]()

## MLP Component

The `Mlp` component standardizes access to the internal values of a transformer's Multi-Layer Perceptron (MLP) or feed-forward network.

### Key Values and Their Locations

The `Mlp` component exposes:

*   `mlp_input`: The input to the MLP sublayer [nnterp/components/mlp.py:30-32]().
*   `mlp_activation`: The output of the activation function within the MLP (e.g., GELU, ReLU) [nnterp/components/mlp.py:36-38]().
*   `mlp_neurons`: The input to the final down-projection layer of the MLP [nnterp/components/mlp.py:42-44]().
*   `mlp_output`: The final output of the MLP sublayer, added to the residual stream [nnterp/components/mlp.py:48-50]().

These values are typically sourced from specific modules or operations within the native MLP's forward pass, such as `act_fn.output` for `mlp_activation` and `down_proj.input` for `mlp_neurons` [nnterp/components/mlp.py:36-44]().

### Data Flow in MLP

```mermaid
graph TD
    A[Input to MLP Sublayer] --> B{Up Projection}
    B --> C{Activation Function}
    C --> D{Down Projection}
    D --> E[MLP Output]

    subgraph nnterp MLP Component
        A_mlp_input[mlp_input]
        C_mlp_activation[mlp_activation]
        D_mlp_neurons[mlp_neurons]
        E_mlp_output[mlp_output]
    end

    A --> A_mlp_input
    C --> C_mlp_activation
    D --> D_mlp_neurons
    E --> E_mlp_output
```
Sources: [nnterp/components/mlp.py:30-50]()

## Mixture-of-Experts (MoE) Component

The `Moe` component extends `Mlp` to provide detailed access to the routing and expert outputs within a Mixture-of-Experts layer. It standardizes the common pattern of MoE computation: router logits, expert selection, and weighted expert outputs.

### MoE Core Logic

Most MoE implementations follow a similar pattern [nnterp/components/moe.py:4-8]():
```python
logits, w, idx = router(x)          # w, idx: [tokens, top_k]; tokens = batch * seq
routed = experts(x, idx, w)         # [tokens, hidden_size]
out    = routed (+ shared(x))
```

`nnterp` reads each value where the model consumes it:
*   `router_logits`: Inside the router's forward, before scoring [nnterp/components/moe.py:10-12]().
*   `expert_weights`, `expert_indices`: As arguments to the experts module [nnterp/components/moe.py:12-13]().
*   `expert_outputs`: Inside `transformers`' grouped experts forward [nnterp/components/moe.py:13-14]().
*   `routed_output`: As the experts' module output [nnterp/components/moe.py:14-15]().

### Key MoE Values and Their Locations

The `Moe` component exposes the following values [nnterp/components/moe.py:106-117]():

*   `router_logits`: The router's logits before scoring, shape `[batch, seq, num_experts]` [nnterp/components/moe.py:106-109](). This is typically read from the `F_linear_0` operation within the router's forward pass [nnterp/components/moe.py:47]().
*   `expert_weights`: The weight each selected expert's output is scaled by, shape `[batch, seq, top_k]` [nnterp/components/moe.py:109-111](). This is read as the third argument to the `experts` module [nnterp/components/moe.py:180-182]().
*   `expert_indices`: The expert each routing slot sends the token to, shape `[batch, seq, top_k]` (int64) [nnterp/components/moe.py:111-112](). This is read as the second argument to the `experts` module [nnterp/components/moe.py:172-174]().
*   `expert_outputs`: Each slot's weighted expert output, shape `[batch, seq, top_k, hidden_size]` [nnterp/components/moe.py:112-114](). This is read from the `weighted_out_view_0` operation within `transformers`' `grouped_mm` or `batched_mm` experts forward [nnterp/components/moe.py:51-52](). It is unavailable if `experts_implementation="eager"` [nnterp/components/moe.py:80-83]().
*   `routed_output`: The sum of the routed experts, without the shared expert [nnterp/components/moe.py:115](). This is the output of the `experts` module [nnterp/components/moe.py:190-192]().
*   `shared_expert_output`: The shared expert's contribution, if the mixture has one [nnterp/components/moe.py:116-117](). This is the output of the `shared_experts` module [nnterp/components/moe.py:200-202]().

The `Moe` component also provides `num_experts` and `top_k` properties, read from the router or experts module [nnterp/components/moe.py:146-147](). The `SCORING` attribute indicates how the router turns logits into weights (e.g., `"softmax"`, `"topk_softmax"`, `"sigmoid"`) [nnterp/components/moe.py:137-140]().

### MoE Data Flow

```mermaid
graph TD
    A[Input to MoE Layer] --> B{Router}
    B -- "router_logits" --> C{Scoring & Top-K Selection}
    C -- "expert_weights" --> D{Experts Module}
    C -- "expert_indices" --> D
    A --> D

    D -- "expert_outputs (per slot)" --> E{Sum Weighted Outputs}
    E -- "routed_output" --> F[MoE Output]

    A --> G{Shared Expert (Optional)}
    G -- "shared_expert_output" --> F

    subgraph nnterp Moe Component
        B_router_logits[router_logits]
        C_expert_weights[expert_weights]
        C_expert_indices[expert_indices]
        D_expert_outputs[expert_outputs]
        E_routed_output[routed_output]
        G_shared_expert_output[shared_expert_output]
    end

    B --> B_router_logits
    C --> C_expert_weights
    C --> C_expert_indices
    D --> D_expert_outputs
    E --> E_routed_output
    G --> G_shared_expert_output
```
Sources: [nnterp/components/moe.py:4-202](), [docs/usage/mixture-of-experts.md:20-28]()

### MoE Availability and Family-Specifics

The availability of MoE values can depend on the specific model family and its configuration. For instance, `expert_outputs` are only available if the `experts_implementation` is `"grouped_mm"` or `"batched_mm"` [nnterp/components/moe.py:75-85]().

Some families might not implement a mixture of experts in a way that exposes these standard values, or might have specific quirks:
*   **Doge**'s `DogeCDMoE` uses product-key routing, which means there's no traditional router or experts module to read values from, making most MoE values unavailable [nnterp/families/doge.py:58-62](), [tests/families/test_doge.py:132-133]().
*   **GraniteMoE-Hybrid**'s `Mlp` component (which represents the shared expert) hosts the mixture values from `block_sparse_moe` if routed experts are present [nnterp/families/granitemoehybrid.py:116-122]().
*   **MiniMax-M2** uses a sigmoid router [nnterp/families/minimax_m2.py:44]().
*   **OLMo-3** and **Gemma-2** use post-attention and post-feedforward layernorms, meaning `attention_output` and `mlp_output` are sourced from these norms rather than the attention/MLP modules directly [docs/extending/overriding-values.md:36-55](), [tests/families/test_olmo3.py:48-50]().

The `no_mixture()` method on the `Moe` class allows families to specify why a particular module does not run a mixture of experts, which then makes the related values unavailable [nnterp/components/moe.py:142-144]().

Sources: [nnterp/components/moe.py:1-228](), [docs/usage/mixture-of-experts.md:1-236](), [docs/extending/overriding-values.md:1-481](), [nnterp/families/doge.py:1-75](), [nnterp/families/granitemoehybrid.py:1-180](), [nnterp/families/minimax_m2.py:1-48](), [tests/families/test_doge.py:1-146](), [tests/families/test_olmo3.py:1-50]()

---

