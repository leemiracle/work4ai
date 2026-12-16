<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/CNTK · page 3 Programming Interfaces · fetched 2026-11-19 -->

# Programming Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CNTK.Common.props](CNTK.Common.props)
- [Examples/1stSteps/LogisticRegression_FunctionalAPI.py](Examples/1stSteps/LogisticRegression_FunctionalAPI.py)
- [Examples/1stSteps/LogisticRegression_GraphAPI.py](Examples/1stSteps/LogisticRegression_GraphAPI.py)
- [Examples/1stSteps/MNIST_Complex_Training.py](Examples/1stSteps/MNIST_Complex_Training.py)
- [Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/CSTrainingCPUOnlyExamples.csproj](Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/CSTrainingCPUOnlyExamples.csproj)
- [Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/packages.config](Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/packages.config)
- [Examples/TrainingCSharp/CSTrainingGPUExamples/CSTrainingGPUExamples.csproj](Examples/TrainingCSharp/CSTrainingGPUExamples/CSTrainingGPUExamples.csproj)
- [Examples/TrainingCSharp/CSTrainingGPUExamples/packages.config](Examples/TrainingCSharp/CSTrainingGPUExamples/packages.config)
- [Source/ActionsLib/NDLNetworkBuilder.cpp](Source/ActionsLib/NDLNetworkBuilder.cpp)
- [Source/ActionsLib/NetworkDescriptionLanguage.cpp](Source/ActionsLib/NetworkDescriptionLanguage.cpp)
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs](Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs)
- [Source/CNTK/ModelEditLanguage.cpp](Source/CNTK/ModelEditLanguage.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.cpp](Source/CNTKv2LibraryDll/MinibatchSource.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.h](Source/CNTKv2LibraryDll/MinibatchSource.h)
- [Source/CNTKv2LibraryDll/Trainer.cpp](Source/CNTKv2LibraryDll/Trainer.cpp)
- [Source/CNTKv2LibraryDll/TrainingSession.cpp](Source/CNTKv2LibraryDll/TrainingSession.cpp)
- [Source/Common/Include/Sequences.h](Source/Common/Include/Sequences.h)
- [Source/ComputationNetworkLib/ComputationNetwork.cpp](Source/ComputationNetworkLib/ComputationNetwork.cpp)
- [Source/ComputationNetworkLib/ComputationNetwork.h](Source/ComputationNetworkLib/ComputationNetwork.h)
- [Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp](Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp](Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.h](Source/ComputationNetworkLib/ComputationNetworkBuilder.h)
- [Source/ComputationNetworkLib/ComputationNetworkEditing.cpp](Source/ComputationNetworkLib/ComputationNetworkEditing.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp](Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp)
- [Source/ComputationNetworkLib/ComputationNode.cpp](Source/ComputationNetworkLib/ComputationNode.cpp)
- [Source/ComputationNetworkLib/ComputationNode.h](Source/ComputationNetworkLib/ComputationNode.h)
- [Source/ComputationNetworkLib/InputAndParamNodes.cpp](Source/ComputationNetworkLib/InputAndParamNodes.cpp)
- [Source/ComputationNetworkLib/InputAndParamNodes.h](Source/ComputationNetworkLib/InputAndParamNodes.h)
- [Source/ComputationNetworkLib/LinearAlgebraNodes.h](Source/ComputationNetworkLib/LinearAlgebraNodes.h)
- [Source/ComputationNetworkLib/NonlinearityNodes.h](Source/ComputationNetworkLib/NonlinearityNodes.h)
- [Source/ComputationNetworkLib/RecurrentNodes.cpp](Source/ComputationNetworkLib/RecurrentNodes.cpp)
- [Source/ComputationNetworkLib/RecurrentNodes.h](Source/ComputationNetworkLib/RecurrentNodes.h)
- [Source/ComputationNetworkLib/ReshapingNodes.cpp](Source/ComputationNetworkLib/ReshapingNodes.cpp)
- [Source/ComputationNetworkLib/ReshapingNodes.h](Source/ComputationNetworkLib/ReshapingNodes.h)
- [Source/ComputationNetworkLib/TrainingNodes.h](Source/ComputationNetworkLib/TrainingNodes.h)
- [Source/Math/CommonMatrix.h](Source/Math/CommonMatrix.h)
- [Source/Math/TensorOps.h](Source/Math/TensorOps.h)
- [Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py](Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py)
- [Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj](Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj)
- [Tests/EndToEndTests/EvalClientTests/CSEvalClientTest/CSEvalClientTest.csproj](Tests/EndToEndTests/EvalClientTests/CSEvalClientTest/CSEvalClientTest.csproj)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/baseline.txt](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/baseline.txt)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/run-test](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/run-test)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/src/Main.java](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/src/Main.java)
- [Tests/UnitTests/ManagedEvalTests/ManagedEvalTests.csproj](Tests/UnitTests/ManagedEvalTests/ManagedEvalTests.csproj)
- [bindings/common/CNTKExceptionHandling.i](bindings/common/CNTKExceptionHandling.i)
- [bindings/common/CNTKManagedCommon.i](bindings/common/CNTKManagedCommon.i)
- [bindings/common/CNTKValueExtend.i](bindings/common/CNTKValueExtend.i)
- [bindings/common/CNTKWarnFilters.i](bindings/common/CNTKWarnFilters.i)
- [bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj](bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj)
- [bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj](bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj)
- [bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj.filters](bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj.filters)
- [bindings/csharp/Swig/cntk_cs.i](bindings/csharp/Swig/cntk_cs.i)
- [bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj](bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj)
- [bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj.filters](bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj.filters)
- [bindings/java/Swig/CNTKNativeUtils.java](bindings/java/Swig/CNTKNativeUtils.java)
- [bindings/java/Swig/cntk_java.i](bindings/java/Swig/cntk_java.i)
- [bindings/java/Swig/generate-java-bindings.cmd](bindings/java/Swig/generate-java-bindings.cmd)
- [bindings/java/Swig/post-build.cmd](bindings/java/Swig/post-build.cmd)
- [bindings/java/Swig/std_unordered_map.i](bindings/java/Swig/std_unordered_map.i)
- [bindings/python/build.bat](bindings/python/build.bat)
- [bindings/python/cntk/SwigDeserializer.h](bindings/python/cntk/SwigDeserializer.h)
- [bindings/python/cntk/cntk_py.i](bindings/python/cntk/cntk_py.i)
- [bindings/python/cntk/initializer.py](bindings/python/cntk/initializer.py)
- [bindings/python/cntk/io/__init__.py](bindings/python/cntk/io/__init__.py)
- [bindings/python/cntk/io/tests/io_tests.py](bindings/python/cntk/io/tests/io_tests.py)
- [bindings/python/cntk/ops/tests/reshaping_test.py](bindings/python/cntk/ops/tests/reshaping_test.py)
- [bindings/python/cntk/tests/initializer_test.py](bindings/python/cntk/tests/initializer_test.py)
- [bindings/python/cntk/train/tests/training_session_test.py](bindings/python/cntk/train/tests/training_session_test.py)
- [bindings/python/cntk/train/trainer.py](bindings/python/cntk/train/trainer.py)
- [bindings/python/cntk/train/training_session.py](bindings/python/cntk/train/training_session.py)

</details>



This page provides an overview of the different ways to interact with the Microsoft Cognitive Toolkit (CNTK). CNTK offers multiple programming interfaces to accommodate various development preferences and scenarios: Python API, C# API, and BrainScript. For information about the core computational model that underlies these interfaces, see [Core Architecture](#2).

## Interface Architecture Overview

CNTK's architecture is built around a core C++ implementation, with language bindings for Python and C# generated using SWIG (Simplified Wrapper and Interface Generator). BrainScript provides a specialized language for network definition that interacts directly with the core library.

```mermaid
graph TD
    subgraph "C++ Core Implementation"
        CNTKCore["CNTK Core Library"] --> CNTKLib["CNTKLibrary.h<br>(C++ API)"]
    end
    
    subgraph "Interface Definitions"
        SWIG["SWIG Interface Files"] --> cntk_py["cntk_py.i<br>(Python Binding)"]
        SWIG --> cntk_cs["cntk_cs.i<br>(C# Binding)"]
    end
    
    subgraph "High-Level APIs"
        PythonAPI["Python API"] --> ops["cntk.ops<br>(Operators)"]
        PythonAPI --> layers["cntk.layers<br>(Neural Network Layers)"]
        PythonAPI --> learners["cntk.learners<br>(Optimizers)"]
        PythonAPI --> train["cntk.train<br>(Training)"]
        PythonAPI --> io["cntk.io<br>(Data Pipeline)"]
        
        CSharpAPI["C# API"] --> CSEval["Evaluation API"]
        CSharpAPI --> CSTraining["Training API"]
        
        BrainScript["BrainScript"] --> LayerConstructors["Layer Constructors"]
    end
    
    CNTKLib --> SWIG
    cntk_py --> PythonAPI
    cntk_cs --> CSharpAPI
    CNTKCore --> BrainScript
```

Sources:
- [bindings/python/cntk/cntk_py.i:1-137]
- [bindings/csharp/Swig/cntk_cs.i:1-50]
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:8-100]

## Python API

The Python API is the most comprehensive and widely used interface for CNTK, offering a flexible and intuitive way to define, train, and evaluate neural networks.

### Structure and Components

```mermaid
graph TD
    Python["Python API"] --> Ops["cntk.ops<br>(Basic Operations)"]
    Python --> Layers["cntk.layers<br>(High-level Layers)"]
    Python --> IO["cntk.io<br>(Data Loading)"]
    Python --> Learners["cntk.learners<br>(Optimization)"]
    Python --> Train["cntk.train<br>(Training Loop)"]
    
    Ops --> Variables["Variable<br>(Inputs/Parameters)"]
    Ops --> Functions["Function<br>(Network Definition)"]
    
    IO --> MinibatchSource["MinibatchSource<br>(Data Provider)"]
    IO --> Deserializers["Deserializers<br>(CTF, Image, etc.)"]
    
    Learners --> SGD["SGDLearner"]
    Learners --> Momentum["MomentumSGDLearner"]
    
    Train --> Trainer["Trainer<br>(Training Controller)"]
    Train --> Evaluator["Evaluator<br>(Model Evaluation)"]
```

Sources:
- [bindings/python/cntk/cntk_py.i:37-75]
- [bindings/python/cntk/io/__init__.py:111-157]

### Key Components

#### Data Pipeline (cntk.io)

The `MinibatchSource` class is the primary entry point for feeding data into CNTK models:

```python
from cntk.io import MinibatchSource, CTFDeserializer, StreamDef

# Create a minibatch source for training data
minibatch_source = MinibatchSource(
    CTFDeserializer('data.txt', 
        StreamDef(field='features', shape=input_dim),
        StreamDef(field='labels', shape=num_output_classes))
)
```

The `MinibatchSource` class orchestrates the reading and processing of training data through various deserializers:

| Deserializer | Purpose |
|--------------|---------|
| `CTFDeserializer` | Reads data in CNTK Text Format |
| `ImageDeserializer` | Processes image data |
| `HTKFeatureDeserializer` | Handles HTK feature files |
| `Base64ImageDeserializer` | Processes base64-encoded images |

Sources:
- [bindings/python/cntk/io/__init__.py:111-256]
- [bindings/python/cntk/io/tests/io_tests.py:12-50]

#### Operations and Layers (cntk.ops, cntk.layers)

CNTK provides both low-level operations and high-level layer abstractions:

```python
import cntk as C

# Low-level operations
x = C.input_variable(784)
W = C.parameter(shape=(784, 10))
b = C.parameter(shape=(10))
y = C.times(x, W) + b

# High-level layers
from cntk.layers import Dense
h = Dense(512, activation=C.relu)(x)
```

Sources:
- [bindings/python/cntk/cntk_py.i:37-55]

#### Training and Evaluation (cntk.train)

The training system consists of a `Trainer` that manages the optimization process:

```python
from cntk.learners import sgd
from cntk.train import Trainer

# Create a trainer
trainer = Trainer(model, (loss, eval_metric), [sgd(model.parameters, lr=0.01)])

# Train for one minibatch
trainer.train_minibatch(minibatch_data)
```

Sources:
- [Source/CNTKv2LibraryDll/Trainer.cpp:1-33]

## C# API

The C# API allows developers to integrate CNTK models into .NET applications, with a primary focus on model evaluation and deployment.

### Structure and Components

```mermaid
graph TD
    CSharp["C# API"] --> CSEval["Evaluation API"]
    CSharp --> CSTraining["Training API"]
    
    CSEval --> CSFunction["Function<br>(Model Definition)"]
    CSEval --> CSValue["Value<br>(Data Container)"]
    
    CSTraining --> CSTrainer["Trainer<br>(Training Loop)"]
    CSTraining --> CSLearner["Learner<br>(Optimization)"]
```

The C# API is implemented using SWIG-generated wrappers around the C++ core:

```csharp
using CNTK;

// Load a pre-trained model
Function model = Function.Load(modelPath, DeviceDescriptor.CPUDevice);

// Create input data
Value inputData = Value.CreateBatch(
    NDShape.CreateNDShape(new int[] { inputDim }), 
    inputValues, 
    DeviceDescriptor.CPUDevice);

// Evaluate the model
var inputDataMap = new Dictionary<Variable, Value>() 
    { { model.Arguments[0], inputData } };
var outputDataMap = new Dictionary<Variable, Value>() 
    { { model.Output, null } };
    
model.Evaluate(inputDataMap, outputDataMap, DeviceDescriptor.CPUDevice);
```

Sources:
- [bindings/csharp/Swig/cntk_cs.i:1-186]
- [bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj:1-5]
- [bindings/common/CNTKManagedCommon.i:1-25]

### Key Differences from Python API

The C# API offers similar functionality to the Python API but with some differences:

| Feature | Python API | C# API |
|---------|------------|--------|
| Primary focus | Model definition, training & evaluation | Model evaluation & deployment |
| Data handling | Rich I/O ecosystem | Simpler data loading options |
| Extension | Easy to extend with Python code | Requires C# implementation |
| Integration | Python applications | .NET applications |

Sources:
- [Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj:1-4]

## BrainScript

BrainScript is a domain-specific language designed specifically for defining neural network architectures in CNTK. It provides a concise, declarative syntax for creating complex models.

### Structure and Components

```mermaid
graph TD
    BS["BrainScript"] --> LayerConstructors["Layer Constructors<br>(LinearLayer, DenseLayer, etc.)"]
    BS --> Operations["Basic Operations<br>(Plus, Times, Sigmoid, etc.)"]
    BS --> Composition["Composable Patterns"]
    
    LayerConstructors --> Parameters["Parameter Initialization"]
    LayerConstructors --> LinearLayer["LinearLayer"]
    LayerConstructors --> ConvLayer["ConvolutionalLayer"]
    LayerConstructors --> PoolingLayer["PoolingLayer"]
    LayerConstructors --> RecurrentLayer["RecurrentLSTMLayer"]
    
    Operations --> ElementWise["ElementWise Operations"]
    Operations --> Reduction["Reduction Operations"]
    Operations --> NonLinear["Activation Functions"]
    
    Composition --> Sequential["Sequential<br>(Layer Pipeline)"]
    Composition --> Parallel["Parallel<br>(Multiple Paths)"]
    Composition --> LayerStack["LayerStack<br>(Multi-Layer Networks)"]
```

Sources:
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:8-326]

### Layer Constructors

BrainScript provides a rich library of layer constructors for building neural networks:

```
# Linear layer definition in BrainScript
LinearLayer {outDim, bias = true, init='glorotUniform', initValueScale=1, 
            inputRank=None, mapRank=None, initBias=0} =
{
    W = ParameterTensor {_ConcatArrays (outDim, inputShape), 
                         init=init, initValueScale=initValueScale}
    b = ParameterTensor {outDim, initValue=initBias}
    apply (x) =
        if bias
        then Times (W, x, outputRank=outputRank, 
                   inferInputRankToMap=inferInputRankToMap) + b
        else Times (W, x, outputRank=outputRank, 
                   inferInputRankToMap=inferInputRankToMap)
}.apply

# Using layers to create a model
model = Sequential (
    DenseLayer{1024, activation=ReLU} :
    DenseLayer{512, activation=ReLU} :
    LinearLayer{10}
)
```

Sources:
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:31-53]
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:56-57]

### Composition Patterns

BrainScript supports compositional patterns for creating complex architectures:

```
# Sequential composition (pipeline of layers)
Sequential (arrayOfFunctions) =
{
    fs = _AsArray (arrayOfFunctions)
    Apply (x, N) = if N == 0 then x else fs[N-1](Apply (x, N-1))
    apply (x) = Apply (x, Length (fs))
}.apply

# Layer stack (generate multiple layers with a generator function)
LayerStack {n, c} = Sequential (array[0..n-1] (c))
```

Sources:
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:316-326]
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:341-342]

## Common Concepts Across Interfaces

Regardless of which programming interface you use, these key concepts remain consistent across CNTK:

### Computational Graph

At the core of CNTK is a computational graph where each node represents an operation:

```mermaid
graph TD
    subgraph "Computational Model"
        Function["Function<br>(Computational Graph)"] --> PrimitiveF["PrimitiveFunction<br>(Basic Operations)"]
        Function --> CompositeF["CompositeFunction<br>(Complex Networks)"]
        Function --> Variable["Variable<br>(Inputs, Parameters, Constants)"]
        Function --> Value["Value<br>(Tensor Data)"]
        Value --> NDArrayView["NDArrayView<br>(Data Storage)"]
    end
```

Sources:
- [Source/ComputationNetworkLib/ComputationNode.h:87-151]
- [Source/ComputationNetworkLib/ComputationNetwork.h:42-67]

### Variable Types and Data Flow

CNTK operates on different types of variables:

| Variable Type | Description | Example |
|--------------|-------------|---------|
| Input | External data fed into the network | Feature vectors, images |
| Parameter | Learnable weights and biases | Network weights |
| Constant | Fixed values used in computation | Normalization constants |
| Output | Results produced by network operations | Predictions, loss values |

Sources:
- [Source/ComputationNetworkLib/InputAndParamNodes.h:30-70]

### Training Process

The training system consists of these key components:

```mermaid
graph TD
    subgraph "Training Process"
        Data["Data Pipeline"] --> Forward["Forward Propagation"]
        Forward --> Loss["Loss Computation"]
        Loss --> Backward["Backward Propagation"]
        Backward --> Update["Parameter Update"]
        Update --> Forward
    end
    
    Data --> MinibatchSource["MinibatchSource"]
    Forward --> ComputationNode["ComputationNode::ForwardProp"]
    Loss --> TrainingCriterion["Training Criterion Node"]
    Backward --> ComputationNode2["ComputationNode::BackpropTo"]
    Update --> Learner["SGD/Momentum Learner"]
```

Sources:
- [Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp:32-55]
- [Source/ComputationNetworkLib/TrainingNodes.h:114-242]
- [Source/ComputationNetworkLib/ComputationNode.cpp:70-131]

## Comparison of Programming Interfaces

Here's a summary comparing the three main programming interfaces:

| Feature | Python API | C# API | BrainScript |
|---------|------------|--------|-------------|
| Primary use case | Research & development | Production deployment | Configuration-based network definition |
| Ease of use | High | Medium | Medium |
| Flexibility | High | Medium | Medium |
| Integration | Python ecosystem | .NET applications | CNTK command-line tools |
| Debugging | Interactive debugging | Visual Studio debugging | Limited debugging capabilities |
| Extensibility | Easy to extend | Requires C# knowledge | Limited to defined constructs |
| Documentation | Extensive | Moderate | Moderate |

Sources:
- [bindings/python/cntk/cntk_py.i:37-75]
- [bindings/csharp/Swig/cntk_cs.i:1-50]
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:8-30]

---

