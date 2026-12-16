<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 4 Quantization · fetched 2026-11-17 -->

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tm_nanodet_plus.cpp](examples/tm_nanodet_plus.cpp)
- [tools/quantize/CMakeLists.txt](tools/quantize/CMakeLists.txt)
- [tools/quantize/README.md](tools/quantize/README.md)
- [tools/quantize/algorithm/quant_dfq.cpp](tools/quantize/algorithm/quant_dfq.cpp)
- [tools/quantize/algorithm/quant_eq.cpp](tools/quantize/algorithm/quant_eq.cpp)
- [tools/quantize/quant_save_graph.cpp](tools/quantize/quant_save_graph.cpp)
- [tools/quantize/quant_save_graph.hpp](tools/quantize/quant_save_graph.hpp)
- [tools/quantize/quant_tool.hpp](tools/quantize/quant_tool.hpp)
- [tools/quantize/quant_tool_int8.cpp](tools/quantize/quant_tool_int8.cpp)
- [tools/quantize/quant_tool_uint8.cpp](tools/quantize/quant_tool_uint8.cpp)
- [tools/quantize/quant_tool_uint8_perchannel.cpp](tools/quantize/quant_tool_uint8_perchannel.cpp)
- [tools/quantize/quant_utils.cpp](tools/quantize/quant_utils.cpp)
- [tools/quantize/quant_utils.hpp](tools/quantize/quant_utils.hpp)

</details>



Tengine's quantization module provides post-training quantization (PTQ) tools to convert floating-point (FP32) models into fixed-point integer models (INT8/UINT8) for improved inference performance on resource-constrained devices. This page documents the quantization process, available algorithms, and the tools provided for model quantization in Tengine.

## Quantization Overview

Quantization in Tengine converts floating-point values to integer representations with corresponding scale factors and zero points, significantly reducing model size and accelerating inference while maintaining acceptable accuracy.

```mermaid
flowchart TD
    A["FP32 Model (.tmfile)"] --> B["Quantization Tool"]
    B --> |"Calibration Images"| C["Calibration Process"]
    C --> D["Generate Quantization Parameters<br>(Scale & Zero Points)"]
    D --> E["Quantize Weights & Activations"]
    E --> F["INT8/UINT8 Model (.tmfile)"]
    
    G["Hardware Acceleration"] <-.-> F
    H["Lower Memory Footprint"] <-.-> F
    I["Faster Inference"] <-.-> F
```
Sources: [tools/quantize/quant_tool_int8.cpp](), [tools/quantize/quant_tool_uint8.cpp](), [tools/quantize/quant_save_graph.cpp]()

## Supported Quantization Methods

Tengine supports two primary quantization methods:

| Method | Description | Data Type | Symmetry | Granularity | Implementation |
|--------|-------------|-----------|----------|-------------|----------------|
| Symmetric per-channel | Uses the same scale for positive and negative values with zero-point=0 | INT8 (-127 to 127) | Symmetric | Per-channel for weights | [tools/quantize/quant_tool_int8.cpp]() |
| Asymmetric per-layer | Uses different scales with non-zero zero-point to handle asymmetric distributions | UINT8 (0 to 255) | Asymmetric | Per-layer | [tools/quantize/quant_tool_uint8.cpp]() |
| Asymmetric per-channel | Similar to asymmetric per-layer but applies different scales for each channel | UINT8 (0 to 255) | Asymmetric | Per-channel | [tools/quantize/quant_tool_uint8_perchannel.cpp]() |

Sources: [tools/quantize/README.md:34-69](), [tools/quantize/README.md:150-159]()

## Quantization Algorithms

Tengine supports multiple calibration algorithms to determine optimal quantization parameters:

```mermaid
flowchart TD
    A["Quantization Algorithms"] --> B["MIN-MAX (Default)"]
    A --> C["KL Divergence"]
    A --> D["ACIQ"]
    A --> E["DFQ (Data-Free)"]
    
    B --> F["Find absolute min/max<br>across calibration set"]
    C --> G["Minimize KL divergence<br>between original and<br>quantized distributions"]
    D --> H["Analytical clipping for<br>quantization optimization"]
    E --> I["Quantize without<br>calibration data"]
    
    F --> J["scale = max(abs(min), abs(max)) / 127"]
    G --> K["Threshold determination<br>through distribution analysis"]
    H --> L["Gaussian modeling for<br>clipping threshold"]
    I --> M["Use statistical properties<br>of weights"]
```
Sources: [tools/quantize/quant_tool_int8.cpp:396-435](), [tools/quantize/quant_tool_uint8.cpp:348-455](), [tools/quantize/algorithm/quant_dfq.cpp]()

### MIN-MAX Algorithm

The default and simplest approach that uses the minimum and maximum values observed in the activation tensors during calibration to compute the scale factors:

- For INT8 (symmetric): `scale = max(abs(min_val), abs(max_val)) / 127`
- For UINT8 (asymmetric): `scale = (max_val - min_val) / 255`, `zero_point = -min_val / scale`

Sources: [tools/quantize/quant_tool_int8.cpp:396-435](), [tools/quantize/quant_tool_uint8.cpp:402-455]()

### KL Divergence Algorithm

Minimizes the Kullback-Leibler divergence between the original floating-point distribution and the quantized distribution:

1. Creates histograms of activation values from calibration data
2. Searches for optimal quantization thresholds that minimize information loss
3. Results in better accuracy than MIN-MAX, especially for asymmetric distributions

Sources: [tools/quantize/quant_tool_int8.cpp:223-349](), [tools/quantize/quant_tool_uint8.cpp:218-348](), [tools/quantize/quant_utils.cpp:420-442]()

### ACIQ Algorithm

Analytical Clipping for Quantization (ACIQ) determines optimal clipping thresholds based on a Gaussian assumption of the weight and activation distributions:

```
threshold = compute_aciq_gaussian_clip(absmax, element_number, bitwidth)
scale = threshold / 127.0 (for INT8)
scale = 2 * threshold / 255.0 (for UINT8)
```

Sources: [tools/quantize/quant_tool_int8.cpp:351-395](), [tools/quantize/quant_tool_uint8.cpp:349-397]()

### Data-Free Quantization (DFQ)

Performs quantization without requiring a calibration dataset by analyzing the model's weights and recalibrating them to compensate for quantization error:

- Particularly useful for layers in sequence (convolution, batch normalization, etc.)
- Rescales weights to minimize the error introduced by quantization

Sources: [tools/quantize/algorithm/quant_dfq.cpp]()

## Quantization Process

The quantization workflow consists of the following steps:

```mermaid
sequenceDiagram
    participant User
    participant Tool as "Quantization Tool"
    participant FP32 as "FP32 Model"
    participant Calib as "Calibration Dataset"
    participant Scale as "Calibration Table"
    participant INT8 as "INT8/UINT8 Model"
    
    User->>Tool: Execute with model, dataset, and parameters
    Tool->>FP32: Load model
    Tool->>Calib: Load calibration images
    
    loop For each calibration image
        Tool->>FP32: Run inference
        FP32-->>Tool: Collect activation values
    end
    
    Tool->>Tool: Calculate scales & zero points
    Tool->>Scale: Save calibration table
    
    Tool->>FP32: Load model again
    Tool->>Scale: Load calibration table
    Tool->>Tool: Quantize weights & activations
    Tool->>INT8: Save quantized model
    
    INT8-->>User: Quantized model ready
```
Sources: [tools/quantize/quant_tool_int8.cpp:89-464](), [tools/quantize/quant_save_graph.cpp:82-353](), [tools/quantize/quant_save_graph.cpp:355-675]()

### Step 1: Load FP32 Model and Prepare Calibration Data

The first step loads the floating-point model and prepares the calibration dataset (usually 500-1000 images).

### Step 2: Calibration

During calibration, the tool:
1. Runs inference on each calibration image
2. Collects statistics about activation values
3. Computes quantization parameters (scales and zero points)

### Step 3: Generate Calibration Table

The calibration process generates a scale file (e.g., `table_minmax.scale`, `table_kl.scale`, or `table_aciq.scale`) containing scales and zero points for each tensor.

### Step 4: Quantize Model

Finally, the tool:
1. Loads the original model again
2. Applies the calibration table to quantize weights and activations
3. Saves the quantized model to a new .tmfile

## Implementation Details

### Activation Quantization

For activation tensors (input and variable tensors), the quantization is performed either per-layer or per-channel depending on the chosen method:

```cpp
// INT8 (Symmetric) Quantization
activation_value_int8 = round(activation_value_fp32 / scale)
// Clip to [-127, 127]
activation_value_int8 = max(-127, min(127, activation_value_int8))

// UINT8 (Asymmetric) Quantization
activation_value_uint8 = round(activation_value_fp32 / scale) + zero_point
// Clip to [0, 255]
activation_value_uint8 = max(0, min(255, activation_value_uint8))
```

Sources: [tools/quantize/quant_tool_int8.cpp:216-219](), [tools/quantize/quant_tool_uint8.cpp:211-214]()

### Weight Quantization

Weight tensors are typically quantized per-channel, especially for convolutional layers:

```cpp
// INT8 (Symmetric) Weight Quantization
for (int channel = 0; channel < channel_num; channel++) {
    scale = max(abs(min_val), abs(max_val)) / 127.0
    for (int i = 0; i < weight_per_channel; i++) {
        int8_weight = round(fp32_weight / scale)
        int8_weight = max(-127, min(127, int8_weight))
    }
}

// UINT8 (Asymmetric) Weight Quantization
scale = (max_val - min_val) / 255.0
zero_point = round(-min_val / scale)
for (int i = 0; i < weight_num; i++) {
    uint8_weight = round(fp32_weight / scale) + zero_point
    uint8_weight = max(0, min(255, uint8_weight))
}
```

Sources: [tools/quantize/quant_save_graph.cpp:491-564](), [tools/quantize/quant_save_graph.cpp:224-277]()

### Bias Quantization

Bias tensors are quantized to INT32 to accommodate the increased range needed after multiplying quantized weights and activations:

```cpp
bias_scale = input_scale * weight_scale
bias_int32 = round(bias_fp32 / bias_scale)
```

Sources: [tools/quantize/quant_save_graph.cpp:566-611](), [tools/quantize/quant_save_graph.cpp:277-306]()

### Special Layer Handling

Some layer types receive special handling during quantization:

1. **Softmax** - Always uses `scale = 1/127` (INT8) or `scale = 1/255` (UINT8)
2. **Pass-through layers** - Layers like ReLU, Max Pooling, Flatten, Reshape, etc. inherit the scale of their inputs for inplace optimization
3. **Elementwise operations** - Special handling to ensure consistent quantization across input tensors

Sources: [tools/quantize/quant_save_graph.cpp:136-203](), [tools/quantize/quant_save_graph.cpp:409-476]()

## Quantization Tools Usage

Tengine provides command-line tools for model quantization:

### INT8 Quantization Tool

```
./quant_tool_int8 -m ./mobilenet_fp32.tmfile -i ./dataset -o ./mobilenet_int8.tmfile -g 3,224,224 -w 104.007,116.669,122.679 -s 0.017,0.017,0.017
```

### UINT8 Quantization Tool

```
./quant_tool_uint8 -m ./mobilenet_fp32.tmfile -i ./dataset -o ./mobilenet_uint8.tmfile -g 3,224,224 -w 104.007,116.669,122.679 -s 0.017,0.017,0.017
```

### Command-Line Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| -m | Input model path (FP32 .tmfile) | Required |
| -i | Calibration images folder | Required |
| -o | Output model path (INT8/UINT8 .tmfile) | Required |
| -a | Algorithm (0:MIN-MAX, 1:KL, 2:ACIQ, 3:DFQ) | 0 |
| -g | Input dimensions (Channel,Height,Width) | 3,224,224 |
| -w | Mean values for preprocessing | 104.0,117.0,123.0 |
| -s | Scale values for preprocessing | 1.0,1.0,1.0 |
| -b | BGR to RGB conversion (0:OFF, 1:ON) | 1 |
| -c | Center crop (0:OFF, 1:ON) | 0 |
| -y | Letterbox dimensions (rows,cols) | 0,0 |
| -k | Focus for YOLOv5 (0:OFF, 1:ON) | 0 |
| -t | Number of threads | 1 |
| -f | Custom calibration scale file | Generated if not provided |
| -z | Evaluate quantization accuracy (0:OFF, 1:ON) | 0 |

Sources: [tools/quantize/README.md:46-71](), [tools/quantize/README.md:162-187]()

## Using Quantized Models

After quantization, the INT8/UINT8 models can be used in your application with the appropriate runtime mode. Tengine provides examples for both INT8 and UINT8 inference:

### INT8 Mode

```cpp
context_t context = create_context("ctx", 1);
int ret = set_context_device(context, "INT8", -1, -1);
// Load INT8 model and run inference
```

### UINT8 Mode

```cpp
context_t context = create_context("ctx", 1);
int ret = set_context_device(context, "UINT8", -1, -1);
// Load UINT8 model and run inference
```

Quantized models typically offer 2-4x speedup on supported hardware with a small accuracy trade-off (usually <1% for classification models).

Sources: [tools/quantize/README.md:42-43](), [tools/quantize/README.md:158-159]()

## System Integration

The quantization tools are integrated with the broader Tengine system as follows:

```mermaid
flowchart TB
    A["Model Conversion (Section 3)"] --> B["FP32 Model (.tmfile)"]
    B --> C["Quantization (Section 4)"]
    C --> D["INT8/UINT8 Model (.tmfile)"]
    D --> E["Tengine Runtime (Device Backends)"]
    
    F["CPU Backend"] --> E
    G["TensorRT Backend"] --> E
    H["TIM-VX Backend"] --> E
    I["Other Backends"] --> E
    
    J["Inference Applications"] --> E
```
Sources: [tools/quantize/CMakeLists.txt](), [tools/quantize/quant_tool.hpp]()

## Building Quantization Tools

The quantization tools are built alongside Tengine using the following CMake option:

```bash
cmake -DTENGINE_BUILD_QUANT_TOOL=ON ..
make
```

This builds the following tools:
- `quant_tool_int8`: For symmetric per-channel INT8 quantization
- `quant_tool_uint8`: For asymmetric per-layer UINT8 quantization
- `quant_tool_uint8_perchannel`: For asymmetric per-channel UINT8 quantization

Note that the quantization tools can only be built on x86 systems but the resulting quantized models can run on any supported platform.

Sources: [tools/quantize/CMakeLists.txt:27-69]()

## Common Issues and Tips

1. **Calibration Dataset**: Use a representative dataset of 500-1000 images for calibration.
2. **Accuracy Loss**: If experiencing significant accuracy loss, try:
   - Using the KL divergence algorithm instead of MIN-MAX
   - Increasing the calibration dataset size
   - Fine-tuning the model after quantization
3. **Special Layers**: Some layer types like Softmax have special handling and fixed scales.
4. **Hardware Support**: Not all hardware supports INT8/UINT8 acceleration; check your platform's capabilities.

---

