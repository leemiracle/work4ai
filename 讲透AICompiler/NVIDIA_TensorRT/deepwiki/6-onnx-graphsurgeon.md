<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 6 ONNX GraphSurgeon · fetched 2026-11-17 -->

# ONNX GraphSurgeon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/onnx-graphsurgeon/CHANGELOG.md](tools/onnx-graphsurgeon/CHANGELOG.md)
- [tools/onnx-graphsurgeon/CONTRIBUTING.md](tools/onnx-graphsurgeon/CONTRIBUTING.md)
- [tools/onnx-graphsurgeon/LICENSE](tools/onnx-graphsurgeon/LICENSE)
- [tools/onnx-graphsurgeon/Makefile](tools/onnx-graphsurgeon/Makefile)
- [tools/onnx-graphsurgeon/docs/conf.py](tools/onnx-graphsurgeon/docs/conf.py)
- [tools/onnx-graphsurgeon/docs/ir/toc.rst](tools/onnx-graphsurgeon/docs/ir/toc.rst)
- [tools/onnx-graphsurgeon/examples/08_replacing_a_subgraph/replace.py](tools/onnx-graphsurgeon/examples/08_replacing_a_subgraph/replace.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py)
- [tools/onnx-graphsurgeon/tests/ir/test_graph.py](tools/onnx-graphsurgeon/tests/ir/test_graph.py)
- [tools/onnx-graphsurgeon/tests/onnx_models.py](tools/onnx-graphsurgeon/tests/onnx_models.py)
- [tools/onnx-graphsurgeon/tests/requirements.txt](tools/onnx-graphsurgeon/tests/requirements.txt)
- [tools/onnx-graphsurgeon/tests/test_api.py](tools/onnx-graphsurgeon/tests/test_api.py)
- [tools/onnx-graphsurgeon/tests/test_importers.py](tools/onnx-graphsurgeon/tests/test_importers.py)
- [tools/onnx-graphsurgeon/tests/test_ir.py](tools/onnx-graphsurgeon/tests/test_ir.py)
- [tools/pytorch-quantization/docs/source/_templates/layout.html](tools/pytorch-quantization/docs/source/_templates/layout.html)

</details>



## Purpose and scope

ONNX GraphSurgeon is a Python tool in `tools/onnx-graphsurgeon` for representing and modifying ONNX graphs. Its public package exposes graph IR types and the `import_onnx` and `export_onnx` entry points, providing a path between an ONNX model and an editable GraphSurgeon representation. This parent page summarizes the package, versioning, documentation, and examples; see [Graph Manipulation](#6.1), [Import and Export](#6.2), and [GraphSurgeon Examples and Tests](#6.3) for details. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-52]()

## Package overview

The package’s public module, `onnx_graphsurgeon`, re-exports `Graph`, `Node`, `Tensor`, `Variable`, `Constant`, `Function`, `import_onnx`, and `export_onnx`. The implementation is organized around the IR under `onnx_graphsurgeon/ir/`, with ONNX conversion code in `importers/` and `exporters/`; tests are organized under `tests/`. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:24-27]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:25-35]() [tools/onnx-graphsurgeon/tests/ir/test_graph.py:23-33]()

**Diagram: User task mapped to GraphSurgeon entities**

```mermaid
flowchart LR
    Model["ONNX model"] -->|"import_onnx"| Graph["Graph"]
    Graph -->|"nodes"| Node["Node"]
    Graph -->|"inputs and outputs"| Tensor["Tensor"]
    Tensor --> Variable["Variable"]
    Tensor --> Constant["Constant"]
    Graph --> Function["Function"]
    Graph -->|"export_onnx"| ModelOut["ONNX model"]
```

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-7]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:24-27]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py:27-73]()

**Diagram: Package paths mapped to workflow responsibilities**

```mermaid
flowchart TD
    User["Model editing workflow"] --> Public["onnx_graphsurgeon/__init__.py"]
    Public --> Import["import_onnx"]
    Import --> Importer["importers/onnx_importer.py"]
    Importer --> IR["ir/Graph, Node, Tensor"]
    IR --> Export["export_onnx"]
    Export --> Exporter["exporters/onnx_exporter.py"]
    Exporter --> Model["ONNX model"]
    Tests["tests/ir and tests"] --> IR
```

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py:25-35]() [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:24-27]() [tools/onnx-graphsurgeon/tests/ir/test_graph.py:23-33]()

## Installation and versioning

The available package source is in `tools/onnx-graphsurgeon`. The public module declares `__version__ = "0.6.2"`; the changelog identifies v0.6.2 and records support for `FLOAT4E2M1` tensors and an ONNX dependency update to version 1.20 or newer. Consult the package’s installation and contribution documentation for environment and installation instructions. [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:10]() [tools/onnx-graphsurgeon/CHANGELOG.md:13-17]()

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:10]() [tools/onnx-graphsurgeon/CHANGELOG.md:13-17]()

## Documentation and examples

The repository includes GraphSurgeon documentation under `tools/onnx-graphsurgeon/docs/` and examples under `tools/onnx-graphsurgeon/examples/`. The test suite provides additional examples of IR construction and graph registration, including operations created through `Graph.layer` and `Graph.register`. The numbered examples and test workflow are covered in [GraphSurgeon Examples and Tests](#6.3). [tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-79]() [tools/onnx-graphsurgeon/CHANGELOG.md:6-17]()

Sources: [tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-79]() [tools/onnx-graphsurgeon/CHANGELOG.md:6-17]()

## Child pages

- [Graph Manipulation](#6.1) — IR objects and graph editing operations.
- [Import and Export](#6.2) — ONNX conversion, type handling, and round trips.
- [GraphSurgeon Examples and Tests](#6.3) — Numbered examples and the test workflow.

Sources: [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-10]()

---

