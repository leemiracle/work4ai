<!-- source: DeepWiki mcp.deepwiki.com · repo mindspore-ai/mindspore · page 7 Graph Transformation · fetched 2026-11-17 -->

# Graph Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/backend/common/pass/add_parallel_group_id_attr.cc](mindspore/ccsrc/backend/common/pass/add_parallel_group_id_attr.cc)
- [mindspore/ccsrc/backend/common/pass/add_parallel_group_id_attr.h](mindspore/ccsrc/backend/common/pass/add_parallel_group_id_attr.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/kv_cache_scatter_update_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/kv_cache_scatter_update_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/kv_cache_scatter_update_info.h](mindspore/ccsrc/frontend/parallel/ops_info/kv_cache_scatter_update_info.h)
- [mindspore/ccsrc/include/transform/graph_ir/utils.h](mindspore/ccsrc/include/transform/graph_ir/utils.h)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.cc](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.cc)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.h](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.h)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.cc](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.cc)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.h](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.h)
- [mindspore/ccsrc/pybind_api/utils/op_enum_py.cc](mindspore/ccsrc/pybind_api/utils/op_enum_py.cc)
- [mindspore/ccsrc/transform/express_ir/onnx_exporter.cc](mindspore/ccsrc/transform/express_ir/onnx_exporter.cc)
- [mindspore/ccsrc/transform/graph_ir/convert.cc](mindspore/ccsrc/transform/graph_ir/convert.cc)
- [mindspore/ccsrc/transform/graph_ir/convert.h](mindspore/ccsrc/transform/graph_ir/convert.h)
- [mindspore/ccsrc/transform/graph_ir/df_graph_manager.cc](mindspore/ccsrc/transform/graph_ir/df_graph_manager.cc)
- [mindspore/ccsrc/transform/graph_ir/df_graph_manager.h](mindspore/ccsrc/transform/graph_ir/df_graph_manager.h)
- [mindspore/ccsrc/transform/graph_ir/graph_builder.h](mindspore/ccsrc/transform/graph_ir/graph_builder.h)
- [mindspore/ccsrc/transform/graph_ir/graph_runner.cc](mindspore/ccsrc/transform/graph_ir/graph_runner.cc)
- [mindspore/ccsrc/transform/graph_ir/graph_runner.h](mindspore/ccsrc/transform/graph_ir/graph_runner.h)
- [mindspore/ccsrc/transform/graph_ir/op_adapter.cc](mindspore/ccsrc/transform/graph_ir/op_adapter.cc)
- [mindspore/ccsrc/transform/graph_ir/op_adapter.h](mindspore/ccsrc/transform/graph_ir/op_adapter.h)
- [mindspore/ccsrc/transform/graph_ir/op_adapter_base.h](mindspore/ccsrc/transform/graph_ir/op_adapter_base.h)
- [mindspore/ccsrc/transform/graph_ir/op_adapter_util.cc](mindspore/ccsrc/transform/graph_ir/op_adapter_util.cc)
- [mindspore/ccsrc/transform/graph_ir/op_adapter_util.h](mindspore/ccsrc/transform/graph_ir/op_adapter_util.h)
- [mindspore/ccsrc/transform/graph_ir/op_declare/op_declare_macro.h](mindspore/ccsrc/transform/graph_ir/op_declare/op_declare_macro.h)
- [mindspore/ccsrc/transform/graph_ir/storage_format_config_factory.cc](mindspore/ccsrc/transform/graph_ir/storage_format_config_factory.cc)
- [mindspore/ccsrc/transform/graph_ir/storage_format_config_factory.h](mindspore/ccsrc/transform/graph_ir/storage_format_config_factory.h)
- [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc](mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc)
- [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.h](mindspore/ccsrc/transform/graph_ir/storage_format_convertor.h)
- [mindspore/ccsrc/transform/graph_ir/storage_format_operator.cc](mindspore/ccsrc/transform/graph_ir/storage_format_operator.cc)
- [mindspore/ccsrc/transform/graph_ir/transform_util.cc](mindspore/ccsrc/transform/graph_ir/transform_util.cc)
- [mindspore/ccsrc/transform/graph_ir/transform_util.h](mindspore/ccsrc/transform/graph_ir/transform_util.h)
- [mindspore/ccsrc/transform/graph_ir/utils.cc](mindspore/ccsrc/transform/graph_ir/utils.cc)
- [mindspore/core/mindapi/base/types.h](mindspore/core/mindapi/base/types.h)
- [mindspore/core/ops/dynamic_gru_v2.h](mindspore/core/ops/dynamic_gru_v2.h)
- [mindspore/core/ops/dynamic_gru_v2_grad.h](mindspore/core/ops/dynamic_gru_v2_grad.h)
- [mindspore/core/ops/op_enum.cc](mindspore/core/ops/op_enum.cc)
- [mindspore/core/ops/op_enum.h](mindspore/core/ops/op_enum.h)
- [mindspore/core/ops/ops_def/doc/kv_cache_scatter_update_doc.yaml](mindspore/core/ops/ops_def/doc/kv_cache_scatter_update_doc.yaml)
- [mindspore/core/ops/string_to_enum.cc](mindspore/core/ops/string_to_enum.cc)
- [mindspore/lite/tools/converter/parser/onnx/onnx_gridsample3d_parser.cc](mindspore/lite/tools/converter/parser/onnx/onnx_gridsample3d_parser.cc)
- [mindspore/lite/tools/converter/parser/onnx/onnx_gridsample_parser.cc](mindspore/lite/tools/converter/parser/onnx/onnx_gridsample_parser.cc)
- [mindspore/python/mindspore/ops_generate/arg_handler.py](mindspore/python/mindspore/ops_generate/arg_handler.py)
- [mindspore/python/mindspore/ops_generate/gen_ops_inner_prim.py](mindspore/python/mindspore/ops_generate/gen_ops_inner_prim.py)
- [tests/st/ops/ascend/test_dynamic_gru_v2.py](tests/st/ops/ascend/test_dynamic_gru_v2.py)
- [tests/st/ops/ascend/test_dynamic_gru_v2_grad.py](tests/st/ops/ascend/test_dynamic_gru_v2_grad.py)
- [tests/ut/cpp/stub/transform/util.cc](tests/ut/cpp/stub/transform/util.cc)
- [tests/ut/python/parallel/test_kv_cache_scatter_update.py](tests/ut/python/parallel/test_kv_cache_scatter_update.py)

</details>



Graph Transformation in MindSpore is the process of converting the internal graph representation (AnfGraph) into device-specific formats (DfGraph), particularly optimized for Ascend AI processors. This transformation enables efficient execution of neural network models on various hardware devices by applying hardware-specific optimizations, memory management strategies, and operator adaptations.

For information about runtime execution of these graphs, see [Runtime System](#5).

## Overview of Graph Transformation

Graph Transformation bridges the gap between MindSpore's device-agnostic representation and the hardware-specific execution environment. The process involves converting operators, managing memory layouts, optimizing graph structures, and preparing the graph for efficient execution.

```mermaid
graph TB
    subgraph "MindSpore Frontend"
        AnfGraph["AnfGraph (Python model)"]
    end
    
    subgraph "Graph Transformation"
        DfGraphConvertor["DfGraphConvertor"]
        OpAdapter["OpAdapter"]
        TransformUtil["TransformUtil"]
        StorageFormatConvertor["StorageFormatConvertor"]
        
        DfGraphConvertor -->|"uses"| OpAdapter
        DfGraphConvertor -->|"uses"| TransformUtil
        DfGraphConvertor -->|"uses"| StorageFormatConvertor
    end
    
    subgraph "Hardware Execution"
        DfGraph["DfGraph (Device-specific)"]
        GraphRunner["GraphRunner"]
        GeSession["GE Session"]
    end
    
    AnfGraph -->|"input"| DfGraphConvertor
    DfGraphConvertor -->|"output"| DfGraph
    DfGraph -->|"executed by"| GraphRunner
    GraphRunner -->|"uses"| GeSession
```

Sources: [mindspore/ccsrc/transform/graph_ir/convert.h]()), [mindspore/ccsrc/transform/graph_ir/convert.cc]()), [mindspore/ccsrc/transform/graph_ir/graph_runner.h]()), [mindspore/ccsrc/transform/graph_ir/graph_runner.cc]())

## Core Components

### DfGraphConvertor

The central component of graph transformation is the `DfGraphConvertor` class, which is responsible for:

1. Converting all nodes in the AnfGraph to DfGraph format
2. Establishing connections between operators
3. Managing parameter initialization
4. Applying graph optimizations
5. Handling device-specific requirements

```mermaid
classDiagram
    class DfGraphConvertor {
        -AnfGraph anf_graph_
        -DfGraph df_graph_
        -HashMap~AnfNode*, OperatorPtr~ op_cache_
        -HashMap~string, OperatorPtr~ vars_
        +ConvertAllNode()
        +BuildGraph(string name)
        +InitParam(TensorOrderMap tensors)
        +GetComputeGraph()
        +GetInitGraph()
    }
    
    class OpAdapter {
        -string op_type_obj_
        -OpAdapterImpl impl_
        +generate(AnfNodePtr anf)
        +setInput(OperatorPtr op, int index, OperatorPtr input)
        +setAttr(OperatorPtr op, string attr_key, ValuePtr attr_value)
    }
    
    class TransformUtil {
        +ConvertDataType(MeDataType type)
        +ConvertFormat(string format, size_t shape_size)
        +ConvertTensor(MeTensorPtr tensor, string format)
    }
    
    DfGraphConvertor --> OpAdapter : uses
    DfGraphConvertor --> TransformUtil : uses
```

Sources: [mindspore/ccsrc/transform/graph_ir/convert.h:93-408]()), [mindspore/ccsrc/transform/graph_ir/convert.cc:485-914]())

### OpAdapter

The `OpAdapter` class serves as an adapter between MindSpore operators and GE (Graph Engine) operators. It handles:

1. Operator generation for target platforms
2. Input/output connection setup
3. Attribute configuration
4. Custom operator handling

```cpp
// Example operations performed by OpAdapter:
OperatorPtr op = adpt->generate(node);  // Generate operator
adpt->setInput(op, index, input);       // Connect inputs
adpt->setAttr(op, attr_name, attr_val); // Set attributes
```

Sources: [mindspore/ccsrc/transform/graph_ir/op_adapter.h:138-574]()), [mindspore/ccsrc/transform/graph_ir/op_adapter.cc:31-386]())

### TransformUtil

The `TransformUtil` class provides utility functions for data conversion, including:

1. Data type conversion between MindSpore and GE
2. Format conversion
3. Tensor conversion
4. Shape transformation

| MindSpore Type | GE Type |
|----------------|---------|
| kNumberTypeFloat16 | DT_FLOAT16 |
| kNumberTypeFloat32 | DT_FLOAT |
| kNumberTypeInt8 | DT_INT8 |
| kNumberTypeInt32 | DT_INT32 |
| kNumberTypeInt64 | DT_INT64 |
| kNumberTypeBool | DT_BOOL |

Sources: [mindspore/ccsrc/transform/graph_ir/transform_util.h:38-222]()), [mindspore/ccsrc/transform/graph_ir/transform_util.cc:91-220]())

### GraphRunner

The `GraphRunner` class manages the execution of transformed graphs on the target hardware:

1. Adding graphs to execution sessions
2. Running graphs synchronously or asynchronously
3. Memory allocation and management
4. Graph compilation

Sources: [mindspore/ccsrc/transform/graph_ir/graph_runner.h:63-151]()), [mindspore/ccsrc/transform/graph_ir/graph_runner.cc:44-136]())

## Transformation Process

### From AnfGraph to DfGraph

The transformation process begins with the `ConvertAllNode` method, which iterates through all nodes in the AnfGraph and converts them to their GE counterparts:

```mermaid
flowchart TD
    Start["ConvertAllNode()"] --> ProcessNodes["Process AnfGraph nodes"]
    ProcessNodes --> NodeType{"Node type?"}
    
    NodeType -->|"CNode"| ConvertCNode["ConvertCNode()"]
    NodeType -->|"Parameter"| ConvertParameter["ConvertParameter()"]
    NodeType -->|"ValueNode"| ConvertValueNode["ConvertValueNode()"]
    
    ConvertCNode --> FindAdapter["FindAdapter(node)"]
    ConvertParameter --> FindAdapter
    ConvertValueNode --> FindAdapter
    
    FindAdapter --> GenerateOp["op = adapter->generate(node)"]
    GenerateOp --> CacheOp["Cache operator"]
    CacheOp --> SetNodeInput["SetNodeInput(node)"]
    SetNodeInput --> UpdateOpDesc["UpdateOpDesc(node)"]
    UpdateOpDesc --> End["Return DfGraphConvertor"]
```

This process involves:

1. Determining the type of each node (CNode, Parameter, or ValueNode)
2. Finding the appropriate adapter for the node type
3. Generating a GE operator using the adapter
4. Caching the generated operator
5. Setting up inputs, outputs, and attributes

Sources: [mindspore/ccsrc/transform/graph_ir/convert.cc:182-276]())

### Graph Optimization

After node conversion, several optimizations are applied:

1. **Identity Optimization**: Removes redundant Identity operators
   ```cpp
   void IdentityOptimization();
   bool IsIdentityRedundant(const ::ge::GNode &node) const;
   void RemoveIdentity(::ge::GNode identity_node);
   ```

2. **NoOp Optimization**: Removes unnecessary NoOp operators
   ```cpp
   void NoOpOptimization();
   bool IsNoOpRedundant(const ::ge::GNode &node) const;
   void RemoveNoOp(::ge::GNode noop);
   ```

3. **Storage Format Optimization**: Adjusts data formats for optimal hardware performance

Sources: [mindspore/ccsrc/transform/graph_ir/convert.cc:316-334]()), [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc:63-79]())

## Device-Specific Adaptations

### Ascend Hardware Support

MindSpore provides specialized optimizations for Ascend AI processors:

1. **Format Adaptation**: Converting between different data formats (NCHW, NHWC, NC1HWC0, etc.)
2. **Operator Fusion**: Combining multiple operators for efficient execution
3. **Memory Layout Optimization**: Optimizing memory layouts for Ascend's architecture

```mermaid
graph TD
    subgraph "Ascend Graph Transformation"
        Format["Format Conversion"]
        Storage["Storage Format Optimization"]
        Fusion["Operator Fusion"]
        Layout["Memory Layout Optimization"]
    end
    
    ConvertGraph["DfGraphConvertor::BuildGraph()"] --> Format
    Format --> Storage
    Storage --> Fusion
    Fusion --> Layout
    Layout --> GeGraph["Optimized GE Graph"]
```

Sources: [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.cc:57-83]()), [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc:17-110]())

### Storage Format Conversion

The `StorageFormatConvertor` specializes in optimizing data storage formats for specific hardware, particularly Ascend:

```cpp
// Example of storage format conversion
void StorageFormatConvertor::SetupStorageFormat(const FuncGraphPtr &graph, const AnfNodePtr &node, 
                                               const std::shared_ptr<GeTensorDesc> &desc)
```

This includes:
- Converting between different tensor formats
- Optimizing data layouts
- Handling hardware-specific format requirements

Sources: [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.h:37-59]()), [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc:37-79]())

## Graph Execution

### Execution Workflow

Once a graph is transformed, it can be executed via the `GraphRunner`:

```mermaid
sequenceDiagram
    participant App as Application
    participant GR as GraphRunner
    participant DGM as DfGraphManager
    participant GE as GE Session
    
    App->>GR: RunGraph(options, inputs)
    GR->>DGM: GetGraphByName(name)
    DGM-->>GR: DfGraphWrapperPtr
    GR->>GE: RunGraph(id, inputs, outputs)
    GE-->>GR: Execution Result
    GR-->>App: Outputs
```

The execution process involves:
1. Retrieving the transformed graph
2. Preparing inputs and outputs
3. Executing the graph on the target hardware
4. Retrieving execution results

Sources: [mindspore/ccsrc/transform/graph_ir/graph_runner.cc:137-198]())

### Memory Management

Effective memory management is crucial for graph execution:

1. **Constant Memory**: For invariant data like model weights
   ```cpp
   void GeGraphExecutor::AllocConstMemory(const transform::RunOptions &options, 
                                         const KernelGraphPtr &graph, size_t memory_size)
   ```

2. **Feature Memory**: For intermediate results and feature maps
   ```cpp
   void GeGraphExecutor::AllocFeatureMemory(const transform::RunOptions &options, size_t memory_size)
   ```

3. **Parameter Memory**: For model parameters
   ```cpp
   void GeGraphExecutor::AllocParameterMemory(const KernelGraphPtr &kernel_graph, std::set<KernelGraphPtr> *memo)
   ```

Sources: [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.cc:562-713]())

## Integration with MindSpore

Graph Transformation integrates with other MindSpore components:

```mermaid
graph TB
    subgraph "Frontend"
        PythonAPI["Python API"]
        nn["nn.Cell"]
        Session["Session"]
    end
    
    subgraph "Graph Transformation"
        DfGraphConvertor["DfGraphConvertor"]
        OpAdapter["OpAdapter"]
        GraphRunner["GraphRunner"]
    end
    
    subgraph "Backend"
        GeDevice["GE Device"]
        AscendDevice["Ascend Device"]
    end
    
    PythonAPI -->|"Builds"| nn
    nn -->|"Compiled by"| Session
    Session -->|"Transforms with"| DfGraphConvertor
    DfGraphConvertor -->|"Uses"| OpAdapter
    DfGraphConvertor -->|"Produces"| GraphRunner
    GraphRunner -->|"Executes on"| GeDevice
    GeDevice -->|"Runs on"| AscendDevice
```

This integration ensures a seamless flow from model definition to hardware execution.

Sources: [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.cc:723-900]()), [mindspore/ccsrc/transform/graph_ir/df_graph_manager.cc:67-126]())

## Summary

MindSpore's Graph Transformation provides a robust mechanism for converting high-level neural network models into hardware-optimized execution graphs. The transformation process applies various optimizations and adaptations to ensure efficient execution on the target hardware, particularly Ascend AI processors.

Key components like `DfGraphConvertor`, `OpAdapter`, and `GraphRunner` work together to provide a seamless pipeline from model definition to hardware execution, enabling MindSpore to achieve high performance across different hardware platforms.

---

