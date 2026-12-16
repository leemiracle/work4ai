<!-- source: DeepWiki mcp.deepwiki.com · repo onnxsim/onnxsim · page 8 Testing · fetched 2026-11-17 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnxsim/model_checking.py](onnxsim/model_checking.py)
- [onnxsim/onnx_simplifier.py](onnxsim/onnx_simplifier.py)
- [tests/test_python_api.py](tests/test_python_api.py)

</details>



This page describes the test suite for onnxsim, located in `tests/test_python_api.py`. It covers the central test helper, the categories of tests included, how CI skipping is handled, and how to run the tests locally. For information about the model validation logic that the tests exercise (random-input inference and output comparison), see [Model Validation and Output Comparison](#2.2). For information about the `simplify()` function parameters exercised by these tests, see [simplify() Function Reference](#2.1).

---

## Test Infrastructure

### Central Helper: `export_simplify_and_check_by_python_api`

All functional tests delegate to a single helper function, `export_simplify_and_check_by_python_api` [tests/test_python_api.py:14-37](). Its role is to encapsulate the full round-trip:

1. Export a `torch.nn.Module` to ONNX via `torch.onnx.export`
2. Optionally validate the exported model via an `is_model_valid` predicate
3. Call `onnxsim.simplify()` with `check_n=3` (three random-input verification passes)
4. Assert that `check_ok` is `True`
5. Return the simplified `onnx.ModelProto` for further structural assertions

The model path (not the `ModelProto` object) is passed to `onnxsim.simplify` [tests/test_python_api.py:35](). This is intentional: it allows the test to cover models larger than 2 GB without loading them fully into memory as Python objects.

**Signature:**

```
export_simplify_and_check_by_python_api(
    m: torch.nn.Module,
    input: Any,
    *,
    is_model_valid: Optional[Callable[[Any], bool]] = None,
    export_kwargs: Optional[Dict[str, Any]] = None,
    simplify_kwargs: Optional[Dict[str, Any]] = None,
) -> onnx.ModelProto
```

| Parameter | Purpose |
|---|---|
| `m` | The `torch.nn.Module` to export and simplify |
| `input` | Dummy input for `torch.onnx.export` |
| `is_model_valid` | Optional predicate to assert something about the pre-simplification model |
| `export_kwargs` | Passed verbatim to `torch.onnx.export` (e.g., `opset_version`, `dynamic_axes`) |
| `simplify_kwargs` | Passed verbatim to `onnxsim.simplify` (e.g., `include_subgraph`, `unused_output`, `test_input_shapes`) |

Sources: [tests/test_python_api.py:14-37]()

---

### CI Skip Decorator

Some tests are excluded from CI due to memory constraints (typically requiring several gigabytes of RAM). The helper `skip_in_ci()` [tests/test_python_api.py:44-47]() reads the `CI` environment variable. If that variable is set to a logically positive value (`"1"`, `"on"`, or `"true"` — checked case-insensitively by `str_is_logical_positive` [tests/test_python_api.py:40-41]()), the test is skipped with a `"memory limited"` reason message.

```python
# Applied as a decorator on memory-heavy tests:
@skip_in_ci()
def test_model_larger_than_2gb(): ...
```

Sources: [tests/test_python_api.py:40-47]()

---

## Test Flow Diagram

**Diagram: Test execution flow through the onnxsim stack**

```mermaid
flowchart TD
    T["pytest test function"]
    H["export_simplify_and_check_by_python_api()"]
    EXP["torch.onnx.export()\n→ writes tmp.onnx"]
    VALID["is_model_valid(model)\n(optional pre-check)"]
    SIM["onnxsim.simplify(model_fn, check_n=3, **simplify_kwargs)"]
    CPP["C.simplify() via cpp2py_export"]
    CHK["model_checking.compare()\n→ generate_rand_input → forward × 3"]
    ASSERT_OK["assert check_ok"]
    ASSERT_STRUCT["structural assertions\n(node count, op types, etc.)"]

    T --> H
    H --> EXP
    EXP --> VALID
    VALID --> SIM
    SIM --> CPP
    CPP --> SIM
    SIM --> CHK
    CHK --> SIM
    SIM --> ASSERT_OK
    ASSERT_OK --> ASSERT_STRUCT
```

Sources: [tests/test_python_api.py:14-37](), [onnxsim/onnx_simplifier.py:100-235](), [onnxsim/model_checking.py:15-185]()

---

## Test Categories

### Basic Constant Folding

These tests verify that pure constant subgraphs are folded away, leaving only the residual computation. They use `do_constant_folding=False` in `torch.onnx.export` to prevent PyTorch from pre-folding before the model even reaches onnxsim.

| Test | Module behavior | Expected result |
|---|---|---|
| `test_just_reshape` | `x.view(...)` with shape arithmetic | 1 node remaining |
| `test_a_model_not_need_simplification` | `x + 1` (no constant sub-expression) | 1 node remaining |
| `test_remove_unused_initializer` | `x + w.T` (transpose of parameter) | 1 node, 1 initializer |

`test_just_reshape` passes `do_constant_folding=False` [tests/test_python_api.py:61](). Without it, PyTorch itself would fold the shape constants before export, making the test trivial.

`test_remove_unused_initializer` uses `is_model_valid` to confirm that a `Transpose` node is present in the pre-simplification model [tests/test_python_api.py:231-233](), ensuring onnxsim actually performed the folding.

Sources: [tests/test_python_api.py:50-78](), [tests/test_python_api.py:217-237]()

---

### Subgraph Simplification

`test_exprimental_simplify_subgraph` [tests/test_python_api.py:80-102]() uses `torch.jit.script` to produce a model with an `If` operator (control flow with true/false branch subgraphs). It calls `simplify_kwargs={"include_subgraph": True}`.

The test comment notes that even with `include_subgraph=True`, onnxsim cannot fully simplify the conditional because a canonical pass in `onnx-optimizer` is needed. The test therefore only verifies that the output model is structurally valid and has the expected node counts in both branches [tests/test_python_api.py:88-102]():

- Top-level graph: 3 nodes
- True-branch subgraph: 2 nodes
- False-branch subgraph: 1 node

Sources: [tests/test_python_api.py:80-102]()

---

### Dynamic Input Shapes

`test_dynamic_batch_size` [tests/test_python_api.py:105-124]() exports a model with a dynamic batch dimension (`dynamic_axes={"input": {0: "batch_size"}}`), then passes `simplify_kwargs={"test_input_shapes": {"input": [2, 3, 4, 5]}}` to provide a concrete shape for the validation runs. This exercises the `test_input_shapes` path in `simplify()` and the `generate_rand_input` path in `model_checking.compare()`.

Sources: [tests/test_python_api.py:105-124](), [onnxsim/model_checking.py:100-129]()

---

### Unused Output Pruning

`test_unused_output` [tests/test_python_api.py:180-214]() defines a model with three independent output branches and passes `simplify_kwargs={"unused_output": ["output1", "output2"]}`. The resulting simplified model should retain only the computation path for `output0`, yielding 4 nodes.

This exercises `remove_unused_output()` in `onnx_simplifier.py` [onnxsim/onnx_simplifier.py:44-57]().

Sources: [tests/test_python_api.py:180-214](), [onnxsim/onnx_simplifier.py:44-57]()

---

### Optional Input Handling

`test_unset_optional_input` [tests/test_python_api.py:270-305]() constructs an ONNX model directly (without PyTorch) using `onnx.helper.make_node` and `onnx.helper.make_model`. The model has a `Resize` node with an empty string (`""`) for optional inputs. After simplification, all inputs are constant initializers, so the entire node should be folded into a single initializer.

This test does **not** use `export_simplify_and_check_by_python_api`; it calls `onnxsim.simplify(model, check_n=3)` directly [tests/test_python_api.py:300](), verifying that the model goes from 1 node and 2 initializers to 0 nodes and 1 initializer.

Sources: [tests/test_python_api.py:270-305]()

---

### `perform_optimization=False` Path

`test_perform_optimization_false` [tests/test_python_api.py:308-327]() verifies that calling `onnxsim.simplify(onnx_model, perform_optimization=False, skip_shape_inference=True)` does not raise an error and returns a non-`None` model. This tests the branch in `simplify()` where `skipped_optimizers` is set to `None` [onnxsim/onnx_simplifier.py:157-159]().

Sources: [tests/test_python_api.py:308-327](), [onnxsim/onnx_simplifier.py:157-159]()

---

### Large Model (>2 GB) — CI-Skipped

`test_model_larger_than_2gb` [tests/test_python_api.py:240-267]() defines a model with five `500 MB` parameters. The total model weight is `~2.5 GB`. This exercises the fallback path in `simplify()` that serializes to a temporary directory and uses `C.simplify_path()` instead of the in-memory `C.simplify()` [onnxsim/onnx_simplifier.py:215-234]().

This test is decorated with `@skip_in_ci()` and will not run in GitHub Actions.

Sources: [tests/test_python_api.py:240-267](), [onnxsim/onnx_simplifier.py:210-234]()

---

### torchvision Integration Tests — CI-Skipped

Several tests run `export_simplify_and_check_by_python_api` against real torchvision models. All are decorated with `@skip_in_ci()`.

| Test | Model | Notes |
|---|---|---|
| `test_torchvision_fasterrcnn_fpn` | `fasterrcnn_resnet50_fpn` | opset 11, `include_subgraph` excluded |
| `test_torchvision_maskrcnn_fpn_opset11` | `maskrcnn_resnet50_fpn` | opset 11 required |
| `test_torchvision_keypointrcnn_fpn` | `keypointrcnn_resnet50_fpn` | opset 11 required |
| `test_torchvision_shufflenet_v2` | `shufflenet_v2_x1_0` | segfaults in CI due to memory |
| `test_torchvision_mnasnet` | `mnasnet1_0` | segfaults in CI due to memory |
| `test_torchvision_deeplabv3` | `deeplabv3_resnet50` | — |

Sources: [tests/test_python_api.py:128-177]()

---

## Test-to-Code Entity Map

**Diagram: Test cases and the `onnxsim` code paths they exercise**

```mermaid
flowchart LR
    subgraph "tests/test_python_api.py"
        T1["test_just_reshape"]
        T2["test_a_model_not_need_simplification"]
        T3["test_exprimental_simplify_subgraph"]
        T4["test_dynamic_batch_size"]
        T5["test_unused_output"]
        T6["test_remove_unused_initializer"]
        T7["test_unset_optional_input"]
        T8["test_perform_optimization_false"]
        T9["test_model_larger_than_2gb\n(skip_in_ci)"]
        T10["test_torchvision_*\n(skip_in_ci)"]
    end

    subgraph "onnxsim/onnx_simplifier.py"
        SIM["simplify()"]
        RUO["remove_unused_output()"]
        RII["remove_initializer_from_input()"]
        PARSE["parse_size()"]
    end

    subgraph "onnxsim/model_checking.py"
        CMP["compare()"]
        GRI["generate_rand_input()"]
        FWD["forward()"]
    end

    subgraph "onnxsim/cpp2py_export.cc"
        CSIM["C.simplify()"]
        CPATH["C.simplify_path()"]
    end

    T1 --> SIM
    T2 --> SIM
    T3 --> SIM
    T4 --> SIM
    T5 --> RUO
    T5 --> SIM
    T6 --> RII
    T6 --> SIM
    T7 --> SIM
    T8 --> SIM
    T9 --> CPATH
    T10 --> SIM

    SIM --> CSIM
    SIM --> CMP
    CMP --> GRI
    CMP --> FWD
    T9 --> CPATH
```

Sources: [tests/test_python_api.py:1-329](), [onnxsim/onnx_simplifier.py:100-235](), [onnxsim/model_checking.py:15-185]()

---

## Test Summary Table

| Test | CI | Key assertion |
|---|---|---|
| `test_just_reshape` | ✅ runs | `len(graph.node) == 1` |
| `test_a_model_not_need_simplification` | ✅ runs | `len(graph.node) == 1` |
| `test_exprimental_simplify_subgraph` | ✅ runs | Subgraph node counts; model valid |
| `test_dynamic_batch_size` | ✅ runs | `len(graph.node) == 1` |
| `test_unused_output` | ✅ runs | `len(graph.node) == 4` |
| `test_remove_unused_initializer` | ✅ runs | `len(graph.node) == 1`, `len(graph.initializer) == 1` |
| `test_unset_optional_input` | ✅ runs | 0 nodes, 1 initializer |
| `test_perform_optimization_false` | ✅ runs | `model is not None` |
| `test_model_larger_than_2gb` | ⛔ skipped | `len(graph.node) == 1` |
| `test_torchvision_fasterrcnn_fpn` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_maskrcnn_fpn_opset11` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_keypointrcnn_fpn` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_shufflenet_v2` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_mnasnet` | ⛔ skipped | `check_ok == True` |
| `test_torchvision_deeplabv3` | ⛔ skipped | `check_ok == True` |

Sources: [tests/test_python_api.py:50-329]()

---

## Running Tests Locally

Tests use `pytest`. The following dependencies must be installed:

- `onnxsim` (built from source or installed)
- `torch`
- `torchvision`
- `pytest`
- `onnxruntime`

```bash
# From the repository root
pytest tests/test_python_api.py -v
```

To also run the CI-skipped tests (requires several GB of available RAM):

```bash
# Do not set CI=1 / CI=true in your environment
pytest tests/test_python_api.py -v
```

If the environment variable `CI` is set to `"1"`, `"on"`, or `"true"` (any casing), all tests decorated with `@skip_in_ci()` will be skipped automatically [tests/test_python_api.py:44-47]().

Sources: [tests/test_python_api.py:40-47]()