<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 6 Python Bindings (PyMNN) · fetched 2026-11-17 -->

# Python Bindings (PyMNN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformers/llm.md](docs/transformers/llm.md)
- [docs/transformers/tokenizer.md](docs/transformers/tokenizer.md)
- [include/MNN/MNNDefine.h](include/MNN/MNNDefine.h)
- [pymnn/examples/MNNLlm/llm_example.py](pymnn/examples/MNNLlm/llm_example.py)
- [pymnn/pip_package/MNN/__init__.py](pymnn/pip_package/MNN/__init__.py)
- [pymnn/pip_package/MNN/llm/__init__.py](pymnn/pip_package/MNN/llm/__init__.py)
- [pymnn/pip_package/MNN/tools/mnnconvert.py](pymnn/pip_package/MNN/tools/mnnconvert.py)
- [pymnn/pip_package/setup.py](pymnn/pip_package/setup.py)
- [pymnn/src/MNN.cc](pymnn/src/MNN.cc)
- [pymnn/src/MNNTools.cc](pymnn/src/MNNTools.cc)
- [pymnn/src/llm.h](pymnn/src/llm.h)
- [pymnn/src/nn.h](pymnn/src/nn.h)
- [pymnn/src/util.h](pymnn/src/util.h)
- [pymnn/test/unit_test.py](pymnn/test/unit_test.py)
- [pymnn/update_mnn_wrapper_assets.sh](pymnn/update_mnn_wrapper_assets.sh)
- [source/core/Macro.h](source/core/Macro.h)
- [source/shape/ShapeMoments.cpp](source/shape/ShapeMoments.cpp)
- [tools/converter/source/optimizer/TemplateMerge.hpp](tools/converter/source/optimizer/TemplateMerge.hpp)
- [tools/converter/source/optimizer/merge/TensorConverterMerge.cpp](tools/converter/source/optimizer/merge/TensorConverterMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxBatchNormMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp](tools/converter/source/optimizer/onnxextra/OnnxConstantOfShape.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp](tools/converter/source/optimizer/onnxextra/OnnxLogSoftmax.cpp)
- [tools/script/gen_unicode_data.py](tools/script/gen_unicode_data.py)
- [transformers/llm/.gitignore](transformers/llm/.gitignore)
- [transformers/llm/engine/CMakeLists.txt](transformers/llm/engine/CMakeLists.txt)
- [transformers/llm/engine/demo/apply_template.cpp](transformers/llm/engine/demo/apply_template.cpp)
- [transformers/llm/engine/demo/tokenizer_demo.cpp](transformers/llm/engine/demo/tokenizer_demo.cpp)
- [transformers/llm/engine/src/sampler.cpp](transformers/llm/engine/src/sampler.cpp)
- [transformers/llm/engine/src/sampler.hpp](transformers/llm/engine/src/sampler.hpp)
- [transformers/llm/engine/src/tokenizer/jinja.hpp](transformers/llm/engine/src/tokenizer/jinja.hpp)

</details>



PyMNN provides Python bindings for the MNN inference engine, enabling Python developers to use MNN's model execution, training, and optimization capabilities without writing C++ code. It wraps the core MNN C++ API through Python C extension modules, exposing `Interpreter`, `Session`, `Tensor`, and higher-level APIs for Express (symbolic computation), training, computer vision, audio processing, and LLM inference.

For model conversion to MNN format, see [Model Conversion and Optimization](#5). For LLM-specific Python APIs, see [Large Language Model Support](#7). For the underlying C++ architecture that PyMNN wraps, see [Core Architecture](#2).

## Architecture Overview

PyMNN consists of two primary C extension modules that bridge Python and MNN's C++ implementation:

MNN Python Bridge Architecture
```mermaid
graph TB
    subgraph "Python Layer"
        PythonApp["Python Application<br/>import MNN"]
        MNNInit["MNN.__init__.py<br/>Package Initialization"]
        Submodules["Submodules<br/>expr, nn, optim, data, cv, audio, llm"]
    end
    
    subgraph "C Extension Layer"
        MNNCEngine["_mnncengine.so/.pyd<br/>Core Engine Bindings"]
        MNNTools["_tools.so/.pyd<br/>Converter/Quantization Tools"]
        
        subgraph "MNN.cc - Extension Definition"
            PyInterpreter["PyMNNInterpreter<br/>Python Type"]
            PySession["PyMNNSession<br/>Python Type"]
            PyTensor["PyMNNTensor<br/>Python Type"]
            PyImageProcess["PyMNNCVImageProcess<br/>Python Type"]
            PyLLM["LLM<br/>Python Type"]
        end
    end
    
    subgraph "MNN C++ Layer"
        Interpreter["MNN::Interpreter<br/>Model Loading"]
        Session["MNN::Session<br/>Execution Context"]
        Tensor["MNN::Tensor<br/>Data Container"]
        ImageProcess["CV::ImageProcess<br/>Image Preprocessing"]
        Express["MNN::Express<br/>Dynamic Graphs"]
        Train["MNN::Train<br/>Training API"]
        LlmCpp["MNN::Transformer::Llm<br/>LLM Engine"]
    end
    
    PythonApp --> MNNInit
    MNNInit --> MNNCEngine
    MNNInit --> MNNTools
    MNNInit --> Submodules
    
    MNNCEngine --> PyInterpreter
    MNNCEngine --> PySession
    MNNCEngine --> PyTensor
    MNNCEngine --> PyImageProcess
    MNNCEngine --> PyLLM
    
    PyInterpreter --> Interpreter
    PySession --> Session
    PyTensor --> Tensor
    PyImageProcess --> ImageProcess
    PyLLM --> LlmCpp
    
    MNNCEngine --> Express
    MNNCEngine --> Train
    
    style MNNCEngine fill:none
    style MNNTools fill:none
    style PyInterpreter fill:none
```

**Sources:** [pymnn/src/MNN.cc:1-295](), [pymnn/pip_package/MNN/__init__.py:1-17](), [pymnn/src/llm.h:12-30](), [pymnn/pip_package/setup.py:38-42]()

### Module Organization

PyMNN's functionality is conditionally compiled based on build flags, resulting in different API surfaces:

| Module | Compile Flag | Purpose | C++ Binding |
|--------|--------------|---------|-------------|
| `MNN.Interpreter`, `MNN.Session`, `MNN.Tensor` | Always included | Core inference API | `Interpreter`, `Session`, `Tensor` |
| `MNN.expr` | `PYMNN_EXPR_API` | Symbolic computation (dynamic graphs) | `MNN::Express` |
| `MNN.nn` | `PYMNN_EXPR_API` | Neural network module API | `MNN::Express::Module` |
| `MNN.optim` | `PYMNN_TRAIN_API` | Training optimizers (SGD, ADAM) | `MNN::Train::ParameterOptimizer` |
| `MNN.data` | `PYMNN_TRAIN_API` | Dataset and DataLoader | `MNN::Train::Dataset` |
| `MNN.cv` | `PYMNN_OPENCV_API` | Image processing utilities | `CV::ImageProcess`, `CV::Matrix` |
| `MNN.audio` | `PYMNN_AUDIO_API` | Audio processing utilities | Audio processing functions |
| `MNN.llm` | `PYMNN_LLM_API` | LLM inference wrapper | `MNN::Transformer::Llm` |

For more details on the C++ binding layer and internal type conversions, see [PyMNN Architecture](#6.1).

**Sources:** [pymnn/src/MNN.cc:1-88](), [pymnn/pip_package/setup.py:171-176](), [pymnn/pip_package/setup.py:261-265]()

## Core Python Types

PyMNN defines primary Python types that wrap MNN C++ objects. Each type is implemented as a CPython extension type with custom allocation, deallocation, and method tables.

Association of Python Types to C++ Entities
```mermaid
graph LR
    subgraph "Python Type Definitions (MNN.cc / llm.h)"
        PyMNNInterpreterType["PyMNNInterpreterType<br/>tp_name: MNN.Interpreter"]
        PyMNNSessionType["PyMNNSessionType<br/>tp_name: MNN.Session"]
        PyMNNTensorType["PyMNNTensorType<br/>tp_name: MNN.Tensor"]
        PyLLMType["PyMNNLLM_Type<br/>tp_name: MNN.llm.Llm"]
    end
    
    subgraph "Python Objects (Instances)"
        PyMNNInterpreter["PyMNNInterpreter<br/>modelPath: string*<br/>interpreter: Interpreter*"]
        PyMNNSession["PyMNNSession<br/>modelPath: string*<br/>session: Session*"]
        PyMNNTensor["PyMNNTensor<br/>tensor: Tensor*<br/>owner: int"]
        PyLLM["LLM<br/>llm: MNN::Transformer::Llm*<br/>is_embedding: bool"]
    end
    
    subgraph "MNN C++ Entities"
        CppInterpreter["MNN::Interpreter"]
        CppSession["MNN::Session"]
        CppTensor["MNN::Tensor"]
        CppLlm["MNN::Transformer::Llm"]
    end
    
    PyMNNInterpreterType --> PyMNNInterpreter
    PyMNNSessionType --> PyMNNSession
    PyMNNTensorType --> PyMNNTensor
    PyLLMType --> PyLLM
    
    PyMNNInterpreter --> CppInterpreter
    PyMNNSession --> CppSession
    PyMNNTensor --> CppTensor
    PyLLM --> CppLlm
```

**Sources:** [pymnn/src/MNN.cc:135-167](), [pymnn/src/llm.h:12-30](), [pymnn/src/MNN.cc:256-567]()

### PyMNNInterpreter

Wraps `MNN::Interpreter` for model loading and session creation. The Python object maintains both a pointer to the C++ interpreter and the model file path for caching purposes.

**Key Methods:**
- `createRuntime(configs)` - Create runtime with backend configurations [pymnn/src/MNN.cc:199-199]()
- `createSession(config, rtinfo=None)` - Create execution session with schedule config [pymnn/src/MNN.cc:200-200]()
- `resizeSession(session)` - Adjust tensor shapes and re-allocate memory [pymnn/src/MNN.cc:201-201]()
- `runSession(session)` - Execute inference [pymnn/src/MNN.cc:203-203]()

**Sources:** [pymnn/src/MNN.cc:135-140](), [pymnn/src/MNN.cc:199-223]()

### PyMNNTensor

Wraps `MNN::Tensor` with ownership semantics. Tensors can own their data or view external memory (like NumPy arrays).

**Key Methods:**
- `getData()` - Returns tensor data as Python tuple.
- `fromNumpy(ndarray)` - Copy data from NumPy array.
- `getNumpyData()` - Return tensor data as NumPy array [pymnn/test/unit_test.py:79-82]().

**Sources:** [pymnn/src/MNN.cc:147-152](), [pymnn/test/unit_test.py:77-93]()

### PyMNN LLM Wrapper

PyMNN provides a specialized wrapper for the MNN LLM engine, enabling high-performance LLM inference in Python.

**Key Methods (Llm class):**
- `load()` - Initialize the model from the configuration [pymnn/pip_package/MNN/llm/__init__.py:164-181]().
- `tokenizer_encode(prompt)` - Convert text/multimodal input to tokens [pymnn/pip_package/MNN/llm/__init__.py:201-218]().
- `generate(input_ids)` - Generate response tokens [pymnn/pip_package/MNN/llm/__init__.py:242-259]().
- `response(prompt, stream=False)` - High-level text-to-text generation [pymnn/pip_package/MNN/llm/__init__.py:261-285]().

**Sources:** [pymnn/src/llm.h:40-197](), [pymnn/pip_package/MNN/llm/__init__.py:158-300]()

## Build System and Installation

PyMNN uses a `setup.py` based build system that triggers CMake to compile the underlying C++ libraries.

- **Dependency Management:** The build system can include support for various hardware backends like CUDA, TensorRT, OpenCL, and Vulkan [pymnn/pip_package/setup.py:72-108]().
- **Version Control:** PyMNN versioning is synchronized with the core MNN version defined in `MNNDefine.h` [include/MNN/MNNDefine.h:75-78](), [pymnn/pip_package/setup.py:7-18]().
- **Packaging:** The build produces standard Python wheels for distribution [pymnn/pip_package/setup.py:22-35]().

For detailed instructions on building PyMNN with specific backends and platform configurations, see [PyMNN Build System](#6.2).

**Sources:** [pymnn/pip_package/setup.py:1-184](), [pymnn/update_mnn_wrapper_assets.sh:1-58]()

## Data Type Conversion System

PyMNN implements bidirectional conversion between Python objects and MNN's C++ data types, with special support for NumPy arrays when available [pymnn/pip_package/setup.py:172-173]().

| Halide Type | Helper Function | Python Context |
|-------------|-----------------|----------------|
| `halide_type_float` | `httFloat()` | [pymnn/src/MNN.cc:178-181]() |
| `halide_type_int` | `httInt()` | [pymnn/src/MNN.cc:168-171]() |
| `halide_type_uint8` | `httUint8()` | [pymnn/src/MNN.cc:188-191]() |
| `halide_type_int64` | `httInt64()` | [pymnn/src/MNN.cc:173-176]() |

**Sources:** [pymnn/src/MNN.cc:168-196](), [pymnn/pip_package/setup.py:172-173]()

## Integration with Other MNN Components

PyMNN serves as the Python interface to multiple MNN subsystems:

- **Express API:** Exposes `MNN::Express` for building dynamic computation graphs [pymnn/src/MNN.cc:15-21]().
- **Training API:** Provides access to `MNN::Train` components including optimizers (SGD, ADAM), loss functions, and dataset loaders [pymnn/src/MNN.cc:38-52]().
- **LLM Engine:** Exposes the specialized LLM inference engine for large model execution [pymnn/src/llm.h:1-17]().
- **CV & Audio:** Provides high-level utilities for image and signal processing [pymnn/src/MNN.cc:22-31]().

**Sources:** [pymnn/src/MNN.cc:1-88](), [pymnn/pip_package/MNN/__init__.py:1-17]()

---

