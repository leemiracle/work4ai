<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 3 Model Conversion · fetched 2026-11-17 -->

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/defines.h.in](source/defines.h.in)
- [source/device/cpu/op/eltwise/eltwise_ref.c](source/device/cpu/op/eltwise/eltwise_ref.c)
- [source/device/cpu/op/hardsigmoid/hardsigmoid_ref.c](source/device/cpu/op/hardsigmoid/hardsigmoid_ref.c)
- [source/graph/graph.c](source/graph/graph.c)
- [source/graph/node.c](source/graph/node.c)
- [source/graph/node.h](source/graph/node.h)
- [source/graph/subgraph.h](source/graph/subgraph.h)
- [source/graph/tensor.c](source/graph/tensor.c)
- [source/graph/tensor.h](source/graph/tensor.h)
- [source/module/module.h](source/module/module.h)
- [tools/convert_tool/CMakeLists.txt](tools/convert_tool/CMakeLists.txt)
- [tools/convert_tool/caffe/caffe2tengine.hpp](tools/convert_tool/caffe/caffe2tengine.hpp)
- [tools/convert_tool/convert_tool.cpp](tools/convert_tool/convert_tool.cpp)
- [tools/convert_tool/darknet/darknet2tengine.cpp](tools/convert_tool/darknet/darknet2tengine.cpp)
- [tools/convert_tool/darknet/darknet2tengine.hpp](tools/convert_tool/darknet/darknet2tengine.hpp)
- [tools/convert_tool/darknet/te_darknet.hpp](tools/convert_tool/darknet/te_darknet.hpp)
- [tools/convert_tool/ncnn/ncnn2tengine.hpp](tools/convert_tool/ncnn/ncnn2tengine.hpp)
- [tools/convert_tool/onnx/onnx2tengine.cpp](tools/convert_tool/onnx/onnx2tengine.cpp)
- [tools/convert_tool/tensorflow/tf2tengine.cpp](tools/convert_tool/tensorflow/tf2tengine.cpp)
- [tools/convert_tool/tensorflow/tf2tengine.hpp](tools/convert_tool/tensorflow/tf2tengine.hpp)
- [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp](tools/convert_tool/utils/graph_optimizer/graph_opt.cpp)
- [tools/convert_tool/utils/graph_optimizer/graph_opt.hpp](tools/convert_tool/utils/graph_optimizer/graph_opt.hpp)
- [tools/save_graph/op_include.h](tools/save_graph/op_include.h)
- [tools/save_graph/tm2_op_save.cpp](tools/save_graph/tm2_op_save.cpp)

</details>



The Model Conversion module in Tengine is responsible for translating models from various deep learning frameworks into Tengine's internal representation for efficient inference. This page documents the architecture, workflow, and usage of the model conversion system.

## Purpose and Scope

The primary purpose of the Model Conversion module is to:

1. Import models from popular deep learning frameworks
2. Transform them into Tengine's internal representation (IR)
3. Apply optimizations to improve performance
4. Save the models as Tengine's native format (.tmfile)

Tengine currently supports conversion from the following frameworks:
- ONNX
- Caffe
- TensorFlow
- TensorFlow Lite
- Darknet
- NCNN
- MXNet

For information about how to quantize models after conversion, see [Quantization](#4).

## Architecture Overview

The Model Conversion system follows a modular architecture with specialized components for each supported framework.

### Model Conversion Workflow

```mermaid
flowchart TD
    A["Source Model\n(ONNX/Caffe/TF/etc.)"] --> B["Convert Tool"]
    B --> C["Format-specific Serializer"]
    C --> D["Load Source Model"]
    D --> E["Create IR Graph"]
    E --> F["Set Graph Inputs"]
    F --> G["Convert Operations & Tensors"]
    G --> H["Set Graph Outputs"]
    H --> I["Optimize Graph"]
    I --> J["Save as Tengine Model (.tmfile)"]
```

Sources: [tools/convert_tool/convert_tool.cpp:60-239](), [tools/convert_tool/onnx/onnx2tengine.cpp:901-950]()

### Serializer Architecture

```mermaid
flowchart TD
    A["Convert Tool"] --> B["Serializer Interface"]
    B --> C1["ONNX\nSerializer"]
    B --> C2["Caffe\nSerializer"]
    B --> C3["TensorFlow\nSerializer"]
    B --> C4["MXNet\nSerializer"]
    B --> C5["Darknet\nSerializer"]
    B --> C6["NCNN\nSerializer"]
    B --> C7["TFLite\nSerializer"]
    
    C1 -.-> D1["op_load_map"]
    C2 -.-> D2["op_load_map"]
    C3 -.-> D3["op_load_map"]
    C4 -.-> D4["op_load_map"]
    C5 -.-> D5["op_load_map"]
    C6 -.-> D6["op_load_map"]
    C7 -.-> D7["op_load_map"]
    
    C1 --> E["IR Graph"]
    C2 --> E
    C3 --> E
    C4 --> E
    C5 --> E
    C6 --> E
    C7 --> E
    
    E --> F["Graph Optimizer"]
    F --> G["Optimized IR Graph"]
    G --> H["Tengine Model (.tmfile)"]
```

Sources: [tools/convert_tool/convert_tool.cpp:174-239](), [tools/convert_tool/onnx/onnx2tengine.hpp:26-67](), [tools/convert_tool/tensorflow/tf2tengine.hpp:224-255]()

## IR Graph Structure

The Intermediate Representation (IR) Graph is the central data structure used during the conversion process.

```mermaid
flowchart TD
    A["IR Graph (ir_graph_t)"] --> B1["Nodes (ir_node_t)"]
    A --> B2["Tensors (ir_tensor_t)"]
    A --> B3["Subgraphs (ir_subgraph_t)"]
    
    B1 --> C1["Operation (op)"]
    B1 --> C2["Input Tensors"]
    B1 --> C3["Output Tensors"]
    
    B2 --> D1["Shape"]
    B2 --> D2["Data Type"]
    B2 --> D3["Data"]
    B2 --> D4["Producer Node"]
    B2 --> D5["Consumer Nodes"]
    
    B3 --> E1["Node List"]
    B3 --> E2["Input Tensors"]
    B3 --> E3["Output Tensors"]
```

Sources: [source/graph/node.h:43-62](), [source/graph/tensor.h:40-67](), [source/graph/subgraph.h:37-59]()

## Conversion Process

The model conversion process follows these steps:

1. **Loading the source model**: Each serializer implements methods to read and parse model files in their respective formats.
2. **Creating the IR Graph**: A graph structure is created to represent the model.
3. **Setting graph inputs**: Input tensors are defined based on the source model.
4. **Converting operations and tensors**: Operations from the source model are mapped to Tengine operations.
5. **Setting graph outputs**: Output tensors are defined.
6. **Optimizing the graph**: Various optimizations are applied to improve performance.
7. **Saving the model**: The converted model is saved in Tengine's native format.

### Loading the Source Model

Each serializer implements specialized methods to load and parse its specific model format.

| Format     | Load Method Example                                      |
|------------|----------------------------------------------------------|
| ONNX       | `load_model_file(std::string model_file, onnx::ModelProto& model)` |
| Caffe      | `load_text_file(std::string model_file, te_caffe::NetParameter& caffe_net)` |
| TensorFlow | `load_binary_file(std::string model_file)` |
| Darknet    | `load_weight_file(ir_graph_t* graph, const char* weight_file, list* sections)` |

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:124-168](), [tools/convert_tool/tensorflow/tf2tengine.cpp:167-194]()

### Creating the IR Graph

An IR graph is created to represent the model structure:

```cpp
ir_graph_t* ir_graph = create_ir_graph((struct context*)context);
```

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:932-937]()

### Converting Operations and Tensors

Operations from the source model are mapped to Tengine operations using operation mapping tables. Each serializer maintains an `op_load_map` that maps source operations to Tengine operations.

For example, in the ONNX serializer:

```cpp
op_load_map["Conv"] = std::make_pair(OP_CONV, load_conv);
op_load_map["Relu"] = std::make_pair(OP_RELU, load_relu);
// More mappings...
```

Sources: [tools/convert_tool/onnx/onnx2tengine.cpp:622-704]()

### Graph Optimization

After conversion, the graph is optimized to improve performance. Optimizations include:

1. Fusing operations (e.g., Conv + ReLU)
2. Eliminating redundant operations
3. Transforming operations for better performance

```mermaid
flowchart TD
    A["IR Graph"] --> B["Graph Optimizer"]
    B --> C1["Fuse Conv + ReLU"]
    B --> C2["Fuse BN + Scale"]
    B --> C3["Replace Operations"]
    B --> C4["Delete Redundant Nodes"]
    
    C1 & C2 & C3 & C4 --> D["Optimized IR Graph"]
```

Sources: [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp:624-675](), [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp:716-732]()

## Serializers

Each serializer follows a similar pattern with specialized methods for its format:

### Common Serializer Interface

All serializers implement:
1. A conversion method (e.g., `onnx2tengine`, `caffe2tengine`)
2. A model loading method
3. Methods to set up graph inputs and outputs
4. Methods to convert operations and tensors

### Format-Specific Serializers

1. **ONNX Serializer**: Converts ONNX models (.onnx)
   - `onnx2tengine(std::string model_file)`
   - Uses Google Protocol Buffers to parse the ONNX model

2. **Caffe Serializer**: Converts Caffe models (.prototxt + .caffemodel)
   - `caffe2tengine(std::string model_file, std::string proto_file)`
   - Supports both binary and text prototxt formats

3. **TensorFlow Serializer**: Converts TensorFlow models (.pb)
   - `tensorflow2tengine(std::string model_file)`
   - Handles TensorFlow's complex operation patterns

4. **Darknet Serializer**: Converts Darknet models (.cfg + .weights)
   - `darknet2tengine(std::string model_file, std::string proto_file)`
   - Specialized for YOLO and other Darknet architectures

5. **NCNN Serializer**: Converts NCNN models (.param + .bin)
   - `ncnn2tengine(std::string params_file, std::string bin_file)`

6. **TFLite Serializer**: Converts TensorFlow Lite models (.tflite)
   - `tflite2tengine(std::string model_file)`

7. **MXNet Serializer**: Converts MXNet models (.params + .json)
   - `mxnet2tengine(std::string model_file, std::string proto_file)`

Sources: [tools/convert_tool/convert_tool.cpp:174-211](), [tools/convert_tool/onnx/onnx2tengine.hpp:26-67](), [tools/convert_tool/caffe/caffe2tengine.hpp:61-85]()

## Command-line Tool

The `convert_tool` utility provides a command-line interface for model conversion.

### Usage

```
./convert_tool -f <format> -m <model_file> [-p <proto_file>] -o <output_file>
```

### Options

| Option | Description                                                       |
|--------|-------------------------------------------------------------------|
| `-f`   | Input format (onnx, caffe, tensorflow, mxnet, darknet, ncnn, tflite) |
| `-p`   | Network structure file (needed for caffe, mxnet, darknet, ncnn)   |
| `-m`   | Network parameter file                                            |
| `-o`   | Output Tengine model file (.tmfile)                               |
| `-h`   | Show help information                                             |

### Examples

```bash
# Convert ONNX model
./convert_tool -f onnx -m mobilenet.onnx -o mobilenet.tmfile

# Convert Caffe model
./convert_tool -f caffe -p mobilenet.prototxt -m mobilenet.caffemodel -o mobilenet.tmfile

# Convert MXNet model
./convert_tool -f mxnet -p mobilenet.params -m mobilenet.json -o mobilenet.tmfile

# Convert Darknet model
./convert_tool -f darknet -p yolov3.cfg -m yolov3.weights -o yolov3.tmfile
```

Sources: [tools/convert_tool/convert_tool.cpp:45-61](), [tools/convert_tool/convert_tool.cpp:73-97]()

## Model Format Support

The following table summarizes the supported model formats and their corresponding files:

| Format     | Structure File      | Parameter File        | Input Flag |
|------------|---------------------|------------------------|------------|
| ONNX       | -                   | .onnx                  | `-m`       |
| Caffe      | .prototxt           | .caffemodel            | `-p -m`    |
| TensorFlow | -                   | .pb                    | `-m`       |
| TFLite     | -                   | .tflite                | `-m`       |
| MXNet      | .json               | .params                | `-p -m`    |
| Darknet    | .cfg                | .weights               | `-p -m`    |
| NCNN       | .param              | .bin                   | `-p -m`    |

Sources: [tools/convert_tool/convert_tool.cpp:104-129]()

## Internal Model Representation

During conversion, models are translated into Tengine's internal representation with the following components:

| Component  | Description                                            | C Structure      |
|------------|--------------------------------------------------------|------------------|
| Graph      | The entire model structure                             | `ir_graph_t`     |
| Node       | Operation node (e.g., Conv, Relu)                      | `ir_node_t`      |
| Tensor     | Data flowing between nodes                             | `ir_tensor_t`    |
| Operator   | Operation implementation                               | `op` in `ir_node_t` |
| Subgraph   | Sub-network that can be executed independently         | `ir_subgraph_t`  |

Sources: [source/graph/node.h:43-62](), [source/graph/tensor.h:40-67](), [source/graph/subgraph.h:37-59]()

## Graph Optimization

After conversion, the graph undergoes optimization to improve performance. The main optimizations include:

1. **Operation Fusion**: Combining operations (e.g., Conv + ReLU → Conv with ReLU activation)
   ```cpp
   // Example: Fusing Conv + ReLU
   struct conv_param* conv_param = (struct conv_param*)conv_node->op.param_mem;
   if (relu_node->op.type == OP_RELU)
       conv_param->activation = 0;
   if (relu_node->op.type == OP_RELU6)
       conv_param->activation = 6;
   ```

2. **BatchNorm Fusion**: Folding BatchNorm operations into Conv or FC layers
   ```cpp
   // Fusing BatchNorm into Conv weights and biases
   weight_bn(graph, conv_node, mean, var, gamma, beta, eps, rescale_factor, bias_tensor);
   ```

3. **Operation Transformation**: Replacing operations with more efficient equivalents
   ```cpp
   // Example: Converting Reduce to AvgPool
   if (change_node_op(node, OP_POOL) < 0)
   {
       return -1;
   }
   struct pool_param* pool_param = (struct pool_param*)node->op.param_mem;
   pool_param->global = 1;
   pool_param->pool_method = POOL_AVG;
   ```

Sources: [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp:624-675](), [tools/convert_tool/utils/graph_optimizer/graph_opt.cpp:716-732](), [tools/convert_tool/onnx/onnx2tengine.cpp:843-882]()

## Design Considerations

The model conversion system is designed with the following considerations:

1. **Modularity**: Each format has its dedicated serializer, making it easy to add support for new formats.

2. **Extensibility**: The operation mapping system allows for easy addition of new operations.

3. **Optimization**: Built-in graph optimization improves model performance without manual intervention.

4. **Portability**: Converted models can be deployed across all platforms supported by Tengine.

Sources: [tools/convert_tool/CMakeLists.txt:19-127](), [tools/convert_tool/convert_tool.cpp:104-129]()

---

