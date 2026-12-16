<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 7 Python Bindings and Tools · fetched 2026-11-19 -->

# Python Bindings and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/job_debian_packages.yml](.github/workflows/job_debian_packages.yml)
- [cmake/developer_package/cross_compile/python_helpers.cmake](cmake/developer_package/cross_compile/python_helpers.cmake)
- [cmake/developer_package/packaging/packaging.cmake](cmake/developer_package/packaging/packaging.cmake)
- [conan.lock](conan.lock)
- [conanfile.txt](conanfile.txt)
- [setup.py](setup.py)
- [src/bindings/python/CMakeLists.txt](src/bindings/python/CMakeLists.txt)
- [src/bindings/python/src/openvino/__init__.py](src/bindings/python/src/openvino/__init__.py)
- [src/bindings/python/src/openvino/_op_base.py](src/bindings/python/src/openvino/_op_base.py)
- [src/bindings/python/src/openvino/_ov_api.py](src/bindings/python/src/openvino/_ov_api.py)
- [src/bindings/python/src/openvino/frontend/tensorflow/node_decoder.py](src/bindings/python/src/openvino/frontend/tensorflow/node_decoder.py)
- [src/bindings/python/src/openvino/package_utils.py](src/bindings/python/src/openvino/package_utils.py)
- [src/bindings/python/src/openvino/preprocess/torchvision/torchvision_preprocessing.py](src/bindings/python/src/openvino/preprocess/torchvision/torchvision_preprocessing.py)
- [src/bindings/python/src/openvino/properties/_properties.py](src/bindings/python/src/openvino/properties/_properties.py)
- [src/bindings/python/src/openvino/test_utils/__init__.py](src/bindings/python/src/openvino/test_utils/__init__.py)
- [src/bindings/python/src/openvino/test_utils/test_api.py](src/bindings/python/src/openvino/test_utils/test_api.py)
- [src/bindings/python/src/openvino/utils/__init__.py](src/bindings/python/src/openvino/utils/__init__.py)
- [src/bindings/python/src/openvino/utils/postponed_constant.py](src/bindings/python/src/openvino/utils/postponed_constant.py)
- [src/bindings/python/src/openvino/utils/types.py](src/bindings/python/src/openvino/utils/types.py)
- [src/bindings/python/src/pyopenvino/CMakeLists.txt](src/bindings/python/src/pyopenvino/CMakeLists.txt)
- [src/bindings/python/src/pyopenvino/core/async_infer_queue.cpp](src/bindings/python/src/pyopenvino/core/async_infer_queue.cpp)
- [src/bindings/python/src/pyopenvino/core/compiled_model.cpp](src/bindings/python/src/pyopenvino/core/compiled_model.cpp)
- [src/bindings/python/src/pyopenvino/core/core.cpp](src/bindings/python/src/pyopenvino/core/core.cpp)
- [src/bindings/python/src/pyopenvino/core/infer_request.cpp](src/bindings/python/src/pyopenvino/core/infer_request.cpp)
- [src/bindings/python/src/pyopenvino/core/infer_request.hpp](src/bindings/python/src/pyopenvino/core/infer_request.hpp)
- [src/bindings/python/src/pyopenvino/core/remote_context.cpp](src/bindings/python/src/pyopenvino/core/remote_context.cpp)
- [src/bindings/python/src/pyopenvino/core/remote_context.hpp](src/bindings/python/src/pyopenvino/core/remote_context.hpp)
- [src/bindings/python/src/pyopenvino/core/remote_tensor.cpp](src/bindings/python/src/pyopenvino/core/remote_tensor.cpp)
- [src/bindings/python/src/pyopenvino/core/remote_tensor.hpp](src/bindings/python/src/pyopenvino/core/remote_tensor.hpp)
- [src/bindings/python/src/pyopenvino/frontend/extension.cpp](src/bindings/python/src/pyopenvino/frontend/extension.cpp)
- [src/bindings/python/src/pyopenvino/frontend/frontend.cpp](src/bindings/python/src/pyopenvino/frontend/frontend.cpp)
- [src/bindings/python/src/pyopenvino/frontend/frontend_module.cmake](src/bindings/python/src/pyopenvino/frontend/frontend_module.cmake)
- [src/bindings/python/src/pyopenvino/frontend/manager.cpp](src/bindings/python/src/pyopenvino/frontend/manager.cpp)
- [src/bindings/python/src/pyopenvino/graph/attribute_visitor.cpp](src/bindings/python/src/pyopenvino/graph/attribute_visitor.cpp)
- [src/bindings/python/src/pyopenvino/graph/model.cpp](src/bindings/python/src/pyopenvino/graph/model.cpp)
- [src/bindings/python/src/pyopenvino/graph/node_factory.cpp](src/bindings/python/src/pyopenvino/graph/node_factory.cpp)
- [src/bindings/python/src/pyopenvino/graph/op.cpp](src/bindings/python/src/pyopenvino/graph/op.cpp)
- [src/bindings/python/src/pyopenvino/graph/op_extension.cpp](src/bindings/python/src/pyopenvino/graph/op_extension.cpp)
- [src/bindings/python/src/pyopenvino/graph/ops/parameter.cpp](src/bindings/python/src/pyopenvino/graph/ops/parameter.cpp)
- [src/bindings/python/src/pyopenvino/graph/preprocess/pre_post_process.cpp](src/bindings/python/src/pyopenvino/graph/preprocess/pre_post_process.cpp)
- [src/bindings/python/src/pyopenvino/graph/rt_map.cpp](src/bindings/python/src/pyopenvino/graph/rt_map.cpp)
- [src/bindings/python/src/pyopenvino/pyopenvino.cpp](src/bindings/python/src/pyopenvino/pyopenvino.cpp)
- [src/bindings/python/src/pyopenvino/utils/utils.cpp](src/bindings/python/src/pyopenvino/utils/utils.cpp)
- [src/bindings/python/src/pyopenvino/utils/utils.hpp](src/bindings/python/src/pyopenvino/utils/utils.hpp)
- [src/bindings/python/tests/mock/pyngraph_fe_mock_api/pyngraph_mock_frontend_api.cpp](src/bindings/python/tests/mock/pyngraph_fe_mock_api/pyngraph_mock_frontend_api.cpp)
- [src/bindings/python/tests/test_graph/test_custom_op.py](src/bindings/python/tests/test_graph/test_custom_op.py)
- [src/bindings/python/tests/test_runtime/test_compiled_model.py](src/bindings/python/tests/test_runtime/test_compiled_model.py)
- [src/bindings/python/tests/test_runtime/test_core.py](src/bindings/python/tests/test_runtime/test_core.py)
- [src/bindings/python/tests/test_runtime/test_model.py](src/bindings/python/tests/test_runtime/test_model.py)
- [src/bindings/python/tests/test_runtime/test_remote_api.py](src/bindings/python/tests/test_runtime/test_remote_api.py)
- [src/bindings/python/tests/test_utils/test_utils.py](src/bindings/python/tests/test_utils/test_utils.py)
- [src/bindings/python/tests/utils/helpers.py](src/bindings/python/tests/utils/helpers.py)
- [src/frontends/onnx/tests/ci_utils/onnxruntime/version](src/frontends/onnx/tests/ci_utils/onnxruntime/version)
- [src/frontends/onnx/tests/tests_python/test_frontend_extension.py](src/frontends/onnx/tests/tests_python/test_frontend_extension.py)
- [src/frontends/onnx/tests/tests_python/test_frontendmanager.py](src/frontends/onnx/tests/tests_python/test_frontendmanager.py)
- [src/frontends/paddle/tests/requirements.txt](src/frontends/paddle/tests/requirements.txt)
- [src/plugins/intel_gpu/include/intel_gpu/runtime/device.hpp](src/plugins/intel_gpu/include/intel_gpu/runtime/device.hpp)
- [src/plugins/intel_gpu/src/runtime/ocl/ocl_device.hpp](src/plugins/intel_gpu/src/runtime/ocl/ocl_device.hpp)
- [src/plugins/intel_gpu/src/runtime/ocl/ocl_device_detector.cpp](src/plugins/intel_gpu/src/runtime/ocl/ocl_device_detector.cpp)
- [src/plugins/intel_gpu/src/runtime/ocl/ocl_wrapper.hpp](src/plugins/intel_gpu/src/runtime/ocl/ocl_wrapper.hpp)
- [src/plugins/intel_gpu/tests/unit/module_tests/device_test.cpp](src/plugins/intel_gpu/tests/unit/module_tests/device_test.cpp)
- [tests/layer_tests/py_frontend_tests/test_torchvision_preprocessor.py](tests/layer_tests/py_frontend_tests/test_torchvision_preprocessor.py)
- [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py](tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py)
- [tests/layer_tests/pytorch_tests/test_neg.py](tests/layer_tests/pytorch_tests/test_neg.py)
- [tests/layer_tests/pytorch_tests/test_quantize.py](tests/layer_tests/pytorch_tests/test_quantize.py)
- [tests/layer_tests/tensorflow_tests/test_tf_FakeQuantize.py](tests/layer_tests/tensorflow_tests/test_tf_FakeQuantize.py)
- [thirdparty/onnx/CMakeLists.txt](thirdparty/onnx/CMakeLists.txt)
- [tools/benchmark_tool/openvino/__init__.py](tools/benchmark_tool/openvino/__init__.py)
- [tools/ovc/openvino/__init__.py](tools/ovc/openvino/__init__.py)

</details>



This page documents the `openvino` Python package, the `pyopenvino` C extension that backs it, the multi-language bindings across Python, JavaScript, and C, the `ovc` (OpenVINO Converter) command-line tool and its `convert_model` API, the `benchmark_app` tool, telemetry integration, and how Python dependency constraints are managed across the repository.

As a parent page, this section provides a high-level architectural overview. For deep technical details, refer to the child pages:
- [Python Bindings (pyopenvino)](#7.1) — Document the `pyopenvino` C extension module: pybind11-based bindings for `ov::Core`, `ov::Model`, `ov::Tensor`, `ov::CompiledModel`, `ov::InferRequest`, `AsyncInferQueue`, opset wrappers, high-level API (`_ov_api.py`), generated `.pyi` stubs, and package layout.
- [JavaScript/Node.js Bindings](#7.2) — Document the OpenVINO Node.js addon (`src/bindings/js/node`), N-API C++ wrappers, TypeScript type definitions (`addon.ts`), npm package structure, and binary distribution via `binary-manager.js`.
- [OpenVINO Model Converter (ovc) and Benchmark Tool](#7.3) — Document the `ovc` CLI and `convert_model` Python API (`convert_impl`, `pytorch_frontend_utils`, `cli_parser`, telemetry), benchmark tools, and NPU-specific utilities (`compile_tool`, `single-image-test`, `protopipe`).
- [C API and Code Samples](#7.4) — Document the C API bindings (`src/bindings/c`) and sample applications across C, C++, Python, and JavaScript (`hello_classification`, `hello_query_device`, `hello_reshape_ssd`, etc.).

---

## The `openvino` Python Package

The top-level `openvino` Python package initializes runtime bindings and exposes core capabilities through `src/openvino/__init__.py`. It imports pybind11-backed components from `_pyopenvino` and combines them with high-level Python wrappers like `_ov_api.py` [src/bindings/python/src/openvino/__init__.py:20-61](). CMake ensures proper alignment of runtime initializers and Python module extensions during compilation [src/bindings/python/CMakeLists.txt:105-128]().

Title: Python Package Initialization and C Extension Mapping
```mermaid
flowchart TD
    InitPy["src/openvino/__init__.py"]
    PyOpenVino["_pyopenvino (pyopenvino.cpp)"]
    OvApi["_ov_api.py"]
    CMake["CMakeLists.txt"]

    CMake -->|"checks python build conditions"| PyOpenVino
    InitPy -->|"imports pybind bindings"| PyOpenVino
    InitPy -->|"imports public classes Core/Model"| OvApi
    OvApi -->|"wraps C++ extension classes"| PyOpenVino
```
Sources: [src/bindings/python/src/openvino/__init__.py:20-73](), [src/bindings/python/CMakeLists.txt:47-101](), [src/bindings/python/src/openvino/_ov_api.py:13-61]()

---

## Language Bindings

OpenVINO exposes core inference capabilities across multiple programming languages through dedicated binding layers that interface directly with the underlying C++ core runtime.

### Python Bindings (`pyopenvino`)
The Python API is powered by the `pyopenvino` C++ extension module defined in `src/pyopenvino.cpp` [src/bindings/python/src/pyopenvino/pyopenvino.cpp:88-92](), utilizing `pybind11` to expose runtime entities like `ov::Core`, `ov::Model`, `ov::Tensor`, and `ov::InferRequest` [src/bindings/python/src/pyopenvino/core/core.cpp:26-36](). Pure-Python wrappers (such as `_ov_api.py`) layer on top of the extension to provide idiomatic convenience. For details, see [Python Bindings (pyopenvino)](#7.1).

### JavaScript/Node.js Bindings
The Node.js integration (`src/bindings/js/node`) exposes core runtime classes via N-API C++ wrappers. It bridges JavaScript/TypeScript environments with OpenVINO compiled models. For details, see [JavaScript/Node.js Bindings](#7.2).

### C API Bindings
The pure-C API (`src/bindings/c`) exposes stable headers (`ov_core`, `ov_model`, `ov_tensor`, `ov_infer_request`), enabling integration with C-based software stacks without C++ dependency requirements. For details, see [C API and Code Samples](#7.4).

Title: Multi-Language Bindings Architecture and Code Entities
```mermaid
flowchart LR
    subgraph LanguageBindings["Language Bindings"]
        Py["Python pyopenvino.cpp"]
        JS["JavaScript bindings/js/node"]
        C["C API bindings/c"]
    end

    subgraph CoreRuntime["Core Runtime"]
        CoreImpl["ov::Core / ov::Model / ov::Tensor"]
    end

    Py -->|"pybind11 bindings"| CoreImpl
    JS -->|"N-API C++ wrappers"| CoreImpl
    C -->|"Direct C structures"| CoreImpl
```
Sources: [src/bindings/python/src/pyopenvino/pyopenvino.cpp:88-108](), [src/bindings/python/src/pyopenvino/core/core.cpp:26-36](), [src/bindings/python/src/openvino/_ov_api.py:13-25]()

---

## Model Converter (`ovc`) and Benchmark Tool

OpenVINO provides command-line and programmatic tools for model conversion and performance evaluation, verified during packaging and integration tests:

- **OpenVINO Converter (`ovc`)**: Translates models from popular source frameworks into OpenVINO IR via `convert_model` [.github/workflows/job_debian_packages.yml:108](). It integrates with telemetry to collect usage metrics.
- **Benchmark Tool (`benchmark_app`)**: Evaluates inference throughput and latency across target devices [.github/workflows/job_debian_packages.yml:106]().

For details, see [OpenVINO Model Converter (ovc) and Benchmark Tool](#7.3).

Sources: [.github/workflows/job_debian_packages.yml:104-108]()

---

## Python Dependency Constraints

Python dependency versions are strictly governed across configuration files to ensure reproducible builds, test execution, and packaging stability:
- **Core Package Initializers**: Managed via initialization entry points in `src/openvino/__init__.py`, `tools/ovc/openvino/__init__.py`, and `tools/benchmark_tool/openvino/__init__.py`.
- **Build Constraints**: CMake verifies interpreter versions, module extensions, and compiler toolsets during Python bindings generation [src/bindings/python/CMakeLists.txt:47-101]().
- **Utility Helpers**: Data conversion helpers in `src/pyopenvino/utils/utils.cpp` and `utils.hpp` manage type mappings between Python objects and `ov::Any` attributes.

Sources: [src/bindings/python/CMakeLists.txt:47-101](), [src/bindings/python/src/pyopenvino/utils/utils.cpp:67-116](), [src/bindings/python/src/pyopenvino/utils/utils.hpp:84-115]()

---

