<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 6 Version Conversion · fetched 2026-11-19 -->

# Version Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VersionConverter.md](docs/VersionConverter.md)
- [onnx/defs/doc_strings.cc](onnx/defs/doc_strings.cc)
- [onnx/defs/doc_strings.h](onnx/defs/doc_strings.h)
- [onnx/version_converter/adapters/CMakeLists.txt](onnx/version_converter/adapters/CMakeLists.txt)
- [onnx/version_converter/adapters/group_normalization_21_20.h](onnx/version_converter/adapters/group_normalization_21_20.h)
- [onnx/version_converter/adapters/resize_12_13.h](onnx/version_converter/adapters/resize_12_13.h)
- [onnx/version_converter/convert.h](onnx/version_converter/convert.h)
- [tests/python/version_converter/automatic_downgrade_test.py](tests/python/version_converter/automatic_downgrade_test.py)
- [tests/python/version_converter/automatic_upgrade_test.py](tests/python/version_converter/automatic_upgrade_test.py)
- [tests/python/version_converter_test.py](tests/python/version_converter_test.py)

</details>



The version converter provides facilities for upgrading and downgrading ONNX models between different opset versions within the default domain (`""` or `"ai.onnx"`). Its primary purpose is to maintain backward and forward compatibility for models and backends without requiring runtime implementations to support every historical version of an operator [docs/VersionConverter.md:7-15](), [onnx/version_converter/convert.h:5-7]().

---

## 6.1. Converter Architecture and API

The conversion system centers around `BaseVersionConverter`, `DefaultVersionConverter`, and the top-level C++ function `ConvertVersion` [docs/VersionConverter.md:29-40](), [onnx/version_converter/convert.h:75-77](). The converter operates on an in-memory graph representation (`Graph`, `Node`, `Value`) rather than raw protocol buffers, enabling complex topological transformations [docs/VersionConverter.md:14-15](), [docs/VersionConverter.md:46](). 

Python bindings expose these capabilities via `onnx.version_converter.convert_version()` [tests/python/version_converter_test.py:43-45]().

For detailed documentation on the conversion engine, `BaseConverter`, `ConvertVersion`, adapter registration, and Python APIs, see [Converter Architecture and API](#6.1).

### Diagram: Conversion Engine Workflow
```mermaid
graph TD
  ModelProtoInput["ModelProto Input"] --> ConvertVersion["ConvertVersion"]
  ConvertVersion --> DefaultVC["DefaultVersionConverter"]
  DefaultVC --> GraphIR["std::shared_ptr<Graph>"]
  GraphIR --> ApplyAdapters["Adapter::adapt()"]
  ApplyAdapters --> ModelProtoOutput["Converted ModelProto"]
```
Sources: [docs/VersionConverter.md:29-40](), [onnx/version_converter/convert.h:75-126](), [tests/python/version_converter_test.py:33-47]()

---

## 6.2. Writing Version Adapters

Individual operator version changes are encapsulated in subclasses of the `Adapter` base class located in `onnx/version_converter/adapters/` [docs/VersionConverter.md:42-47](), [onnx/version_converter/adapters/adapter.h](). Adapters typically transform nodes from version $i$ to $i+1$ (upgrades) or $i+1$ to $i$ (downgrades) [docs/VersionConverter.md:48-50](). 

Common examples include per-operator adjustments for `Pad`, `Resize`, `Softmax`, `Upsample`, `Reshape`, `Gemm`, and attribute-to-input/input-to-attribute conversions [onnx/version_converter/convert.h:20-74]().

For detailed guides on implementing transformers and operator-specific adapters, see [Writing Version Adapters](#6.2).

### Diagram: Adapter Registration and Execution Hierarchy
```mermaid
graph TD
  AdapterBase["Adapter (Base Class)"] --> ConcreteAdapter["Per-Op Adapters (e.g., Resize_12_13, GroupNormalization_21_20)"]
  ConcreteAdapter --> RegMethod["DefaultVersionConverter::DefaultVersionConverter()"]
  RegMethod --> RegisterCall["BaseVersionConverter::registerAdapter()"]
```
Sources: [docs/VersionConverter.md:42-50](), [onnx/version_converter/convert.h:122-146](), [onnx/version_converter/adapters/group_normalization_21_20.h:18-21](), [onnx/version_converter/adapters/resize_12_13.h:15-18]()

---

## 6.3. Automatic Upgrade and Downgrade Testing

The conversion framework includes automated test suites under `tests/python/version_converter/` (`automatic_upgrade_test.py` and `automatic_downgrade_test.py`) that systematically validate operator upgrade and downgrade paths against model checker rules and reference evaluations [tests/python/version_converter/automatic_downgrade_test.py:19-24](), [tests/python/version_converter/automatic_upgrade_test.py:21-29]().

For details on test coverage and execution frameworks, see [Converter Architecture and API](#6.1).

Sources: [tests/python/version_converter_test.py:32-48](), [tests/python/version_converter/automatic_downgrade_test.py:19-24](), [tests/python/version_converter/automatic_upgrade_test.py:21-29]()

---

