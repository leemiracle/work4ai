<!-- source: DeepWiki mcp.deepwiki.com · repo arcee-ai/mergekit · page 3 Merge Methods · fetched 2026-11-28 -->

# Merge Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/create_a_merge_method.md](docs/create_a_merge_method.md)
- [docs/merge_methods.md](docs/merge_methods.md)
- [mergekit/merge_methods/__init__.py](mergekit/merge_methods/__init__.py)
- [mergekit/merge_methods/easy_define.py](mergekit/merge_methods/easy_define.py)
- [mergekit/merge_methods/generalized_task_arithmetic.py](mergekit/merge_methods/generalized_task_arithmetic.py)
- [mergekit/merge_methods/karcher.py](mergekit/merge_methods/karcher.py)
- [mergekit/merge_methods/nearswap.py](mergekit/merge_methods/nearswap.py)
- [mergekit/merge_methods/ram.py](mergekit/merge_methods/ram.py)
- [mergekit/merge_methods/registry.py](mergekit/merge_methods/registry.py)
- [mergekit/sparsify.py](mergekit/sparsify.py)
- [tests/test_basic_merges.py](tests/test_basic_merges.py)
- [tests/test_sparsify.py](tests/test_sparsify.py)

</details>



This page documents the merge method system: the abstract `MergeMethod` interface, the `REGISTERED_MERGE_METHODS` registry, how a method is selected via YAML configuration, and a reference summary of all built-in methods.

For detailed parameter documentation and usage examples for each method, see the child pages:
- Linear and interpolation methods → [Linear and SLERP Methods](#3.1)
- Task arithmetic family → [Task Arithmetic Methods](#3.2)
- Model Stock, Karcher, Passthrough, SCE, RAM, Arcee Fusion → [Advanced Methods](#3.3)
- Sparsification internals → [Sparsification Techniques](#3.4)
- Adding your own method → [Creating Custom Merge Methods](#3.5)

---

## The `MergeMethod` Interface

Every merge strategy in MergeKit is an instance of a class that satisfies the `MergeMethod` abstract base class, defined in [mergekit/merge_methods/base.py]().

Each `MergeMethod` instance must implement:

| Method | Return Type | Purpose |
|---|---|---|
| `name()` | `str` | YAML key used in `merge_method:` field |
| `pretty_name()` | `Optional[str]` | Human-readable display name (model cards) |
| `reference_url()` | `Optional[str]` | Link to paper or reference source |
| `parameters()` | `List[ConfigParameterDef]` | Method-level parameters (applied globally) |
| `tensor_parameters()` | `List[ConfigParameterDef]` | Per-model parameters (applied per tensor) |
| `make_task(...)` | `Task` | Produces a DAG task node for this merge operation |

`ConfigParameterDef` specifies a parameter name, whether it is required, and a default value. The `make_task()` method receives resolved parameter values and returns a `Task` object that integrates into the execution graph (see [Task Execution Framework](#2.3)).

Sources: [mergekit/merge_methods/base.py](), [mergekit/merge_methods/karcher.py:63-107](), [mergekit/merge_methods/generalized_task_arithmetic.py:28-99]()

---

## The Registry

**Method lookup diagram:**

```mermaid
flowchart LR
    A["YAML: merge_method: ties"] --> B["MergeConfiguration.merge_method"]
    B --> C["mergekit.merge_methods.get(method_name)"]
    C --> D["REGISTERED_MERGE_METHODS dict"]
    D --> E["MergeMethod instance"]
    E --> F["MergeMethod.make_task(...)"]
    F --> G["Task node in DAG"]
```

Sources: [mergekit/merge_methods/__init__.py:15-18](), [mergekit/merge_methods/registry.py:103-105]()

### `STATIC_MERGE_METHODS` and `REGISTERED_MERGE_METHODS`

[mergekit/merge_methods/registry.py:20-101]() defines `STATIC_MERGE_METHODS`, a list of pre-constructed `MergeMethod` instances. These are converted into `REGISTERED_MERGE_METHODS`, a `Dict[str, MergeMethod]` keyed by `method.name()`.

```python
REGISTERED_MERGE_METHODS: Dict[str, MergeMethod] = {
    method.name(): method for method in STATIC_MERGE_METHODS
}
```

[mergekit/merge_methods/registry.py:103-105]()

### Decorator-Registered Methods

Several methods are registered via the `@merge_method` decorator defined in [mergekit/merge_methods/easy_define.py:26-31](). The decorator generates a `MergeMethod` subclass and inserts it into `REGISTERED_MERGE_METHODS` as a side effect of module import.

The `__init__.py` triggers these registrations explicitly:

```python
import mergekit.merge_methods.multislerp
import mergekit.merge_methods.nearswap
import mergekit.merge_methods.ram
import mergekit.merge_methods.sce
```

[mergekit/merge_methods/__init__.py:4-7]()

### `get()` Function

The `get()` function provides a single entry point for retrieving a method instance by name.

```python
def get(method: str) -> MergeMethod:
    if method in REGISTERED_MERGE_METHODS:
        return REGISTERED_MERGE_METHODS[method]
    raise RuntimeError(f"Unimplemented merge method {method}")
```

[mergekit/merge_methods/__init__.py:15-18]()

---

## Method Class Hierarchy

**Class hierarchy diagram:**

```mermaid
classDiagram
    class MergeMethod {
        <<abstract>>
        +name() str
        +pretty_name() Optional~str~
        +reference_url() Optional~str~
        +parameters() List~ConfigParameterDef~
        +tensor_parameters() List~ConfigParameterDef~
        +make_task(...) Task
    }
    class GeneralizedTaskArithmeticMerge {
        +consensus_method Optional~ConsensusMethod~
        +sparsification_method Optional~SparsificationMethod~
        +default_normalize bool
        +default_rescale bool
        +method_name str
    }
    class LinearMerge
    class SlerpMerge
    class NuSlerpMerge
    class PassthroughMerge
    class ModelStockMerge
    class ArceeFusionMerge
    class KarcherMerge

    MergeMethod <|-- LinearMerge
    MergeMethod <|-- SlerpMerge
    MergeMethod <|-- NuSlerpMerge
    MergeMethod <|-- PassthroughMerge
    MergeMethod <|-- ModelStockMerge
    MergeMethod <|-- ArceeFusionMerge
    MergeMethod <|-- KarcherMerge
    MergeMethod <|-- GeneralizedTaskArithmeticMerge
```

Sources: [mergekit/merge_methods/registry.py:20-101](), [mergekit/merge_methods/generalized_task_arithmetic.py:28-34](), [mergekit/merge_methods/karcher.py:63-72]()

Decorator-registered methods (`nearswap`, `sce`, `ram`, `multislerp`) also effectively subclass `MergeMethod`, though their class definitions are generated dynamically by the `pydantic.create_model` call in the decorator logic [mergekit/merge_methods/easy_define.py:171]().

---

## All Available Methods

| YAML `merge_method` | Implementation Class / Origin | Min Models | Base Model | Child Page |
|---|---|---|---|---|
| `linear` | `LinearMerge` | 2 | Not required | [Linear and SLERP Methods](#3.1) |
| `slerp` | `SlerpMerge` | 2 | Required | [Linear and SLERP Methods](#3.1) |
| `nuslerp` | `NuSlerpMerge` | 2 | Optional | [Linear and SLERP Methods](#3.1) |
| `multislerp` | `@merge_method` (multislerp.py) | 2 | Optional | [Linear and SLERP Methods](#3.1) |
| `task_arithmetic` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `ties` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `dare_ties` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `dare_linear` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `breadcrumbs` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `breadcrumbs_ties` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `della` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `della_linear` | `GeneralizedTaskArithmeticMerge` | 2 | Required | [Task Arithmetic Methods](#3.2) |
| `model_stock` | `ModelStockMerge` | 3 | Required | [Advanced Methods](#3.3) |
| `karcher` | `KarcherMerge` | 2 | Not required | [Advanced Methods](#3.3) |
| `passthrough` | `PassthroughMerge` | 1 | Not required | [Advanced Methods](#3.3) |
| `nearswap` | `@merge_method` (nearswap.py) | 2 | Required | [Advanced Methods](#3.3) |
| `sce` | `@merge_method` (sce.py) | 2 | Required | [Advanced Methods](#3.3) |
| `ram` | `@merge_method` (ram.py) | 2 | Required | [Advanced Methods](#3.3) |
| `arcee_fusion` | `ArceeFusionMerge` | 2 | Required | [Advanced Methods](#3.3) |

Sources: [mergekit/merge_methods/registry.py:20-101](), [mergekit/merge_methods/__init__.py:4-7](), [docs/merge_methods.md:5-25]()

---

## The `GeneralizedTaskArithmeticMerge` Framework

Eight of the registered methods share a single implementation: `GeneralizedTaskArithmeticMerge` [mergekit/merge_methods/generalized_task_arithmetic.py:28-34](). Each is a distinct frozen instance that varies in its configuration of consensus and sparsification:

| YAML name | `consensus_method` | `sparsification_method` | `default_normalize` | `default_rescale` |
|---|---|---|---|---|
| `task_arithmetic` | `None` | `None` | `False` | `False` |
| `ties` | `sum` | `magnitude` | `True` | `False` |
| `dare_ties` | `sum` | `random` | `False` | `True` |
| `dare_linear` | `None` | `random` | `False` | `True` |
| `breadcrumbs` | `None` | `magnitude_outliers` | `False` | `False` |
| `breadcrumbs_ties` | `sum` | `magnitude_outliers` | `False` | `False` |
| `della` | `sum` | `della_magprune` | `True` | `True` |
| `della_linear` | `None` | `della_magprune` | `False` | `True` |

Sources: [mergekit/merge_methods/registry.py:29-101]()

**Execution flow for `GTATask`:**

```mermaid
flowchart TD
    A["GTATask.execute()"] --> B["get_task_vectors()"]
    B --> C["Compute delta = model_tensor - base_tensor"]
    C --> D{"method.sparsification_method?"}
    D -- "None" --> F["Stack weighted deltas"]
    D -- "magnitude / random / etc" --> E["sparsify() from mergekit/sparsify.py"]
    E --> F
    F --> G{"method.consensus_method?"}
    G -- "None" --> H["Sum weighted deltas"]
    G -- "sum / count" --> I["get_mask(): sign consensus"]
    I --> H
    H --> J{"normalize?"}
    J -- "True" --> K["Divide by weight sum"]
    J -- "False" --> L["Apply lambda scaling"]
    K --> L
    L --> M["Return base + mixed_delta"]
```

Sources: [mergekit/merge_methods/generalized_task_arithmetic.py:119-184]()

### `ConsensusMethod` and `SparsificationMethod`

- **Consensus**: Defined in [mergekit/merge_methods/generalized_task_arithmetic.py:23-25](). `sum` is the standard TIES approach (majority sign weighted by magnitude).
- **Sparsification**: Defined in [mergekit/sparsify.py:10-14](). Methods include `magnitude` pruning, `random` (Bernoulli) pruning, and specialized variants like `della_magprune`.
- **Rescaling**: `RescaleNorm` [mergekit/sparsify.py:17-19]() allows the `sparsify()` function to restore the L1, L2, or Linf norm of the tensor after pruning.

---

## Selecting a Method in YAML

The `merge_method` field in a YAML configuration selects the method by its `name()` string. At runtime, the `MergeConfiguration` reader uses the registry to find the corresponding `MergeMethod` object.

```yaml
merge_method: ties
base_model: path/to/base
models:
  - model: path/to/model_a
    parameters:
      weight: 0.5
      density: 0.5
  - model: path/to/model_b
    parameters:
      weight: 0.5
      density: 0.5
```

The planner calls `MergeMethod.make_task()` for every weight in the model architecture, creating a `Task` that will eventually be executed by the `Executor` [mergekit/merge_methods/base.py:53-61]().

Sources: [mergekit/merge_methods/__init__.py:15-18](), [tests/test_basic_merges.py:171-179]()

---

