<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 7 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/models/test_model_classification.cpp](tests/models/test_model_classification.cpp)
- [tests/models/test_model_yolofastest.cpp](tests/models/test_model_yolofastest.cpp)
- [tests/models/test_model_yolov3.cpp](tests/models/test_model_yolov3.cpp)
- [tests/models/test_trt_model_classification.cpp](tests/models/test_trt_model_classification.cpp)
- [tests/op/test_onnx_op_batchnorm_epsilon.cpp](tests/op/test_onnx_op_batchnorm_epsilon.cpp)
- [tests/op/test_onnx_op_batchnorm_example.cpp](tests/op/test_onnx_op_batchnorm_example.cpp)
- [tests/test.sh](tests/test.sh)
- [tests/test_arm32.sh](tests/test_arm32.sh)
- [tests/test_arm64.sh](tests/test_arm64.sh)
- [tests/test_arm64_trt.sh](tests/test_arm64_trt.sh)

</details>



This page documents the comprehensive testing framework used for validating the Tengine inference engine. The testing framework ensures correct functionality across different operators, models, and hardware backends.

## Overview

The Tengine testing framework consists of multiple test suites designed to validate different aspects of the system:

1. **Operator Tests** - Verify individual operators across different backends
2. **Model Tests** - Validate complete model inference pipelines
3. **Backend-specific Tests** - Test hardware-specific implementations (TIM-VX, TensorRT, etc.)
4. **Cross-platform Tests** - Ensure functionality across different architectures (x86, ARM32, ARM64)

```mermaid
flowchart TD
    subgraph "Tengine Testing Framework"
        A["Test Build System (CMake)"] --> B["Operator Tests"]
        A --> C["Model Tests"]
        A --> D["Cross-platform Tests"]
        
        B --> B1["CPU Operator Tests"]
        B --> B2["TIM-VX Operator Tests"]
        B --> B3["TensorRT Operator Tests"]
        B --> B4["ONNX Operator Tests"]
        
        C --> C1["Classification Models"]
        C --> C2["Object Detection Models"]
        C --> C3["Segmentation Models"]
        C --> C4["Pose Estimation Models"]
        
        D --> D1["x86 Tests"]
        D --> D2["ARM32 Tests"]
        D --> D3["ARM64 Tests"]
    end
```

Sources: [tests/CMakeLists.txt:1-300]()

## Test Organization

The testing system is primarily managed through CMake, which defines test functions, compilation rules, and dependencies. Tests are organized by type (operator vs. model) and by target backend (CPU, TIM-VX, TensorRT, etc.).

### Directory Structure

```
tests/
├── CMakeLists.txt        # Main test configuration
├── common/               # Common testing utilities
│   ├── tengine_operations.c
│   └── util/             # Utility functions
├── models/               # Model test implementations
│   ├── test_model_classification.cpp
│   ├── test_model_yolov3.cpp
│   └── ...
├── op/                   # Operator test implementations
│   ├── test_onnx_op_*.cpp
│   ├── test_timvx_op_*.cpp
│   └── ...
├── test.sh               # Test execution script
├── test_arm32.sh         # ARM32-specific test script
├── test_arm64.sh         # ARM64-specific test script
└── test_arm64_trt.sh     # ARM64 TensorRT test script
```

Sources: [tests/CMakeLists.txt:1-300](), [tests/test.sh:1-46]()

## Test Execution Flow

The following diagram illustrates the general flow of a Tengine test:

```mermaid
sequenceDiagram
    participant Test as "Test Program"
    participant Tengine as "Tengine Runtime"
    participant Reference as "Reference Data"
    
    Test->>Tengine: init_tengine()
    Test->>Tengine: create_graph()
    Test->>Tengine: get_graph_input_tensor()
    Test->>Tengine: set_tensor_shape()
    Test->>Tengine: set_tensor_buffer()
    Test->>Tengine: prerun_graph_multithread()
    
    alt Operator Test
        Test->>Test: Load test input from .pb file
    else Model Test
        Test->>Test: Load input data from .bin file
    end
    
    Test->>Tengine: run_graph()
    Tengine->>Test: Return execution results
    
    Test->>Reference: Load reference data
    Test->>Test: Compare with reference (float_mismatch())
    
    Test->>Tengine: postrun_graph()
    Test->>Tengine: destroy_graph()
    Test->>Tengine: release_tengine()
    
    Test->>Test: Return test result (pass/fail)
```

Sources: [tests/models/test_model_classification.cpp:80-286](), [tests/op/test_onnx_op_batchnorm_example.cpp:36-225]()

## Operator Tests

Operator tests verify the correctness of individual operations (like convolution, pooling, activation functions) across different backends. Each test loads predefined inputs, executes the operation, and compares the output with a reference result.

### Backend-Specific Operator Tests

Tengine tests operators across multiple hardware backends:

```mermaid
flowchart LR
    subgraph "Operator Tests"
        OP["Operator Tests"] --> OP1["OpenDLA Tests"]
        OP --> OP2["TIM-VX Tests"]
        OP --> OP3["TensorRT Tests"]
        OP --> OP4["Torch Tests"]
        OP --> OP5["ONNX Tests"]
        
        OP1 --> OD1["test_opendla_op_concat"]
        OP1 --> OD2["test_opendla_op_convolution"]
        OP1 --> OD3["..."]
        
        OP2 --> TV1["test_timvx_op_clip"]
        OP2 --> TV2["test_timvx_op_convolution"]
        OP2 --> TV3["..."]
        
        OP3 --> TR1["test_tensorrt_op_clip"]
        OP3 --> TR2["test_tensorrt_op_concat"]
        OP3 --> TR3["..."]
        
        OP5 --> ON1["test_onnx_op_abs"]
        OP5 --> ON2["test_onnx_op_add"]
        OP5 --> ON3["..."]
    end
```

Sources: [tests/CMakeLists.txt:7-187](), [tests/CMakeLists.txt:190-300]()

### ONNX Operator Tests

ONNX (Open Neural Network Exchange) operator tests are a special category that uses the ONNX model format to validate operator implementations against standard reference outputs. These tests ensure compatibility with models converted from other frameworks.

The ONNX tests:
1. Parse `.pb` files containing input and expected output data
2. Execute the operator using Tengine's runtime
3. Compare the results against the reference

Sources: [tests/op/test_onnx_op_batchnorm_example.cpp:25-225](), [tests/op/test_onnx_op_batchnorm_epsilon.cpp:25-226]()

## Model Tests

Model tests validate entire neural network models by running inference and comparing the results with reference outputs. These tests ensure that complex models work correctly end-to-end.

### Model Types

The testing framework includes tests for a variety of model architectures:

| Category | Models |
|----------|--------|
| Classification | MobileNet, ResNet50, Inception, ShuffleNet, etc. |
| Object Detection | YOLOv3/v4/v5, MobileNet-SSD, EfficientDet, NanoDet, etc. |
| Face Detection/Recognition | RetinaFace, UltraFace, MobileFaceNet |
| Pose Estimation | OpenPose, AlphaPose, HRNet |
| OCR | CRNN |
| Segmentation | YOLACT, U-Net |

Sources: [tests/test.sh:5-34](), [tests/CMakeLists.txt:303-342]()

### Model Test Implementation

Model tests follow a common pattern:

1. Load the model file (`.tmfile`)
2. Set input tensor shape and allocate buffer
3. Preprocess input data 
4. Run inference
5. Validate outputs against reference data

```mermaid
flowchart TD
    subgraph "Model Test Flow"
        A["Load Model (.tmfile)"] --> B["Set Input Tensor Shape"]
        B --> C["Allocate Input/Output Buffers"]
        C --> D["Load Test Input Data (.bin)"]
        D --> E["Run Inference"]
        E --> F["Load Reference Output (.bin)"]
        F --> G["Compare Results"]
        G --> H{"Match?"}
        H -->|"Yes"| I["Test Passed"]
        H -->|"No"| J["Test Failed"]
    end
```

Sources: [tests/models/test_model_classification.cpp:80-286](), [tests/models/test_model_yolov3.cpp:52-194]()

## Cross-Platform Testing

Tengine is designed to run on various platforms, so the testing framework includes scripts for testing on different architectures.

### Platform-Specific Test Scripts

- **test.sh** - Main test script for the host platform
- **test_arm32.sh** - Tests ARM 32-bit using QEMU emulation
- **test_arm64.sh** - Tests ARM 64-bit using QEMU emulation
- **test_arm64_trt.sh** - Tests ARM 64-bit with TensorRT backend

These scripts run a series of model tests with specific parameters for each model:

```bash
# Example from test.sh
"./tests/test_model_classification -m squeezenet -i images/cat.jpg -g 227,227 -w 104.007,116.669,122.679 -s 1,1,1"
```

Sources: [tests/test.sh:1-46](), [tests/test_arm32.sh:1-26](), [tests/test_arm64.sh:1-28](), [tests/test_arm64_trt.sh:1-31]()

## CMake Test Integration

The testing framework is fully integrated with CMake's testing utilities. Each test is registered with `add_test()`, allowing tests to be run through CTest.

### Test Function Templates

The CMake configuration defines function templates for different types of tests:

```mermaid
flowchart TD
    subgraph "CMake Test Functions"
        A["Testing Functions"] --> B["tengine_opendla_op_test()"]
        A --> C["tengine_timvx_op_test()"]
        A --> D["tengine_tensorrt_op_test()"]
        A --> E["tengine_torch_op_test()"]
        A --> F["tengine_onnx_op_test()"]
        A --> G["TENGINE_MODEL_TEST()"]
        A --> H["TENGINE_TIMVX_MODEL_TEST()"]
    end
```

Each function template:
1. Creates an executable from source files
2. Links with the Tengine library
3. Sets include directories
4. Adds compiler options if needed
5. Registers the test with CTest using `add_test()`

Sources: [tests/CMakeLists.txt:7-39](), [tests/CMakeLists.txt:46-103](), [tests/CMakeLists.txt:129-159](), [tests/CMakeLists.txt:162-187](), [tests/CMakeLists.txt:190-300](), [tests/CMakeLists.txt:303-339]()

## Validation Methodology

All tests use a common validation approach that compares the test output with reference data:

```cpp
int float_mismatch(float* current, float* reference, int size)
{
    for (int i = 0; i < size; i++)
    {
        float tmp = fabs(current[i]) - fabs(reference[i]);
        if (fabs(tmp) > 0.001)
        {
            fprintf(stderr, "test failed, index:%d, a:%f, b:%f\n", i, current[i], reference[i]);
            return -1;
        }
    }
    fprintf(stderr, "test pass\n");
    return 0;
}
```

The reference data is typically stored in binary files (`.bin`) for model tests or in Protocol Buffer files (`.pb`) for ONNX operator tests.

Sources: [tests/models/test_model_classification.cpp:51-66](), [tests/models/test_model_yolov3.cpp:36-50](), [tests/models/test_model_yolofastest.cpp:45-58]()

## Adding New Tests

To add a new test to the Tengine testing framework:

1. For **operator tests**:
   - Create a new source file in the `tests/op/` directory
   - Add the test to the appropriate section in `tests/CMakeLists.txt`

2. For **model tests**:
   - Add a new source file in the `tests/models/` directory
   - Add the test to `tests/CMakeLists.txt` using the `TENGINE_MODEL_TEST()` function
   - Add the test command to the appropriate test script

3. Generate reference data:
   - For model tests, run the model with known inputs and save the outputs as binary files
   - For ONNX operator tests, use the ONNX reference implementation to generate expected outputs

## Conclusion

The Tengine testing framework provides comprehensive validation of operators, models, and backends across different platforms. It ensures that the Tengine inference engine maintains correctness and compatibility as development progresses.

The modular design of the testing system makes it easy to add new tests as new operators, models, or hardware backends are supported. The integration with CMake and CTest provides a standardized way to build, run, and report test results.

---

