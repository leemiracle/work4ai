<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 9 Developer Tools · fetched 2026-11-17 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/include/megdnn/oprs/cv.h](dnn/include/megdnn/oprs/cv.h)
- [imperative/python/megengine/core/tensor/dtype.py](imperative/python/megengine/core/tensor/dtype.py)
- [imperative/python/megengine/module/__init__.py](imperative/python/megengine/module/__init__.py)
- [imperative/python/megengine/module/vision.py](imperative/python/megengine/module/vision.py)
- [imperative/python/megengine/tools/network_visualize.py](imperative/python/megengine/tools/network_visualize.py)
- [imperative/python/megengine/utils/module_stats.py](imperative/python/megengine/utils/module_stats.py)
- [imperative/python/megengine/utils/module_utils.py](imperative/python/megengine/utils/module_utils.py)
- [imperative/python/megengine/utils/network.py](imperative/python/megengine/utils/network.py)
- [imperative/python/megengine/utils/network_node.py](imperative/python/megengine/utils/network_node.py)
- [imperative/python/test/unit/optimizer/test_lamb.py](imperative/python/test/unit/optimizer/test_lamb.py)
- [imperative/python/test/unit/utils/test_module_stats.py](imperative/python/test/unit/utils/test_module_stats.py)
- [imperative/python/test/unit/utils/test_network.py](imperative/python/test/unit/utils/test_network.py)
- [imperative/src/impl/ops/specializations.cpp](imperative/src/impl/ops/specializations.cpp)
- [imperative/src/impl/ops/vision.cpp](imperative/src/impl/ops/vision.cpp)
- [imperative/tablegen/generated/enum_macro.h](imperative/tablegen/generated/enum_macro.h)
- [imperative/tablegen/generated/hash.txt](imperative/tablegen/generated/hash.txt)
- [imperative/tablegen/generated/opdef.cpp.inl](imperative/tablegen/generated/opdef.cpp.inl)
- [imperative/tablegen/generated/opdef.cpy.inl](imperative/tablegen/generated/opdef.cpy.inl)
- [imperative/tablegen/generated/opdef.h.inl](imperative/tablegen/generated/opdef.h.inl)
- [imperative/tablegen/generated/opdef.py.inl](imperative/tablegen/generated/opdef.py.inl)
- [scripts/whl/android/utils.sh](scripts/whl/android/utils.sh)
- [src/core/include/megbrain/ir/ops.td](src/core/include/megbrain/ir/ops.td)
- [src/custom/impl/platform/custom_cuda.cpp](src/custom/impl/platform/custom_cuda.cpp)
- [src/custom/include/megbrain/custom/platform/custom_cuda.h](src/custom/include/megbrain/custom/platform/custom_cuda.h)
- [src/opr/impl/customop/cropandpad/opr_impl.cpp](src/opr/impl/customop/cropandpad/opr_impl.cpp)
- [src/opr/impl/customop/cropandpad/opr_impl.h](src/opr/impl/customop/cropandpad/opr_impl.h)

</details>



This document covers the developer tools provided by MegEngine for analyzing, visualizing, and manipulating neural network models. These tools are primarily aimed at developers working with MegEngine models to understand model complexity, memory usage, computational cost, and internal structure.

For information about operator definitions, see [Operator Definition System](#9.1). For network analysis tools, see [Network Analysis and Visualization](#9.2).

## Overview of Developer Tools

MegEngine provides several developer tools to help with model development, debugging, and optimization:

1. **Module Statistics** - Tools for analyzing model parameters, computational complexity (FLOPs), and memory usage
2. **Network Visualization** - Tools for visualizing model architecture and exporting to TensorBoard
3. **Network Management** - Utilities for loading, manipulating, and saving model graphs
4. **Vision Module Utilities** - Specialized tools for computer vision models

```mermaid
graph TD
    subgraph "Developer Tools"
        ModStats["Module Statistics\nimperative/python/megengine/utils/module_stats.py"]
        NetVis["Network Visualization\nimperative/python/megengine/tools/network_visualize.py"]
        NetMgmt["Network Management\nimperative/python/megengine/utils/network.py"]
        ModuleUtils["Module Utilities\nimperative/python/megengine/utils/module_utils.py"]
    end
    
    subgraph "Core Components"
        TensorSystem["Tensor System"]
        ModuleSystem["Module System\nimperative/python/megengine/module"]
        ImperativeRT["Imperative Runtime"]
    end
    
    ModStats --> ModuleSystem
    ModStats --> TensorSystem
    NetVis --> NetMgmt
    NetMgmt --> ImperativeRT
    ModuleUtils --> ModuleSystem
```

Sources:
- [imperative/python/megengine/utils/module_stats.py]()
- [imperative/python/megengine/tools/network_visualize.py]()
- [imperative/python/megengine/utils/network.py]()
- [imperative/python/megengine/utils/module_utils.py]()
- [imperative/python/megengine/module/__init__.py]()

## Module Statistics

The module statistics tools enable developers to analyze and profile neural network models, including:
- Parameter counting and memory usage
- Computational complexity (FLOPs)
- Activation memory requirements
- Receptive field analysis

### Main Interface

The primary entry point for statistics gathering is the `module_stats()` function:

```python
def module_stats(
    model: M.Module,
    inputs: Iterable[np.ndarray] = None,
    input_shapes: list = None,
    cal_params: bool = True,
    cal_flops: bool = True,
    cal_activations: bool = True,
    logging_to_stdout: bool = True,
    bar_length_max: int = 20,
)
```

### Architecture

```mermaid
flowchart TD
    subgraph "Module Stats Main Function"
        moduleStats["module_stats()"]
    end
    
    subgraph "Core Statistics Functions"
        getOpStats["get_op_stats()\nCalculate operation statistics"]
        getParamStats["get_param_stats()\nCalculate parameter statistics"]
        getActivationStats["get_activation_stats()\nCalculate activation memory"]
    end
    
    subgraph "Summary Functions"
        sumOpStats["sum_op_stats()"]
        sumParamStats["sum_param_stats()"]
        sumActivationStats["sum_activations_stats()"]
    end
    
    subgraph "Reporting Functions"
        printOpStats["print_op_stats()"]
        printParamStats["print_param_stats()"] 
        printActivationStats["print_activations_stats()"]
        printSummary["print_summary()"]
    end
    
    subgraph "Registration System"
        registerFlops["register_flops()"]
        registerReceptiveField["register_receptive_field()"]
        hookModules["hook_modules"]
    end
    
    moduleStats --> getOpStats
    moduleStats --> getParamStats
    moduleStats --> getActivationStats
    
    getOpStats --> sumOpStats
    getParamStats --> sumParamStats
    getActivationStats --> sumActivationStats
    
    sumOpStats --> printOpStats
    sumParamStats --> printParamStats
    sumActivationStats --> printActivationStats
    
    sumOpStats --> printSummary
    sumParamStats --> printSummary
    sumActivationStats --> printSummary
    
    registerFlops --> getOpStats
    registerReceptiveField --> getOpStats
    hookModules --> moduleStats
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:424-633]()

### Registration System

MegEngine provides a registration system to calculate FLOPs and receptive fields for custom module types:

```python
# Register FLOPs calculation for custom modules
@register_flops(MyCustomModule)
def flops_my_module(module, inputs, outputs):
    # Calculate and return FLOPs
    return flops_count

# Register receptive field calculation for custom modules
@register_receptive_field(MyCustomModule)
def receptive_field_my_module(module, inputs, outputs):
    # Calculate and return receptive field and stride
    return (rf_h, rf_w), (stride_h, stride_w)
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:69-86]()
- [imperative/python/megengine/utils/network_node.py:364-421]()

### Example Output

The module statistics tools generate tables with detailed information about each layer's parameters, computational cost, and memory usage:

```
flops stats: 
name          class_name    input_shapes                  output_shapes                flops       flops_cum   percentage  bar
conv1         Conv2d        [(1, 3, 224, 224)]            [(1, 64, 112, 112)]         118.01 MOPs 118.01 MOPs 1.41%      #
bn1           BatchNorm2d   [(1, 64, 112, 112)]           [(1, 64, 112, 112)]         5.12 MOPs   123.13 MOPs 0.06%      
...
total                                                      8.37 G                      8.37 GOPs                           

param stats:
name          dtype         shape                mean         std          param_dim   nbits size        size_cum    percentage  size_bar
conv1.weight  float32       (64, 3, 7, 7)        -0.000145    0.0351       9408        32    37.63 KiB   37.63 KiB   0.15%      
bn1.weight    float32       (64,)                0.999        0.00316      64          32    256 B       37.89 KiB   0.00%      
...
total                                                                      25.56 M             102.24 MiB

summary 
item                         value
#params                      60
total_param_dims             25.56 M
total_param_size             102.24 MiB
total_flops                  8.37 GOPs
total_act_dims               16.81 M
total_act_size               67.23 MiB
flops/param_size             85.806
```

Sources:
- [imperative/python/megengine/utils/module_stats.py:175-421]()

## Network Visualization and Analysis

MegEngine provides tools for visualizing and analyzing network structures, including TensorBoard integration.

### Network Visualization

The `visualize()` function is the main entry point for network visualization:

```python
def visualize(
    model_path: str,
    log_path: str,
    input: np.ndarray = None,
    inp_dict: dict = None,
    cal_params: bool = True,
    cal_flops: bool = True,
    cal_activations: bool = True,
    logging_to_stdout: bool = True,
    bar_length_max: int = 20,
)
```

This function:
1. Loads a serialized MegEngine model
2. Analyzes its structure
3. Calculates statistics such as FLOPs and parameter count
4. Generates visualization data for TensorBoard

```mermaid
flowchart TD
    subgraph "Network Visualization Process"
        visualize["visualize()"]
        loadNetwork["Network.load()"]
        resetBatchSize["reset_batch_size()"]
        graphCompile["_compile()"]
        
        calculateStats["Calculate Statistics"]
        getFlops["get_op_stats()"]
        getParams["get_param_stats()"]
        getActivation["get_activation_stats()"]
        
        generateTensorboard["Generate TensorBoard"]
        graphDef["GraphDef"]
        runMetadata["RunMetadata"]
        
        printStats["Print Statistics"]
    end
    
    visualize --> loadNetwork
    loadNetwork --> resetBatchSize
    resetBatchSize --> graphCompile
    
    graphCompile --> calculateStats
    calculateStats --> getFlops
    calculateStats --> getParams
    calculateStats --> getActivation
    
    calculateStats --> generateTensorboard
    generateTensorboard --> graphDef
    generateTensorboard --> runMetadata
    
    calculateStats --> printStats
```

Sources:
- [imperative/python/megengine/tools/network_visualize.py:32-276]()

### Network Management

The `Network` class provides tools for loading, manipulating, and saving network graphs:

```python
# Load a model
graph = Network.load(model_path)

# Replace variables in the graph
graph.replace_vars({old_var: new_var})

# Replace operators in the graph
graph.replace_oprs({old_opr: new_opr})

# Save the modified model
graph.dump(output_file)
```

Key features:
- Loading and saving models
- Adding and removing outputs
- Replacing variables and operators
- Optimizing for inference

```mermaid
flowchart TD
    subgraph "Network Class Core Components"
        Network["Network Class"]
        
        subgraph "Loading & Saving"
            load["load()"]
            dump["dump()"]
        end
        
        subgraph "Graph Manipulation"
            replaceVars["replace_vars()"]
            replaceOprs["replace_oprs()"]
            addOutput["add_output()"]
            removeOutput["remove_output()"]
        end
        
        subgraph "Network Data"
            inputVars["input_vars"]
            outputVars["output_vars"]
            allOprs["all_oprs"]
            allVars["all_vars"]
        end
        
        subgraph "Query & Filter"
            oprFilter["opr_filter"]
            varFilter["var_filter"]
            paramsFilter["params_filter"]
        end
    end
    
    Network --> load
    Network --> dump
    
    Network --> replaceVars
    Network --> replaceOprs
    Network --> addOutput
    Network --> removeOutput
    
    Network --> inputVars
    Network --> outputVars
    Network --> allOprs
    Network --> allVars
    
    Network --> oprFilter
    Network --> varFilter
    Network --> paramsFilter
```

Sources:
- [imperative/python/megengine/utils/network.py:29-542]()

## Network Node System

MegEngine's network analysis is built on a system of `VarNode` and `OpNode` classes that represent variables and operators in a computation graph.

### VarNode

`VarNode` represents a variable in the computation graph. It inherits from `Tensor` and adds functionality for network analysis:

```python
class VarNode(NetworkNode, Tensor):
    # Properties
    @property
    def users(self): ...  # List of operators using this variable
    
    @property
    def owner(self): ...  # Operator that produced this variable
    
    @property
    def shape(self): ...  # Shape with symbolic or inferred dimensions
```

### OpNode

`OpNode` represents an operator in the computation graph:

```python
class OpNode(NetworkNode):
    # Fields
    inputs = []  # Input variables
    outputs = []  # Output variables
    params = {}  # Operator parameters
    
    # Methods
    def compile(self): ...  # Compile the operator
    def add_inp_var(self, x): ...  # Add input variable
    def add_out_var(self, x): ...  # Add output variable
```

Specialized OpNode classes include:
- `Elemwise` - Element-wise operations
- `TypeCvt` - Type conversion
- `MatrixMul` - Matrix multiplication
- `ConvolutionForward` - Convolution operations

```mermaid
classDiagram
    class NetworkNode {
        <<abstract>>
    }
    
    class VarNode {
        -_users
        -_owner
        -_name
        -_id
        +var()
        +owner()
        +users()
        +shape()
    }
    
    class OpNode {
        +inputs
        +outputs
        +params
        +compile()
        +add_inp_var()
        +add_out_var()
    }
    
    class ConstOpBase {
        +set_value()
        +numpy()
        +device
    }
    
    class ImmutableTensor {
    }
    
    class Host2DeviceCopy {
    }
    
    class ReadOnlyOpNode {
    }
    
    class SpecializedOpNodes {
        Elemwise
        TypeCvt
        MatrixMul
        ConvolutionForward
        ...
    }
    
    NetworkNode <|-- VarNode
    NetworkNode <|-- OpNode
    OpNode <|-- ConstOpBase
    OpNode <|-- Host2DeviceCopy
    OpNode <|-- ReadOnlyOpNode
    OpNode <|-- SpecializedOpNodes
    ConstOpBase <|-- ImmutableTensor
```

Sources:
- [imperative/python/megengine/utils/network_node.py:22-678]()

## Vision Module Utilities

MegEngine provides specialized modules for computer vision tasks, with utilities for:

- Image augmentation and transformation
- Noise addition
- Spatial transformations
- Blur and sharpening effects

Key modules include:
- `AdditiveGaussianNoise` - Add Gaussian noise to images
- `LinearContrast` - Adjust image contrast
- `Rotate` - Rotate images
- `GaussianBlur` - Apply Gaussian blur to images
- `Emboss` - Add emboss effect to images

```mermaid
flowchart TD
    subgraph "Vision Module Base Classes"
        Module["Module\n(Base class)"]
        AdditiveElemwise["AdditiveElemwise\nBase class for noise modules"]
        ActiveBlur["ActiveBlur\nBase class for blur effects"]
    end
    
    subgraph "Noise Addition"
        AdditiveGaussianNoise["AdditiveGaussianNoise"]
        AdditivePoissionNoise["AdditivePoissonNoise"]
        AdditiveLaplaceNoise["AdditiveLaplaceNoise"]
    end
    
    subgraph "Image Effects"
        LinearContrast["LinearContrast"]
        Emboss["Emboss"]
        Sharpen["Sharpen"]
    end
    
    subgraph "Spatial Transformations"
        Resize["Resize"]
        Rotate["Rotate"]
        Flip["Flip"]
    end
    
    Module --> AdditiveElemwise
    Module --> ActiveBlur
    Module --> LinearContrast
    
    AdditiveElemwise --> AdditiveGaussianNoise
    AdditiveElemwise --> AdditivePoissionNoise
    AdditiveElemwise --> AdditiveLaplaceNoise
    
    ActiveBlur --> Emboss
    ActiveBlur --> Sharpen
```

Sources:
- [imperative/python/megengine/module/vision.py:33-443]()

## Conclusion

MegEngine's developer tools provide a comprehensive suite of utilities for analyzing, visualizing, and manipulating neural network models. These tools can help developers understand model complexity, optimize performance, and debug issues in their models.

The core components include:
- Module statistics for analyzing model complexity
- Network visualization and TensorBoard integration
- Network manipulation utilities for modifying model graphs
- Vision module utilities for computer vision tasks

Together, these tools form a powerful development environment for MegEngine users.

Sources:
- [imperative/python/megengine/utils/module_stats.py]()
- [imperative/python/megengine/tools/network_visualize.py]()
- [imperative/python/megengine/utils/network.py]()
- [imperative/python/megengine/utils/network_node.py]()
- [imperative/python/megengine/module/vision.py]()

---

