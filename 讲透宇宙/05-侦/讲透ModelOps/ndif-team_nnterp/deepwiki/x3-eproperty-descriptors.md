<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · extra page EProperty Descriptors · fetched 2026-11-28 -->

# EProperty Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [GAPS.md](GAPS.md)
- [docs/developing/architecture.md](docs/developing/architecture.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/developing/eproperty-internals.md](docs/developing/eproperty-internals.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [docs/extending/adding-a-family.md](docs/extending/adding-a-family.md)
- [docs/extending/custom-values.md](docs/extending/custom-values.md)
- [docs/extending/registering.md](docs/extending/registering.md)
- [docs/patterns/cross-family-sweep.md](docs/patterns/cross-family-sweep.md)
- [docs/usage/attention-interior.md](docs/usage/attention-interior.md)
- [docs/usage/layouts.md](docs/usage/layouts.md)
- [docs/usage/loading.md](docs/usage/loading.md)
- [nnterp/components/eproperty.py](nnterp/components/eproperty.py)
- [site/docs/guide/loading.md](site/docs/guide/loading.md)
- [site/docs/guide/values/attention.md](site/docs/guide/values/attention.md)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)
- [tests/tp_worker.py](tests/tp_worker.py)

</details>



This page covers the technical internals of `EProperty` and `DerivedEProperty` descriptors in `nnterp`. It details how standard values are resolved, read via `.output` or `.source`, transformed, assigned, and how availability checks (`Unavailable`) are enforced before execution.

Sources: [nnterp/components/eproperty.py](), [docs/developing/eproperty-internals.md]()

---

## Core Architecture: `EProperty` and `DerivedEProperty`

An `EProperty` extends nnsight's native `eproperty` class (`[nnterp/components/eproperty.py]()`) by introducing two core capabilities:
1. **Compile-time and run-time availability checking** via `Unavailable` errors and check predicates (`[nnterp/components/eproperty.py]()`).
2. **Path-based key resolution**, allowing a single descriptor to target the host module, a relative sibling path, an absolute root path, or a dynamically drilled operation inside an eager forward pass (`[nnterp/components/eproperty.py]()`).

`DerivedEProperty` computes values dynamically by combining multiple served standard values during a trace.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    sub5 -- "Standard Value" --> sub6
    
    sub5_val1["\"Attention Probabilities\""] --> sub6_cls1["nnterp.components.attention.Attention.attention_probabilities"]
    sub5_val2["\"Layer Output\""] --> sub6_cls2["nnterp.components.layer.Layer.layer_output"]
    sub5_val3["\"Unavailable Reason\""] --> sub6_cls3["nnterp.components.eproperty.EProperty.reason"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `EProperty`.*

Sources: [nnterp/components/eproperty.py](), [docs/developing/eproperty-internals.md]()

---

## Resolution Paths and Data Flow

When a user reads or writes a standard value through an envoy attribute, `EProperty.__get__` and `EProperty.__set__` resolve the target location using key string patterns:

- **Host Output (`"output"`):** Targets the output of the current module (`[nnterp/components/eproperty.py]()`).
- **Relative Path (`"../norm.output"`):** Steps up or sideways across the envoy tree using native module names or aliases (`[nnterp/components/eproperty.py]()`).
- **Absolute Root Path (`"/projector.output"`):** Anchored at `envoy.root` and walked downward (`[nnterp/components/eproperty.py]()`).
- **Source Operation (`"source.<call>.source.<op>.output"`):** Drills into the runtime execution graph of a forward function, instrumenting it for the current run (`[nnterp/components/eproperty.py]()`, `[docs/developing/eproperty-internals.md]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
    A["\"Read Standard Value\""] --> B["\"Check Availability\""]
    B --> C["\"Resolve Location Path\""]
    C --> D["\"Fetch via Mediator\""]
    end

    subgraph CodeEntitySpace
    A1["EProperty.__get__"] --> B1["EProperty._check"]
    B1 --> C1["Envoy.get / SourceEnvoy.source"]
    C1 --> D1["Mediator.value"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data flow bridge from access request to nnsight `Mediator` retrieval.*

Sources: [nnterp/components/eproperty.py](), [nnsight src/nnsight/intervention/eproperty.py]()

---

## Postprocessors, Transforms, and Assignment

Reading and writing via `EProperty` leverages nnsight's `WriteBack` mechanism (`[nnsight src/nnsight/intervention/eproperty.py]()`):
- **Preprocessing:** The stub function decorated by `EProperty` acts as a preprocess on the served value before it is returned to the user (`[docs/developing/eproperty-internals.md]()`).
- **Transforms:** When a view is reshaped or sliced, a `WriteBack` closure (`partial(transform, obj, view, raw)`) is bound to `mediator.transform` (`[docs/developing/eproperty-internals.md]()`).
- **Flush on Execution:** `Mediator.flush` applies queued swaps when the worker advances, ensuring in-place edits and reassignments correctly write back into the computation graph (`[docs/developing/eproperty-internals.md]()`).
- **Tensor-Parallel Reassembly:** For models sharded across devices, `EProperty.piece_axis` gathers values along split dimensions (such as heads or neurons) on read and splits edits back across ranks (`[nnterp/components/eproperty.py](), [tests/test_tensor_parallel.py]()`).

Sources: [nnterp/components/eproperty.py](), [nnsight src/nnsight/intervention/eproperty.py](), [tests/test_tensor_parallel.py]()

---

## Error Handling and Availability (`Unavailable`)

If a checkpoint lacks a particular value (e.g., reading attention interior probabilities on a model loaded with `sdpa` instead of `eager`), the descriptor raises `Unavailable` before execution (`[nnterp/components/eproperty.py]()`):

- `EProperty.reason(obj)` evaluates the `unavailable` predicate against the envoy instance (`[nnterp/components/eproperty.py]()`).
- If a reason string is returned, `_check(obj)` raises `Unavailable` immediately upon access (`[nnterp/components/eproperty.py]()`).
- `Standard.support()` aggregates these reason states across the entire model without raising exceptions (`[docs/usage/availability.md](), [nnterp/components/eproperty.py]()`).
- Target attribute lookups that fail due to missing underlying modules raise `RuntimeError` wrapped via `_check` to prevent naked `AttributeError` suppressions (`[nnterp/components/eproperty.py]()`).

Sources: [nnterp/components/eproperty.py](), [docs/usage/availability.md]()

---

