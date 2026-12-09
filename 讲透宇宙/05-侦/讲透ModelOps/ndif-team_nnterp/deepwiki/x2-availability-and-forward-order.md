<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · extra page Availability and Forward Order · fetched 2026-11-28 -->

# Availability and Forward Order

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/api-quick-reference.md](docs/reference/api-quick-reference.md)
- [docs/usage/availability.md](docs/usage/availability.md)
- [nnterp/components/state_space.py](nnterp/components/state_space.py)
- [nnterp/order.py](nnterp/order.py)
- [nnterp/standardized.py](nnterp/standardized.py)
- [site/docs/guide/names.md](site/docs/guide/names.md)
- [site/docs/guide/values/availability.md](site/docs/guide/values/availability.md)
- [site/docs/guide/values/layouts.md](site/docs/guide/values/layouts.md)
- [site/docs/reference/glossary.md](site/docs/reference/glossary.md)
- [tests/test_order.py](tests/test_order.py)

</details>



This page details how `nnterp` determines and reports the availability of standard values within a model. It covers the `Unavailable` error, the `support()` method, and the `nnterp/order.py` module, which tracks the forward pass order of values.

## Value Availability

Not all standard values are present in every model checkpoint. For example, some models lack an MLP module, or certain attention interior values might be unavailable if the model uses `sdpa` (Scaled Dot-Product Attention) instead of `eager` attention. `nnterp` provides mechanisms to query value availability before execution and raises specific errors when unavailable values are accessed.

### `model.support()`

The `support()` method on a `StandardizedTransformer` instance provides a comprehensive report of which standard values are available for that specific model and why others are not [nnterp/standardized.py:509-510]().

- **Return Value**: `support()` returns a dictionary where keys are standard value names (e.g., `"logits"`, `"self_attn.attention_probabilities"`).
    - A `None` value indicates the value is available.
    - A string value provides the reason for unavailability.
    - For block-level values, if all blocks have the value, it's `None`. Otherwise, it's a dictionary `{layer_index: reason}` for blocks where the value is unavailable [docs/usage/availability.md:40-42]().

- **Forms of `support()`**:
    - `model.support()`: Reports availability for all root values and all block values across all layers [docs/usage/availability.md:40-42]().
    - `model.support(layer=i)`: Reports availability for values within a specific layer `i` [docs/usage/availability.md:43]().
    - `envoy.support()`: Reports availability for values directly hosted by a specific envoy (e.g., `model.layers[0].self_attn.support()`) [docs/usage/availability.md:44]().

- **Example**:
    ```python
    from nnterp import StandardizedTransformer

    model = StandardizedTransformer("facebook/opt-125m", dispatch=True)
    support = model.support()

    print(support["layer_output"]) # None
    print(support["self_attn.attention_probabilities"][0]) # "read inside the eager attention forward, but this model runs 'sdpa'; ..."
    print("mlp.mlp_output" in support) # False (OPT has no MLP)
    ```
    [docs/usage/availability.md:26-33]()

- **Reasons for Unavailability**: Common reasons include:
    - `read inside the eager attention forward, but this model runs 'sdpa'; load with attn_implementation='eager'`: For attention interior values when `attn_implementation` is not `"eager"` [docs/usage/availability.md:125-127]().
    - `no self_attn module on this block`: For values of a module that is absent on a specific block (common in hybrid architectures) [docs/usage/availability.md:90-91]().
    - `the state after each token is materialized only by the token-by-token kernel`: For recurrent mixer states when not configured for per-token state materialization [docs/usage/availability.md:94-97]().

Sources: [nnterp/standardized.py:509-510](), [docs/usage/availability.md:40-44](), [docs/usage/availability.md:26-33](), [docs/usage/availability.md:125-127](), [docs/usage/availability.md:90-91](), [docs/usage/availability.md:94-97]()

### `Unavailable` Error

Attempting to read or write an unavailable value will raise an `nnterp.Unavailable` exception [nnterp/components/eproperty.py:100-101](). This error is raised at the point of access, before the model's forward pass begins, and includes the same reason string reported by `support()` [docs/usage/availability.md:109-111]().

```python
import nnterp

model = nnterp.StandardizedTransformer("openai-community/gpt2", dispatch=True)
try:
    with model.trace("The Eiffel Tower is in"):
        pattern = model.layers[0].self_attn.attention_probabilities.save()
except nnterp.Unavailable as error:
    print(error)
# Unavailable: model.transformer.h.0.attn.attention_probabilities is not available:
#   read inside the eager attention forward, but this model runs 'sdpa'; load with attn_implementation='eager'
```
[docs/usage/availability.md:113-117]()

If a module itself does not exist on a block (e.g., `mlp` on OPT), accessing it will raise a standard `AttributeError`, not `Unavailable` [docs/usage/availability.md:119-121]().

Sources: [nnterp/components/eproperty.py:100-101](), [docs/usage/availability.md:109-111](), [docs/usage/availability.md:113-117](), [docs/usage/availability.md:119-121]()

## Forward Order Tracking (`nnterp/order.py`)

The `nnterp/order.py` module is responsible for determining the execution order of standard values during a model's forward pass. This information is crucial for understanding data flow and for sorting interventions or reads in a causally consistent manner.

### `model.order()` and `model.rank()`

`StandardizedTransformer` instances provide two methods to query the forward order:

-   `model.order(layer: int | None = None) -> dict[str, int]`: Returns a dictionary mapping standard value names to their rank (an integer representing their position in the forward pass).
    -   If `layer` is `None`, it returns the order of root-level values.
    -   If `layer` is an integer, it returns the order of values within that specific block [tests/test_order.py:40-44]().
    -   The ranks are relative to the scope (root or block), starting from 0.

-   `model.rank(name: str, layer: int | None = None) -> tuple[int, int]`: Returns a tuple `(layer_index, value_rank)` representing the global rank of a specific value.
    -   `layer_index` is `-1` for root values before any blocks, `model.num_layers` for root values after all blocks, and the actual layer index for block-specific values.
    -   `value_rank` is the rank within that specific scope [tests/test_order.py:45-49]().
    -   This global rank can be used to sort a list of reads to ensure they are processed in forward order [tests/test_order.py:54-57]().

### Implementation Details

The forward order is determined by a "probe run" using `nnterp.order.probe()` [nnterp/order.py:26-49]().

1.  **`nnterp.order.available(host, prefix)`**: Gathers all available standard values for a given host (e.g., `model`, `Layer`, `Attention`) [nnterp/order.py:13-15]().
2.  **`nnterp.order.block_values(block)`**: Extends `available` to include values from a block and its standard children (e.g., `self_attn`, `mlp`) [nnterp/order.py:18-22]().
3.  **`nnterp.order.compute(model)`**: This is the core function that orchestrates the probing [nnterp/order.py:53-88]().
    -   It identifies unique "shapes" of blocks (block class and the set of values it contains) to avoid redundant probing in hybrid models [nnterp/order.py:64-66]().
    -   It collects all available root values and one instance of each unique block shape as `targets` [nnterp/order.py:67-70]().
    -   It attempts to run `probe` using `model.scan` (which uses meta tensors and no weights for efficiency) [nnterp/order.py:71-72]().
    -   If `model.scan` fails (e.g., due to data-dependent branches in the forward pass), it falls back to `model.trace`, which loads weights [nnterp/order.py:73-74]().
    -   The `probe` function performs a special trace:
        -   It invokes the model with a dummy prompt.
        -   For each target value, it performs an empty `tracer.invoke()` and accesses the value (`getattr(host, prop.name)`). This action "parks" the read until the forward pass reaches that value's location.
        -   When the value is reached, its `location` (either its source operation or its derived property identifier) is recorded along with its `layer` and `name`.
        -   The list of recorded locations is returned in the order they were encountered during the forward pass [nnterp/order.py:39-49]().
    -   The `compute` function then processes these ordered locations to assign ranks, handling root values before blocks (`-1`), within blocks (`layer_index`), and root values after blocks (`num_layers`) [nnterp/order.py:76-86]().
4.  **`nnterp.order.cached(model)`**: Caches the computed order for a given model instance to avoid recomputing it [nnterp/order.py:91-94](). This also ensures that kernel routing (e.g., `route_kernels`) is applied before the order is measured.

### Diagram: Forward Order Computation Flow

```mermaid
graph TD
    A["StandardizedTransformer.order()/rank()"] --> B{Is order cached?};
    B -- Yes --> C["Return cached order"];
    B -- No --> D["nnterp.order.cached()"];

    D --> E["nnterp.order.compute(model)"];

    E --> F["Identify unique block shapes"];
    E --> G["Collect all available root values and one of each block shape as 'targets'"];

    G --> H{"Try nnterp.order.probe(model, targets, model.scan)"};
    H -- Success --> I["Process probe results"];
    H -- Failure (e.g., meta tensor issues) --> J{"Try nnterp.order.probe(model, targets, model.trace)"};
    J -- Success --> I;
    J -- Failure --> K["Raise error"];

    I --> L["Assign ranks: -1 (pre-blocks), layer_idx (in-block), num_layers (post-blocks)"];
    L --> M["Cache computed order"];
    M --> C;

    subgraph nnterp.order.probe()
        P1["tracer.invoke('dummy prompt')"]
        P2["For each target (layer, name, host, prop):"]
        P3["  tracer.invoke()"]
        P4["  Access value: getattr(host, prop.name)"]
        P5["  (Read parks until forward reaches value's location)"]
        P6["  Record (layer, name, location) when value is served"]
        P1 --> P2;
        P2 --> P3;
        P3 --> P4;
        P4 --> P5;
        P5 --> P6;
        P6 --> P7["Return ordered list of (layer, name, location)"];
    end

    H --> P1;
    J --> P1;
```
**Diagram: Forward Order Computation Flow**

Sources: [nnterp/order.py:26-49](), [nnterp/order.py:13-15](), [nnterp/order.py:18-22](), [nnterp/order.py:53-88](), [nnterp/order.py:64-66](), [nnterp/order.py:67-70](), [nnterp/order.py:71-72](), [nnterp/order.py:73-74](), [nnterp/order.py:39-49](), [nnterp/order.py:76-86](), [nnterp/order.py:91-94](), [tests/test_order.py:40-44](), [tests/test_order.py:45-49](), [tests/test_order.py:54-57]()

### Example: Llama Block Order

The `tests/test_order.py` file provides a concrete example of the expected forward order for a Llama block:

```python
LLAMA_BLOCK = {
    "layer_input": 0,
    "attention_norm_output": 1,
    "self_attn.attention_queries": 2,
    "self_attn.attention_keys": 2,
    "self_attn.attention_values": 2,
    "self_attn.attention_scores": 3,
    "self_attn.attention_probabilities": 4,
    "self_attn.attention_head_outputs": 5,
    "self_attn.attention_premix": 6,
    "self_attn.attention_output": 7,
    "layer_mid": 8,
    "mlp_norm_output": 9,
    "mlp_input": 10,
    "mlp.mlp_activation": 11,
    "mlp.mlp_neurons": 12,
    "mlp.mlp_output": 13,
    "layer_output": 14,
}
```
[tests/test_order.py:12-30]()

Notice that `attention_queries`, `attention_keys`, and `attention_values` share the same rank (2). This is because they are typically arguments to a single attention call and are considered to occur at the same "location" in the forward pass [nnterp/order.py:45-46]().

Sources: [tests/test_order.py:12-30](), [nnterp/order.py:45-46]()

---

