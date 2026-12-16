<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 5 Reference Implementation (Python Runtime) · fetched 2026-11-19 -->

# Reference Implementation (Python Runtime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ShapeAnnotationSemantics.md](docs/ShapeAnnotationSemantics.md)
- [onnx/backend/test/__init__.py](onnx/backend/test/__init__.py)
- [onnx/backend/test/case/node/resize.py](onnx/backend/test/case/node/resize.py)
- [onnx/reference/op_run.py](onnx/reference/op_run.py)
- [onnx/reference/ops/experimental/op_im2col.py](onnx/reference/ops/experimental/op_im2col.py)
- [onnx/reference/ops/op_clip.py](onnx/reference/ops/op_clip.py)
- [onnx/reference/ops/op_constant.py](onnx/reference/ops/op_constant.py)
- [onnx/reference/ops/op_conv.py](onnx/reference/ops/op_conv.py)
- [onnx/reference/ops/op_gather_elements.py](onnx/reference/ops/op_gather_elements.py)
- [onnx/reference/ops/op_if.py](onnx/reference/ops/op_if.py)
- [onnx/reference/ops/op_loop.py](onnx/reference/ops/op_loop.py)
- [onnx/reference/ops/op_resize.py](onnx/reference/ops/op_resize.py)
- [onnx/reference/ops/op_scan.py](onnx/reference/ops/op_scan.py)
- [onnx/reference/ops/op_scatter_elements.py](onnx/reference/ops/op_scatter_elements.py)
- [onnx/reference/reference_evaluator.py](onnx/reference/reference_evaluator.py)
- [onnx/reference/shape_annotation_checker.py](onnx/reference/shape_annotation_checker.py)
- [tests/python/reference_evaluator_test.py](tests/python/reference_evaluator_test.py)

</details>



The ONNX reference implementation provides a pure-Python execution engine (`ReferenceEvaluator`) and a comprehensive suite of reference operator implementations (`onnx/reference/ops`) built on top of NumPy [onnx/reference/reference_evaluator.py:28-33](). Its primary purpose is to validate ONNX operator semantics, execute models for testing and debugging, and serve as an executable specification of the ONNX standard.

---

## 5.1. ReferenceEvaluator Architecture

The core evaluation engine is centered around `ReferenceEvaluator`, which parses ONNX models, graphs, functions, or individual nodes and executes them sequentially [onnx/reference/reference_evaluator.py:28-29](). Each operator is mapped to an instance of an `OpRun` subclass [onnx/reference/op_run.py:144](), which unpacks attributes, handles inputs, and performs the underlying NumPy computations. 

Control-flow operators (`If`, `Loop`, `Scan`) and function bodies require specialized execution contexts where nested subgraphs (`GraphProto`) are evaluated recursively with lexical capture and variable scoping rules [onnx/reference/ops/op_if.py:15](), [onnx/reference/ops/op_loop.py:11](), [onnx/reference/ops/op_scan.py:11](). Additionally, the runtime supports optional shape annotation checking (`ShapeAnnotationChecker`) to validate tensor shapes dynamically against static declarations [onnx/reference/reference_evaluator.py:50-59]().

```mermaid
title "Execution Flow from Model Proto to NumPy Evaluation"
graph TD
    ModelInput["User Model / Proto"] --> RefEval["ReferenceEvaluator (onnx/reference/reference_evaluator.py)"]
    RefEval --> OpDispatcher["Operator Dispatcher"]
    OpDispatcher --> OpRunClass["OpRun Base Class (onnx/reference/op_run.py)"]
    OpRunClass --> NumPyOp["NumPy / Specialized Op Implementation (onnx/reference/ops/)"]
```
*Sources: [onnx/reference/reference_evaluator.py:28-61](), [onnx/reference/op_run.py:144-185]()*

For comprehensive documentation of `ReferenceEvaluator`, `OpRun`, op dispatch, control-flow execution, and shape annotation checking, see [ReferenceEvaluator Architecture](#5.1).

---

## 5.2. Reference Operator Implementations

Operator implementations are organized under the `onnx/reference/ops` directory [onnx/reference/reference_evaluator.py:89-90](). Each operator version or variant is registered in central registries such as `_op_list.py` [onnx/reference/reference_evaluator.py:93-96](). Domain-specific operators—such as traditional machine learning operators (`ai.onnx.ml`), experimental features, and preview training operators (`ai.onnx.preview.training`)—are isolated in dedicated subpackages.

The implementations leverage NumPy vectorization where possible while faithfully adhering to complex operator specifications, such as multi-dimensional pooling (`MaxUnpool`), padded convolutions (`Conv`), interpolation and resizing (`Resize`), and sparse tensor manipulations [onnx/reference/ops/op_conv.py:56](), [onnx/reference/ops/op_resize.py]().

```mermaid
title "Control Flow and Subgraph Execution Hierarchy"
graph TD
    ParentNode["Control Flow Node (If, Loop, Scan)"] --> SubclassOp["OpRun Subclass (op_if.py, op_loop.py, op_scan.py)"]
    SubclassOp --> ContextMgr["Context & Lexical Scope Capture"]
    ContextMgr --> SubgraphExec["Subgraph Evaluator (GraphProto)"]
    SubgraphExec --> RecursiveEval["Recursive ReferenceEvaluator"]
```
*Sources: [onnx/reference/ops/op_if.py:15-41](), [onnx/reference/ops/op_loop.py:11-32](), [onnx/reference/ops/op_scan.py:11-60]()*

For complete details on the operator implementation tree, registration mechanisms (`_op_list`), domain subpackages, and representative math/tensor implementations, see [Reference Operator Implementations](#5.2).

---

