<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tinyengine · page 8 Model Compatibility · fetched 2026-11-22 -->

# Model Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_generator/converters/tflite_parser/maxpool.py](code_generator/converters/tflite_parser/maxpool.py)
- [code_generator/converters/tflite_parser/mean1dto2d.py](code_generator/converters/tflite_parser/mean1dto2d.py)
- [code_generator/converters/tflite_parser/upsample.py](code_generator/converters/tflite_parser/upsample.py)
- [tests/examples/assets/detection_fpn/codegen.zip](tests/examples/assets/detection_fpn/codegen.zip)
- [tests/examples/assets/tiny_training/codegen.zip](tests/examples/assets/tiny_training/codegen.zip)
- [tests/examples/assets/vww/codegen.zip](tests/examples/assets/vww/codegen.zip)
- [tests/examples/assets/vww_patchedbased/codegen.zip](tests/examples/assets/vww_patchedbased/codegen.zip)

</details>



## Purpose and Scope

This document outlines which model architectures and operators are compatible with TinyEngine, providing information about supported neural network model types, conversion processes, and operator limitations. For detailed information about the code generation process, see [Code Generation Pipeline](#2) and for memory optimization techniques, see [Memory Optimization Techniques](#1.1).

## Supported Model Formats

TinyEngine primarily supports models from the following sources:

```mermaid
flowchart TD
    subgraph "Supported Model Sources"
        TF["TensorFlow Lite Models"] --> TFC["TinyEngine Converter"]
        MCU["MCUNet Model Zoo"] --> TFC
    end
    
    subgraph "Conversion Process"
        TFC --> LAY["Layer Information"]
        LAY --> MS["Memory Scheduler"]
        MS --> CG["Code Generator"]
        CG --> DEP["Deployable C Code"]
    end
```

Sources: [code_generator/converters/tflite_parser/mean1dto2d.py](), [code_generator/converters/tflite_parser/maxpool.py](), [code_generator/converters/tflite_parser/upsample.py]()

## Kernel Support and Optimizations

TinyEngine supports various kernel operations with specialized optimizations:

```mermaid
flowchart TD
    subgraph "Kernel Operations"
        DWC["Depthwise Convolution"]
        POOL["Pooling Operations"]
        UPS["Upsampling"]
        OTHER["Other Operations"]
    end
    
    subgraph "Depthwise Convolution Variants"
        DWC --> K33S1["Kernel 3×3, Stride 1"]
        DWC --> K33S2["Kernel 3×3, Stride 2"]
        DWC --> K55S1["Kernel 5×5, Stride 1"]
        DWC --> K55S2["Kernel 5×5, Stride 2"]
        DWC --> K77S1["Kernel 7×7, Stride 1"]
        DWC --> K77S2["Kernel 7×7, Stride 2"]
    end
    
    subgraph "Memory Layouts"
        CHW["CHW Format"] --- K33S1
        CHW --- K33S2
        CHW --- K55S1
        CHW --- K55S2
        CHW --- K77S1
        CHW --- K77S2
    end
    
    subgraph "Optimization Options"
        INPLACE["In-place Computation"] --- K33S1
        INPLACE --- K33S2
        INPLACE --- K55S1
        INPLACE --- K55S2
        INPLACE --- K77S1
        INPLACE --- K77S2
        
        FPREQ["FP Requantization"] --- K33S1
        FPREQ --- K33S2
        FPREQ --- K55S1
        FPREQ --- K55S2
        FPREQ --- K77S1
        FPREQ --- K77S2
        
        MASK["Mask/Bitmask Options"] --- K33S1
        MASK --- K33S2
        MASK --- K55S1
        MASK --- K55S2
        MASK --- K77S1
        MASK --- K77S2
    end
    
    subgraph "Pooling Operations"
        POOL --> MAXP["Max Pooling"]
        POOL --> AVGP["Average Pooling"]
    end
```

Sources: [tests/examples/assets/detection_fpn/codegen.zip](), [tests/examples/assets/vww/codegen.zip](), [tests/examples/assets/vww_patchedbased/codegen.zip](), [tests/examples/assets/tiny_training/codegen.zip]()

## Supported Operators

TinyEngine has parsers for converting the following TensorFlow Lite operators:

| Operator Type | Description | Supported Configurations |
|---------------|-------------|--------------------------|
| MAX_POOL_2D | Max pooling operation | Various filter sizes and strides |
| AVERAGE_POOL_2D | Average pooling operation | Various filter sizes and strides |
| MEAN | Converted to average pooling operation | 1D to 2D conversion |
| UPSAMPLE | Increases spatial dimensions | Various scaling factors |
| DEPTHWISE_CONV_2D | Depthwise separable convolution | Kernels: 3×3, 5×5, 7×7<br>Strides: 1, 2<br>Memory layout: CHW<br>Optimizations: in-place, FP requantization |
| CONV_2D | Standard convolution | Various configurations |
| ADD | Element-wise addition | - |
| CONCATENATION | Tensor concatenation | - |
| RESHAPE | Reshapes input tensor | - |

Note: This table lists the main supported operators based on the available files. For a complete and up-to-date list, see [Supported Operators](#8.1).

Sources: [code_generator/converters/tflite_parser/mean1dto2d.py](), [code_generator/converters/tflite_parser/maxpool.py](), [code_generator/converters/tflite_parser/upsample.py]()

## Model Conversion Process

The TinyEngine model conversion process involves several steps to transform a TFLite model into optimized code for microcontrollers:

```mermaid
sequenceDiagram
    participant TF as "TFLite Model"
    participant TC as "TFliteConvertor"
    participant LI as "Layer Information"
    participant PR as "Patch Resizer (optional)"
    participant MS as "Memory Scheduler"
    participant CG as "Code Generator"
    participant CC as "C Compiler"
    
    TF->>TC: Convert
    TC->>LI: Generate layer info
    
    alt Patch-based Inference
        LI->>PR: Optimize with patches
        PR->>MS: Schedule memory
    else Standard Inference
        LI->>MS: Schedule memory directly
    end
    
    MS->>CG: Generate optimized code
    CG->>CC: Generate C source/header
    CC->>CC: Compile for target device
```

Sources: [tests/examples/assets/detection_fpn/codegen.zip](), [tests/examples/assets/vww/codegen.zip](), [tests/examples/assets/vww_patchedbased/codegen.zip](), [tests/examples/assets/tiny_training/codegen.zip]()

## Memory Layout Considerations

TinyEngine primarily works with the CHW (Channel, Height, Width) memory layout for its internal operations, although it can convert from models using HWC layout:

| Memory Layout | Description | Usage in TinyEngine |
|---------------|-------------|---------------------|
| CHW | Channel, Height, Width | Primary internal format for optimized operations |
| HWC | Height, Width, Channel | Converted to CHW for processing |

The CHW format is preferred for many of TinyEngine's optimization techniques, particularly for convolution operations.

Sources: [tests/examples/assets/detection_fpn/codegen.zip](), [tests/examples/assets/vww/codegen.zip](), [tests/examples/assets/vww_patchedbased/codegen.zip](), [tests/examples/assets/tiny_training/codegen.zip]()

## Quantization Support

TinyEngine supports both integer inference and floating-point requantization:

| Quantization Method | Description | Application |
|---------------------|-------------|-------------|
| Integer Inference | Fixed-point operations for integer data types | Memory-efficient inference |
| FP Requantization | Converting between floating-point and integer representations | Higher accuracy while maintaining efficiency |

The implemented operators have variations with floating-point requantization (`fpreq`) support, allowing for flexible trade-offs between accuracy and performance.

Sources: [tests/examples/assets/detection_fpn/codegen.zip](), [tests/examples/assets/vww/codegen.zip](), [tests/examples/assets/vww_patchedbased/codegen.zip](), [tests/examples/assets/tiny_training/codegen.zip]()

## Application-Specific Models

TinyEngine has been tested and optimized for several application-specific models:

| Application | Model Type | Notes |
|-------------|------------|-------|
| Visual Wake Words (VWW) | Lightweight CNN | Person detection on microcontrollers |
| Person Detection | CNN | Optimized for OpenMV camera platforms |
| Face Mask Detection | CNN | COVID-19 application for embedded devices |
| On-device Training | Small neural networks | Supports training on MCUs |

For detailed implementation of these examples, see [Deployment Examples](#4) and the specific application pages under sections [5](#5) through [5.2](#5.2).

Sources: [tests/examples/assets/vww/codegen.zip](), [tests/examples/assets/vww_patchedbased/codegen.zip](), [tests/examples/assets/tiny_training/codegen.zip]()

## Patch-based Inference

For larger models, TinyEngine supports patch-based inference to efficiently process inputs larger than available memory:

```mermaid
graph TD
    subgraph "Standard Inference"
        FullInput["Full Input Tensor"] --> FullProcess["Process Entire Tensor"]
        FullProcess --> FullOutput["Full Output Tensor"]
    end
    
    subgraph "Patch-based Inference"
        Input["Large Input Tensor"] --> Split["Split into Patches"]
        Split --> Process["Process Each Patch"]
        Process --> Combine["Combine Results"]
        Combine --> Output["Output Tensor"]
    end
    
    Memory["Limited Memory Constraint"] --> Split
```

This approach is particularly useful for computer vision applications where the input image is too large to fit in memory all at once.

Sources: [tests/examples/assets/vww_patchedbased/codegen.zip]()

## Limitations and Considerations

When using TinyEngine for model deployment, consider the following limitations:

1. **Memory Constraints**: Models must fit within the limited memory of target microcontrollers, even with TinyEngine's optimizations
2. **Operator Support**: Not all TensorFlow Lite operators are supported; complex custom operations may require additional implementation
3. **Architecture Limitations**: Best suited for feed-forward networks; recurrent networks and transformers may have limited support
4. **Quantization Accuracy**: Integer inference may result in some accuracy loss compared to floating-point models

For testing and verification of model compatibility, see [Testing and Verification](#8.2).

Sources: [tests/examples/assets/detection_fpn/codegen.zip](), [tests/examples/assets/vww/codegen.zip](), [tests/examples/assets/vww_patchedbased/codegen.zip](), [tests/examples/assets/tiny_training/codegen.zip]()

---

