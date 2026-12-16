<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · page 5 Framework Integration · fetched 2026-11-17 -->

# Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/pml_cc_test.cmake](cmake/pml_cc_test.cmake)
- [cmake/pml_lit_test.cmake](cmake/pml_lit_test.cmake)
- [cmake/pml_python.cmake](cmake/pml_python.cmake)
- [networks/scitile/LAS/CMakeLists.txt](networks/scitile/LAS/CMakeLists.txt)
- [networks/scitile/LAS/cg_tests.py](networks/scitile/LAS/cg_tests.py)
- [networks/scitile/LAS/conjgrad.py](networks/scitile/LAS/conjgrad.py)
- [plaidml/bridge/keras/CMakeLists.txt](plaidml/bridge/keras/CMakeLists.txt)
- [plaidml/bridge/keras/__init__.py](plaidml/bridge/keras/__init__.py)
- [plaidml/bridge/keras/backend_test.py](plaidml/bridge/keras/backend_test.py)
- [plaidml/bridge/openvino/CMakeLists.txt](plaidml/bridge/openvino/CMakeLists.txt)
- [plaidml/bridge/openvino/plaidml_ops.def](plaidml/bridge/openvino/plaidml_ops.def)
- [plaidml/bridge/openvino/tests/functional/CMakeLists.txt](plaidml/bridge/openvino/tests/functional/CMakeLists.txt)
- [plaidml/edsl/tests/CMakeLists.txt](plaidml/edsl/tests/CMakeLists.txt)

</details>



## Purpose and Scope

This document explains how PlaidML integrates with popular machine learning frameworks. PlaidML serves as a backend for these frameworks, allowing them to utilize PlaidML's optimized compilation pipeline and execute operations on various hardware targets. This document covers the integration with Keras and OpenVINO, detailing the architecture, implementation, and build processes for these framework bridges.

For information about the core PlaidML architecture, see [Architecture](#2).
For details on the compiler pipeline that these frameworks ultimately utilize, see [Compiler Pipeline](#2.2).

## Architecture Overview

### PlaidML Framework Integration Architecture

```mermaid
flowchart TD
    subgraph "ML Frameworks"
        K["Keras"]
        OV["OpenVINO"]
    end
    
    subgraph "Framework Bridges"
        KB["Keras Bridge
        plaidml.bridge.keras"]
        OVB["OpenVINO Bridge
        plaidml.bridge.openvino"]
    end
    
    subgraph "PlaidML Core"
        EDSL["Embedded DSL (EDSL)"]
        OPS["Operation Library"]
        EXEC["Execution Engine"]
    end
    
    K --> KB
    OV --> OVB
    
    KB --> EDSL
    KB --> OPS
    KB --> EXEC
    
    OVB --> EDSL
    OVB --> OPS
    OVB --> EXEC
    
    EDSL --> CT["Compiler Toolchain"]
    OPS --> CT
    
    CT --> BT["Backend Targets (X86, etc)"]
```

Sources: 
- [CMakeLists.txt:136-137]()
- [plaidml/bridge/keras/__init__.py:1-20]()
- [plaidml/bridge/openvino/CMakeLists.txt:1-29]()

The diagram illustrates how machine learning frameworks like Keras and OpenVINO connect to PlaidML through framework-specific bridges. These bridges translate framework-specific operations and models into PlaidML's Embedded Domain-Specific Language (EDSL), which is then passed to the PlaidML compiler toolchain and eventually executed on the target hardware.

## Keras Bridge

The Keras Bridge allows PlaidML to act as a backend for the Keras deep learning framework. It implements the Keras backend API, enabling Keras models to run on hardware supported by PlaidML.

### Implementation Structure

```mermaid
flowchart TD
    subgraph "Keras API"
        KF["Keras Frontend"]
        KB["Keras Backend API"]
    end
    
    subgraph "PlaidML Keras Bridge"
        PKBI["__init__.py
        Backend Implementation"]
        KC["_KerasNode Class"]
        KO["Operator Functions
        conv2d, dense, etc."]
        KR["_Runner Class
        Program Execution"]
    end
    
    subgraph "PlaidML Core"
        PE["plaidml.edsl"]
        PO["plaidml.op"]
        PX["plaidml.exec"]
    end
    
    KF --> KB
    KB --> PKBI
    
    PKBI --> KC
    PKBI --> KO
    PKBI --> KR
    
    KC --> PE
    KO --> PO
    KR --> PX
```

Sources:
- [plaidml/bridge/keras/__init__.py:115-169]()
- [plaidml/bridge/keras/__init__.py:178-310]()
- [plaidml/bridge/keras/__init__.py:580-700]()

### Key Components

1. **Keras Backend Implementation**: The bridge implements the Keras backend API in `plaidml/bridge/keras/__init__.py`. This includes tensor operations, neural network layers, and utility functions required by Keras.

2. **_KerasNode Class**: This class represents a node in the computation graph. It wraps PlaidML tensors and provides operator overloading for arithmetic operations.

   ```python
   class _KerasNode(object):
       def __init__(self, opname, name=None, input=None, tensor=None, var=None, const=None, operands=[]):
           # Implementation details
           pass
   ```

3. **_Runner Class**: Handles the compilation and execution of PlaidML programs created from Keras operations.

   ```python
   class _Runner(object):
       def __init__(self, name, shapes, inputs, outputs, updates):
           # Implementation details
           pass
       
       def run(self, inputs):
           # Execution implementation
           pass
   ```

### Supported Operations

The Keras bridge supports a wide range of operations required by Keras, including:

- Basic tensor operations (add, subtract, multiply, divide)
- Neural network layers (convolution, pooling, dense)
- Activation functions (relu, sigmoid, tanh)
- Loss functions (binary crossentropy, categorical crossentropy)
- Optimizers (gradient descent operations)

### Usage Example

To use PlaidML with Keras, you simply need to set the Keras backend to PlaidML before importing Keras:

```python
import os
os.environ['KERAS_BACKEND'] = 'plaidml.bridge.keras'
import keras
```

Sources:
- [plaidml/bridge/keras/__init__.py:1-100]()
- [plaidml/bridge/keras/backend_test.py:14]()
- [plaidml/bridge/keras/__init__.py:580-830]()

## OpenVINO Bridge

The OpenVINO Bridge enables OpenVINO models to run on hardware supported by PlaidML. It translates OpenVINO operations into PlaidML operations and utilizes the PlaidML compiler pipeline for optimization and execution.

### Supported Operations

The OpenVINO bridge supports a wide range of operations as defined in `plaidml/bridge/openvino/plaidml_ops.def`, including:

| Category | Operations |
|----------|------------|
| Basic Operations | Add, Subtract, Multiply, Divide, MatMul |
| Neural Network Layers | Convolution, GroupConvolution, DepthToSpace, BatchNormInference |
| Activations | ReLU, Sigmoid, Tanh, HardSigmoid, HSigmoid, Mish |
| Pooling | MaxPool, AvgPool, ROIPooling, PSROIPooling |
| Reshaping | Reshape, Squeeze, Unsqueeze, Transpose |
| Other | Softmax, LogSoftmax, NormalizeL2, FakeQuantize |

### Implementation Structure

```mermaid
flowchart TD
    subgraph "OpenVINO Framework"
        OVF["OpenVINO Frontend"]
        OVP["OpenVINO Plugin API"]
    end
    
    subgraph "PlaidML OpenVINO Bridge"
        POVB["PlaidML Plugin
        plaidml_builder.cpp"]
        POVO["Operation Implementations
        plaidml_ops.cpp"]
        POVU["Utilities
        plaidml_util.cpp"]
    end
    
    subgraph "PlaidML Core"
        PEDSL["plaidml.edsl"]
        POP["plaidml.op"]
        PEXEC["plaidml.exec"]
    end
    
    OVF --> OVP
    OVP --> POVB
    
    POVB --> POVO
    POVB --> POVU
    
    POVO --> PEDSL
    POVO --> POP
    POVB --> PEXEC
```

Sources:
- [plaidml/bridge/openvino/CMakeLists.txt:9-20]()
- [plaidml/bridge/openvino/plaidml_ops.def:1-86]()

### Implementation Details

The OpenVINO bridge is implemented as a plugin for the OpenVINO Inference Engine. The key components include:

1. **PlaidML Builder**: Responsible for building PlaidML computation graphs from OpenVINO operations.

2. **Operation Implementations**: Implementations of OpenVINO operations using PlaidML's EDSL and operation library.

3. **Utilities**: Helper functions for converting between OpenVINO and PlaidML data types and shapes.

The bridge supports over 80 different OpenVINO operations, from basic arithmetic to complex neural network layers as seen in the `plaidml_ops.def` file.

## Build System

Both the Keras and OpenVINO bridges are integrated into the PlaidML build system using CMake.

### CMake Configuration

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CM["CMakeLists.txt
        Main Build Config"]
        PMLB["PlaidML Bridge Directory"]
    end
    
    subgraph "Keras Bridge Build"
        KCM["plaidml/bridge/keras/CMakeLists.txt"]
        KPY["pml_py_library"]
        KWH["pml_py_wheel"]
        KT["pml_py_test"]
    end
    
    subgraph "OpenVINO Bridge Build"
        OVCM["plaidml/bridge/openvino/CMakeLists.txt"]
        OVLIB["pml_cc_library"]
        OVPLG["plugin/"]
        OVTST["tests/functional/"]
    end
    
    CM --> PMLB
    PMLB --> KCM
    PMLB --> OVCM
    
    KCM --> KPY
    KCM --> KWH
    KCM --> KT
    
    OVCM --> OVLIB
    OVCM --> OVPLG
    OVCM --> OVTST
```

Sources:
- [CMakeLists.txt:136-137]()
- [plaidml/bridge/keras/CMakeLists.txt:1-45]()
- [plaidml/bridge/openvino/CMakeLists.txt:1-76]()
- [cmake/pml_python.cmake:9-239]()

### Keras Bridge Build

The Keras bridge is built as a Python library with the following components:

1. **Python Library**: Built using `pml_py_library` in `plaidml/bridge/keras/CMakeLists.txt`
2. **Python Wheel**: Created using `pml_py_wheel` for distribution
3. **Tests**: Run using `pml_py_test` with the test script `backend_test.py`

### OpenVINO Bridge Build

The OpenVINO bridge is built as a C++ library with the following components:

1. **C++ Library**: Built using `pml_cc_library` in `plaidml/bridge/openvino/CMakeLists.txt`
2. **Plugin**: Built in the `plugin/` subdirectory
3. **Tests**: Located in the `tests/functional/` subdirectory

## Testing Framework

Both bridges include extensive tests to ensure compatibility with their respective frameworks.

### Keras Bridge Tests

The Keras bridge tests in `backend_test.py` verify that PlaidML correctly implements the Keras backend API. The tests compare the results of operations between PlaidML, Theano, and TensorFlow backends to ensure consistent behavior.

The tests use a combination of exact comparison (`compareForwardExact`) and approximate comparison (`compareForwardClose`) to handle numerical differences between backends.

### OpenVINO Bridge Tests

The OpenVINO bridge includes functional tests to verify that operations behave correctly. These tests are built with the OpenVINO test framework and include both comprehensive tests and smoke tests for quick verification.

Sources:
- [plaidml/bridge/keras/backend_test.py:115-313]()
- [plaidml/bridge/openvino/tests/functional/CMakeLists.txt:1-39]()
- [cmake/pml_cc_test.cmake:1-110]()
- [cmake/pml_lit_test.cmake:1-58]()

## Conclusion

PlaidML's framework integration system provides bridges to popular machine learning frameworks, allowing them to leverage PlaidML's optimized compilation pipeline and hardware support. The Keras bridge implements the Keras backend API, enabling Keras models to run on PlaidML. The OpenVINO bridge acts as a plugin for the OpenVINO Inference Engine, supporting a wide range of operations.

These bridges are integrated into the PlaidML build system and include extensive tests to ensure compatibility and correctness. The modular design allows PlaidML to support multiple frameworks while sharing the core compilation and execution infrastructure.

---

