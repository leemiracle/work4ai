<!-- source: DeepWiki mcp.deepwiki.com · repo mindspore-ai/mindspore · page 3 Neural Network Framework · fetched 2026-11-17 -->

# Neural Network Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/api_python/mindspore.common.initializer.rst](docs/api/api_python/mindspore.common.initializer.rst)
- [docs/api/api_python/mindspore.communication.rst](docs/api/api_python/mindspore.communication.rst)
- [docs/api/api_python/mindspore/mindspore.Parameter.rst](docs/api/api_python/mindspore/mindspore.Parameter.rst)
- [docs/api/api_python/mindspore/mindspore.async_ckpt_thread_status.rst](docs/api/api_python/mindspore/mindspore.async_ckpt_thread_status.rst)
- [docs/api/api_python/mindspore/mindspore.build_searched_strategy.rst](docs/api/api_python/mindspore/mindspore.build_searched_strategy.rst)
- [docs/api/api_python/mindspore/mindspore.export.rst](docs/api/api_python/mindspore/mindspore.export.rst)
- [docs/api/api_python/mindspore/mindspore.load.rst](docs/api/api_python/mindspore/mindspore.load.rst)
- [docs/api/api_python/mindspore/mindspore.load_checkpoint.rst](docs/api/api_python/mindspore/mindspore.load_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.load_distributed_checkpoint.rst](docs/api/api_python/mindspore/mindspore.load_distributed_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.load_param_into_net.rst](docs/api/api_python/mindspore/mindspore.load_param_into_net.rst)
- [docs/api/api_python/mindspore/mindspore.merge_sliced_parameter.rst](docs/api/api_python/mindspore/mindspore.merge_sliced_parameter.rst)
- [docs/api/api_python/mindspore/mindspore.obfuscate_model.rst](docs/api/api_python/mindspore/mindspore.obfuscate_model.rst)
- [docs/api/api_python/mindspore/mindspore.parse_print.rst](docs/api/api_python/mindspore/mindspore.parse_print.rst)
- [docs/api/api_python/mindspore/mindspore.save_checkpoint.rst](docs/api/api_python/mindspore/mindspore.save_checkpoint.rst)
- [docs/api/api_python/nn/mindspore.nn.Cell.rst](docs/api/api_python/nn/mindspore.nn.Cell.rst)
- [docs/api/api_python/nn/mindspore.nn.GetNextSingleOp.rst](docs/api/api_python/nn/mindspore.nn.GetNextSingleOp.rst)
- [docs/api/api_python/nn/mindspore.nn.GraphCell.rst](docs/api/api_python/nn/mindspore.nn.GraphCell.rst)
- [docs/api/api_python/nn/mindspore.nn.thor.rst](docs/api/api_python/nn/mindspore.nn.thor.rst)
- [docs/api/api_python/train/mindspore.train.BackupAndRestore.rst](docs/api/api_python/train/mindspore.train.BackupAndRestore.rst)
- [docs/api/api_python/train/mindspore.train.CheckpointConfig.rst](docs/api/api_python/train/mindspore.train.CheckpointConfig.rst)
- [docs/api/api_python/train/mindspore.train.ConvertModelUtils.rst](docs/api/api_python/train/mindspore.train.ConvertModelUtils.rst)
- [docs/api/api_python/train/mindspore.train.EarlyStopping.rst](docs/api/api_python/train/mindspore.train.EarlyStopping.rst)
- [docs/api/api_python/train/mindspore.train.LossMonitor.rst](docs/api/api_python/train/mindspore.train.LossMonitor.rst)
- [docs/api/api_python/train/mindspore.train.Model.rst](docs/api/api_python/train/mindspore.train.Model.rst)
- [docs/api/api_python/train/mindspore.train.ReduceLROnPlateau.rst](docs/api/api_python/train/mindspore.train.ReduceLROnPlateau.rst)
- [docs/api/api_python/train/mindspore.train.TimeMonitor.rst](docs/api/api_python/train/mindspore.train.TimeMonitor.rst)
- [docs/api/api_python_en/mindspore.communication.rst](docs/api/api_python_en/mindspore.communication.rst)
- [mindspore/ccsrc/include/common/utils/dynamic_obfuscation/dynamic_obfuscation.h](mindspore/ccsrc/include/common/utils/dynamic_obfuscation/dynamic_obfuscation.h)
- [mindspore/ccsrc/include/common/utils/dynamic_obfuscation/registry_opaque_predicate.h](mindspore/ccsrc/include/common/utils/dynamic_obfuscation/registry_opaque_predicate.h)
- [mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.cc](mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.cc)
- [mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.h](mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.h)
- [mindspore/ccsrc/pybind_api/ir/param_info_py.cc](mindspore/ccsrc/pybind_api/ir/param_info_py.cc)
- [mindspore/ccsrc/utils/dynamic_obfuscation/OWNERS](mindspore/ccsrc/utils/dynamic_obfuscation/OWNERS)
- [mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc](mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc)
- [mindspore/ccsrc/utils/dynamic_obfuscation/registry_opaque_predicate.cc](mindspore/ccsrc/utils/dynamic_obfuscation/registry_opaque_predicate.cc)
- [mindspore/core/ir/param_info.h](mindspore/core/ir/param_info.h)
- [mindspore/python/mindspore/common/api.py](mindspore/python/mindspore/common/api.py)
- [mindspore/python/mindspore/common/initializer.py](mindspore/python/mindspore/common/initializer.py)
- [mindspore/python/mindspore/common/parameter.py](mindspore/python/mindspore/common/parameter.py)
- [mindspore/python/mindspore/communication/__init__.py](mindspore/python/mindspore/communication/__init__.py)
- [mindspore/python/mindspore/communication/_comm_helper.py](mindspore/python/mindspore/communication/_comm_helper.py)
- [mindspore/python/mindspore/communication/management.py](mindspore/python/mindspore/communication/management.py)
- [mindspore/python/mindspore/nn/cell.py](mindspore/python/mindspore/nn/cell.py)
- [mindspore/python/mindspore/nn/optim/thor.py](mindspore/python/mindspore/nn/optim/thor.py)
- [mindspore/python/mindspore/ops/_register_for_op.py](mindspore/python/mindspore/ops/_register_for_op.py)
- [mindspore/python/mindspore/ops/operations/_opaque_predicate_registry.py](mindspore/python/mindspore/ops/operations/_opaque_predicate_registry.py)
- [mindspore/python/mindspore/train/callback/_checkpoint.py](mindspore/python/mindspore/train/callback/_checkpoint.py)
- [mindspore/python/mindspore/train/dataset_helper.py](mindspore/python/mindspore/train/dataset_helper.py)
- [mindspore/python/mindspore/train/model.py](mindspore/python/mindspore/train/model.py)
- [mindspore/python/mindspore/train/serialization.py](mindspore/python/mindspore/train/serialization.py)
- [mindspore/python/mindspore/train/train_thor/convert_utils.py](mindspore/python/mindspore/train/train_thor/convert_utils.py)
- [tests/st/export_and_load/test_ckpt.py](tests/st/export_and_load/test_ckpt.py)
- [tests/ut/python/mindir/ori_net.mindir](tests/ut/python/mindir/ori_net.mindir)
- [tests/ut/python/mindir/test_dynamic_obfuscation.py](tests/ut/python/mindir/test_dynamic_obfuscation.py)

</details>



The Neural Network Framework in MindSpore provides the foundation for building, training, and deploying neural networks. This document explains the core components of this framework, focusing on the `Cell` class architecture, parameter management, and how networks are built and executed in MindSpore.

For information about execution modes (Graph Mode vs PyNative Mode), see [Execution Framework](#4).

## Architecture Overview

The Neural Network Framework centers around the `Cell` class, which serves as the basic building block for constructing neural networks. Models and network layers inherit from this base class, creating a hierarchical structure of cells and parameters that make up deep learning models.

```mermaid
graph TD
    subgraph "MindSpore Neural Network Framework"
        Cell["nn.Cell (Base Class)"]
        Parameter["Parameter"]
        Tensor["Tensor"]
        
        subgraph "Common Cells"
            LayerNorm["nn.LayerNorm"]
            Conv2d["nn.Conv2d"]
            Dense["nn.Dense"]
            ReLU["nn.ReLU"]
            CustomCell["Custom Cells"]
        end
        
        subgraph "Training Components"
            Model["train.Model"]
            Optimizer["nn.Optimizer"]
            LossFunction["nn.LossFunction"]
            WithLossCell["nn.WithLossCell"]
            TrainOneStepCell["nn.TrainOneStepCell"]
        end
        
        Cell --> Parameter
        Cell --> Tensor
        
        LayerNorm --> Cell
        Conv2d --> Cell
        Dense --> Cell
        ReLU --> Cell
        CustomCell --> Cell
        
        Model --> Cell
        WithLossCell --> Cell
        TrainOneStepCell --> Cell
        
        Parameter --> Tensor
        
        Model --> Parameter
        Model --> LossFunction
        Model --> Optimizer
    end
```

Sources:
- [mindspore/python/mindspore/nn/cell.py:49-109](). The `Cell` class definition.
- [mindspore/python/mindspore/common/parameter.py:122-187](). The `Parameter` class definition.
- [mindspore/python/mindspore/train/model.py:258-347](). The `Model` class definition.

## The Cell Class

The `Cell` class is the foundation of neural networks in MindSpore. It manages a cell's parameters, child cells, and defines its computation behavior. All neural network layers and models inherit from `Cell`.

```mermaid
classDiagram
    class Cell {
        -OrderedDict _cells
        -OrderedDict _params
        -bool training
        -bool requires_grad
        +__init__(auto_prefix, flags)
        +construct(*args, **kwargs)
        +__call__(*args, **kwargs)
        +set_train(mode)
        +trainable_params()
        +get_parameters()
        +update_cell_prefix()
        +compile_and_run(*args, **kwargs)
    }
    
    class Parameter {
        -name
        -requires_grad
        -layerwise_parallel
        -init_data()
        -set_data()
    }
    
    class CustomCell {
        -Layer1 layer1
        -Layer2 layer2
        +construct(x)
    }
    
    Cell *-- Parameter : contains
    Cell *-- Cell : contains child cells
    CustomCell --|> Cell : inherits
```

### Key Properties of Cell

1. **Child Cells Management**: Cells can contain other cells as attributes, forming a hierarchical structure.
2. **Parameter Management**: Cells automatically track parameters assigned to them.
3. **Computation Definition**: The `construct` method defines the forward computation.
4. **Execution Control**: Supports both Graph Mode (static) and PyNative Mode (dynamic) execution.
5. **Training State**: Controls whether the cell is in training or inference mode.

Sources:
- [mindspore/python/mindspore/nn/cell.py:114-168](). Cell class initialization.
- [mindspore/python/mindspore/nn/cell.py:683-723](). The `__call__` method showing execution mode handling.
- [mindspore/python/mindspore/nn/cell.py:517-523](). The `set_train` method for toggling training mode.

### Cell Lifecycle

When a `Cell` is created and used, it goes through the following lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant Cell as Cell Class
    participant Compiler as Graph Compiler
    participant Runtime as Runtime System
    
    User->>Cell: Create nn.Cell subclass
    User->>Cell: Define construct method
    User->>Cell: Add parameters/child cells
    
    User->>Cell: __call__(inputs)
    
    alt Graph Mode
        Cell->>Compiler: compile(inputs)
        Compiler->>Runtime: Generate execution graph
        Runtime->>Cell: Execute and return result
    else PyNative Mode
        Cell->>Cell: run_construct(inputs)
        Cell->>Runtime: Execute ops dynamically
        Runtime->>Cell: Return computation result
    end
    
    User->>Cell: set_train(True/False)
    User->>Cell: save/load parameters
```

Sources:
- [mindspore/python/mindspore/nn/cell.py:685-723](). The `__call__` method that initiates execution.
- [mindspore/python/mindspore/nn/cell.py:478-493](). The `_run_construct` method for executing the network.
- [mindspore/docs/api/api_python/nn/mindspore.nn.Cell.rst:517-532](). Documentation for `set_train` method.

## Parameter Management

Parameters are special tensors that represent trainable weights in a neural network. They are automatically registered to cells when assigned as attributes.

```mermaid
graph TD
    subgraph "Parameter Management"
        Cell["nn.Cell"]
        Params["_params OrderedDict"]
        ChildCells["_cells OrderedDict"]
        ParamTuple["ParameterTuple"]
        
        subgraph "Parameter Lifecycle"
            Create["Create Parameter"]
            Register["Register to Cell"]
            Access["Access during forward pass"]
            Update["Update during backprop"]
            Save["Save to checkpoint"]
            Load["Load from checkpoint"]
        end
        
        Cell --> Params
        Cell --> ChildCells
        Params --> ParamTuple
        
        Create --> Register
        Register --> Access
        Access --> Update
        Update --> Save
        Save --> Load
        Load --> Access
    end
```

### Key Aspects of Parameter Management

1. **Auto Registration**: When a `Parameter` is assigned to a cell attribute, it's automatically added to the cell's parameter list.
2. **Naming**: Parameters have unique names for identification in saved models.
3. **Initialization**: Parameters can be initialized with values or initializers.
4. **Gradient Tracking**: Controls whether parameters are updated during training.
5. **Data Access**: Parameters provide access to their data for forward computation.

Sources:
- [mindspore/python/mindspore/common/parameter.py:246-267](). Parameter `__init__` method.
- [mindspore/python/mindspore/nn/cell.py:764-767](). Parameter registration in Cell's `__setattr__`.
- [mindspore/python/mindspore/common/parameter.py:300-308](). Parameter initialization handling.

## Building Neural Networks

Custom neural networks are created by extending the `Cell` class and implementing the `construct` method. Components of a network are defined in the `__init__` method and connected in the `construct` method.

### Example Structure of a Custom Network

```mermaid
graph TD
    subgraph "Custom Network Implementation"
        MyNet["class MyNet(nn.Cell)"]
        Init["__init__\n- Define layers\n- Initialize parameters"]
        Construct["construct\n- Define forward pass\n- Connect layers"]
        
        Layers["Layers\n- nn.Conv2d\n- nn.BatchNorm2d\n- nn.Dense\n- etc."]
        Params["Parameters\n- weights\n- biases"]
        Activations["Activations\n- nn.ReLU\n- nn.Sigmoid\n- etc."]
        
        MyNet --> Init
        MyNet --> Construct
        
        Init --> Layers
        Init --> Params
        Init --> Activations
        
        Construct --> Layers
        Construct --> Params
        Construct --> Activations
    end
```

### Key Patterns in Network Building

1. **Layer Definition**: Layers are defined as class attributes in `__init__`.
2. **Forward Propagation**: The computation flow is defined in the `construct` method.
3. **Parameter Sharing**: Parameters can be shared across layers by reusing the same parameter instance.
4. **Custom Operations**: Operations from the `ops` module can be used for custom computation.
5. **Composite Cells**: Complex networks can be composed of multiple cell modules.

Sources:
- [mindspore/python/mindspore/nn/cell.py:83-96](). Example of a custom cell definition.
- [mindspore/docs/api/api_python/nn/mindspore.nn.Cell.rst:132-144](). Documentation for the `construct` method.

## Training and Inference

The `Model` class provides a high-level API for training and inference using neural networks. It wraps the network, loss function, and optimizer to streamline the training process.

```mermaid
graph TD
    subgraph "Training and Inference"
        Network["nn.Cell Network"]
        Loss["Loss Function"]
        Optim["Optimizer"]
        
        Model["train.Model"]
        
        Dataset["Dataset"]
        
        Train["model.train(epochs, dataset)"]
        Eval["model.eval(dataset)"]
        Predict["model.predict(inputs)"]
        
        Network --> Model
        Loss --> Model
        Optim --> Model
        
        Dataset --> Train
        Dataset --> Eval
        
        Model --> Train
        Model --> Eval
        Model --> Predict
    end
```

### Training Components

1. **Network**: The neural network model (`nn.Cell`).
2. **Loss Function**: Defines the optimization objective.
3. **Optimizer**: Updates model parameters based on gradients.
4. **Dataset**: Provides data for training and evaluation.
5. **Callbacks**: Monitor and control the training process.

Sources:
- [mindspore/python/mindspore/train/model.py:346-378](). The `Model` class initialization.
- [mindspore/python/mindspore/train/model.py:1078-1254](). The `train` method implementation.
- [mindspore/docs/api/api_python/train/mindspore.train.Model.rst:1-14](). Model class documentation.

## Integration with Other Systems

The Neural Network Framework integrates with other MindSpore systems to provide a complete deep learning platform.

```mermaid
flowchart TD
    subgraph "Neural Network Framework Integration"
        NNF["Neural Network Framework"]
        
        subgraph "Core Components"
            Cell["nn.Cell"]
            Parameter["Parameter"]
            Model["train.Model"]
        end
        
        subgraph "Connected Systems"
            Tensor["Tensor System"]
            Execution["Execution Framework"]
            Dataset["Dataset System"]
            Checkpoint["Checkpoint System"]
            Parallel["Parallel Execution"]
            Context["Context System"]
        end
        
        NNF --- Cell
        NNF --- Parameter
        NNF --- Model
        
        Cell --- Tensor
        Cell --- Execution
        Cell --- Context
        
        Model --- Dataset
        Model --- Checkpoint
        Model --- Parallel
        
        Parameter --- Tensor
        Parameter --- Checkpoint
    end
```

### Key Integration Points

1. **Tensor System**: Networks operate on tensors as inputs and outputs.
2. **Execution Framework**: Determines how networks are compiled and executed.
3. **Dataset System**: Provides data for training and evaluation.
4. **Checkpoint System**: Saves and loads model parameters.
5. **Parallel Execution**: Enables distributed training of neural networks.
6. **Context System**: Configures execution environment (device, mode, etc.).

Sources:
- [mindspore/python/mindspore/train/dataset_helper.py:213-261](). Integration with the dataset system.
- [mindspore/python/mindspore/train/serialization.py:436-496](). Checkpoint saving functionality.
- [mindspore/python/mindspore/communication/management.py:108-206](). Distributed communication initialization.

## Serialization and Checkpoints

The Neural Network Framework provides mechanisms for saving and loading model parameters, allowing trained models to be persisted and reused.

```mermaid
graph TD
    subgraph "Model Serialization"
        Net["nn.Cell Network"]
        Params["Parameters"]
        
        Save["save_checkpoint()"]
        Load["load_checkpoint()"]
        Export["export()"]
        
        CheckpointFile["Checkpoint File (.ckpt)"]
        MindIRFile["MindIR File (.mindir)"]
        ONNXFile["ONNX File (.onnx)"]
        
        Net --> Params
        Params --> Save
        Save --> CheckpointFile
        
        CheckpointFile --> Load
        Load --> Params
        
        Net --> Export
        Export --> MindIRFile
        Export --> ONNXFile
    end
```

### Serialization Features

1. **Checkpoints**: Save and load model parameters for resuming training.
2. **Model Export**: Convert models to portable formats (MINDIR, ONNX).
3. **Encryption**: Secure model parameters with encryption.
4. **Selective Loading**: Load specific parameters from checkpoints.
5. **Callback Integration**: Automatically save checkpoints during training.

Sources:
- [mindspore/python/mindspore/train/serialization.py:436-496](). The `save_checkpoint` function.
- [mindspore/docs/api/api_python/mindspore/mindspore.save_checkpoint.rst:1-14](). Save checkpoint documentation.
- [mindspore/python/mindspore/train/callback/_checkpoint.py:101-171](). Checkpoint configuration options.

## Advanced Features

The Neural Network Framework includes several advanced features for specialized network architectures and training scenarios.

### Mixed Precision Training

Supports automatic mixed precision training to improve performance while maintaining accuracy.

### Distributed Training

Enables training across multiple devices or machines through data and model parallelism.

### Model Security

Provides model obfuscation to protect intellectual property in deployed models.

### Graph Optimization

Applies automatic optimizations to improve execution efficiency in graph mode.

Sources:
- [mindspore/python/mindspore/train/model.py:403-409](). Mixed precision configuration.
- [mindspore/python/mindspore/nn/cell.py:574-642](). Sharding support for distributed training.
- [mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc:36-98](). Model obfuscation implementation.

## Conclusion

MindSpore's Neural Network Framework provides a comprehensive foundation for building, training, and deploying deep learning models. The `Cell` class serves as the core building block, enabling hierarchical composition of networks and automatic parameter management. The framework supports flexible execution modes, distributed training, and integration with various systems to create a complete deep learning platform.

---

