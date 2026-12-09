# Page: Introduction to TextGrad

# Introduction to TextGrad

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/prompt_optimization.py](evaluation/prompt_optimization.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the TextGrad framework, covering its core philosophy of treating text as differentiable variables and its primary use cases for optimizing textual content through gradient-based methods. This introduction focuses on the fundamental concepts and architecture that enable automatic "differentiation" via text feedback from Large Language Models (LLMs).

For detailed information about specific components, see [Core Components](#2). For engine configuration and LLM provider setup, see [Engine System](#3). For practical implementation examples, see [Usage Examples](#5).

## Core Philosophy: Autograd for Text

TextGrad implements a revolutionary approach to text optimization by extending the gradient descent paradigm from numerical optimization to textual content. The framework treats text as differentiable variables and uses LLM feedback as "textual gradients" to iteratively improve content quality.

The core innovation lies in implementing backpropagation through text feedback, where LLMs provide structured critique that serves as gradients for optimization. This enables automatic differentiation via text, making it possible to optimize any textual content - from prompts and code to mathematical solutions and creative writing.

**Key Conceptual Mapping:**

```mermaid
graph TB
    subgraph "Traditional PyTorch"
        tensor["torch.Tensor<br/>Numerical data"]
        sgd["SGD<br/>Gradient descent"]
        mse["MSELoss<br/>Numerical loss"]
        backward["loss.backward()<br/>Automatic differentiation"]
    end
    
    subgraph "TextGrad Framework"
        variable["tg.Variable<br/>Text content"]
        tgd["TGD<br/>Textual gradient descent"]
        textloss["TextLoss<br/>LLM-based evaluation"]
        textbackward["loss.backward()<br/>Text-based gradients"]
    end
    
    tensor -.->|"Conceptual mapping"| variable
    sgd -.->|"Text optimization"| tgd
    mse -.->|"Natural language loss"| textloss
    backward -.->|"LLM feedback"| textbackward
```

Sources: [README.md:23-31](), [README.md:85-86]()

## Core Components Overview

The TextGrad framework consists of several key components that work together to enable text-based optimization:

```mermaid
graph TB
    subgraph "Core TextGrad Components"
        Variable["tg.Variable<br/>• Text content holder<br/>• Gradient accumulation<br/>• Computational graph nodes"]
        BlackboxLLM["tg.BlackboxLLM<br/>• LLM wrapper<br/>• System prompt integration<br/>• Forward pass execution"]
        TextLoss["tg.TextLoss<br/>• Natural language loss<br/>• LLM-based evaluation<br/>• Custom criteria"]
        TGD["tg.TGD<br/>• TextualGradientDescent<br/>• Parameter optimization<br/>• Gradient-based updates"]
    end
    
    subgraph "Engine Layer"
        get_engine["tg.get_engine()<br/>• Engine factory<br/>• Provider abstraction"]
        set_backward_engine["tg.set_backward_engine()<br/>• Global configuration<br/>• Feedback provider"]
    end
    
    subgraph "Supporting Systems"
        DataLoader["tg.tasks.DataLoader<br/>• Batch processing<br/>• Dataset handling"]
        load_task["tg.tasks.load_task<br/>• Task loading<br/>• Evaluation functions"]
    end
    
    Variable --> BlackboxLLM
    BlackboxLLM --> TextLoss
    TextLoss --> TGD
    TGD --> Variable
    
    get_engine --> BlackboxLLM
    set_backward_engine --> TextLoss
    
    DataLoader --> Variable
    load_task --> TextLoss
```

Sources: [README.md:92-107](), [README.md:121-134](), [evaluation/prompt_optimization.py:81-86]()

## Basic Workflow

TextGrad follows a PyTorch-inspired workflow that makes it intuitive for developers familiar with deep learning frameworks:

### 1. Variable Creation and Model Setup

```python
# Create text variables with gradient tracking
question = tg.Variable(question_string, 
                      role_description="question to the LLM",
                      requires_grad=False)

# Set up LLM model with system prompt
model = tg.BlackboxLLM("gpt-4o")
answer = model(question)
```

### 2. Loss Function Definition

```python
# Define evaluation criteria in natural language
evaluation_instruction = ("Evaluate the answer for accuracy, "
                         "be logical and critical. "
                         "Provide concise feedback.")
loss_fn = tg.TextLoss(evaluation_instruction)
```

### 3. Optimization Loop

```python
# Standard PyTorch-style optimization
optimizer = tg.TGD(parameters=[answer])
loss = loss_fn(answer)
loss.backward()  # LLM provides textual gradients
optimizer.step()  # Update based on feedback
```

**Workflow Diagram:**

```mermaid
flowchart TD
    start["Start: Text Input"] --> variable["tg.Variable<br/>Text + metadata"]
    variable --> model["tg.BlackboxLLM<br/>Forward pass"]
    model --> output["Generated output"]
    output --> loss["tg.TextLoss<br/>LLM evaluation"]
    loss --> backward["loss.backward()<br/>Textual gradients"]
    backward --> optimizer["tg.TGD.step()<br/>Text optimization"]
    optimizer --> variable
    optimizer --> end["Optimized text"]
```

Sources: [README.md:91-107](), [README.md:117-145](), [README.md:209-245]()

## Architecture Overview

TextGrad's architecture is built around several interconnected systems that enable seamless text optimization:

```mermaid
graph TB
    subgraph "Application Layer"
        PromptOpt["Prompt Optimization"]
        CodeOpt["Code Optimization"]
        SolutionOpt["Solution Optimization"]
        MultimodalOpt["Multimodal Tasks"]
    end
    
    subgraph "Core Framework"
        Variable["Variable System<br/>• tg.Variable<br/>• requires_grad<br/>• role_description"]
        Autograd["Autograd System<br/>• backward()<br/>• gradient computation<br/>• chain rule"]
        Optimizer["Optimization<br/>• TGD<br/>• zero_grad()<br/>• step()"]
    end
    
    subgraph "Loss & Evaluation"
        TextLossSystem["Loss Functions<br/>• tg.TextLoss<br/>• tg.ImageQALoss<br/>• Custom evaluation"]
        TaskSystem["Task Loading<br/>• load_task()<br/>• eval_fn<br/>• DataLoader"]
    end
    
    subgraph "Engine Infrastructure"
        EngineFactory["Engine Management<br/>• get_engine()<br/>• set_backward_engine()<br/>• Provider abstraction"]
        LLMProviders["LLM Providers<br/>• OpenAI<br/>• Anthropic<br/>• Local models"]
    end
    
    PromptOpt --> Variable
    CodeOpt --> Variable
    SolutionOpt --> Variable
    MultimodalOpt --> Variable
    
    Variable --> Autograd
    Autograd --> Optimizer
    Optimizer --> Variable
    
    Variable --> TextLossSystem
    TextLossSystem --> Autograd
    TaskSystem --> TextLossSystem
    
    EngineFactory --> LLMProviders
    LLMProviders --> Variable
    LLMProviders --> TextLossSystem
```

Sources: [README.md:23-32](), [evaluation/prompt_optimization.py:81-90](), [README.md:266-292]()

## Installation and Quick Start

TextGrad can be installed through multiple package managers and supports various LLM providers:

### Installation Options

| Method | Command | Use Case |
|--------|---------|----------|
| PyPI | `pip install textgrad` | Standard installation |
| Conda | `conda install -c conda-forge textgrad` | Conda environments |
| Development | `pip install git+https://github.com/zou-group/textgrad.git` | Latest features |
| With VLLM | `pip install textgrad[vllm]` | Local model support |

### Minimal Example

The following example demonstrates the complete TextGrad workflow for optimizing a mathematical solution:

```python
import textgrad as tg

# Configure the optimization engine
tg.set_backward_engine("gpt-4o", override=True)

# Create optimizable text variable
solution = tg.Variable(initial_solution_text,
                      requires_grad=True,
                      role_description="solution to the math question")

# Define loss function and optimizer
loss_fn = tg.TextLoss("Evaluate the mathematical solution for accuracy")
optimizer = tg.TGD(parameters=[solution])

# Optimization step
loss = loss_fn(solution)
loss.backward()
optimizer.step()
```

### Engine Configuration

TextGrad supports multiple LLM providers through a unified interface:

```mermaid
graph LR
    subgraph "Supported Engines"
        OpenAI["OpenAI<br/>gpt-4o, gpt-3.5-turbo"]
        Anthropic["Anthropic<br/>claude-3-opus"]
        Local["Local Models<br/>LM Studio, Ollama"]
        Experimental["Experimental<br/>experimental:gpt-4o"]
    end
    
    get_engine["tg.get_engine()"] --> OpenAI
    get_engine --> Anthropic
    get_engine --> Local
    get_engine --> Experimental
    
    set_backward_engine["tg.set_backward_engine()"] --> OpenAI
    set_backward_engine --> Anthropic
    set_backward_engine --> Local
    set_backward_engine --> Experimental
```

Sources: [README.md:173-203](), [README.md:54-66](), [README.md:212-233]()

## Use Cases and Applications

TextGrad enables optimization across diverse domains where textual content quality matters:

**Primary Applications:**
- **Prompt Engineering**: Automatically optimize system prompts for better LLM performance
- **Code Optimization**: Improve code solutions based on test results and requirements
- **Mathematical Solutions**: Refine problem-solving approaches and explanations
- **Multimodal Tasks**: Optimize text-image reasoning for visual question answering
- **Creative Content**: Enhance writing quality through iterative feedback

**Research Applications:**
- Solution optimization for mathematical reasoning
- Test-time optimization for programming tasks
- Multi-step agent reasoning improvement
- Educational content generation and refinement

Sources: [README.md:151-152](), [README.md:205-338](), [evaluation/prompt_optimization.py:1-28]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/prompt_optimization.py](evaluation/prompt_optimization.py)
- [textgrad/tasks/base.py](textgrad/tasks/base.py)
- [textgrad/variable.py](textgrad/variable.py)

</details>



This document covers the fundamental concepts that form the foundation of the TextGrad framework. It explains the core data structures, computational model, and optimization paradigm that enable automatic differentiation through text feedback from large language models.

For information about specific engine implementations, see [Engine System](#3). For practical usage examples, see [Usage Examples](#5). For advanced optimization techniques, see [Advanced Features](#6).

## Variable System

The `Variable` class is the fundamental building block of TextGrad, analogous to tensors in PyTorch but designed for textual content. Variables represent nodes in a computational graph and support gradient computation through natural language feedback.

### Variable Architecture

```mermaid
graph TB
    subgraph "Variable Class Structure"
        Variable["Variable"]
        Value["value: Union[str, bytes]"]
        Role["role_description: str"]
        Grad["requires_grad: bool"]
        Predecessors["predecessors: Set[Variable]"]
        Gradients["gradients: Set[Variable]"]
        GradFn["grad_fn: Function"]
    end
    
    subgraph "Core Methods"
        Init["__init__()"]
        Add["__add__()"]
        Backward["backward()"]
        SetRole["set_role_description()"]
        GetGrad["get_gradient_text()"]
    end
    
    subgraph "Gradient Management"
        ResetGrad["reset_gradients()"]
        CheckReduce["_check_and_reduce_gradients()"]
        ReduceMeta["_reduce_meta: List"]
    end
    
    Variable --> Value
    Variable --> Role
    Variable --> Grad
    Variable --> Predecessors
    Variable --> Gradients
    Variable --> GradFn
    
    Variable --> Init
    Variable --> Add
    Variable --> Backward
    Variable --> SetRole
    Variable --> GetGrad
    
    Gradients --> ResetGrad
    Gradients --> CheckReduce
    Gradients --> ReduceMeta
```

Key properties of Variables:

| Property | Type | Purpose |
|----------|------|---------|
| `value` | `Union[str, bytes]` | The actual textual content |
| `role_description` | `str` | Semantic description of variable's purpose |
| `requires_grad` | `bool` | Whether gradients should be computed |
| `predecessors` | `Set[Variable]` | Parent nodes in computation graph |
| `gradients` | `Set[Variable]` | Accumulated gradient feedback |
| `grad_fn` | `Function` | Backward pass function |

**Sources:** [textgrad/variable.py:11-81]()

### Variable Operations

Variables support addition operations that create new nodes in the computational graph:

```mermaid
graph LR
    subgraph "Variable Addition"
        VarA["Variable A<br/>value: 'Hello'<br/>role: 'greeting'"]
        VarB["Variable B<br/>value: ' World'<br/>role: 'target'"]
        VarC["Variable C<br/>value: 'Hello World'<br/>role: 'greeting and target'"]
    end
    
    subgraph "Backward Function"
        BackwardFn["_backward_idempotent<br/>variables: [A, B]<br/>summation: C"]
    end
    
    VarA --> VarC
    VarB --> VarC
    VarC --> BackwardFn
    BackwardFn --> VarA
    BackwardFn --> VarB
```

The addition operation creates a new Variable with:
- Combined value: `self.value + to_add.value`
- Combined role: `"greeting and target"`
- Gradient requirement: `self.requires_grad | to_add.requires_grad`
- Predecessors: `[self, to_add]`

**Sources:** [textgrad/variable.py:88-109]()

## Computational Graph Architecture

TextGrad builds computational graphs where Variables are nodes and operations create edges. The graph enables automatic differentiation through textual feedback.

### Graph Structure and Traversal

```mermaid
graph TB
    subgraph "Forward Pass"
        Input["Variable<br/>'question'<br/>requires_grad=False"]
        Model["BlackboxLLM<br/>model(input)"]
        Output["Variable<br/>'answer'<br/>requires_grad=True"]
        Loss["TextLoss<br/>loss_fn(output)"]
        LossVar["Variable<br/>'feedback'<br/>requires_grad=False"]
    end
    
    subgraph "Backward Pass"
        Topo["build_topo()<br/>Topological Sort"]
        BackProp["Gradient Computation<br/>v.grad_fn()"]
        Reduce["_check_and_reduce_gradients()"]
    end
    
    Input --> Model
    Model --> Output
    Output --> Loss
    Loss --> LossVar
    
    LossVar --> Topo
    Topo --> BackProp
    BackProp --> Reduce
    
    Output -.->|"predecessors"| Input
    LossVar -.->|"predecessors"| Output
```

The backward pass algorithm follows these steps:

1. **Topological Sort**: Orders nodes using `build_topo()` function
2. **Gradient Computation**: Processes nodes in reverse topological order
3. **Chain Rule Application**: Calls `grad_fn()` for each node with gradients
4. **Gradient Reduction**: Aggregates multiple gradients using `_check_and_reduce_gradients()`

**Sources:** [textgrad/variable.py:167-189](), [textgrad/variable.py:282-322]()

## Textual Gradients and Backward Propagation

Unlike numerical gradients, TextGrad uses natural language feedback as gradients. This feedback is generated by LLMs and propagated through the computation graph.

### Gradient Flow Mechanism

```mermaid
graph TB
    subgraph "Gradient Types"
        NumGrad["Numerical Gradients<br/>∂L/∂x = 0.42"]
        TextGrad["Textual Gradients<br/>'The answer lacks specific<br/>mathematical reasoning'"]
    end
    
    subgraph "Gradient Generation"
        BackwardEngine["SingletonBackwardEngine<br/>get_engine()"]
        LLMCall["LLM API Call<br/>generate feedback"]
        GradVar["Variable<br/>gradient feedback<br/>role: 'feedback to answer'"]
    end
    
    subgraph "Gradient Propagation"
        CurrentVar["Variable<br/>current node"]
        PredVar["Variable<br/>predecessor"]
        IdempotentBack["_backward_idempotent()<br/>propagate feedback"]
    end
    
    TextGrad --> BackwardEngine
    BackwardEngine --> LLMCall
    LLMCall --> GradVar
    
    GradVar --> CurrentVar
    CurrentVar --> IdempotentBack
    IdempotentBack --> PredVar
```

### Gradient Aggregation and Reduction

When multiple gradients accumulate on a single Variable, TextGrad supports reduction operations:

| Reduction Type | Function | Purpose |
|---------------|----------|---------|
| Identity | No reduction | Keep all gradients separate |
| Average | Custom averaging function | Combine multiple feedback sources |
| Custom | User-defined operation | Domain-specific gradient combination |

**Sources:** [textgrad/variable.py:325-363](), [textgrad/variable.py:146-149]()

## LLM Engine System

The engine system abstracts different LLM providers and manages the computational backend for both forward passes and gradient computation.

### Engine Architecture

```mermaid
graph TB
    subgraph "Engine Factory"
        GetEngine["get_engine(engine_name)<br/>Factory Function"]
        EngineLM["EngineLM<br/>Abstract Base"]
    end
    
    subgraph "Concrete Engines"
        ChatOpenAI["ChatOpenAI<br/>OpenAI API"]
        ChatAnthropic["ChatAnthropic<br/>Claude models"]
        ChatGroq["ChatGroq<br/>Groq API"]
        LiteLLMEngine["LiteLLMEngine<br/>Multi-provider"]
    end
    
    subgraph "Configuration"
        SingletonEngine["SingletonBackwardEngine<br/>Global gradient engine"]
        SetBackward["set_backward_engine()<br/>Configure gradients"]
    end
    
    subgraph "Usage in Components"
        BlackboxLLM["BlackboxLLM<br/>Forward pass wrapper"]
        TextLoss["TextLoss<br/>Loss computation"]
        TGD["TextualGradientDescent<br/>Optimization"]
    end
    
    GetEngine --> EngineLM
    EngineLM --> ChatOpenAI
    EngineLM --> ChatAnthropic
    EngineLM --> ChatGroq
    EngineLM --> LiteLLMEngine
    
    SetBackward --> SingletonEngine
    SingletonEngine --> EngineLM
    
    EngineLM --> BlackboxLLM
    EngineLM --> TextLoss
    EngineLM --> TGD
```

### Engine Configuration Pattern

The TextGrad system uses a singleton pattern for backward engine configuration:

1. **Set Global Engine**: `tg.set_backward_engine("gpt-4o")`
2. **Automatic Usage**: All gradient computations use the configured engine
3. **Override Option**: Individual operations can specify different engines

**Sources:** [README.md:94](), [evaluation/prompt_optimization.py:83]()

## Optimization Process

TextGrad implements `TextualGradientDescent` (TGD), which optimizes Variables using textual feedback instead of numerical gradients.

### Optimization Pipeline

```mermaid
graph LR
    subgraph "Initialization"
        Params["parameters: List[Variable]<br/>Variables to optimize"]
        TGDInit["TextualGradientDescent<br/>optimizer = tg.TGD(parameters)"]
    end
    
    subgraph "Forward Pass"
        Model["model(input)<br/>Generate response"]
        Response["Variable<br/>model output"]
        LossComp["loss_fn(response)<br/>Evaluate quality"]
        LossVar["Variable<br/>loss value"]
    end
    
    subgraph "Backward Pass"
        LossBack["loss.backward()<br/>Compute gradients"]
        GradAccum["Variable.gradients<br/>Textual feedback"]
    end
    
    subgraph "Update Step"
        OptimizerStep["optimizer.step()<br/>Update parameters"]
        ZeroGrad["optimizer.zero_grad()<br/>Reset gradients"]
    end
    
    Params --> TGDInit
    TGDInit --> Model
    Model --> Response
    Response --> LossComp
    LossComp --> LossVar
    
    LossVar --> LossBack
    LossBack --> GradAccum
    GradAccum --> OptimizerStep
    OptimizerStep --> ZeroGrad
```

### Optimization Loop Structure

The standard TextGrad optimization follows this pattern:

1. **Forward Pass**: Generate output using current parameters
2. **Loss Computation**: Evaluate output quality with loss function
3. **Backward Pass**: Compute textual gradients via LLM feedback
4. **Parameter Update**: Modify Variables based on gradient feedback
5. **Gradient Reset**: Clear accumulated gradients for next iteration

**Sources:** [README.md:122-145](), [evaluation/prompt_optimization.py:119-133]()

### Loss Functions and Evaluation

TextGrad supports various loss functions that generate textual feedback:

| Loss Function | Purpose | Input Types |
|---------------|---------|-------------|
| `TextLoss` | General text evaluation | Single Variable |
| `ImageQALoss` | Multimodal evaluation | Text + Image Variables |
| `MultiFieldEvaluation` | Structured comparison | Multiple Variables |
| Custom Functions | Domain-specific evaluation | User-defined |

**Sources:** [README.md:133](), [evaluation/prompt_optimization.py:127-130]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [textgrad/__init__.py](textgrad/__init__.py)

</details>



This guide covers how to install TextGrad and set up your environment for using the framework. TextGrad enables gradient-based optimization of text content using Large Language Models (LLMs) through a PyTorch-like API. For conceptual information about the TextGrad framework, see [Core Concepts](#1.1).

## System Requirements

Before installing TextGrad, ensure your system meets the following requirements:

- Python 3.9 or higher
- Pip package manager
- Internet connection (for accessing LLM APIs)
- Optional: GPU with CUDA support (for local model inference)

Sources: [setup.py:13-13]()

## Installation Methods

### Standard Installation

TextGrad can be installed directly from PyPI using pip:

```bash
pip install textgrad
```

This will install TextGrad and all its required dependencies.

### Installation with Optional Dependencies

TextGrad supports additional features through optional dependencies. To install TextGrad with VLLM support for local model inference:

```bash
pip install textgrad[vllm]
```

### Installation from Source

For the latest development version or contributing to the project:

```bash
git clone https://github.com/zou-group/textgrad.git
cd textgrad
pip install -e .
```

Sources: [setup.py:9-34]()

## Core Dependencies

TextGrad depends on several Python packages that are automatically installed with it:

| Package | Version | Purpose |
|---------|---------|---------|
| openai | >=1.23.6 | OpenAI API integration |
| tenacity | >=8.2.3 | Retry logic for API calls |
| python-dotenv | >=1.0.0 | Environment variable management |
| pandas | >=1.5.3 | Data handling |
| platformdirs | >=3.11.0 | Platform-specific directories |
| datasets | >=2.14.6 | Dataset management |
| diskcache | >=5.6.3 | Caching mechanisms |
| graphviz | >=0.20.3 | Visualization of computation graphs |
| litellm | >=1.49.5 | Multi-provider LLM support |
| pillow | Latest | Image processing for multimodal features |
| httpx | Latest | HTTP client for API calls |

Sources: [requirements.txt:1-13]()

## Installation Architecture

```mermaid
graph TD
    subgraph "Installation Process"
        pip["pip install textgrad"] --> setuptools["setuptools"]
        setuptools --> requirements["requirements.txt"]
        requirements --> core["Core Dependencies"]
        pip --> extras["Optional Dependencies"]
    end
    
    subgraph "Core Dependencies"
        openai["openai"]
        tenacity["tenacity"]
        dotenv["python-dotenv"]
        pandas["pandas"]
        platformdirs["platformdirs"]
        datasets["datasets"]
        diskcache["diskcache"]
        graphviz["graphviz"]
        gdown["gdown"]
        litellm["litellm"]
        pillow["pillow"]
        httpx["httpx"]
    end
    
    subgraph "Optional Dependencies"
        vllm["vllm (Local Models)"]
    end
    
    setuptools --> pkg["TextGrad Package"]
    pkg --> modules["TextGrad Modules"]
    
    subgraph "TextGrad Modules"
        variable["Variable"]
        loss["TextLoss"]
        model["BlackboxLLM"]
        engine["EngineLM"]
        optimizer["TGD"]
        config["Configuration"]
        autograd["Autograd"]
    end
```

Sources: [setup.py:1-34](), [requirements.txt:1-13](), [textgrad/__init__.py:26-33]()

## Environment Setup

### API Keys Configuration

TextGrad requires API keys for various LLM providers. It's recommended to store these in environment variables or a `.env` file:

```bash
# OpenAI
export OPENAI_API_KEY=your_openai_api_key

# Anthropic
export ANTHROPIC_API_KEY=your_anthropic_api_key

# Azure OpenAI
export AZURE_OPENAI_API_KEY=your_azure_api_key
export AZURE_OPENAI_ENDPOINT=your_azure_endpoint

# Other providers as needed
```

For greater security, store these in a `.env` file and load them with `python-dotenv`. TextGrad will automatically look for a `.env` file in your current working directory.

### Environment Variables

TextGrad supports these configuration environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| TEXTGRAD_LOG_DIR | ./logs/ | Directory for storing log files |

Sources: [textgrad/__init__.py:6-6]()

## Basic Configuration

After installation, you'll need to configure TextGrad for your specific use case. The following examples demonstrate the minimal setup required to get started:

### Importing TextGrad

```python
import textgrad as tg
```

### Setting Up an LLM Engine

TextGrad uses the concept of an "engine" to interface with various LLM providers. Configure your preferred engine as follows:

```python
# Get an engine (e.g., OpenAI GPT-4)
engine = tg.get_engine("gpt-4")

# Set as the default backward engine for gradient computation
tg.set_backward_engine(engine)
```

### Verifying Installation

To verify that TextGrad is installed correctly and your LLM engine is configured properly:

```python
import textgrad as tg

# Simple test with a variable
var = tg.Variable("This is a test", requires_grad=True)
model = tg.BlackboxLLM()
response = model(var)

print("TextGrad installation successful!")
print(f"Response: {response.text}")
```

Sources: [textgrad/__init__.py:26-34]()

## TextGrad Component Architecture

```mermaid
graph TD
    subgraph "Installation Components"
        pip["pip install textgrad"]
        setup["setup.py"]
        requirements["requirements.txt"]
    end
    
    subgraph "Runtime Environment"
        dotenv[".env file / Environment Variables"]
        logging["TEXTGRAD_LOG_DIR"]
    end
    
    subgraph "TextGrad Framework"
        variable["tg.Variable"]
        loss["tg.TextLoss"]
        model["tg.BlackboxLLM"]
        engine["tg.EngineLM / tg.get_engine()"]
        optimizer["tg.TextualGradientDescent / tg.TGD"]
        config["tg.set_backward_engine()"]
        singleton["SingletonBackwardEngine"]
        autograd["tg.sum / tg.aggregate"]
    end
    
    pip --> setup
    setup --> requirements
    setup --> TextGrad["TextGrad Package"]
    
    TextGrad --> variable
    TextGrad --> loss
    TextGrad --> model
    TextGrad --> engine
    TextGrad --> optimizer
    TextGrad --> config
    TextGrad --> autograd
    
    config --> singleton
    dotenv --> engine
    logging --> TextGrad
```

Sources: [textgrad/__init__.py:1-34](), [setup.py:9-34]()

## Next Steps

After completing the installation and setup process, you'll be ready to create your first TextGrad optimization project. To learn how to build applications with TextGrad, refer to:

- [Variable System](#2.1) - Learn about TextGrad's core Variable class
- [Engine System](#3) - Configure LLM providers
- [Usage Examples](#5) - See practical examples of TextGrad in action

For specific use cases involving different engines, see:
- [OpenAI and Azure Engines](#3.2)
- [Local Model Integration](#3.4)

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/loss.py](textgrad/loss.py)
- [textgrad/model.py](textgrad/model.py)
- [textgrad/optimizer/optimizer.py](textgrad/optimizer/optimizer.py)
- [textgrad/tasks/base.py](textgrad/tasks/base.py)
- [textgrad/variable.py](textgrad/variable.py)

</details>



This page documents the fundamental building blocks of the TextGrad framework. These components implement an autograd-like system for text optimization, enabling gradient-based refinement of textual content through Large Language Models (LLMs). The core components form a computational graph that supports backpropagation through text operations. For detailed information about specific implementations, see the subpages on [Variable System](2.1), [Loss Functions](2.2), [BlackboxLLM](2.3), and [Optimization (TGD)](2.4).

## Overview of Core Components

TextGrad implements a text-based autograd system with four primary classes that form a computational graph for text optimization. Each component handles a specific aspect of the gradient-based text optimization pipeline.

### Core Component Architecture

```mermaid
graph TD
    subgraph "textgrad/variable.py"
        Variable["Variable<br/>• value: str/bytes<br/>• role_description: str<br/>• requires_grad: bool<br/>• gradients: Set[Variable]<br/>• predecessors: Set[Variable]"]
    end
    
    subgraph "textgrad/model.py"
        BlackboxLLM["BlackboxLLM<br/>• engine: EngineLM<br/>• system_prompt: Variable<br/>• llm_call: LLMCall"]
    end
    
    subgraph "textgrad/loss.py"
        TextLoss["TextLoss<br/>• eval_system_prompt: Variable<br/>• engine: EngineLM<br/>• llm_call: LLMCall"]
        ImageQALoss["ImageQALoss<br/>• multimodal_llm_call: OrderedFieldsMultimodalLLMCall"]
        MultiFieldEvaluation["MultiFieldEvaluation<br/>• formatted_llm_call: FormattedLLMCall"]
    end
    
    subgraph "textgrad/optimizer/optimizer.py"
        TextualGradientDescent["TextualGradientDescent<br/>• parameters: List[Variable]<br/>• engine: EngineLM<br/>• constraints: List[str]"]
    end
    
    Variable --> BlackboxLLM
    Variable --> TextLoss
    Variable --> ImageQALoss
    Variable --> MultiFieldEvaluation
    Variable --> TextualGradientDescent
    BlackboxLLM --> Variable
    TextLoss --> Variable
    ImageQALoss --> Variable
    MultiFieldEvaluation --> Variable
```

The framework consists of four primary components:

| Component | Class | Purpose | File Location |
|-----------|--------|---------|---------------|
| **Variable** | `Variable` | Text data with gradient tracking | `textgrad/variable.py` |
| **Model Wrapper** | `BlackboxLLM` | Differentiable LLM interface | `textgrad/model.py` |
| **Loss Functions** | `TextLoss`, `ImageQALoss`, `MultiFieldEvaluation` | Text evaluation criteria | `textgrad/loss.py` |
| **Optimizer** | `TextualGradientDescent` | Gradient-based parameter updates | `textgrad/optimizer/optimizer.py` |

Sources: [textgrad/variable.py:11-81](), [textgrad/model.py:8-52](), [textgrad/loss.py:9-229](), [textgrad/optimizer/optimizer.py:81-194]()

## Variable

The `Variable` class in `textgrad/variable.py` is the core data structure representing text content within a computational graph. It supports both string and image data through its `value` attribute and maintains gradient information for optimization.

### Variable Class Structure

```mermaid
classDiagram
    class Variable {
        +Union[str, bytes] value
        +str role_description
        +bool requires_grad
        +Set[Variable] gradients
        +Dict[Variable, str] gradients_context
        +Set[Variable] predecessors
        +List _reduce_meta
        +grad_fn
        +__init__(value, image_path, predecessors, requires_grad, role_description)
        +__add__(to_add) Variable
        +set_value(value)
        +get_value() Union[str, bytes]
        +set_role_description(role_description)
        +get_role_description() str
        +get_gradient_text() str
        +get_short_value(n_words_offset) str
        +backward(engine)
        +reset_gradients()
        +generate_graph(print_gradients) Digraph
    }
```

### Key Implementation Details

The `Variable` constructor handles multiple data types and validation:

| Parameter | Type | Purpose | Validation |
|-----------|------|---------|-----------|
| `value` | `Union[str, bytes, int]` | Primary content | Converted to string if int, bytes for images |
| `image_path` | `str` | Path or URL to image | Mutually exclusive with `value` |
| `predecessors` | `List[Variable]` | Computation graph links | Must not require grad if this Variable doesn't |
| `requires_grad` | `bool` | Enable gradient computation | Cannot be True for image content |
| `role_description` | `str` | Semantic purpose description | Required parameter for LLM context |

### Gradient System

The gradient system uses several data structures:
- `gradients`: `Set[Variable]` - Collection of gradient Variables
- `gradients_context`: `Dict[Variable, str]` - Contextual information for each gradient
- `_reduce_meta`: `List` - Metadata for gradient reduction operations

### Computational Graph Operations

Variables support addition operations that maintain the computational graph:

```python
# Variable.__add__ creates new Variable with combined predecessors
total = var1 + var2  # Creates Variable with predecessors=[var1, var2]
```

The `backward()` method implements topological sorting for gradient computation and calls `_check_and_reduce_gradients()` for gradient aggregation.

Sources: [textgrad/variable.py:11-81](), [textgrad/variable.py:151-190](), [textgrad/variable.py:282-322]()

## BlackboxLLM

The `BlackboxLLM` class in `textgrad/model.py` provides a differentiable wrapper around LLM engines. It extends the `Module` class and implements the core interface for treating language models as differentiable functions within the computational graph.

### BlackboxLLM Implementation

```mermaid
classDiagram
    class Module {
        <<abstract>>
        +forward(x)
    }
    
    class BlackboxLLM {
        +EngineLM engine
        +Variable system_prompt
        +LLMCall llm_call
        +__init__(engine, system_prompt)
        +parameters() List[Variable]
        +forward(x) Variable
    }
    
    class LLMCall {
        +EngineLM engine
        +Variable system_prompt
        +__call__(input_variable) Variable
    }
    
    class SingletonBackwardEngine {
        +get_engine() EngineLM
    }
    
    Module <|-- BlackboxLLM
    BlackboxLLM --> LLMCall
    BlackboxLLM --> EngineLM
    BlackboxLLM --> SingletonBackwardEngine
    LLMCall --> EngineLM
```

### Engine Resolution Logic

The `BlackboxLLM` constructor implements a priority system for engine resolution:

1. **Explicit engine parameter**: If `engine` is provided, it takes precedence
2. **Global backward engine**: Falls back to `SingletonBackwardEngine().get_engine()`
3. **String to engine conversion**: Converts string engine names using `get_engine()`
4. **Error handling**: Raises exception if no engine is available

### Parameters Method

The `parameters()` method returns optimizable components:
- Returns `[self.system_prompt]` if system prompt exists
- Returns empty list `[]` if no system prompt
- Enables system prompt optimization through gradient-based methods

### Forward Pass

The `forward()` method delegates to `LLMCall`:
- Input: `Variable` containing the prompt
- Output: New `Variable` containing LLM response
- Automatically establishes predecessor relationships in computational graph

Sources: [textgrad/model.py:8-52](), [textgrad/autograd/llm_ops.py:15-45]()

## Loss Functions

The `textgrad/loss.py` module implements multiple loss function classes that enable text evaluation through natural language criteria. All loss functions extend the `Module` base class and use LLM engines for evaluation.

### Loss Function Hierarchy

```mermaid
classDiagram
    class Module {
        <<abstract>>
        +forward()
    }
    
    class TextLoss {
        +Variable eval_system_prompt
        +EngineLM engine
        +LLMCall llm_call
        +__init__(eval_system_prompt, engine)
        +forward(instance) Variable
    }
    
    class MultiFieldEvaluation {
        +Variable evaluation_instruction
        +List[str] role_descriptions
        +EngineLM engine
        +Variable system_prompt
        +FormattedLLMCall formatted_llm_call
        +forward(inputs) Variable
    }
    
    class ImageQALoss {
        +Variable evaluation_instruction
        +EngineLM engine
        +Variable system_prompt
        +OrderedFieldsMultimodalLLMCall multimodal_llm_call
        +forward(image, question, response) Variable
    }
    
    class MultiChoiceTestTime {
        +Variable tt_system_prompt
        +EngineLM engine
        +FormattedLLMCall formatted_llm_call
        +forward(question, prediction) Variable
    }
    
    Module <|-- TextLoss
    Module <|-- MultiFieldEvaluation
    Module <|-- ImageQALoss
    Module <|-- MultiChoiceTestTime
```

### TextLoss Implementation

`TextLoss` provides single-variable evaluation:
- **Constructor**: Accepts `eval_system_prompt` (Variable or string) and optional `engine`
- **Engine Resolution**: Uses `SingletonBackwardEngine` if no engine provided
- **Forward Pass**: Evaluates input `Variable` using `LLMCall`

### MultiFieldEvaluation Implementation

`MultiFieldEvaluation` enables comparison between multiple variables:
- **Role Descriptions**: Maps each input to a semantic role
- **Format String**: Creates structured prompt with instruction and labeled fields
- **Dynamic Fields**: Builds `formatted_llm_call` with configurable field mappings

### ImageQALoss Implementation

`ImageQALoss` handles multimodal evaluation:
- **Multimodal Support**: Uses `OrderedFieldsMultimodalLLMCall` for image + text inputs
- **Fixed Field Order**: Evaluation Instruction → Question → Image → Answer
- **Forward Method**: Takes `image`, `question`, and `response` Variables

### MultiChoiceTestTime Implementation

`MultiChoiceTestTime` provides test-time evaluation for multiple choice questions:
- **Default System Prompt**: Uses `DEFAULT_TEST_TIME` constant for critical evaluation
- **Format String**: Combines instruction, question, and prediction in structured format
- **Test-Time Focus**: Designed for identifying reasoning errors rather than solving

Sources: [textgrad/loss.py:9-53](), [textgrad/loss.py:54-112](), [textgrad/loss.py:195-229](), [textgrad/loss.py:147-194]()

## Optimization System

The `textgrad/optimizer/optimizer.py` module implements text-based optimizers that update `Variable` content using textual gradients. The optimization system includes both basic and advanced optimizers with different update strategies.

### Optimizer Class Hierarchy

```mermaid
classDiagram
    class Optimizer {
        <<abstract>>
        +List[Variable] parameters
        +__init__(parameters)
        +zero_grad()
        +step()* 
    }
    
    class TextualGradientDescent {
        +EngineLM engine
        +int verbose
        +List[str] constraints
        +List[str] new_variable_tags
        +str optimizer_system_prompt
        +List[str] in_context_examples
        +int gradient_memory
        +Dict gradient_memory_dict
        +__init__(parameters, verbose, engine, constraints, ...)
        +step()
        +_update_prompt(variable) str
        +get_gradient_memory_text(variable) str
        +update_gradient_memory(variable)
    }
    
    class TextualGradientDescentwithMomentum {
        +List momentum_storage
        +int momentum_window
        +bool do_momentum
        +__init__(parameters, engine, momentum_window, ...)
        +step()
        +_update_prompt(variable, momentum_storage_idx) str
        +_update_momentum_storage(variable, momentum_storage_idx)
    }
    
    Optimizer <|-- TextualGradientDescent
    Optimizer <|-- TextualGradientDescentwithMomentum
```

### TextualGradientDescent Implementation

The core optimizer class supports multiple configuration options:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `parameters` | `List[Variable]` | Variables to optimize | Required |
| `engine` | `Union[EngineLM, str]` | Optimizer engine | From `validate_engine_or_get_default()` |
| `verbose` | `int` | Print optimization steps | `0` |
| `constraints` | `List[str]` | Natural language constraints | `None` |
| `new_variable_tags` | `List[str]` | Parse tags for updated content | `["<IMPROVED_VARIABLE>", "</IMPROVED_VARIABLE>"]` |
| `gradient_memory` | `int` | Number of past gradients to retain | `0` |

### Gradient Processing Functions

The module includes utility functions for gradient handling:

- `get_gradient_and_context_text(variable)`: Aggregates gradients with context information
- Uses `GRADIENT_TEMPLATE` and `GRADIENT_MULTIPART_TEMPLATE` for formatting
- Handles both string and multimodal gradient content

### Optimization Step Process

The `step()` method implements the core optimization logic:

1. **Prompt Construction**: Calls `_update_prompt()` with current variable state
2. **LLM Generation**: Uses optimizer engine to generate improved content
3. **Content Parsing**: Extracts new variable value using `new_variable_tags`
4. **Variable Update**: Calls `parameter.set_value(new_value)`
5. **Gradient Memory**: Optionally updates gradient history

### TextualGradientDescentwithMomentum

The momentum variant adds historical context:
- **Momentum Storage**: Maintains `momentum_storage` list for each parameter
- **Window Management**: Limits history to `momentum_window` entries
- **Context Integration**: Includes past values in optimization prompts

Sources: [textgrad/optimizer/optimizer.py:81-194](), [textgrad/optimizer/optimizer.py:196-280](), [textgrad/optimizer/optimizer.py:11-46]()

## Optimization Flow

The TextGrad optimization cycle follows a structured sequence that parallels traditional gradient-based optimization but operates on textual content through LLM evaluations.

### Complete Optimization Sequence

```mermaid
sequenceDiagram
    participant V as Variable
    participant BLLM as BlackboxLLM
    participant TL as TextLoss
    participant BE as backward_engine
    participant TGD as TextualGradientDescent
    participant UE as update_engine
    
    Note over V,UE: Optimization Loop Iteration
    
    V->>BLLM: forward(input_variable)
    BLLM->>+LLMCall: __call__(input_variable)
    LLMCall->>-BLLM: response_variable
    BLLM->>V: return response_variable
    
    V->>TL: forward(response_variable)
    TL->>+LLMCall: __call__(response_variable)
    LLMCall->>-TL: evaluation_variable
    TL->>V: return loss_variable
    
    V->>+BE: loss.backward(engine)
    BE->>BE: build_topo(self)
    BE->>BE: reversed topological order
    loop For each variable in topo order
        BE->>BE: _check_and_reduce_gradients(v, engine)
        BE->>BE: v.grad_fn(backward_engine)
    end
    BE->>-V: gradients populated
    
    V->>+TGD: optimizer.step()
    TGD->>TGD: _update_prompt(parameter)
    TGD->>+UE: engine(prompt, system_prompt)
    UE->>-TGD: improved_text
    TGD->>TGD: parse new_variable_tags
    TGD->>V: parameter.set_value(new_value)
    TGD->>-V: parameter updated
```

### Gradient Computation Process

The `backward()` method in `Variable` implements topological sorting and gradient propagation:

1. **Topological Sort**: Uses `build_topo()` to order variables in dependency sequence
2. **Gradient Initialization**: Resets `gradients` set for root variable
3. **Backward Pass**: Iterates through variables in reverse topological order
4. **Gradient Reduction**: Calls `_check_and_reduce_gradients()` for gradient aggregation
5. **Function Execution**: Invokes `grad_fn()` if present for chain rule application

### Engine Configuration Requirements

The optimization process requires proper engine configuration:

- **Backward Engine**: Set via `SingletonBackwardEngine` or passed to `backward()`
- **Optimizer Engine**: Configured in `TextualGradientDescent` constructor
- **Engine Validation**: Uses `validate_engine_or_get_default()` for resolution

### Error Handling and Parsing

The optimization system includes robust error handling:

- **Tag Parsing**: Extracts content between `new_variable_tags` using string splitting
- **IndexError Handling**: Provides detailed error messages for parsing failures
- **Engine Resolution**: Multiple fallback mechanisms for engine configuration

Sources: [textgrad/variable.py:151-190](), [textgrad/optimizer/optimizer.py:168-194](), [textgrad/optimizer/optimizer.py:176-186]()

## Component Relationships

The following diagram illustrates how TextGrad's core components connect to the broader architecture:

```mermaid
graph TD
    subgraph "Core Components"
        V["Variable"]
        BLLM["BlackboxLLM"]
        TL["TextLoss"]
        TGD["TextualGradientDescent"]
    end
    
    subgraph "Engine System"
        ES["Engine System"] 
        EF["Engine Factory"]
        SBE["SingletonBackwardEngine"]
    end
    
    subgraph "Applications"
        SO["Solution Optimization"]
        PO["Prompt Optimization"]
        CO["Code Optimization"]
        MM["Multimodal QA"]
    end
    
    V --> BLLM
    V --> TL
    V --> TGD
    BLLM --> ES
    TL --> ES
    TGD --> ES
    ES --> EF
    ES --> SBE
    
    BLLM --> SO
    BLLM --> PO
    BLLM --> CO
    BLLM --> MM
    TL --> SO
    TL --> PO
    TL --> CO
    TL --> MM
    TGD --> SO
    TGD --> PO
    TGD --> CO
    TGD --> MM
```

Sources: [README.md:82-146]()

TextGrad's core components are designed to work together seamlessly while maintaining a level of abstraction from the specific LLM engines. This architecture allows for flexibility in which engines are used while providing a consistent interface for text optimization.

---

# Page: Variable System

# Variable System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_basics.py](tests/test_basics.py)
- [textgrad/tasks/base.py](textgrad/tasks/base.py)
- [textgrad/variable.py](textgrad/variable.py)

</details>



## Purpose and Scope

The Variable System is the foundational data representation layer in TextGrad, implementing differentiable variables for text-based optimization. This system provides the core `Variable` class that serves as nodes in computational graphs, enabling gradient-based optimization of textual content through Large Language Models (LLMs).

This document covers the `Variable` class implementation, computational graph construction, gradient tracking mechanisms, and multimodal data handling. For information about loss functions that operate on variables, see [Loss Functions](#2.2). For details about optimizers that update variables, see [Optimization (TGD)](#2.4).

## Core Variable Class

The `Variable` class in [textgrad/variable.py:11-81]() represents the fundamental unit of computation in TextGrad. Each Variable instance encapsulates textual or image data along with metadata necessary for gradient-based optimization.

### Variable Class Structure

```mermaid
classDiagram
    class Variable {
        +str|bytes value
        +str role_description
        +bool requires_grad
        +Set~Variable~ predecessors
        +Set~Variable~ gradients
        +Dict gradients_context
        +Function grad_fn
        +List _reduce_meta
        +__init__(value, image_path, predecessors, requires_grad, role_description)
        +__add__(to_add) Variable
        +backward(engine)
        +get_gradient_text() str
        +get_short_value(n_words_offset) str
        +set_grad_fn(grad_fn)
        +reset_gradients()
        +generate_graph(print_gradients) Digraph
    }
    
    class EngineLM {
        <<interface>>
        +generate(prompt, system_prompt)
        +__call__(prompt, system_prompt)
    }
    
    Variable --> EngineLM : uses for backward()
    Variable "0..*" --> "0..*" Variable : predecessors
    Variable "0..*" --> "0..*" Variable : gradients
```

### Variable Initialization

Variables support multiple data types and configurations:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `value` | `str\|bytes\|int` | The content of the variable | No (default: "") |
| `image_path` | `str` | Path or URL to image file | No (default: "") |
| `predecessors` | `List[Variable]` | Parent nodes in computation graph | No (default: None) |
| `requires_grad` | `bool` | Whether to compute gradients | No (default: True) |
| `role_description` | `str` | Semantic description of variable's role | Yes |

The constructor [textgrad/variable.py:12-81]() handles type conversion, validates inputs, and manages image data loading from files or URLs.

**Sources:** [textgrad/variable.py:11-81](), [tests/test_basics.py:145-159]()

## Computational Graph Structure

Variables form directed acyclic graphs (DAGs) where edges represent computational dependencies. The graph structure enables automatic differentiation through backpropagation.

### Graph Construction and Traversal

```mermaid
graph TB
    subgraph "Computational Graph Operations"
        Variable1["Variable(value='input', role='prompt')"]
        Variable2["Variable(value='response', role='llm_output')"]
        Variable3["Variable(value='combined', role='final_result')"]
        
        Variable1 --> Variable2
        Variable1 --> Variable3
        Variable2 --> Variable3
    end
    
    subgraph "Topological Ordering"
        build_topo["build_topo(v)"]
        topo_list["topo = []"]
        visited_set["visited = set()"]
        
        build_topo --> topo_list
        build_topo --> visited_set
    end
    
    subgraph "Backward Pass"
        backward_method["Variable.backward(engine)"]
        grad_computation["_check_and_reduce_gradients()"]
        grad_fn_execution["v.grad_fn(backward_engine)"]
        
        backward_method --> grad_computation
        grad_computation --> grad_fn_execution
    end
```

The topological ordering algorithm [textgrad/variable.py:172-178]() ensures correct gradient flow during backpropagation. Each variable maintains references to its `predecessors` and can accumulate `gradients` from multiple sources.

**Sources:** [textgrad/variable.py:168-190](), [textgrad/variable.py:222-236]()

## Gradient System

The gradient system implements automatic differentiation for textual content using LLMs as differentiable functions.

### Gradient Accumulation and Reduction

```mermaid
flowchart TD
    Variable_gradients["Variable.gradients: Set[Variable]"]
    gradients_context["Variable.gradients_context: Dict[Variable, str]"]
    
    subgraph "Gradient Operations"
        get_gradient_text["get_gradient_text()"]
        reset_gradients["reset_gradients()"]
        backward_pass["backward(engine)"]
    end
    
    subgraph "Gradient Reduction"
        check_reduce["_check_and_reduce_gradients()"]
        reduce_meta["Variable._reduce_meta"]
        id_to_gradient_set["id_to_gradient_set"]
        reduction_op["id_to_op[group_id](gradients, engine)"]
    end
    
    Variable_gradients --> get_gradient_text
    Variable_gradients --> check_reduce
    reduce_meta --> check_reduce
    check_reduce --> id_to_gradient_set
    id_to_gradient_set --> reduction_op
    
    backward_pass --> check_reduce
```

The gradient reduction mechanism [textgrad/variable.py:282-322]() groups gradients by reduction identifiers and applies operations like averaging to consolidate feedback from multiple sources.

**Sources:** [textgrad/variable.py:146-149](), [textgrad/variable.py:282-322](), [textgrad/variable.py:113-117]()

## Multimodal Support

Variables support both textual and image data through a unified interface, enabling multimodal optimization tasks.

### Data Type Handling

The Variable constructor handles multiple input formats:

- **Text data**: String values stored directly in `value` attribute
- **Image data**: Binary data loaded from file paths or URLs
- **Integer data**: Automatically converted to string representation
- **NumPy types**: Converted to native Python types when available

Image loading [textgrad/variable.py:62-69]() supports both local file paths and HTTP URLs, automatically downloading and storing image content as bytes.

**Sources:** [textgrad/variable.py:44-69](), [tests/test_basics.py:201-250]()

## Variable Operations

Variables support arithmetic operations and functional transformations that maintain gradient tracking through the computation graph.

### Addition and Summation

```mermaid
graph LR
    subgraph "Variable Addition"
        var1["Variable A"]
        var2["Variable B"] 
        add_op["__add__()"]
        result["Variable(A.value + B.value)"]
        
        var1 --> add_op
        var2 --> add_op
        add_op --> result
    end
    
    subgraph "Gradient Function"
        set_grad_fn["result.set_grad_fn()"]
        backward_idempotent["_backward_idempotent()"]
        
        result --> set_grad_fn
        set_grad_fn --> backward_idempotent
    end
    
    subgraph "Predecessors"
        predecessors["result.predecessors = [A, B]"]
        requires_grad["result.requires_grad = A.requires_grad | B.requires_grad"]
        
        result --> predecessors
        result --> requires_grad
    end
```

The `__add__` method [textgrad/variable.py:88-108]() creates new Variables with combined values and establishes predecessor relationships. The `_backward_idempotent` function [textgrad/variable.py:325-367]() handles gradient backpropagation for summation operations.

**Sources:** [textgrad/variable.py:88-108](), [textgrad/variable.py:325-367](), [tests/test_basics.py:160-170]()

## Graph Visualization

Variables provide built-in computation graph visualization using Graphviz, enabling inspection of complex optimization processes.

### Visualization Features

The `generate_graph` method [textgrad/variable.py:191-279]() creates visual representations with:

- **Node information**: Variable values, roles, and gradient functions
- **Edge relationships**: Predecessor connections in the computation graph  
- **Gradient display**: Optional gradient text visualization
- **Metadata**: Reduction metadata and function names

The visualization uses topological ordering to ensure proper graph layout and includes text wrapping for readability.

**Sources:** [textgrad/variable.py:191-279]()

## Integration with TextGrad Ecosystem

The Variable System interfaces with other TextGrad components through well-defined protocols:

```mermaid
graph TB
    subgraph "Variable System Core"
        Variable["Variable"]
        grad_fn["Variable.grad_fn"]
        predecessors["Variable.predecessors"]
        gradients["Variable.gradients"]
    end
    
    subgraph "Loss Functions"
        TextLoss["TextLoss"]
        ImageQALoss["ImageQALoss"] 
        MultiFieldEvaluation["MultiFieldEvaluation"]
    end
    
    subgraph "Optimizers"
        TextualGradientDescent["TextualGradientDescent"]
        TGDMomentum["TGD with Momentum"]
    end
    
    subgraph "Engine System"
        EngineLM["EngineLM"]
        SingletonBackwardEngine["SingletonBackwardEngine"]
        get_engine["get_engine()"]
    end
    
    subgraph "Autograd Operations"
        LLMCall["LLMCall"]
        FormattedLLMCall["FormattedLLMCall"]
        MultimodalLLMCall["MultimodalLLMCall"]
    end
    
    Variable --> TextLoss
    Variable --> ImageQALoss
    Variable --> MultiFieldEvaluation
    
    TextualGradientDescent --> Variable
    TGDMomentum --> Variable
    
    Variable --> EngineLM
    SingletonBackwardEngine --> EngineLM
    
    LLMCall --> Variable
    FormattedLLMCall --> Variable
    MultimodalLLMCall --> Variable
    
    grad_fn --> LLMCall
    grad_fn --> FormattedLLMCall
```

Variables serve as the data interchange format between all TextGrad components, maintaining gradient information and computational relationships throughout the optimization process.

**Sources:** [textgrad/variable.py:1-10](), [textgrad/variable.py:151-167](), [tests/test_basics.py:7-11]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/loss.py](textgrad/loss.py)
- [textgrad/model.py](textgrad/model.py)
- [textgrad/optimizer/optimizer.py](textgrad/optimizer/optimizer.py)

</details>



This document covers the loss function system in TextGrad, which provides evaluation mechanisms for optimizing textual variables. Loss functions serve as the feedback mechanism in TextGrad's optimization loop, generating gradients for the `TextualGradientDescent` optimizer through LLM-based evaluation.

For information about the Variable system that loss functions operate on, see [Variable System](#2.1). For optimization algorithms that consume loss function outputs, see [Optimization (TGD)](#2.4). For multimodal evaluation workflows, see [Multimodal Workflows](#4.3).

## Loss Function Architecture

TextGrad's loss functions are implemented as `Module` subclasses that integrate with the autograd system. All loss functions follow a common pattern of accepting `Variable` inputs and producing evaluation feedback through LLM calls.

```mermaid
graph TB
    subgraph "Loss Function Base Architecture"
        Module["Module (autograd.function)"]
        Variable["Variable"]
        EngineLM["EngineLM"]
        SingletonBackwardEngine["SingletonBackwardEngine"]
    end
    
    subgraph "Core Loss Functions"
        TextLoss["TextLoss"]
        MultiFieldEvaluation["MultiFieldEvaluation"] 
        ImageQALoss["ImageQALoss"]
        MultiChoiceTestTime["MultiChoiceTestTime"]
    end
    
    subgraph "LLM Call Types"
        LLMCall["LLMCall"]
        FormattedLLMCall["FormattedLLMCall"]
        OrderedFieldsMultimodalLLMCall["OrderedFieldsMultimodalLLMCall"]
    end
    
    Module --> TextLoss
    Module --> MultiFieldEvaluation
    Module --> ImageQALoss
    Module --> MultiChoiceTestTime
    
    TextLoss --> LLMCall
    MultiFieldEvaluation --> FormattedLLMCall
    ImageQALoss --> OrderedFieldsMultimodalLLMCall
    MultiChoiceTestTime --> FormattedLLMCall
    
    Variable --> TextLoss
    Variable --> MultiFieldEvaluation
    Variable --> ImageQALoss
    
    EngineLM --> LLMCall
    EngineLM --> FormattedLLMCall
    EngineLM --> OrderedFieldsMultimodalLLMCall
    
    SingletonBackwardEngine --> EngineLM
```

Sources: [textgrad/loss.py:1-229](), [textgrad/autograd/__init__.py:4-5]()

## Engine Integration Pattern

All loss functions follow a consistent engine resolution pattern that supports both explicit engine specification and singleton backward engine fallback.

```mermaid
graph LR
    subgraph "Engine Resolution Flow"
        Constructor["Loss Function Constructor"]
        EngineParam["engine parameter"]
        SingletonCheck["SingletonBackwardEngine().get_engine()"]
        GetEngine["get_engine(engine_string)"]
        EngineLMInstance["EngineLM instance"]
    end
    
    Constructor --> EngineParam
    EngineParam -->|"engine=None"| SingletonCheck
    EngineParam -->|"engine=string"| GetEngine
    EngineParam -->|"engine=EngineLM"| EngineLMInstance
    SingletonCheck --> EngineLMInstance
    GetEngine --> EngineLMInstance
```

Sources: [textgrad/loss.py:35-41](), [textgrad/loss.py:80-86](), [textgrad/loss.py:171-177](), [textgrad/loss.py:202-208]()

## TextLoss

`TextLoss` provides basic text evaluation functionality using a system prompt and LLM engine. It's the simplest loss function for single-variable evaluation.

| Component | Type | Purpose |
|-----------|------|---------|
| `eval_system_prompt` | `Variable` or `str` | Evaluation instruction for the LLM |
| `engine` | `EngineLM` or `str` | LLM engine for evaluation |
| `llm_call` | `LLMCall` | Handles the actual LLM interaction |

```mermaid
graph TB
    subgraph "TextLoss Implementation"
        TextLossClass["TextLoss"]
        EvalSystemPrompt["eval_system_prompt: Variable"]
        Engine["engine: EngineLM"]
        LLMCallInstance["llm_call: LLMCall"]
    end
    
    subgraph "Forward Method Flow"
        ForwardMethod["forward(instance: Variable)"]
        LLMCallExecution["llm_call(instance)"]
        ReturnResult["Return: Variable"]
    end
    
    TextLossClass --> EvalSystemPrompt
    TextLossClass --> Engine
    TextLossClass --> LLMCallInstance
    
    ForwardMethod --> LLMCallExecution
    LLMCallExecution --> ReturnResult
    
    LLMCallInstance --> LLMCallExecution
```

Sources: [textgrad/loss.py:9-52]()

## MultiFieldEvaluation

`MultiFieldEvaluation` enables comparison of multiple variables with structured formatting. It uses `FormattedLLMCall` to handle complex input layouts with role descriptions.

| Component | Type | Purpose |
|-----------|------|---------|
| `evaluation_instruction` | `Variable` | Base evaluation instruction |
| `role_descriptions` | `List[str]` | Role descriptions for each input variable |
| `format_string` | `str` | Template for structuring the evaluation prompt |
| `formatted_llm_call` | `FormattedLLMCall` | Handles structured LLM calls |

```mermaid
graph TB
    subgraph "MultiFieldEvaluation Structure"
        MultiFieldClass["MultiFieldEvaluation"]
        EvalInstruction["evaluation_instruction: Variable"]
        RoleDescriptions["role_descriptions: List[str]"]
        FormatString["format_string: str"]
        FormattedLLMCallInstance["formatted_llm_call: FormattedLLMCall"]
    end
    
    subgraph "Format String Construction"
        FormatStringItems["format_string_items: List[str]"]
        InstructionTemplate['"{{instruction}}"']
        RoleTemplate['"**{role}**: {{role}}"']
        JoinedFormat["'\\n'.join(format_string_items)"]
    end
    
    MultiFieldClass --> EvalInstruction
    MultiFieldClass --> RoleDescriptions
    MultiFieldClass --> FormatString
    MultiFieldClass --> FormattedLLMCallInstance
    
    RoleDescriptions --> FormatStringItems
    FormatStringItems --> InstructionTemplate
    FormatStringItems --> RoleTemplate
    RoleTemplate --> JoinedFormat
    JoinedFormat --> FormatString
```

Sources: [textgrad/loss.py:54-112]()

## ImageQALoss

`ImageQALoss` handles multimodal evaluation scenarios involving images, questions, and text responses. It uses `OrderedFieldsMultimodalLLMCall` to manage the complex input structure.

| Component | Type | Purpose |
|-----------|------|---------|
| `evaluation_instruction` | `Variable` | Evaluation instruction converted to Variable |
| `system_prompt` | `Variable` | System prompt for multimodal evaluation |
| `multimodal_llm_call` | `OrderedFieldsMultimodalLLMCall` | Handles multimodal inputs |

```mermaid
graph TB
    subgraph "ImageQALoss Components"
        ImageQALossClass["ImageQALoss"]
        EvalInstructionVar["evaluation_instruction: Variable"]
        SystemPromptVar["system_prompt: Variable"]
        MultimodalLLMCall["multimodal_llm_call: OrderedFieldsMultimodalLLMCall"]
    end
    
    subgraph "Forward Method Inputs"
        ImageVar["image: Variable"]
        QuestionVar["question: Variable"] 
        ResponseVar["response: Variable"]
        InputsDict["inputs: Dict"]
    end
    
    subgraph "Ordered Fields Structure"
        Field1['"Evaluation Instruction"']
        Field2['"Question"']
        Field3['"Image"']
        Field4['"Answer"']
    end
    
    ImageQALossClass --> EvalInstructionVar
    ImageQALossClass --> SystemPromptVar
    ImageQALossClass --> MultimodalLLMCall
    
    ImageVar --> InputsDict
    QuestionVar --> InputsDict
    ResponseVar --> InputsDict
    EvalInstructionVar --> InputsDict
    
    Field1 --> MultimodalLLMCall
    Field2 --> MultimodalLLMCall
    Field3 --> MultimodalLLMCall
    Field4 --> MultimodalLLMCall
```

Sources: [textgrad/loss.py:195-229]()

## MultiChoiceTestTime

`MultiChoiceTestTime` provides specialized evaluation for multiple choice questions during test-time optimization. It uses a predefined system prompt for critical analysis.

| Component | Value | Purpose |
|-----------|-------|---------|
| Default System Prompt | `DEFAULT_TEST_TIME` | Pre-configured prompt for test-time evaluation |
| Format String | `"{instruction}\nQuestion: {{question}}\nAnswer by the language model: {{prediction}}"` | Template structure |
| Fields | `{"prediction": None, "question": None}` | Input field mapping |

```mermaid
graph TB
    subgraph "MultiChoiceTestTime Structure"
        MultiChoiceClass["MultiChoiceTestTime"]
        DefaultTestTime["DEFAULT_TEST_TIME: str"]
        TTSystemPrompt["tt_system_prompt: Variable"]
        FormatStringMC["format_string: str"]
        FormattedLLMCallMC["formatted_llm_call: FormattedLLMCall"]
    end
    
    subgraph "Forward Method Processing"
        QuestionStr["question: str"]
        PredictionVar["prediction: Variable"]
        QuestionVariable["question_variable: Variable"]
        InputsDictMC["inputs: Dict"]
    end
    
    MultiChoiceClass --> DefaultTestTime
    DefaultTestTime --> TTSystemPrompt
    MultiChoiceClass --> FormatStringMC
    MultiChoiceClass --> FormattedLLMCallMC
    
    QuestionStr --> QuestionVariable
    QuestionVariable --> InputsDictMC
    PredictionVar --> InputsDictMC
    InputsDictMC --> FormattedLLMCallMC
```

Sources: [textgrad/loss.py:145-194]()

## Usage Patterns

Loss functions integrate with the broader TextGrad optimization workflow through several key patterns:

### Basic Evaluation Pattern
```python
# Create loss function
loss_fn = TextLoss(evaluation_instruction, engine)

# Evaluate variable
result = loss_fn(variable_to_evaluate)
```

### Multi-Variable Comparison Pattern
```python
# Create multi-field evaluator
evaluator = MultiFieldEvaluation(
    evaluation_instruction,
    role_descriptions=["prediction", "ground_truth"],
    engine=engine
)

# Compare variables
result = evaluator([prediction_var, ground_truth_var])
```

### Multimodal Evaluation Pattern
```python
# Create image QA loss
loss_fn = ImageQALoss(evaluation_instruction, engine)

# Evaluate multimodal inputs
result = loss_fn(image_var, question_var, response_var)
```

Sources: [textgrad/loss.py:22-29](), [textgrad/loss.py:75-76](), [textgrad/loss.py:220-229]()

---

# Page: BlackboxLLM

# BlackboxLLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/loss.py](textgrad/loss.py)
- [textgrad/model.py](textgrad/model.py)
- [textgrad/optimizer/optimizer.py](textgrad/optimizer/optimizer.py)

</details>



The `BlackboxLLM` class provides a modular wrapper for Large Language Model interactions within the TextGrad framework. It serves as a differentiable neural network module that can be integrated into computational graphs for text optimization.

This page covers the `BlackboxLLM` wrapper class specifically. For information about the underlying engine implementations, see [Engine System](#3). For details about the Variable system that BlackboxLLM operates on, see [Variable System](#2.1). For optimization of BlackboxLLM parameters, see [Optimization (TGD)](#2.4).

## Architecture Overview

```mermaid
graph TB
    subgraph "TextGrad Core Framework"
        Variable["Variable<br/>Text content + gradients"]
        Module["Module<br/>Base class for differentiable components"]
        LLMCall["LLMCall<br/>Autograd function for LLM operations"]
    end
    
    subgraph "BlackboxLLM Implementation"
        BlackboxLLM["BlackboxLLM<br/>Module wrapper for LLM"]
        SystemPrompt["system_prompt: Variable<br/>Optional system prompt parameter"]
        Engine["engine: EngineLM<br/>LLM backend engine"]
    end
    
    subgraph "Engine System"
        EngineLM["EngineLM<br/>Abstract base class"]
        GetEngine["get_engine()<br/>Factory function"]
        SingletonBackwardEngine["SingletonBackwardEngine<br/>Global engine configuration"]
    end
    
    Module --> BlackboxLLM
    BlackboxLLM --> SystemPrompt
    BlackboxLLM --> Engine
    BlackboxLLM --> LLMCall
    
    Variable --> SystemPrompt
    Variable --> LLMCall
    LLMCall --> Variable
    
    GetEngine --> Engine
    SingletonBackwardEngine --> Engine
    EngineLM --> Engine
    
    Engine --> LLMCall
```

Sources: [textgrad/model.py:8-52](), [textgrad/autograd/__init__.py](), [textgrad/engine/__init__.py]()

## Class Structure

The `BlackboxLLM` class extends the `Module` base class to provide a standardized interface for LLM operations within the TextGrad computational graph.

### Class Definition and Initialization

```mermaid
classDiagram
    class Module {
        <<abstract>>
        +forward()
        +parameters()
    }
    
    class BlackboxLLM {
        -engine: EngineLM
        -system_prompt: Variable
        -llm_call: LLMCall
        +__init__(engine, system_prompt)
        +forward(x: Variable) Variable
        +parameters() List[Variable]
    }
    
    class LLMCall {
        -engine: EngineLM
        -system_prompt: Variable
        +__call__(input: Variable) Variable
    }
    
    class Variable {
        +value: str
        +requires_grad: bool
        +role_description: str
    }
    
    Module <|-- BlackboxLLM
    BlackboxLLM --> LLMCall
    BlackboxLLM --> Variable
    LLMCall --> Variable
```

Sources: [textgrad/model.py:8-28](), [textgrad/autograd/function.py]()

### Initialization Parameters

The `BlackboxLLM` constructor accepts two main parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `engine` | `Union[EngineLM, str]` | `None` | LLM engine instance or engine name string |
| `system_prompt` | `Union[Variable, str]` | `None` | Optional system prompt for the LLM |

The initialization process follows this logic:

```mermaid
flowchart TD
    Start["BlackboxLLM.__init__()"] --> CheckEngine{"engine provided?"}
    CheckEngine -->|No| CheckSingleton{"SingletonBackwardEngine<br/>has engine?"}
    CheckEngine -->|Yes| ProcessEngine["Process engine parameter"]
    
    CheckSingleton -->|No| RaiseError["Raise Exception:<br/>No engine provided"]
    CheckSingleton -->|Yes| UseSingleton["Use SingletonBackwardEngine.get_engine()"]
    
    ProcessEngine --> IsString{"engine is string?"}
    UseSingleton --> SetEngine["Set self.engine"]
    
    IsString -->|Yes| GetEngineCall["Call get_engine(engine)"]
    IsString -->|No| SetEngine
    GetEngineCall --> SetEngine
    
    SetEngine --> ProcessSystemPrompt["Process system_prompt parameter"]
    ProcessSystemPrompt --> CreateLLMCall["Create LLMCall instance"]
    CreateLLMCall --> End["Initialization complete"]
    
    RaiseError --> End
```

Sources: [textgrad/model.py:18-28](), [textgrad/config.py]()

## Core Methods

### Forward Pass

The `forward` method performs the actual LLM inference by delegating to the internal `LLMCall` instance:

```python
def forward(self, x: Variable) -> Variable:
    return self.llm_call(x)
```

This method:
- Accepts a `Variable` containing the input text
- Passes it through the configured `LLMCall` autograd function
- Returns a new `Variable` with the LLM's response
- Maintains gradient tracking for optimization

Sources: [textgrad/model.py:42-51]()

### Parameter Management

The `parameters` method returns trainable parameters for optimization:

```python
def parameters(self):
    params = []
    if self.system_prompt:
        params.append(self.system_prompt)
    return params
```

This enables the `system_prompt` to be optimized using TextGrad optimizers when `requires_grad=True`.

Sources: [textgrad/model.py:30-40]()

## Integration with Engine System

```mermaid
graph LR
    subgraph "Engine Resolution"
        Input["engine parameter<br/>(str or EngineLM or None)"]
        Resolver{"Resolution Logic"}
        SingletonCheck["SingletonBackwardEngine.get_engine()"]
        GetEngineFactory["get_engine(engine_name)"]
        EngineInstance["EngineLM instance"]
    end
    
    subgraph "BlackboxLLM Usage"
        BlackboxLLM["BlackboxLLM instance"]
        LLMCall["LLMCall(engine, system_prompt)"]
        Forward["forward(Variable) -> Variable"]
    end
    
    Input --> Resolver
    Resolver -->|None| SingletonCheck
    Resolver -->|str| GetEngineFactory
    Resolver -->|EngineLM| EngineInstance
    
    SingletonCheck --> EngineInstance
    GetEngineFactory --> EngineInstance
    
    EngineInstance --> BlackboxLLM
    BlackboxLLM --> LLMCall
    LLMCall --> Forward
```

Sources: [textgrad/model.py:18-24](), [textgrad/engine/__init__.py](), [textgrad/config.py]()

## System Prompt Handling

The `system_prompt` parameter can be provided as either a string or `Variable`:

| Input Type | Processing | Result |
|------------|------------|---------|
| `str` | Wrapped in `Variable` with `requires_grad=False` | Non-trainable system prompt |
| `Variable` | Used directly | Respects existing `requires_grad` setting |
| `None` | No system prompt | LLM uses default behavior |

When a string is provided, it's automatically converted to a `Variable` with the role description "system prompt for the language model".

Sources: [textgrad/model.py:25-27]()

## Usage Patterns

### Basic LLM Wrapper

```python
# Using with engine string
llm = BlackboxLLM(engine="gpt-4o", system_prompt="You are a helpful assistant.")

# Using with engine instance  
engine = get_engine("gpt-4o")
llm = BlackboxLLM(engine=engine)

# Using global backward engine
set_backward_engine("gpt-4o") 
llm = BlackboxLLM()  # Uses global engine
```

### Integration with Optimization

```python
# Trainable system prompt
system_prompt = Variable("You are a helpful assistant.", requires_grad=True)
llm = BlackboxLLM(engine="gpt-4o", system_prompt=system_prompt)

# Get parameters for optimizer
optimizer = TextualGradientDescent(llm.parameters())
```

### Forward Pass Usage

```python
input_text = Variable("What is machine learning?", requires_grad=True)
response = llm(input_text)  # Calls forward() method
```

Sources: [textgrad/model.py:8-52](), [textgrad/optimizer/optimizer.py]()

## Error Handling

The `BlackboxLLM` class includes robust error handling for engine configuration:

```mermaid
graph TD
    Init["BlackboxLLM.__init__()"] --> EngineCheck{"Engine provided?"}
    EngineCheck -->|No| SingletonCheck{"SingletonBackwardEngine<br/>configured?"}
    EngineCheck -->|Yes| ValidEngine["Valid engine"]
    
    SingletonCheck -->|No| Exception["Exception:<br/>'No engine provided...'"]
    SingletonCheck -->|Yes| UseSingleton["Use singleton engine"]
    
    UseSingleton --> ValidEngine
    ValidEngine --> Success["Successful initialization"]
    
    Exception --> Failure["Initialization failed"]
```

The error message provides clear guidance: "Either provide an engine as the argument to this call, or use `textgrad.set_backward_engine(engine)` to set the backward engine."

Sources: [textgrad/model.py:18-21](), [textgrad/config.py]()

---

# Page: Optimization (TGD)

# Optimization (TGD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/loss.py](textgrad/loss.py)
- [textgrad/model.py](textgrad/model.py)
- [textgrad/optimizer/optimizer.py](textgrad/optimizer/optimizer.py)

</details>



This document covers TextGrad's optimization system, specifically the TextualGradientDescent (TGD) optimizer and related components. The optimization system enables gradient-based updates to textual parameters using LLM feedback. For information about loss function implementations that work with these optimizers, see [Loss Functions](#2.2). For details about the Variable system that provides the optimization targets, see [Variable System](#2.1).

## Core Optimization Architecture

The optimization system is built around an abstract `Optimizer` base class that defines the interface for all TextGrad optimizers. The primary implementation is `TextualGradientDescent`, with an extended version supporting momentum.

```mermaid
classDiagram
    class Optimizer {
        <<abstract>>
        +List~Variable~ parameters
        +__init__(parameters)
        +zero_grad()
        +step()* 
    }
    
    class TextualGradientDescent {
        +EngineLM engine
        +int verbose
        +List~str~ constraints
        +str optimizer_system_prompt
        +List~str~ new_variable_tags
        +List~str~ in_context_examples
        +int gradient_memory
        +dict gradient_memory_dict
        +__init__(parameters, engine, constraints, ...)
        +step()
        +_update_prompt(variable)
        +get_gradient_memory_text(variable)
        +update_gradient_memory(variable)
    }
    
    class TextualGradientDescentwithMomentum {
        +List~list~ momentum_storage
        +int momentum_window
        +bool do_momentum
        +__init__(engine, parameters, momentum_window, ...)
        +step()
        +_update_prompt(variable, momentum_storage_idx)
        +_update_momentum_storage(variable, momentum_storage_idx)
    }
    
    class Variable {
        +str value
        +bool requires_grad
        +set gradients
        +dict gradients_context
        +set_value(new_value)
        +get_gradient_text()
        +get_role_description()
    }
    
    Optimizer <|-- TextualGradientDescent
    Optimizer <|-- TextualGradientDescentwithMomentum
    TextualGradientDescent --> Variable : optimizes
    TextualGradientDescentwithMomentum --> Variable : optimizes
```

Sources: [textgrad/optimizer/optimizer.py:48-280]()

## TextualGradientDescent Implementation

The `TextualGradientDescent` class implements the core optimization logic for updating textual parameters based on gradient feedback from LLMs. It constructs optimization prompts that include the current parameter value, gradient information, constraints, and context.

### Core Configuration

| Parameter | Type | Purpose |
|-----------|------|---------|
| `parameters` | `List[Variable]` | Variables to optimize |
| `engine` | `Union[EngineLM, str]` | LLM engine for generating updates |
| `verbose` | `int` | Verbosity level for logging |
| `constraints` | `List[str]` | Natural language constraints |
| `new_variable_tags` | `List[str]` | Tags to extract updated values |
| `gradient_memory` | `int` | Number of past gradients to retain |

The optimizer validates that all parameters contain string values, as multimodal content updates are not yet supported:

```python
if type(parameter.value) != str:
    raise NotImplementedError(f"We cannot yet update multimodal content...")
```

Sources: [textgrad/optimizer/optimizer.py:81-124]()

### Optimization Flow

```mermaid
flowchart TD
    A["step()"] --> B["For each parameter"]
    B --> C["_update_prompt(parameter)"]
    C --> D["get_gradient_and_context_text(variable)"]
    D --> E["Construct TGD prompt with:<br/>• Current value<br/>• Gradient feedback<br/>• Constraints<br/>• Context examples"]
    E --> F["engine(prompt, system_prompt)"]
    F --> G["Extract new value using tags"]
    G --> H["parameter.set_value(new_value)"]
    H --> I["Update gradient memory if enabled"]
    I --> J["Next parameter or complete"]
    
    G --> K["IndexError if extraction fails"]
    K --> L["Log error and raise exception"]
```

Sources: [textgrad/optimizer/optimizer.py:168-194]()

## Gradient Processing

The `get_gradient_and_context_text()` function aggregates gradient information from a Variable's gradient set, handling both simple string gradients and complex multimodal contexts.

### Gradient Aggregation Process

```mermaid
flowchart TD
    A["get_gradient_and_context_text(variable)"] --> B["Initialize gradient_content = []"]
    B --> C["For each gradient in variable.gradients"]
    C --> D{"gradients_context[g] is None?"}
    
    D -->|Yes| E["Add g.value directly"]
    D -->|No| F["Get context from gradients_context[g]"]
    
    F --> G{"context['context'] type check"}
    G -->|str| H["Format with GRADIENT_TEMPLATE"]
    G -->|list| I["Format with GRADIENT_MULTIPART_TEMPLATE<br/>Extend with context list + prompt"]
    G -->|other| J["Raise ValueError"]
    
    E --> K["Continue to next gradient"]
    H --> K
    I --> K
    K --> L{"More gradients?"}
    L -->|Yes| C
    L -->|No| M{"All content is strings?"}
    
    M -->|Yes| N["Return '\\n'.join(gradient_content)"]
    M -->|No| O["Return gradient_content list"]
```

The function supports two gradient templates:
- `GRADIENT_TEMPLATE`: For simple string contexts
- `GRADIENT_MULTIPART_TEMPLATE`: For multimodal content with image/text combinations

Sources: [textgrad/optimizer/optimizer.py:11-46]()

## Momentum-based Optimization

`TextualGradientDescentwithMomentum` extends the base optimizer with historical context, maintaining a sliding window of past parameter values and their corresponding gradients.

### Momentum Storage Structure

The momentum system maintains a `momentum_storage` list where each parameter gets its own history:

```python
self.momentum_storage = [[] for _ in range(len(parameters))]
```

Each entry contains:
- `value`: Past parameter value
- `gradients`: Gradient information at that step

### Momentum Integration

```mermaid
flowchart TD
    A["step()"] --> B["For each parameter with index"]
    B --> C["_update_momentum_storage(parameter, idx)"]
    C --> D{"len(momentum_storage[idx]) >= momentum_window?"}
    D -->|Yes| E["Pop oldest entry"]
    D -->|No| F["Add new entry with current value + gradients"]
    E --> F
    F --> G["_update_prompt(parameter, idx)"]
    G --> H["Build past_values string from momentum_storage"]
    H --> I["Include past steps in optimization prompt"]
    I --> J["Generate and apply update"]
```

Sources: [textgrad/optimizer/optimizer.py:196-280]()

## Integration with Variables and Loss Functions

The optimization system integrates tightly with TextGrad's Variable system and loss functions to create a complete optimization pipeline.

### Variable Requirements

For optimization to work, Variables must:
- Have `requires_grad=True`
- Contain string values (multimodal optimization not yet supported)
- Accumulate gradients in the `gradients` set
- Store gradient context in `gradients_context` dict

### Loss Function Integration

```mermaid
graph LR
    A["Variable<br/>(requires_grad=True)"] --> B["Loss Function<br/>(TextLoss, ImageQALoss, etc.)"]
    B --> C["Backward Pass<br/>(gradient computation)"]
    C --> D["Variable.gradients<br/>updated"]
    D --> E["Optimizer.step()<br/>(TGD update)"]
    E --> F["Variable.value<br/>updated"]
    F --> A
```

The optimizer accesses gradient information through:
- `variable.gradients`: Set of gradient Variables
- `variable.gradients_context`: Context dict for each gradient
- `variable.get_gradient_text()`: Aggregated gradient text

Sources: [textgrad/optimizer/optimizer.py:11-46](), [textgrad/optimizer/optimizer.py:143-166]()

## Prompt Construction and Engine Integration

The optimization system constructs detailed prompts using the `construct_tgd_prompt()` function from optimizer prompts, which supports various optimization modes:

- **Constrained optimization**: Includes natural language constraints
- **In-context examples**: Provides examples of good optimizations
- **Gradient memory**: Includes historical gradient information
- **Momentum**: Incorporates past parameter values

The system uses configurable tags (default: `<IMPROVED_VARIABLE>`, `</IMPROVED_VARIABLE>`) to extract the updated parameter value from the LLM response, with robust error handling for malformed responses.

Sources: [textgrad/optimizer/optimizer.py:8](), [textgrad/optimizer/optimizer.py:176-186]()

---

# Page: Engine System

# Engine System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/config.py](textgrad/config.py)
- [textgrad/engine/__init__.py](textgrad/engine/__init__.py)
- [textgrad/engine/groq.py](textgrad/engine/groq.py)

</details>



The Engine System provides TextGrad's interface layer to various Large Language Model (LLM) providers and local model deployments. It implements a factory pattern for engine instantiation, manages global engine configuration through a singleton pattern, and abstracts different provider APIs behind a common interface.

This system handles the creation, configuration, and lifecycle management of LLM engines that power TextGrad's automatic differentiation capabilities. For information about how engines are used within loss functions and optimization, see [Loss Functions](#2.2) and [Optimization (TGD)](#2.4).

## Engine Factory Architecture

The core of the Engine System is the `get_engine()` factory function that routes engine requests to appropriate provider implementations based on naming conventions and prefixes.

```mermaid
graph TB
    Client["Client Code"] --> get_engine["get_engine(engine_name, **kwargs)"]
    get_engine --> shortcuts["__ENGINE_NAME_SHORTCUTS__"]
    get_engine --> validation["Parameter Validation"]
    
    validation --> experimental["experimental: prefix"]
    validation --> azure["azure- prefix"] 
    validation --> gpt["gpt-4/gpt-3.5 patterns"]
    validation --> claude["claude patterns"]
    validation --> gemini["gemini patterns"]
    validation --> together["together patterns"]
    validation --> cohere["command patterns"]
    validation --> ollama["ollama- prefix"]
    validation --> vllm["vllm patterns"]
    validation --> groq["groq patterns"]
    
    experimental --> LiteLLMEngine["LiteLLMEngine"]
    azure --> AzureChatOpenAI["AzureChatOpenAI"]
    gpt --> ChatOpenAI["ChatOpenAI"]
    claude --> ChatAnthropic["ChatAnthropic"]
    gemini --> ChatGemini["ChatGemini"]
    together --> ChatTogether["ChatTogether"]
    cohere --> ChatCohere["ChatCohere"]
    ollama --> ollama_openai["ChatOpenAI with OLLAMA_BASE_URL"]
    vllm --> ChatVLLM["ChatVLLM"]
    groq --> ChatGroq["ChatGroq"]
    
    get_engine --> multimodal_check["_check_if_multimodal()"]
    multimodal_check --> is_multimodal["is_multimodal flag"]
```

**Engine Name Resolution Flow**

Sources: [textgrad/engine/__init__.py:31-84]()

The factory function performs several resolution steps:

1. **Shortcut Resolution**: Maps friendly names to full model identifiers using `__ENGINE_NAME_SHORTCUTS__`
2. **Parameter Validation**: Validates provider-specific parameters like `seed` and `cache`
3. **Prefix Routing**: Routes to appropriate provider based on engine name patterns
4. **Multimodal Detection**: Determines multimodal capabilities from `__MULTIMODAL_ENGINES__` list

## Engine Management System

TextGrad uses a singleton pattern to manage the global backward engine used for gradient computation across the framework.

```mermaid
graph TB
    subgraph "Singleton Management"
        SingletonBackwardEngine["SingletonBackwardEngine"]
        instance["_instance (class variable)"]
        engine_attr["engine: EngineLM"]
    end
    
    subgraph "Public Interface"
        set_backward_engine["set_backward_engine(engine, override=False)"]
        validate_engine_or_get_default["validate_engine_or_get_default(engine)"]
    end
    
    subgraph "Instance Methods"
        set_engine["set_engine(engine, override=False)"]
        get_engine_method["get_engine()"]
    end
    
    Client --> set_backward_engine
    Client --> validate_engine_or_get_default
    
    set_backward_engine --> SingletonBackwardEngine
    validate_engine_or_get_default --> SingletonBackwardEngine
    
    SingletonBackwardEngine --> set_engine
    SingletonBackwardEngine --> get_engine_method
    
    set_engine --> engine_attr
    get_engine_method --> engine_attr
    
    instance --> SingletonBackwardEngine
```

**Singleton Engine Management**

Sources: [textgrad/config.py:4-60]()

The `SingletonBackwardEngine` class ensures only one global engine instance exists:

- **Creation**: Uses `__new__` method to enforce singleton pattern
- **Engine Setting**: `set_engine()` with optional override protection
- **Engine Retrieval**: `get_engine()` returns the current global engine
- **Validation**: `validate_engine_or_get_default()` ensures an engine is available

## Base Engine Architecture

All engine implementations inherit from abstract base classes that define the common interface and provide optional caching capabilities.

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        EngineLM["EngineLM (ABC)"]
        CachedEngine["CachedEngine"]
    end
    
    subgraph "Concrete Implementations"
        ChatOpenAI["ChatOpenAI"]
        AzureChatOpenAI["AzureChatOpenAI"] 
        ChatAnthropic["ChatAnthropic"]
        ChatGroq["ChatGroq"]
        ChatVLLM["ChatVLLM"]
        ChatGemini["ChatGemini"]
        ChatTogether["ChatTogether"]
        ChatCohere["ChatCohere"]
        LiteLLMEngine["LiteLLMEngine"]
    end
    
    subgraph "Configuration"
        cache_path["cache_path (platformdirs)"]
        model_string["model_string"]
        system_prompt["system_prompt"]
        is_multimodal["is_multimodal flag"]
    end
    
    EngineLM -.-> ChatOpenAI
    EngineLM -.-> ChatAnthropic
    EngineLM -.-> ChatVLLM
    EngineLM -.-> ChatGemini
    EngineLM -.-> ChatTogether
    EngineLM -.-> ChatCohere
    EngineLM -.-> LiteLLMEngine
    
    CachedEngine -.-> ChatOpenAI
    CachedEngine -.-> ChatGroq
    CachedEngine -.-> ChatVLLM
    
    ChatOpenAI -.-> AzureChatOpenAI
    ChatOpenAI -.-> ChatGroq
    
    cache_path --> CachedEngine
    model_string --> EngineLM
    system_prompt --> EngineLM
    is_multimodal --> EngineLM
```

**Engine Class Hierarchy**

Sources: [textgrad/engine/__init__.py:1](), [textgrad/engine/groq.py:17-48]()

Key architectural components:

- **EngineLM**: Abstract base class defining the engine interface
- **CachedEngine**: Mixin providing disk caching via `platformdirs` and cache databases
- **Inheritance Patterns**: Concrete engines inherit from both base classes when caching is supported

## Provider Integration Patterns

Each provider integration follows specific patterns for authentication, model selection, and feature support.

| Provider | Engine Class | Authentication | Special Features |
|----------|--------------|----------------|------------------|
| OpenAI | `ChatOpenAI` | `OPENAI_API_KEY` | Seed support, multimodal |
| Azure OpenAI | `AzureChatOpenAI` | Azure credentials | Enterprise deployment |
| Anthropic | `ChatAnthropic` | `ANTHROPIC_API_KEY` | Claude models, multimodal |
| Groq | `ChatGroq` | `GROQ_API_KEY` | High-speed inference |
| VLLM | `ChatVLLM` | Local deployment | Local model serving |
| Gemini | `ChatGemini` | Google credentials | Google models |
| Together | `ChatTogether` | Together credentials | Hosted open models |
| Cohere | `ChatCohere` | Cohere credentials | Command models |
| Ollama | `ChatOpenAI` + base_url | Local | OpenAI-compatible local |

Sources: [textgrad/engine/__init__.py:45-83]()

## Multimodal Engine Support

The system tracks which engines support multimodal inputs (text + images) through a predefined list and validation functions.

```mermaid
graph LR
    subgraph "Multimodal Detection"
        __MULTIMODAL_ENGINES__["__MULTIMODAL_ENGINES__ list"]
        _check_if_multimodal["_check_if_multimodal(engine_name)"]
        validate_multimodal_engine["validate_multimodal_engine(engine)"]
    end
    
    subgraph "Supported Models"
        gpt4_turbo["gpt-4-turbo"]
        gpt4o["gpt-4o"] 
        claude3_sonnet["claude-3-5-sonnet-20240620"]
        claude3_opus["claude-3-opus-20240229"]
        claude3_haiku["claude-3-haiku-20240307"]
    end
    
    __MULTIMODAL_ENGINES__ --> _check_if_multimodal
    _check_if_multimodal --> validate_multimodal_engine
    
    __MULTIMODAL_ENGINES__ -.-> gpt4_turbo
    __MULTIMODAL_ENGINES__ -.-> gpt4o
    __MULTIMODAL_ENGINES__ -.-> claude3_sonnet
    __MULTIMODAL_ENGINES__ -.-> claude3_opus
    __MULTIMODAL_ENGINES__ -.-> claude3_haiku
```

**Multimodal Validation System**

Sources: [textgrad/engine/__init__.py:14-30]()

The multimodal system provides:

- **Engine List**: `__MULTIMODAL_ENGINES__` defines supported multimodal models
- **Detection**: `_check_if_multimodal()` returns boolean for engine capability  
- **Validation**: `validate_multimodal_engine()` raises errors for incompatible engines
- **Flag Setting**: `is_multimodal` parameter passed to engine constructors

## Caching and Performance

Engine implementations support disk-based caching to improve performance and reduce API costs during development and experimentation.

**Caching Implementation**

Sources: [textgrad/engine/groq.py:35-37]()

- **Cache Location**: Uses `platformdirs.user_cache_dir("textgrad")` for cross-platform cache directories
- **Cache Naming**: Per-engine cache databases named `cache_{provider}_{model}.db`
- **Cache Integration**: `CachedEngine` mixin class provides caching functionality
- **Cache Control**: Some engines support cache-related parameters in `get_engine()`

The caching system allows engines to store and retrieve previous API responses, significantly improving performance during iterative development and reducing costs when working with paid API providers.

---

# Page: Engine Management

# Engine Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/config.py](textgrad/config.py)
- [textgrad/engine/__init__.py](textgrad/engine/__init__.py)
- [textgrad/engine/groq.py](textgrad/engine/groq.py)

</details>



This document covers the engine management system in TextGrad, which provides centralized creation, configuration, and lifecycle management of LLM engines. Engine management includes the factory pattern for engine instantiation via `get_engine()`, backward engine configuration through `SingletonBackwardEngine`, and validation mechanisms for engine compatibility.

For information about specific engine implementations (OpenAI, Azure, etc.), see [OpenAI and Azure Engines](#3.2) and [Cloud Provider Engines](#3.3). For local model integration details, see [Local Model Integration](#3.4).

## Engine Factory System

The `get_engine()` function serves as the primary factory for creating LLM engine instances. It provides a unified interface for instantiating different engine types while handling engine-specific configuration and validation.

### Engine Factory Architecture

```mermaid
graph TB
    subgraph "Factory Interface"
        get_engine["get_engine(engine_name, **kwargs)"]
        shortcuts["__ENGINE_NAME_SHORTCUTS__"]
        multimodal_check["_check_if_multimodal()"]
    end
    
    subgraph "Engine Resolution"
        experimental["experimental: prefix"]
        azure["azure prefix"]
        openai_check["gpt-4/gpt-3.5 check"]
        claude_check["claude check"]
        gemini_check["gemini check"]
        together_check["together check"]
        cohere_check["command-* check"]
        ollama_check["ollama prefix"]
        vllm_check["vllm check"]
        groq_check["groq check"]
    end
    
    subgraph "Engine Instances"
        LiteLLMEngine["LiteLLMEngine"]
        AzureChatOpenAI["AzureChatOpenAI"]
        ChatOpenAI["ChatOpenAI"]
        ChatAnthropic["ChatAnthropic"]
        ChatGemini["ChatGemini"]
        ChatTogether["ChatTogether"]
        ChatCohere["ChatCohere"]
        ChatVLLM["ChatVLLM"]
        ChatGroq["ChatGroq"]
    end
    
    get_engine --> shortcuts
    get_engine --> multimodal_check
    get_engine --> experimental
    
    experimental --> LiteLLMEngine
    azure --> AzureChatOpenAI
    openai_check --> ChatOpenAI
    claude_check --> ChatAnthropic
    gemini_check --> ChatGemini
    together_check --> ChatTogether
    cohere_check --> ChatCohere
    ollama_check --> ChatOpenAI
    vllm_check --> ChatVLLM
    groq_check --> ChatGroq
    
    shortcuts --> experimental
    shortcuts --> azure
    shortcuts --> openai_check
    shortcuts --> claude_check
```

Sources: [textgrad/engine/__init__.py:31-84]()

### Engine Name Resolution

The factory supports multiple engine naming conventions and shortcuts:

| Shortcut | Full Engine Name |
|----------|------------------|
| `opus` | `claude-3-opus-20240229` |
| `haiku` | `claude-3-haiku-20240307` |
| `sonnet` | `claude-3-sonnet-20240229` |
| `sonnet-3.5` | `claude-3-5-sonnet-20240620` |
| `together-llama-3-70b` | `together-meta-llama/Llama-3-70b-chat-hf` |
| `vllm-llama-3-8b` | `vllm-meta-llama/Meta-Llama-3-8B-Instruct` |

The engine resolution process follows a hierarchical pattern matching system:

1. **Shortcut Resolution**: [textgrad/engine/__init__.py:32-33]()
2. **Prefix-based Detection**: Experimental, Azure, Ollama prefixes
3. **Model Name Pattern Matching**: GPT, Claude, Gemini, etc.
4. **Provider-specific Logic**: Together, Cohere, VLLM, Groq

Sources: [textgrad/engine/__init__.py:4-11](), [textgrad/engine/__init__.py:31-84]()

## Backward Engine Management

The backward engine system manages the global LLM engine used for gradient computation and optimization. It implements a singleton pattern to ensure consistent engine usage across the framework.

### SingletonBackwardEngine Architecture

```mermaid
graph TB
    subgraph "Singleton Pattern"
        SingletonBackwardEngine["SingletonBackwardEngine"]
        instance["_instance (class variable)"]
        engine_attr["engine: EngineLM"]
    end
    
    subgraph "Configuration Interface"
        set_backward_engine["set_backward_engine()"]
        set_engine["set_engine()"]
        get_engine_method["get_engine()"]
        validate_engine_or_get_default["validate_engine_or_get_default()"]
    end
    
    subgraph "Engine Sources"
        string_engine["str (engine name)"]
        engine_instance["EngineLM instance"]
        get_engine_factory["get_engine() factory"]
    end
    
    SingletonBackwardEngine --> instance
    SingletonBackwardEngine --> engine_attr
    
    set_backward_engine --> set_engine
    set_backward_engine --> get_engine_factory
    set_engine --> engine_attr
    get_engine_method --> engine_attr
    
    string_engine --> set_backward_engine
    engine_instance --> set_backward_engine
    
    validate_engine_or_get_default --> get_engine_method
    validate_engine_or_get_default --> get_engine_factory
```

Sources: [textgrad/config.py:4-60]()

### Engine Configuration Methods

The `SingletonBackwardEngine` provides several methods for engine management:

**Engine Setting**: The `set_engine()` method accepts an `EngineLM` instance and optional override parameter:
- Prevents accidental engine replacement without explicit override
- Raises exception if engine already set and `override=False`
- Thread-safe singleton instantiation

**Engine Retrieval**: The `get_engine()` method returns the currently configured engine instance or `None` if not set.

**Global Configuration**: The module-level `set_backward_engine()` function provides a convenient interface:
- Accepts either engine name strings or `EngineLM` instances
- Automatically resolves engine names using the factory
- Supports all kwargs from `get_engine()`

Sources: [textgrad/config.py:21-34](), [textgrad/config.py:45-49]()

## Engine Validation System

The engine management system includes validation mechanisms for engine compatibility and configuration.

### Multimodal Engine Validation

```mermaid
graph TB
    subgraph "Multimodal Support"
        multimodal_engines["__MULTIMODAL_ENGINES__"]
        check_if_multimodal["_check_if_multimodal()"]
        validate_multimodal_engine["validate_multimodal_engine()"]
    end
    
    subgraph "Supported Models"
        gpt4_turbo["gpt-4-turbo"]
        gpt4o["gpt-4o"]
        claude35_sonnet["claude-3-5-sonnet-20240620"]
        claude3_opus["claude-3-opus-20240229"]
        claude3_sonnet["claude-3-sonnet-20240229"]
        claude3_haiku["claude-3-haiku-20240307"]
        gpt4_turbo_dated["gpt-4-turbo-2024-04-09"]
    end
    
    subgraph "Validation Logic"
        engine_model_string["engine.model_string"]
        name_matching["Name matching"]
        validation_error["ValueError if not multimodal"]
    end
    
    multimodal_engines --> gpt4_turbo
    multimodal_engines --> gpt4o
    multimodal_engines --> claude35_sonnet
    multimodal_engines --> claude3_opus
    multimodal_engines --> claude3_sonnet
    multimodal_engines --> claude3_haiku
    multimodal_engines --> gpt4_turbo_dated
    
    check_if_multimodal --> multimodal_engines
    validate_multimodal_engine --> check_if_multimodal
    validate_multimodal_engine --> engine_model_string
    
    engine_model_string --> name_matching
    name_matching --> validation_error
```

Sources: [textgrad/engine/__init__.py:14-29]()

### Engine Parameter Validation

The factory performs several validation checks:

**Seed Parameter Validation**: Only OpenAI engines support the `seed` parameter:
```python
if "seed" in kwargs and "gpt-4" not in engine_name and "gpt-3.5" not in engine_name and "gpt-35" not in engine_name:
    raise ValueError(f"Seed is currently supported only for OpenAI engines, not {engine_name}")
```

**Cache Parameter Validation**: Only experimental LiteLLM engines support caching:
```python
if "cache" in kwargs and "experimental" not in engine_name:
    raise ValueError(f"Cache is currently supported only for LiteLLM engines, not {engine_name}")
```

**Engine Existence Validation**: The `validate_engine_or_get_default()` function ensures engine availability:
- Checks if engine provided as parameter
- Falls back to singleton backward engine
- Resolves string engine names to instances
- Raises exception if no engine available

Sources: [textgrad/engine/__init__.py:35-39](), [textgrad/config.py:52-60]()

## Configuration Lifecycle

The engine management system follows a specific configuration lifecycle for optimal performance and consistency.

### Engine Initialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant get_engine
    participant SingletonBackwardEngine
    participant EngineImpl
    
    Client->>get_engine: get_engine("gpt-4o", **kwargs)
    get_engine->>get_engine: Resolve shortcuts
    get_engine->>get_engine: Validate parameters
    get_engine->>get_engine: Pattern match engine type
    get_engine->>EngineImpl: Create ChatOpenAI instance
    EngineImpl-->>get_engine: Return engine
    get_engine-->>Client: Return configured engine
    
    Client->>SingletonBackwardEngine: set_backward_engine(engine)
    SingletonBackwardEngine->>SingletonBackwardEngine: Check override conditions
    SingletonBackwardEngine->>SingletonBackwardEngine: Store engine reference
    SingletonBackwardEngine-->>Client: Configuration complete
```

Sources: [textgrad/engine/__init__.py:31-84](), [textgrad/config.py:45-49]()

### Best Practices

**Engine Configuration**: Configure the backward engine early in application lifecycle:
- Use `set_backward_engine()` for global configuration
- Prefer engine instances over string names for performance
- Set `override=True` only when intentionally changing engines

**Factory Usage**: Leverage the factory for consistent engine creation:
- Use shortcuts for common models ("opus", "sonnet-3.5")
- Specify multimodal requirements explicitly
- Handle provider-specific parameters appropriately

**Validation Integration**: Validate engines before critical operations:
- Use `validate_multimodal_engine()` for vision tasks
- Check engine compatibility with optimization objectives
- Verify API credentials and connectivity

Sources: [textgrad/config.py:21-34](), [textgrad/engine/__init__.py:23-29]()

---

# Page: OpenAI and Azure Engines

# OpenAI and Azure Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_engines.py](tests/test_engines.py)
- [textgrad/engine/openai.py](textgrad/engine/openai.py)

</details>



This document details the implementation and usage of OpenAI and Azure OpenAI engines within the TextGrad framework. These engines allow TextGrad to leverage OpenAI's API and Azure's OpenAI service for language model inference, gradient computation, and optimization.

For information about other cloud provider engines, see [Cloud Provider Engines](#3.3). For local model integration, see [Local Model Integration](#3.4).

## Overview

The OpenAI and Azure engines provide access to models like GPT-3.5 and GPT-4 within the TextGrad framework. These implementations support both text-only and multimodal inputs, feature automatic retrying on failures, and include response caching for efficiency.

Engine Architecture Overview

```mermaid
flowchart TD
    subgraph "Base Classes"
        EngineLM["EngineLM"]
        CachedEngine["CachedEngine"]
        BaseOpenAIEngine["BaseOpenAIEngine"]
    end
    
    subgraph "Concrete Implementations"
        ChatOpenAI["ChatOpenAI"]
        AzureChatOpenAI["AzureChatOpenAI"]
    end
    
    subgraph "Client Libraries"
        OpenAIClient["OpenAI client"]
        AzureOpenAIClient["AzureOpenAI client"]
    end
    
    subgraph "API Endpoints"
        OpenAIAPI["OpenAI API"]
        AzureAPI["Azure OpenAI API"]
        OllamaAPI["Ollama (localhost:11434)"]
    end
    
    EngineLM --> BaseOpenAIEngine
    CachedEngine --> BaseOpenAIEngine
    BaseOpenAIEngine --> ChatOpenAI
    BaseOpenAIEngine --> AzureChatOpenAI
    
    ChatOpenAI --> OpenAIClient
    ChatOpenAI --> OllamaAPI
    AzureChatOpenAI --> AzureOpenAIClient
    
    OpenAIClient --> OpenAIAPI
    AzureOpenAIClient --> AzureAPI
```

Sources: [textgrad/engine/openai.py:31](), [textgrad/engine/openai.py:158](), [textgrad/engine/openai.py:194]().

## Implementation Details

### BaseOpenAIEngine Class

The `BaseOpenAIEngine` class serves as the common base for both OpenAI and Azure implementations. It inherits from `EngineLM` and `CachedEngine`, providing shared functionality for OpenAI-compatible APIs.

Core functionality:
- Unified interface for OpenAI-style API calls
- Content formatting for both text and multimodal inputs
- Retry mechanism with exponential backoff
- Response caching infrastructure
- System prompt management

### ChatOpenAI Class

The `ChatOpenAI` class extends `BaseOpenAIEngine` to provide access to OpenAI's API and Ollama local servers.

Key features:
- Supports standard OpenAI models (GPT-3.5, GPT-4, etc.)
- Optional support for Ollama via `base_url` parameter
- Multimodal input support (for compatible models)
- Environment-based configuration

Class Hierarchy and Key Methods

```mermaid
classDiagram
    class EngineLM {
        <<abstract>>
        +generate(content, system_prompt, **kwargs)
        +__call__(prompt, **kwargs)
    }
    
    class CachedEngine {
        <<mixin>>
        -_check_cache(key)
        -_save_cache(key, response)
        +cache_path: str
    }
    
    class BaseOpenAIEngine {
        +DEFAULT_SYSTEM_PROMPT: str
        +system_prompt: str
        +model_string: str
        +is_multimodal: bool
        +generate(content, system_prompt, **kwargs)
        -_generate_from_single_prompt(prompt, system_prompt, temperature, max_tokens, top_p)
        -_generate_from_multiple_input(content, system_prompt, temperature, max_tokens, top_p)
        -_format_content(content)
        +__call__(prompt, **kwargs)
    }
    
    class ChatOpenAI {
        +base_url: str
        +client: OpenAI
        +__init__(model_string, system_prompt, is_multimodal, base_url)
    }
    
    class AzureChatOpenAI {
        +client: AzureOpenAI
        +__init__(model_string, system_prompt, is_multimodal)
    }
    
    EngineLM <|-- BaseOpenAIEngine
    CachedEngine <|-- BaseOpenAIEngine
    BaseOpenAIEngine <|-- ChatOpenAI
    BaseOpenAIEngine <|-- AzureChatOpenAI
```

Sources: [textgrad/engine/openai.py:31-156](), [textgrad/engine/openai.py:158-192](), [textgrad/engine/openai.py:194-238]().

### AzureChatOpenAI Class

The `AzureChatOpenAI` class extends `BaseOpenAIEngine` to work with Azure's OpenAI service. It uses the `AzureOpenAI` client instead of the standard `OpenAI` client, requiring different authentication and endpoint configuration.

Key differences from `ChatOpenAI`:
- Uses `AzureOpenAI` client with Azure-specific configuration
- Requires Azure-specific environment variables
- Uses deployment names instead of model names
- Separate cache namespace to avoid conflicts

Sources: [textgrad/engine/openai.py:194-238]().

## Configuration

### Environment Variables

Both engine implementations rely on environment variables for authentication and configuration:

| Engine | Required Environment Variables | Optional Variables |
|--------|-------------------------------|-------------------|
| ChatOpenAI | `OPENAI_API_KEY` | - |
| ChatOpenAI (Ollama) | - | `OLLAMA_BASE_URL` (defaults to "http://localhost:11434/v1") |
| AzureChatOpenAI | `AZURE_OPENAI_API_KEY`<br>`AZURE_OPENAI_API_BASE` | `AZURE_OPENAI_API_VERSION` (defaults to "2023-07-01-preview") |

The Ollama integration allows ChatOpenAI to connect to local model servers without requiring an OpenAI API key.

Sources: [textgrad/engine/openai.py:23-28](), [textgrad/engine/openai.py:180-191](), [textgrad/engine/openai.py:227-237]().

### Initialization Parameters

#### ChatOpenAI

```python
ChatOpenAI(
    model_string: str = "gpt-3.5-turbo-0613",
    system_prompt: str = BaseOpenAIEngine.DEFAULT_SYSTEM_PROMPT,
    is_multimodal: bool = False,
    base_url: str = None,
    **kwargs
)
```

- `model_string`: OpenAI model identifier
- `system_prompt`: Default system prompt for conversations
- `is_multimodal`: Whether the model supports multimodal inputs
- `base_url`: Override API endpoint (used for Ollama integration)

#### AzureChatOpenAI

```python
AzureChatOpenAI(
    model_string: str = "gpt-35-turbo",
    system_prompt: str = BaseOpenAIEngine.DEFAULT_SYSTEM_PROMPT,
    is_multimodal: bool = False,
    **kwargs
)
```

- `model_string`: Azure deployment name (not the base model name)
- `system_prompt`: Default system prompt for conversations
- `is_multimodal`: Whether the model supports multimodal inputs

Sources: [textgrad/engine/openai.py:34-44](), [textgrad/engine/openai.py:159-166](), [textgrad/engine/openai.py:194-200]().

## Request Processing Flow

Request Processing Through BaseOpenAIEngine

```mermaid
sequenceDiagram
    participant Client as "TextGrad Client"
    participant Engine as "BaseOpenAIEngine"
    participant Cache as "CachedEngine._check_cache()"
    participant API as "client.chat.completions.create()"
    
    Client->>Engine: "generate(content, system_prompt)"
    
    alt "isinstance(content, str)"
        Engine->>Engine: "_generate_from_single_prompt()"
    else "isinstance(content, list)"
        Engine->>Engine: "_generate_from_multiple_input()"
        Engine->>Engine: "_format_content()"
    end
    
    Engine->>Cache: "_check_cache(cache_key)"
    
    alt "cache hit"
        Cache-->>Engine: "cached_response"
    else "cache miss"
        Engine->>API: "chat.completions.create()"
        
        Note over Engine,API: "@retry(wait=wait_random_exponential, stop=stop_after_attempt(5))"
        
        alt "API failure"
            API--xEngine: "Exception"
            Engine->>API: "Retry with backoff"
        end
        
        API-->>Engine: "response.choices[0].message.content"
        Engine->>Cache: "_save_cache(cache_key, response)"
    end
    
    Engine-->>Client: "response"
```

Sources: [textgrad/engine/openai.py:46-102](), [textgrad/engine/openai.py:126-155]().

## Multimodal Support

Multimodal Content Processing in _format_content()

```mermaid
flowchart TD
    subgraph "Input Processing"
        ListInput["content: List[Union[str, bytes]]"]
        FormatContent["_format_content()"]
        FormattedList["List[dict] for API"]
    end
    
    subgraph "Text Processing"
        StrItem["str item"]
        TextDict["{\"type\": \"text\", \"text\": item}"]
        StrItem --> TextDict
    end
    
    subgraph "Image Processing"
        BytesItem["bytes item"]
        GetImageType["get_image_type_from_bytes()"]
        Base64Encode["base64.b64encode()"]
        ImageDict["{\"type\": \"image_url\", \"image_url\": {\"url\": data_url}}"]
        
        BytesItem --> GetImageType
        GetImageType --> Base64Encode
        Base64Encode --> ImageDict
    end
    
    ListInput --> FormatContent
    FormatContent --> StrItem
    FormatContent --> BytesItem
    TextDict --> FormattedList
    ImageDict --> FormattedList
    
    subgraph "API Request"
        FormattedList --> APICall["client.chat.completions.create(messages=[{\"role\": \"user\", \"content\": formatted_content}])"]
    end
```

The multimodal validation occurs in the `generate()` method, checking if the model's `is_multimodal` flag is set before processing mixed content inputs.

Sources: [textgrad/engine/openai.py:58-66](), [textgrad/engine/openai.py:104-124](), [textgrad/engine/openai.py:126-155]().

## Caching System

Cache Implementation Using platformdirs and SQLite

```mermaid
flowchart TD
    subgraph "Cache Setup"
        PlatformDirs["platformdirs.user_cache_dir('textgrad')"]
        CachePath["cache_openai_{model_string}.db"]
        AzureCachePath["cache_azure_{model_string}.db"]
        
        PlatformDirs --> CachePath
        PlatformDirs --> AzureCachePath
    end
    
    subgraph "Cache Operations"
        CacheKey["sys_prompt_arg + prompt\n(or JSON for multimodal)"]
        CheckCache["CachedEngine._check_cache()"]
        SaveCache["CachedEngine._save_cache()"]
        SQLiteDB["SQLite Database"]
        
        CacheKey --> CheckCache
        CheckCache --> SQLiteDB
        SQLiteDB --> CachedResponse["Cached Response or None"]
        
        NewResponse["API Response"] --> SaveCache
        SaveCache --> SQLiteDB
    end
    
    CachePath --> SQLiteDB
    AzureCachePath --> SQLiteDB
```

The cache keys are constructed differently for single-prompt and multimodal requests:
- Single prompt: `sys_prompt_arg + prompt`
- Multimodal: `sys_prompt_arg + json.dumps(formatted_content)`

Sources: [textgrad/engine/openai.py:172-173](), [textgrad/engine/openai.py:220-223](), [textgrad/engine/openai.py:79-80](), [textgrad/engine/openai.py:137-140]().

## Retry Mechanism

Tenacity-Based Retry Configuration

```mermaid
flowchart TD
    subgraph "Retry Decorator Configuration"
        RetryDecorator["@retry"]
        WaitConfig["wait=wait_random_exponential(min=1, max=5)"]
        StopConfig["stop=stop_after_attempt(5)"]
        
        RetryDecorator --> WaitConfig
        RetryDecorator --> StopConfig
    end
    
    subgraph "Execution Flow"
        Generate["BaseOpenAIEngine.generate()"]
        APICall["client.chat.completions.create()"]
        Exception["API Exception"]
        WaitTime["Random exponential backoff (1-5s)"]
        Retry["Retry attempt"]
        MaxAttempts["5 attempts maximum"]
        Success["Successful response"]
        
        Generate --> APICall
        APICall --> Exception
        Exception --> WaitTime
        WaitTime --> Retry
        Retry --> APICall
        APICall --> Success
        
        Exception --> MaxAttempts
        MaxAttempts --> FinalFailure["Final failure after 5 attempts"]
    end
```

The retry mechanism is applied to the `generate()` method and handles transient API failures with exponential backoff between 1-5 seconds.

Sources: [textgrad/engine/openai.py:14-18](), [textgrad/engine/openai.py:46]().

## Integration with TextGrad

These engines can be obtained and configured using TextGrad's engine management system. The factory function `get_engine()` handles instantiation based on engine name patterns.

### Engine Factory Integration

```python
import textgrad as tg

# Get OpenAI engine
openai_engine = tg.get_engine("gpt-3.5-turbo")

# Get Azure OpenAI engine  
azure_engine = tg.get_engine("azure-gpt-35-turbo")

# Get Ollama engine (uses ChatOpenAI with base_url)
ollama_engine = tg.get_engine("ollama-llama2")

# Set as default backward engine
tg.set_backward_engine(openai_engine)
```

### Ollama Integration

The `ChatOpenAI` class supports Ollama local model servers through the `base_url` parameter. When using the "ollama-" prefix with `get_engine()`, it configures `ChatOpenAI` to connect to the local Ollama server.

```python
# Ollama engine uses OLLAMA_BASE_URL or defaults to http://localhost:11434/v1
ollama_engine = tg.get_engine("ollama-mistral")
```

For more details on engine management, see [Engine Management](#3.1).

Sources: [tests/test_engines.py:5-15](), [textgrad/engine/openai.py:186-191]().

## Common Use Cases

### Text Generation

```python
# Basic text generation using _generate_from_single_prompt()
response = openai_engine.generate("Tell me about machine learning")

# With custom system prompt
response = openai_engine.generate(
    "Tell me about machine learning",
    system_prompt="You are an expert in AI research."
)

# With generation parameters
response = openai_engine.generate(
    "Write a creative story",
    temperature=0.8,
    max_tokens=1000,
    top_p=0.9
)
```

### Multimodal Generation

```python
# For multimodal models (e.g., GPT-4V) using _generate_from_multiple_input()
with open("image.jpg", "rb") as f:
    image_bytes = f.read()

# Mixed content list triggers multimodal processing
response = openai_engine.generate([
    "Describe this image in detail", 
    image_bytes
])
```

### Azure-Specific Usage

```python
# Azure engines use deployment names instead of model names
azure_engine = tg.get_engine("azure-gpt-4")

# The model_string becomes the deployment name in Azure
response = azure_engine.generate("Hello world")
```

Sources: [textgrad/engine/openai.py:69-102](), [textgrad/engine/openai.py:126-155](), [textgrad/engine/openai.py:233-238]().

## Conclusion

The OpenAI and Azure engines provide a robust interface to two of the most popular LLM providers within the TextGrad framework. They handle authentication, request formatting, caching, error handling, and multimodal inputs, allowing developers to focus on their text optimization tasks rather than API integration details.

---

# Page: Cloud Provider Engines

# Cloud Provider Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [textgrad/engine/bedrock.py](textgrad/engine/bedrock.py)

</details>



This document covers TextGrad's integration with cloud-based large language model providers through specialized engine implementations. These engines provide access to enterprise-grade models hosted on cloud platforms, offering scalable inference capabilities with built-in reliability features.

The cloud provider engines currently include AWS Bedrock integration and other cloud-based model providers. For OpenAI and Azure-specific implementations, see [OpenAI and Azure Engines](#3.2). For local model integration, see [Local Model Integration](#3.4).

## AWS Bedrock Engine

The `ChatBedrockEngine` class provides integration with AWS Bedrock, Amazon's managed service for foundation models. This engine supports both text-only and multimodal interactions with models like Claude-3 and other Bedrock-hosted models.

### Architecture Overview

```mermaid
graph TB
    subgraph "Cloud Provider Engine Architecture"
        EngineFactory["get_engine()"] --> BedrockEngine["ChatBedrockEngine"]
        BedrockEngine --> EngineLM["EngineLM<br/>(Base Class)"]
        BedrockEngine --> CachedEngine["CachedEngine<br/>(Caching Mixin)"]
        
        BedrockEngine --> LangchainClient["ChatBedrock<br/>(langchain_aws)"]
        LangchainClient --> BedrockClient["BaseClient<br/>(botocore)"]
        
        BedrockEngine --> CacheDB["cache_bedrock_{model}.db<br/>(diskcache)"]
        BedrockEngine --> RetryLogic["@retry<br/>(tenacity)"]
    end
    
    subgraph "Message Flow"
        UserPrompt["User Prompt"] --> MessageFormat["SystemMessage + HumanMessage"]
        MessageFormat --> BedrockAPI["Bedrock API"]
        BedrockAPI --> ResponseText["Response Text"]
    end
    
    UserPrompt --> BedrockEngine
    BedrockEngine --> MessageFormat
    ResponseText --> BedrockEngine
```

Sources: [textgrad/engine/bedrock.py:1-156]()

### Class Implementation

The `ChatBedrockEngine` inherits from both `EngineLM` and `CachedEngine`, providing a complete cloud provider engine implementation:

```mermaid
graph TB
    subgraph "ChatBedrockEngine Implementation"
        Constructor["__init__()<br/>bedrock_client: BaseClient<br/>model_string: str<br/>system_prompt: str<br/>is_multimodal: bool"] 
        
        CallMethod["__call__()<br/>prompt: Union[str, List[Union[str, bytes]]]"]
        GenerateMethod["generate()<br/>@retry decorator<br/>Routes to _generate_from_single_prompt<br/>or _generate_from_multiple_input"]
        
        SinglePrompt["_generate_from_single_prompt()<br/>String input handling"]
        MultiInput["_generate_from_multiple_input()<br/>Multimodal input handling"]
        
        FormatContent["_format_content()<br/>Convert bytes to base64<br/>Structure for Bedrock API"]
        UpdateClient["_update_chat_client()<br/>Dynamic parameter updates"]
    end
    
    Constructor --> CallMethod
    CallMethod --> GenerateMethod
    GenerateMethod --> SinglePrompt
    GenerateMethod --> MultiInput
    MultiInput --> FormatContent
    GenerateMethod --> UpdateClient
```

Sources: [textgrad/engine/bedrock.py:20-156]()

### Key Features

| Feature | Implementation | Location |
|---------|---------------|----------|
| **Retry Logic** | `@retry(wait=wait_random_exponential(min=1, max=5), stop=stop_after_attempt(5))` | [textgrad/engine/bedrock.py:51]() |
| **Caching** | Per-model cache files with `user_cache_dir("textgrad")` | [textgrad/engine/bedrock.py:31-32]() |
| **Multimodal Support** | Base64 image encoding with automatic type detection | [textgrad/engine/bedrock.py:80-102]() |
| **Dynamic Configuration** | Runtime parameter updates without recreating client | [textgrad/engine/bedrock.py:130-155]() |

### Multimodal Processing

The Bedrock engine supports multimodal inputs through a structured content formatting system:

```mermaid
graph LR
    subgraph "Multimodal Input Processing"
        Input["List[Union[str, bytes]]"] --> FormatContent["_format_content()"]
        
        FormatContent --> TextItem["str → {'type': 'text', 'text': item}"]
        FormatContent --> ImageItem["bytes → {'type': 'image', 'source': {...}}"]
        
        ImageItem --> ImageType["get_image_type_from_bytes()"]
        ImageItem --> Base64["base64.b64encode()"]
        
        TextItem --> FormattedList["Formatted Content List"]
        ImageItem --> FormattedList
        FormattedList --> HumanMessage["HumanMessage(content=formatted_content)"]
    end
```

Sources: [textgrad/engine/bedrock.py:80-102](), [textgrad/engine/bedrock.py:104-128]()

### Configuration and Initialization

The `ChatBedrockEngine` requires a pre-configured Bedrock client and supports various initialization parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `bedrock_client` | `BaseClient` | Required | Pre-configured boto3 Bedrock client |
| `model_string` | `str` | `"anthropic.claude-3-sonnet-20240229-v1:0"` | Bedrock model identifier |
| `system_prompt` | `str` | `"You are a helpful, creative, and smart assistant"` | Default system prompt |
| `is_multimodal` | `bool` | `False` | Enable multimodal capabilities |
| `**kwargs` | `Any` | `{}` | Additional model parameters |

The engine automatically creates model-specific cache files in the user's cache directory and validates multimodal capabilities based on the `is_multimodal` flag.

Sources: [textgrad/engine/bedrock.py:23-44]()

### Error Handling and Dependencies

The Bedrock engine includes robust dependency management and error handling:

- **Import Validation**: Checks for `langchain_aws` package availability with helpful error messages
- **Multimodal Validation**: Prevents multimodal operations on text-only model configurations  
- **Retry Mechanism**: Exponential backoff retry logic for transient API failures
- **Cache Integration**: Automatic caching with collision-resistant cache keys

Sources: [textgrad/engine/bedrock.py:1-4](), [textgrad/engine/bedrock.py:58-59](), [textgrad/engine/bedrock.py:51]()

## Other Cloud Provider Engines

While the AWS Bedrock engine provides the primary cloud provider implementation, the TextGrad architecture supports additional cloud providers through the same `EngineLM` interface. The `get_engine()` factory function can instantiate various cloud provider engines based on configuration.

Sources: Based on architecture diagrams and engine system design patterns

---

# Page: Local Model Integration

# Local Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Local-Model-With-LMStudio.ipynb](examples/notebooks/Local-Model-With-LMStudio.ipynb)
- [textgrad/engine/local_model_openai_api.py](textgrad/engine/local_model_openai_api.py)

</details>



This document covers TextGrad's integration with locally hosted language models through OpenAI-compatible API endpoints. This enables users to run TextGrad optimization workflows entirely on local infrastructure using models served through LM Studio, Ollama, or custom OpenAI-compatible servers.

For cloud-based model engines, see [Cloud Provider Engines](#3.3). For general engine management patterns, see [Engine Management](#3.1).

## Purpose and Architecture

Local model integration in TextGrad allows users to leverage locally hosted models while maintaining compatibility with the existing engine architecture. This is achieved through the `ChatExternalClient` class, which wraps external OpenAI-compatible clients and integrates them into TextGrad's engine system.

### Local Model Engine Architecture

```mermaid
graph TB
    subgraph "TextGrad Engine System"
        EngineFactory["get_engine()"]
        EngineLM["EngineLM (Abstract Base)"]
        ChatOpenAI["ChatOpenAI"]
    end
    
    subgraph "Local Model Integration"
        ChatExternalClient["ChatExternalClient"]
        ExternalClient["OpenAI Client Instance"]
    end
    
    subgraph "Local Infrastructure"
        LMStudio["LM Studio Server<br/>localhost:1234"]
        Ollama["Ollama API<br/>localhost:11434"]
        CustomServer["Custom OpenAI-Compatible<br/>Server"]
    end
    
    EngineFactory --> EngineLM
    EngineLM <|-- ChatOpenAI
    ChatOpenAI <|-- ChatExternalClient
    ChatExternalClient --> ExternalClient
    
    ExternalClient --> LMStudio
    ExternalClient --> Ollama
    ExternalClient --> CustomServer
    
    style ChatExternalClient fill:#e1f5fe
    style ExternalClient fill:#fff3e0
```

Sources: [textgrad/engine/local_model_openai_api.py:9-50](), [examples/notebooks/Local-Model-With-LMStudio.ipynb:20-29]()

## ChatExternalClient Implementation

The `ChatExternalClient` class serves as the primary interface for local model integration. It inherits from `ChatOpenAI` but accepts an external OpenAI client instance instead of creating its own.

### Class Structure and Initialization

```mermaid
graph TB
    subgraph "ChatExternalClient Implementation"
        Init["__init__(client, model_string, system_prompt)"]
        SuperInit["super().__init__()"]
        ClientAssignment["self.client = client"]
        ApiKeySetup["Environment Variable Setup"]
    end
    
    subgraph "Inherited from ChatOpenAI"
        Generate["generate()"]
        ChatCompletion["chat completion methods"]
        Caching["caching capabilities"]
    end
    
    Init --> ApiKeySetup
    Init --> SuperInit
    Init --> ClientAssignment
    SuperInit --> Generate
    SuperInit --> ChatCompletion
    SuperInit --> Caching
    
    style Init fill:#e1f5fe
    style SuperInit fill:#fff3e0
```

The constructor parameters are:
- `client`: An `OpenAI` client object pointing to the local server
- `model_string`: Model identifier used for caching and API requests
- `system_prompt`: System prompt for chat completions (defaults to `DEFAULT_SYSTEM_PROMPT`)

Sources: [textgrad/engine/local_model_openai_api.py:17-49]()

### API Key Handling

The class automatically handles API key configuration for local servers that may not require authentication:

| Scenario | Behavior |
|----------|----------|
| `OPENAI_API_KEY` not set | Uses client's API key and sets environment variable |
| `OPENAI_API_KEY` already set | Preserves existing environment variable |
| Local server (LM Studio) | Typically uses placeholder key like `"lm-studio"` |

Sources: [textgrad/engine/local_model_openai_api.py:42-44]()

## Setup and Configuration

### Basic Local Model Setup

The typical workflow for integrating a local model involves three steps:

```mermaid
graph LR
    A["Start Local Server<br/>(LM Studio, Ollama)"] --> B["Create OpenAI Client<br/>with local base_url"]
    B --> C["Initialize ChatExternalClient<br/>with client and model"]
    C --> D["Set as Backward Engine<br/>tg.set_backward_engine()"]
    
    style A fill:#e1f5fe
    style D fill:#fff3e0
```

### LM Studio Integration

LM Studio provides an OpenAI-compatible API server for local models:

1. **Server Configuration**: Default endpoint at `http://localhost:1234/v1`
2. **Client Creation**: Use OpenAI client with local `base_url`
3. **Authentication**: Placeholder API key (typically `"lm-studio"`)

### Ollama Integration

Ollama follows a similar pattern but uses different default ports and endpoints:

1. **Server Configuration**: Default endpoint at `http://localhost:11434/v1/chat/completions`
2. **Client Creation**: Configure OpenAI client for Ollama's API format
3. **Model Specification**: Use Ollama model names (e.g., `"llama2:7b"`)

Sources: [examples/notebooks/Local-Model-With-LMStudio.ipynb:25-28]()

## Usage Patterns

### Engine Registration and Usage

```mermaid
graph TB
    subgraph "Engine Setup Flow"
        CreateClient["OpenAI(base_url=local_url, api_key=placeholder)"]
        CreateEngine["ChatExternalClient(client, model_string)"]
        SetBackward["tg.set_backward_engine(engine, override=True)"]
    end
    
    subgraph "TextGrad Operations"
        Variable["tg.Variable(text, requires_grad=True)"]
        Loss["tg.TextLoss(system_prompt)"]
        Optimizer["tg.TGD([variable])"]
        Backward["loss.backward()"]
        Step["optimizer.step()"]
    end
    
    CreateClient --> CreateEngine
    CreateEngine --> SetBackward
    SetBackward --> Variable
    Variable --> Loss
    Loss --> Optimizer
    Optimizer --> Backward
    Backward --> Step
    
    style SetBackward fill:#e1f5fe
    style Backward fill:#fff3e0
```

### Manual Engine Passing

For scenarios where global engine configuration is not suitable, engines can be passed explicitly to TextGrad components:

- Loss functions accept `engine` parameter
- Backward operations can specify custom engines
- Optimization steps can override default engines

Sources: [examples/notebooks/Local-Model-With-LMStudio.ipynb:44-65](), [examples/notebooks/Local-Model-With-LMStudio.ipynb:169-172]()

## Integration Considerations

### Performance Characteristics

| Aspect | Local Models | Cloud APIs |
|--------|--------------|------------|
| Latency | Variable (CPU/GPU dependent) | Network dependent |
| Throughput | Hardware limited | Rate limited |
| Cost | Hardware/electricity only | Per-token pricing |
| Privacy | Complete local control | Data sent to provider |

### Model Compatibility

Local model integration works with any server that provides OpenAI-compatible endpoints:

- **LM Studio**: Direct compatibility with downloaded models
- **Ollama**: Native OpenAI API compatibility 
- **vLLM**: OpenAI-compatible server mode
- **Custom servers**: Any implementation following OpenAI API spec

### Caching Behavior

`ChatExternalClient` inherits caching capabilities from `ChatOpenAI`, using the `model_string` parameter for cache differentiation. This ensures that different local models maintain separate cache entries.

Sources: [textgrad/engine/local_model_openai_api.py:26](), [textgrad/engine/local_model_openai_api.py:46-47]()

---

# Page: Experimental Engines

# Experimental Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/engine_experimental/base.py](textgrad/engine_experimental/base.py)
- [textgrad/engine_experimental/engine_utils.py](textgrad/engine_experimental/engine_utils.py)
- [textgrad/engine_experimental/litellm.py](textgrad/engine_experimental/litellm.py)
- [textgrad/engine_experimental/openai.py](textgrad/engine_experimental/openai.py)

</details>



This document covers TextGrad's experimental engine implementations, which provide alternative LLM engine architectures and testing grounds for new features. These engines are located in the `textgrad/engine_experimental/` directory and offer experimental functionality that may eventually be integrated into the main engine system.

For information about the main production engine system, see [Engine Management](#3.1). For cloud provider engines like AWS Bedrock and Groq, see [Cloud Provider Engines](#3.3).

## Architecture Overview

The experimental engine system provides an alternative implementation pathway for LLM engines, featuring its own base classes, caching mechanisms, and utility functions. This system allows for rapid prototyping and testing of new engine features before they are integrated into the main codebase.

### Experimental Engine Class Hierarchy

```mermaid
graph TB
    EngineLM["EngineLM<br/>(Abstract Base Class)"]
    cached["cached<br/>(Decorator Function)"]
    
    subgraph "Concrete Implementations"
        OpenAIEngine["OpenAIEngine<br/>textgrad.engine_experimental.openai"]
        OpenAICompatibleEngine["OpenAICompatibleEngine<br/>textgrad.engine_experimental.openai"]
        LiteLLMEngine["LiteLLMEngine<br/>textgrad.engine_experimental.litellm"]
    end
    
    subgraph "Support Systems"
        engine_utils["engine_utils<br/>open_ai_like_formatting()"]
        diskcache["diskcache.Cache<br/>(External Library)"]
        tenacity["tenacity<br/>(Retry Logic)"]
    end
    
    EngineLM --> OpenAIEngine
    EngineLM --> OpenAICompatibleEngine
    EngineLM --> LiteLLMEngine
    
    cached --> OpenAIEngine
    cached --> LiteLLMEngine
    
    engine_utils --> OpenAIEngine
    engine_utils --> LiteLLMEngine
    
    diskcache --> EngineLM
    tenacity --> OpenAIEngine
    tenacity --> LiteLLMEngine
```

Sources: [textgrad/engine_experimental/base.py](), [textgrad/engine_experimental/openai.py](), [textgrad/engine_experimental/litellm.py]()

## Base Experimental Engine

The experimental engine system is built around the `EngineLM` abstract base class, which defines the core interface and functionality for all experimental engines.

### EngineLM Base Class

The `EngineLM` class provides the foundation for experimental engines with the following key features:

| Feature | Implementation | Location |
|---------|---------------|----------|
| System Prompt | `system_prompt: str` | [textgrad/engine_experimental/base.py:33]() |
| Model String | `model_string: str` | [textgrad/engine_experimental/base.py:34]() |
| Multimodal Support | `is_multimodal: bool` | [textgrad/engine_experimental/base.py:35]() |
| Caching | `cache: Union[dc.Cache, bool]` | [textgrad/engine_experimental/base.py:36]() |

The base class requires implementations of two abstract methods:
- `_generate_from_single_prompt()` - Handle string input
- `_generate_from_multiple_input()` - Handle multimodal input (List[Union[str, bytes]])

### Caching System

The experimental engines use a custom `cached` decorator that provides intelligent caching based on SHA256 hashes of input parameters:

```mermaid
graph LR
    input["Input Args + Kwargs"]
    hash["SHA256 Hash"]
    cache_check["Cache Check"]
    cache_hit["Cache Hit<br/>Return Cached Result"]
    cache_miss["Cache Miss<br/>Execute Function"]
    cache_store["Store Result"]
    
    input --> hash
    hash --> cache_check
    cache_check --> cache_hit
    cache_check --> cache_miss
    cache_miss --> cache_store
```

Sources: [textgrad/engine_experimental/base.py:11-29]()

## OpenAI Experimental Implementation

The experimental OpenAI engine provides an alternative implementation to the main OpenAI engine with additional features and flexibility.

### OpenAIEngine Class

The `OpenAIEngine` class offers the following key features:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Client Initialization | `OpenAI(api_key=os.getenv("OPENAI_API_KEY"))` | Direct OpenAI client setup |
| Validation | `validate()` method | API key verification |
| Single Prompt | `_generate_from_single_prompt()` | Text-only generation |
| Multimodal | `_generate_from_multiple_input()` | Image + text generation |

The engine uses retry logic with exponential backoff for robust API interaction:

```mermaid
graph TB
    request["API Request"]
    retry_decorator["@retry decorator<br/>wait_random_exponential(min=1, max=5)<br/>stop_after_attempt(3)"]
    openai_call["openai_call()<br/>chat.completions.create()"]
    success["Success<br/>Return Response"]
    retry_logic["Retry Logic<br/>Exponential Backoff"]
    failure["Final Failure<br/>Raise Exception"]
    
    request --> retry_decorator
    retry_decorator --> openai_call
    openai_call --> success
    openai_call --> retry_logic
    retry_logic --> openai_call
    retry_logic --> failure
```

Sources: [textgrad/engine_experimental/openai.py:17-82]()

### OpenAICompatibleEngine Class

The `OpenAICompatibleEngine` extends `OpenAIEngine` to support external OpenAI-compatible clients:

- Accepts external client in constructor: `client` parameter
- Bypasses internal client initialization
- Enables integration with custom OpenAI-compatible endpoints

Sources: [textgrad/engine_experimental/openai.py:85-109]()

## LiteLLM Engine

The `LiteLLMEngine` provides experimental support for multiple LLM providers through the LiteLLM library, offering a unified interface for various model providers.

### LiteLLMEngine Implementation

| Feature | Implementation | Details |
|---------|---------------|---------|
| Provider Support | `litellm.completion()` | Multi-provider unified API |
| Model String | `self.model_string` | Provider-specific model identifier |
| Multimodal | `is_multimodal=True` (default) | Built-in multimodal support |
| Message Format | OpenAI-style messages | Consistent interface |

### LiteLLM Processing Flow

```mermaid
graph TB
    input["Input Content"]
    format_check["Check Input Type"]
    single["str<br/>Single Prompt"]
    multi["List[Union[str, bytes]]<br/>Multimodal Input"]
    
    format_single["Standard Message Format"]
    format_multi["open_ai_like_formatting()<br/>Convert bytes to base64"]
    
    litellm_call["litellm.completion()<br/>model=self.model_string"]
    response["Extract Response<br/>choices[0]['message']['content']"]
    
    input --> format_check
    format_check --> single
    format_check --> multi
    
    single --> format_single
    multi --> format_multi
    
    format_single --> litellm_call
    format_multi --> litellm_call
    
    litellm_call --> response
```

Sources: [textgrad/engine_experimental/litellm.py:12-56]()

## Engine Utilities

The experimental engine system includes specialized utility functions for handling multimodal content and formatting.

### Multimodal Content Processing

The `open_ai_like_formatting()` function converts mixed content into OpenAI-compatible message format:

| Input Type | Processing | Output Format |
|------------|------------|---------------|
| `str` | Direct text | `{"type": "text", "text": content}` |
| `bytes` | Image detection + base64 | `{"type": "image_url", "image_url": {...}}` |

### Image Type Detection

The utility functions provide robust image type detection:

```mermaid
graph LR
    bytes_input["bytes Input"]
    jpeg_check["is_jpeg()<br/>Check b'\\xFF\\xD8\\xFF'"]
    png_check["is_png()<br/>Check PNG signature"]
    type_result["Image Type<br/>'jpeg' or 'png'"]
    error["ValueError<br/>Unsupported format"]
    
    bytes_input --> jpeg_check
    bytes_input --> png_check
    jpeg_check --> type_result
    png_check --> type_result
    jpeg_check --> error
    png_check --> error
```

Sources: [textgrad/engine_experimental/engine_utils.py:4-18](), [textgrad/engine_experimental/engine_utils.py:20-42]()

## Key Differences from Main Engines

The experimental engines differ from the main engine system in several important ways:

| Aspect | Main Engines | Experimental Engines |
|--------|--------------|---------------------|
| Base Class | Various implementations | Unified `EngineLM` base |
| Caching | Engine-specific | Unified `@cached` decorator |
| Multimodal Utils | Distributed | Centralized in `engine_utils` |
| Retry Logic | Engine-specific | Consistent `tenacity` implementation |
| Client Management | Varied approaches | Standardized patterns |

### Integration Status

The experimental engines serve as:
- **Testing Ground**: New features and patterns
- **Alternative Implementations**: Different architectural approaches  
- **Research Platform**: Experimental functionality before production integration
- **Compatibility Testing**: Support for new providers and APIs

Sources: [textgrad/engine_experimental/base.py](), [textgrad/engine_experimental/openai.py](), [textgrad/engine_experimental/litellm.py](), [textgrad/engine_experimental/engine_utils.py]()

---

# Page: Multimodal Capabilities

# Multimodal Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/tasks/multimodal/__init__.py](textgrad/tasks/multimodal/__init__.py)
- [textgrad/tasks/multimodal/mathvista.py](textgrad/tasks/multimodal/mathvista.py)
- [textgrad/tasks/multimodal/scienceqa.py](textgrad/tasks/multimodal/scienceqa.py)

</details>



## Purpose and Scope

TextGrad's multimodal capabilities enable gradient-based optimization of text responses to visual question answering tasks. This system combines image inputs with text prompts, allowing optimization of language model responses using visual context. The multimodal framework supports datasets like MathVista for mathematical reasoning with images and ScienceQA for scientific question answering.

For core optimization concepts, see [Core Components](#2). For engine configuration with multimodal models, see [Engine System](#3). For practical multimodal optimization examples, see [Multimodal Optimization](#5.4).

## Task Loading System

The multimodal system uses a factory pattern to instantiate different multimodal datasets through a single entry point.

```mermaid
graph TB
    subgraph "Factory System"
        LoadTask["load_multimodal_instance_task()"]
        TaskName["task_name: str"]
        EvalAPI["evaluation_api: EngineLM"]
    end
    
    subgraph "Dataset Implementations"
        MathVista["MathVistaDataset"]
        ScienceQA["ScienceQADataset"]
    end
    
    subgraph "Core Integration"
        Dataset["Dataset (ABC)"]
        ImageQALoss["ImageQALoss"]
        Variable["Variable"]
    end
    
    TaskName --> LoadTask
    EvalAPI --> LoadTask
    
    LoadTask --> MathVista
    LoadTask --> ScienceQA
    
    Dataset <|-- MathVista
    Dataset <|-- ScienceQA
    
    MathVista --> ImageQALoss
    ScienceQA --> ImageQALoss
    
    ImageQALoss --> Variable
    
    style LoadTask fill:#e1f5fe
    style MathVista fill:#fff3e0
    style ScienceQA fill:#fff3e0
```

**Factory Function Usage**

The `load_multimodal_instance_task` function in [textgrad/tasks/multimodal/__init__.py:4-16]() serves as the main entry point:

| Task Name | Dataset Class | Split | Purpose |
|-----------|---------------|-------|---------|
| "mathvista" | `MathVistaDataset` | "testmini" | Visual math problem solving |
| "scienceqa" | `ScienceQADataset` | "test" | Science Q&A with images |

Sources: [textgrad/tasks/multimodal/__init__.py:4-16]()

## Dataset Architecture

Both multimodal datasets follow a consistent architecture pattern that integrates with TextGrad's core optimization framework.

```mermaid
graph TB
    subgraph "Dataset Instance"
        GetItem["__getitem__(index)"]
        ImageBytes["image_bytes"]
        Query["query: str"]
        Answer["answer"]
        QuesData["ques_data: dict"]
        TestObjective["test_time_objective"]
        EvalFn["instance_eval_fn"]
    end
    
    subgraph "Core Components"
        Variable["Variable"]
        ImageQALoss["ImageQALoss"]
        Engine["evaluation_api: EngineLM"]
    end
    
    subgraph "Processing Pipeline"
        ImageCompress["compress_image()"]
        TaskInstruction["task_instruction"]
        EvalInstruction["evaluation_instruction"]
    end
    
    GetItem --> ImageBytes
    GetItem --> Query
    GetItem --> Answer
    GetItem --> QuesData
    GetItem --> TestObjective
    GetItem --> EvalFn
    
    ImageCompress --> ImageBytes
    TaskInstruction --> Query
    
    TestObjective --> ImageQALoss
    ImageQALoss --> Variable
    Engine --> ImageQALoss
    
    EvalInstruction --> ImageQALoss
    
    style GetItem fill:#e1f5fe
    style TestObjective fill:#fff3e0
    style ImageQALoss fill:#f3e5f5
```

**Dataset Return Format**

Each dataset returns a tuple: `(image_bytes, query, answer, ques_data, test_time_objective, instance_eval_fn)`

Sources: [textgrad/tasks/multimodal/mathvista.py:277](), [textgrad/tasks/multimodal/scienceqa.py:154]()

## MathVista Integration

The `MathVistaDataset` handles visual mathematical reasoning problems from the AI4Math/MathVista dataset.

**Key Features:**
- Multiple question types: integer, float, list, multiple choice
- Precision handling for numerical answers
- Demo-based answer extraction using GPT-3.5-turbo
- Image compression for Claude models

```mermaid
graph TB
    subgraph "MathVistaDataset"
        Init["__init__(evaluation_api, root, split)"]
        GetItem["__getitem__(index)"]
        TaskInstr["get_default_task_instruction()"]
        EvalInstr["get_default_evaluation_instruction()"]
    end
    
    subgraph "Answer Processing"
        ExtractAnswer["extract_answer(response, problem)"]
        NormalizeAnswer["normalize_extracted_answer()"]
        DemoPrompt["demo_prompt (lines 46-83)"]
        CreateTest["create_test_prompt()"]
    end
    
    subgraph "Question Types"
        Integer["answer_type: integer"]
        Float["answer_type: float"]  
        List["answer_type: list"]
        MultiChoice["question_type: multi_choice"]
    end
    
    subgraph "Image Handling"
        CompressImage["compress_image()"]
        ClaudeFormat["Claude: JPEG compression"]
        DefaultFormat["Others: PNG format"]
    end
    
    Init --> GetItem
    GetItem --> CompressImage
    GetItem --> TaskInstr
    GetItem --> EvalInstr
    
    ExtractAnswer --> DemoPrompt
    ExtractAnswer --> CreateTest
    ExtractAnswer --> NormalizeAnswer
    
    NormalizeAnswer --> Integer
    NormalizeAnswer --> Float
    NormalizeAnswer --> List
    NormalizeAnswer --> MultiChoice
    
    CompressImage --> ClaudeFormat
    CompressImage --> DefaultFormat
    
    style MathVistaDataset fill:#e1f5fe
    style ExtractAnswer fill:#fff3e0
    style CompressImage fill:#f3e5f5
```

**Default Task Instruction:**
"You will answer a mathematical reasoning question based on an image. Please ensure you accurately interpret the image and think step by step."

**Answer Extraction Pipeline:**
1. Quick extraction attempts for direct formats
2. Falls back to GPT-3.5-turbo with demo prompt [textgrad/tasks/multimodal/mathvista.py:46-83]()
3. Normalizes based on question type and precision requirements

Sources: [textgrad/tasks/multimodal/mathvista.py:225-343]()

## ScienceQA Integration  

The `ScienceQADataset` handles scientific question answering with visual context from the derek-thomas/ScienceQA dataset.

**Key Features:**
- Multiple choice format with A-J options
- Context hints integration
- Choice similarity matching for answer normalization
- PNG image format preservation

```mermaid
graph TB
    subgraph "ScienceQADataset"
        Init["__init__(evaluation_api, root, split)"]
        LoadData["load_scienceqa_data()"]
        GetItem["__getitem__(index)"]
        Options["options: [A, B, C, ...]"]
    end
    
    subgraph "Data Loading"
        CacheCheck["Try load from disk cache"]
        HFLoad["load_dataset('derek-thomas/ScienceQA')"]
        FilterImg["filter(image is not None)"]
        AddPID["map: add pid index"]
    end
    
    subgraph "Query Construction"
        TaskInstr["task_instruction"]
        Hint["hint (optional)"]
        Question["question"]
        Choices["choices with (A), (B), ..."]
    end
    
    subgraph "Answer Processing"
        ExtractAnswer["extract_answer(response_text)"]
        FindSimilar["find_most_similar_choice()"]
        NormalizeAnswer["normalize_extracted_answer()"]
        PreprocessText["preprocess_text()"]
    end
    
    Init --> LoadData
    LoadData --> CacheCheck
    CacheCheck --> HFLoad
    HFLoad --> FilterImg
    FilterImg --> AddPID
    
    GetItem --> TaskInstr
    GetItem --> Hint
    GetItem --> Question
    GetItem --> Choices
    
    ExtractAnswer --> FindSimilar
    FindSimilar --> PreprocessText
    FindSimilar --> NormalizeAnswer
    
    style ScienceQADataset fill:#e1f5fe
    style LoadData fill:#fff3e0
    style ExtractAnswer fill:#f3e5f5
```

**Answer Extraction Process:**
1. Pattern matching for "Answer: (A)" format [textgrad/tasks/multimodal/scienceqa.py:67-69]()
2. Fallback to text after "Answer: " [textgrad/tasks/multimodal/scienceqa.py:72-74]()
3. Similarity matching using word overlap [textgrad/tasks/multimodal/scienceqa.py:47-58]()

Sources: [textgrad/tasks/multimodal/scienceqa.py:101-227]()

## Image Processing

Both datasets implement image compression to handle size constraints for different LLM providers.

**Compression Strategies:**

| Provider Type | Format | Compression | Max Size |
|---------------|--------|-------------|----------|
| Claude models | JPEG | Iterative resize (90% scale) | 3.6MB |
| Other models | PNG | Original format | No limit |

```mermaid
graph TB
    subgraph "Image Compression Pipeline"
        Input["decoded_image: PIL.Image"]
        CheckProvider["Check provider type"]
        ClaudeFlow["'claude' in model_string"]
        OtherFlow["Other providers"]
    end
    
    subgraph "Claude Compression"
        ConvertRGB["Convert to RGB if needed"]
        SaveJPEG["Save as JPEG"]
        CheckSize["size <= 3.6MB?"]
        Resize["Resize by 90%"]
        Buffer1["BytesIO buffer"]
    end
    
    subgraph "Standard Processing"
        SavePNG["Save as PNG"]
        Buffer2["BytesIO buffer"]
        Return["Return bytes"]
    end
    
    Input --> CheckProvider
    CheckProvider --> ClaudeFlow
    CheckProvider --> OtherFlow
    
    ClaudeFlow --> ConvertRGB
    ConvertRGB --> SaveJPEG
    SaveJPEG --> CheckSize
    CheckSize -->|No| Resize
    Resize --> SaveJPEG
    CheckSize -->|Yes| Buffer1
    Buffer1 --> Return
    
    OtherFlow --> SavePNG
    SavePNG --> Buffer2
    Buffer2 --> Return
    
    style Input fill:#e1f5fe
    style CheckProvider fill:#fff3e0
    style ConvertRGB fill:#f3e5f5
```

Sources: [textgrad/tasks/multimodal/mathvista.py:15-42](), [textgrad/tasks/multimodal/scienceqa.py:13-40]()

## Integration with Core Framework

Multimodal datasets integrate with TextGrad's core components through the `ImageQALoss` function and `Variable` system.

```mermaid
graph TB
    subgraph "Optimization Pipeline"
        Instance["instance: Variable"]
        TestObjective["test_time_objective()"]
        ImageQALoss["ImageQALoss"]
        Engine["evaluation_api: EngineLM"]
    end
    
    subgraph "Variable Creation"
        VarImage["Variable(image_bytes)"]
        VarQuestion["Variable(question)"]
        VarResponse["Variable(response)"]
        RequiresGrad["requires_grad: bool"]
    end
    
    subgraph "Loss Computation"
        EvalInstruction["evaluation_instruction"]
        LossCall["eval_fn(question, image, response)"]
        Gradient["Gradient computation"]
    end
    
    Instance --> TestObjective
    TestObjective --> VarImage
    TestObjective --> VarQuestion
    TestObjective --> ImageQALoss
    
    VarImage --> RequiresGrad
    VarQuestion --> RequiresGrad
    VarResponse --> RequiresGrad
    
    ImageQALoss --> EvalInstruction
    ImageQALoss --> LossCall
    ImageQALoss --> Engine
    
    LossCall --> Gradient
    
    style TestObjective fill:#e1f5fe
    style ImageQALoss fill:#fff3e0
    style Gradient fill:#f3e5f5
```

**Test-Time Objective Pattern:**
```python
def test_time_objective(instance: Variable):
    var_image = Variable(image, role_description="image input", requires_grad=False)
    var_question = Variable(question, role_description="question input", requires_grad=False)
    return eval_fn(question=var_question, image=var_image, response=instance)
```

**Evaluation Function Pattern:**
Both datasets provide instance-specific evaluation functions that extract and normalize answers, then compare with ground truth for scoring.

Sources: [textgrad/tasks/multimodal/mathvista.py:304-313](), [textgrad/tasks/multimodal/scienceqa.py:191-198](), [textgrad/tasks/multimodal/mathvista.py:335-342](), [textgrad/tasks/multimodal/scienceqa.py:220-227]()

---

# Page: MathVista Integration

# MathVista Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/tasks/multimodal/__init__.py](textgrad/tasks/multimodal/__init__.py)
- [textgrad/tasks/multimodal/mathvista.py](textgrad/tasks/multimodal/mathvista.py)
- [textgrad/tasks/multimodal/scienceqa.py](textgrad/tasks/multimodal/scienceqa.py)

</details>



This document covers the integration of the MathVista visual math reasoning dataset with TextGrad's optimization framework. The integration enables test-time optimization of solutions to visual mathematical problems through multimodal LLM interactions.

For general multimodal workflow patterns, see [Multimodal Workflows](#4.3). For ScienceQA dataset integration, see [ScienceQA Integration](#4.2).

## Overview

The MathVista integration provides a complete pipeline for loading, processing, and optimizing responses to visual mathematical reasoning problems. The system handles image compression, answer extraction, normalization, and evaluation within TextGrad's computational graph framework.

```mermaid
graph TB
    subgraph "Dataset Loading"
        HF["HuggingFace Dataset<br/>AI4Math/MathVista"]
        MVDataset["MathVistaDataset"]
        LoadFunc["load_multimodal_instance_task()"]
    end
    
    subgraph "Data Processing"
        CompressImg["compress_image()"]
        TaskInstr["Task Instructions"]
        QuesData["Question Metadata"]
    end
    
    subgraph "TextGrad Integration"
        Variable["Variable<br/>(image, query, response)"]
        ImageQALoss["ImageQALoss"]
        TestTimeObj["Test-time Objective"]
    end
    
    subgraph "Answer Processing"
        ExtractAns["extract_answer()"]
        NormalizeAns["normalize_extracted_answer()"]
        SafeEqual["safe_equal()"]
    end
    
    HF --> MVDataset
    LoadFunc --> MVDataset
    MVDataset --> CompressImg
    MVDataset --> TaskInstr
    MVDataset --> QuesData
    
    CompressImg --> Variable
    TaskInstr --> Variable
    Variable --> ImageQALoss
    ImageQALoss --> TestTimeObj
    
    TestTimeObj --> ExtractAns
    ExtractAns --> NormalizeAns
    NormalizeAns --> SafeEqual
```

Sources: [textgrad/tasks/multimodal/mathvista.py:1-343](), [textgrad/tasks/multimodal/__init__.py:4-8]()

## Dataset Implementation

The `MathVistaDataset` class inherits from `Dataset` and implements the core functionality for handling visual math problems. The class loads data from HuggingFace's AI4Math/MathVista dataset and processes it for TextGrad optimization.

### Class Structure

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `__init__` | Initialize dataset with evaluation API and configuration | Sets up caching, instructions, and data loading |
| `__getitem__` | Return processed dataset item | Image compression, query formatting, objective creation |
| `__len__` | Return dataset size | Standard dataset interface |
| Task Instructions | Default prompting strategy | `get_default_task_instruction()` |
| Evaluation Instructions | Response evaluation prompts | `get_default_evaluation_instruction()` |

```mermaid
graph LR
    Init["__init__()<br/>evaluation_api, split, root"]
    GetItem["__getitem__()<br/>index"]
    TaskObj["_get_instance_test_time_objective()"]
    EvalFn["_get_instance_eval_fn()"]
    
    Init --> GetItem
    GetItem --> TaskObj
    GetItem --> EvalFn
    
    subgraph "Data Processing"
        CompImg["compress_image()"]
        FormatQuery["Query Formatting"]
        QuesData["Question Metadata"]
    end
    
    GetItem --> CompImg
    GetItem --> FormatQuery
    GetItem --> QuesData
```

Sources: [textgrad/tasks/multimodal/mathvista.py:225-277]()

### Image Processing

The system includes sophisticated image compression to handle size constraints across different LLM providers:

```mermaid
graph TB
    DecImg["decoded_image<br/>(PIL Image)"]
    CheckProvider["Check Provider<br/>Claude vs Others"]
    
    subgraph "Compression Pipeline"
        CompressFunc["compress_image()"]
        ConvertRGB["Convert to RGB/L"]
        InitialSave["Save as JPEG"]
        CheckSize["Size > 3.6MB?"]
        ResizeLoop["Resize Loop<br/>width * 0.9, height * 0.9"]
        FinalBuffer["Final Buffer"]
    end
    
    subgraph "Direct Processing"
        SavePNG["Save as PNG"]
        DirectBuffer["Direct Buffer"]
    end
    
    DecImg --> CheckProvider
    CheckProvider -->|Claude| CompressFunc
    CheckProvider -->|Others| SavePNG
    
    CompressFunc --> ConvertRGB
    ConvertRGB --> InitialSave
    InitialSave --> CheckSize
    CheckSize -->|Yes| ResizeLoop
    CheckSize -->|No| FinalBuffer
    ResizeLoop --> CheckSize
    
    SavePNG --> DirectBuffer
```

Sources: [textgrad/tasks/multimodal/mathvista.py:15-42](), [textgrad/tasks/multimodal/mathvista.py:254-261]()

## Answer Processing Pipeline

The MathVista integration implements a comprehensive answer processing system that handles multiple answer types and formats commonly found in mathematical reasoning problems.

### Answer Extraction

The `extract_answer()` function implements a multi-stage extraction process:

```mermaid
graph TB
    Response["LLM Response"]
    CheckEmpty["Empty Response?"]
    CheckMC["Multi-choice?<br/>Response in choices?"]
    TryInt["Try Integer<br/>Conversion"]
    TryFloat["Try Float<br/>Conversion"]
    QuickExt["Quick Extract<br/>Regex Pattern"]
    LLMExt["LLM Extraction<br/>GPT-3.5-turbo"]
    
    Response --> CheckEmpty
    CheckEmpty -->|No| CheckMC
    CheckMC -->|Yes| Response
    CheckMC -->|No| TryInt
    TryInt -->|Fail| TryFloat
    TryFloat -->|Fail| QuickExt
    QuickExt -->|Fail| LLMExt
    
    subgraph "LLM Extraction Process"
        DemoPrompt["demo_prompt<br/>Few-shot Examples"]
        TestPrompt["create_test_prompt()"]
        ChatOpenAI["ChatOpenAI<br/>gpt-3.5-turbo"]
    end
    
    LLMExt --> DemoPrompt
    DemoPrompt --> TestPrompt
    TestPrompt --> ChatOpenAI
```

The system includes comprehensive few-shot examples for different answer types:

| Answer Type | Example Format | Extraction Pattern |
|-------------|----------------|-------------------|
| Integer | `14` | Direct integer conversion |
| Float (1 decimal) | `0.6` | Float with precision rounding |
| Float (2 decimal) | `1.45` | Float with precision rounding |
| List | `[2007, 2008]` | String representation of list |
| Multiple Choice | `B` | Option letter extraction |

Sources: [textgrad/tasks/multimodal/mathvista.py:100-145](), [textgrad/tasks/multimodal/mathvista.py:46-83]()

### Answer Normalization

The `normalize_extracted_answer()` function standardizes answers according to question requirements:

```mermaid
graph LR
    ExtAnswer["Extracted Answer"]
    CheckType["Question Type"]
    
    subgraph "Multi-choice Processing"
        ExtractLetter["Extract Letter<br/>Regex: \\(([a-zA-Z])\\)"]
        CheckOptions["In Options?"]
        GetSimilar["get_most_similar()<br/>Levenshtein Distance"]
    end
    
    subgraph "Numeric Processing"
        IntConvert["Integer: int(float(x))"]
        FloatRound["Float: round(x, precision)"]
    end
    
    subgraph "List Processing"
        StrConvert["String Conversion"]
    end
    
    ExtAnswer --> CheckType
    CheckType -->|multi_choice| ExtractLetter
    CheckType -->|integer| IntConvert
    CheckType -->|float| FloatRound
    CheckType -->|list| StrConvert
    
    ExtractLetter --> CheckOptions
    CheckOptions -->|No| GetSimilar
```

Sources: [textgrad/tasks/multimodal/mathvista.py:156-209](), [textgrad/tasks/multimodal/mathvista.py:147-153]()

## TextGrad Integration Points

The MathVista dataset integrates with TextGrad's core components through two main interfaces:

### Test-time Objective Creation

```mermaid
graph TB
    GetItem["__getitem__()"]
    TestTimeObj["_get_instance_test_time_objective()"]
    
    subgraph "Objective Components"
        ImageQALoss["ImageQALoss<br/>evaluation_instruction, engine"]
        VarImage["Variable<br/>image, requires_grad=False"]
        VarQuestion["Variable<br/>question, requires_grad=False"]
        VarInstance["Variable<br/>response instance"]
    end
    
    subgraph "Loss Function Call"
        EvalFn["eval_fn(question, image, response)"]
        LossCompute["Loss Computation"]
    end
    
    GetItem --> TestTimeObj
    TestTimeObj --> ImageQALoss
    TestTimeObj --> VarImage
    TestTimeObj --> VarQuestion
    
    ImageQALoss --> EvalFn
    VarImage --> EvalFn
    VarQuestion --> EvalFn
    VarInstance --> EvalFn
    EvalFn --> LossCompute
```

Sources: [textgrad/tasks/multimodal/mathvista.py:304-313]()

### Evaluation Function Creation

The dataset creates instance-specific evaluation functions that extract and match answers:

```mermaid
graph TB
    GetInstanceEval["_get_instance_eval_fn()"]
    LambdaFunc["Lambda Function<br/>response → score, result_data"]
    
    subgraph "Evaluation Pipeline"
        ExtractAns["extract_answer()<br/>response.value, question_data"]
        NormAns["normalize_extracted_answer()<br/>extracted, question_data"]
        SafeEq["safe_equal()<br/>normalized, correct_answer"]
        ScoreCalc["Score Calculation<br/>1 if true_false else 0"]
    end
    
    subgraph "Result Data"
        ResultDict["Result Dictionary<br/>extracted_answer<br/>normalized_answer<br/>true_false"]
    end
    
    GetInstanceEval --> LambdaFunc
    LambdaFunc --> ExtractAns
    ExtractAns --> NormAns
    NormAns --> SafeEq
    SafeEq --> ScoreCalc
    ScoreCalc --> ResultDict
```

Sources: [textgrad/tasks/multimodal/mathvista.py:335-342](), [textgrad/tasks/multimodal/mathvista.py:315-333]()

## Task Loading Integration

The MathVista dataset is accessible through the unified multimodal task loading interface:

```mermaid
graph LR
    LoadFunc["load_multimodal_instance_task()"]
    TaskName["task_name: 'mathvista'"]
    EvalAPI["evaluation_api: EngineLM"]
    
    subgraph "MathVista Creation"
        MVImport["from textgrad.tasks.multimodal.mathvista<br/>import MathVistaDataset"]
        MVInstance["MathVistaDataset<br/>evaluation_api, split='testmini'"]
    end
    
    LoadFunc --> TaskName
    LoadFunc --> EvalAPI
    TaskName -->|mathvista| MVImport
    EvalAPI --> MVInstance
    MVImport --> MVInstance
```

The function supports additional parameters passed through `*args` and `**kwargs` to customize dataset behavior, including custom task and evaluation instructions.

Sources: [textgrad/tasks/multimodal/__init__.py:4-8]()

## Configuration and Customization

The MathVista integration supports extensive customization through initialization parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `evaluation_api` | `EngineLM` | Required | Engine for loss computation |
| `root` | `str` | `platformdirs.user_cache_dir("textgrad")` | Dataset cache directory |
| `split` | `str` | `"testmini"` | Dataset split (`"testmini"` or `"test"`) |
| `task_instruction` | `str` | Default reasoning prompt | Custom task description |
| `evaluation_instruction` | `str` | Default evaluation prompt | Custom evaluation criteria |

The default task instruction emphasizes step-by-step mathematical reasoning:
> "You will answer a mathematical reasoning question based on an image. Please ensure you accurately interpret the image and think step by step."

The default evaluation instruction focuses on reasoning verification:
> "Please evaluate the existing answer to the visual math problem without solving it yourself. Verify that the answer provides accurate reasoning logic to address the question."

Sources: [textgrad/tasks/multimodal/mathvista.py:226-238](), [textgrad/tasks/multimodal/mathvista.py:282-296]()

---

# Page: ScienceQA Integration

# ScienceQA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/tasks/multimodal/__init__.py](textgrad/tasks/multimodal/__init__.py)
- [textgrad/tasks/multimodal/mathvista.py](textgrad/tasks/multimodal/mathvista.py)
- [textgrad/tasks/multimodal/scienceqa.py](textgrad/tasks/multimodal/scienceqa.py)

</details>



This document covers the integration of the ScienceQA dataset within the TextGrad framework, providing multimodal optimization capabilities for scientific question answering tasks. The integration enables gradient-based optimization of responses to visual science questions through the `ScienceQADataset` class and associated processing utilities.

For information about the broader multimodal task system, see [Multimodal Capabilities](#4). For MathVista integration specifics, see [MathVista Integration](#4.1).

## Dataset Overview

The ScienceQA integration provides access to the ScienceQA dataset, which contains scientific questions paired with images and multiple-choice answers. The implementation handles dataset loading, image preprocessing, answer extraction, and evaluation within the TextGrad optimization framework.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ScienceQADataset` | Main dataset class | `__getitem__`, `__len__`, `load_scienceqa_data` |
| `load_multimodal_instance_task` | Factory function | Creates ScienceQA dataset instances |
| Answer extraction utilities | Response processing | `extract_answer`, `normalize_extracted_answer` |
| Image processing utilities | Multimodal support | `compress_image` |

Sources: [textgrad/tasks/multimodal/scienceqa.py:101-228](), [textgrad/tasks/multimodal/__init__.py:10-13]()

## System Architecture

```mermaid
graph TB
    subgraph "TextGrad Core"
        Variable["Variable"]
        ImageQALoss["ImageQALoss"]
        EngineLM["EngineLM"]
    end
    
    subgraph "ScienceQA Integration"
        LoadTask["load_multimodal_instance_task"]
        ScienceQADataset["ScienceQADataset"]
        CompressImage["compress_image"]
        ExtractAnswer["extract_answer"]
        NormalizeAnswer["normalize_extracted_answer"]
    end
    
    subgraph "Data Sources"
        HFDatasets["datasets.load_dataset"]
        ScienceQAData["derek-thomas/ScienceQA"]
        CachedData["Local disk cache"]
    end
    
    subgraph "Evaluation Pipeline"
        TestTimeObjective["_get_instance_test_time_objective"]
        InstanceEvalFn["_get_instance_eval_fn"]
        EvalExtractionMatching["eval_extraction_and_matching"]
    end
    
    LoadTask --> ScienceQADataset
    ScienceQADataset --> HFDatasets
    HFDatasets --> ScienceQAData
    ScienceQAData --> CachedData
    
    ScienceQADataset --> CompressImage
    ScienceQADataset --> TestTimeObjective
    ScienceQADataset --> InstanceEvalFn
    
    TestTimeObjective --> ImageQALoss
    TestTimeObjective --> Variable
    ImageQALoss --> EngineLM
    
    InstanceEvalFn --> EvalExtractionMatching
    EvalExtractionMatching --> ExtractAnswer
    EvalExtractionMatching --> NormalizeAnswer
```

Sources: [textgrad/tasks/multimodal/scienceqa.py:1-228](), [textgrad/tasks/multimodal/__init__.py:1-17]()

## Core Components

### ScienceQADataset Class

The `ScienceQADataset` class extends the base `Dataset` class and serves as the primary interface for accessing ScienceQA data within TextGrad. The class handles dataset initialization, caching, and provides standardized access to question-image-answer triplets.

**Key Parameters:**
- `evaluation_api`: The LLM engine used for evaluation
- `root`: Cache directory for dataset storage
- `split`: Dataset split (currently supports "test")
- `task_instruction`: Custom instruction for the task
- `evaluation_instruction`: Custom instruction for evaluation

**Core Methods:**
- `__getitem__(index)`: Returns processed data tuple for a single instance
- `load_scienceqa_data()`: Handles dataset loading with caching
- `get_default_task_instruction()`: Provides default task formatting
- `get_default_evaluation_instruction()`: Provides default evaluation criteria

Sources: [textgrad/tasks/multimodal/scienceqa.py:101-114](), [textgrad/tasks/multimodal/scienceqa.py:167-181]()

### Data Loading and Caching

The dataset implements a two-tier caching strategy: first attempting to load from local disk cache, then falling back to downloading from Hugging Face datasets. The implementation filters for examples with non-empty images and adds unique process IDs.

```mermaid
graph LR
    Start["Dataset Request"] --> CheckCache["Check Local Cache"]
    CheckCache -->|"Cache Hit"| LoadCache["Load from Disk"]
    CheckCache -->|"Cache Miss"| LoadHF["Load from HF"]
    LoadHF --> FilterImages["Filter Non-null Images"]
    FilterImages --> AddPIDs["Add Process IDs"]
    AddPIDs --> SaveCache["Save to Cache"]
    SaveCache --> Return["Return Dataset"]
    LoadCache --> Return
```

Sources: [textgrad/tasks/multimodal/scienceqa.py:167-181]()

## Data Processing Pipeline

### Instance Data Structure

Each dataset instance returns a standardized tuple containing:

1. `image_bytes`: Compressed image data
2. `query`: Formatted question with task instructions
3. `answer`: Ground truth answer index
4. `ques_data`: Metadata dictionary
5. `test_time_objective`: Loss function for optimization
6. `instance_eval_fn`: Evaluation function for scoring

```mermaid
graph TD
    RawData["Raw Dataset Item"] --> ExtractFields["Extract Fields"]
    ExtractFields --> ProcessImage["Process Image"]
    ExtractFields --> FormatQuery["Format Query"]
    ExtractFields --> CreateMetadata["Create Metadata"]
    
    ProcessImage --> CompressImage["compress_image()"]
    FormatQuery --> AddInstruction["Add task_instruction"]
    AddInstruction --> AddHint["Add hint (if present)"]
    AddHint --> AddChoices["Format choices"]
    
    CompressImage --> CreateObjective["_get_instance_test_time_objective"]
    CreateMetadata --> CreateEvalFn["_get_instance_eval_fn"]
    
    CreateObjective --> TestTimeObj["test_time_objective"]
    CreateEvalFn --> InstanceEval["instance_eval_fn"]
    
    TestTimeObj --> ReturnTuple["Return Data Tuple"]
    InstanceEval --> ReturnTuple
```

Sources: [textgrad/tasks/multimodal/scienceqa.py:115-154]()

### Image Processing

The integration handles image processing differently based on the evaluation engine. Claude models require compressed images due to API limitations, while other models use standard PNG encoding.

**Image Compression Logic:**
- Target maximum size: 3.6MB
- Compression method: Iterative resizing with LANCZOS resampling
- Fallback protection: Prevents excessive resolution loss

Sources: [textgrad/tasks/multimodal/scienceqa.py:13-40](), [textgrad/tasks/multimodal/scienceqa.py:136-143]()

## Answer Extraction and Evaluation

### Answer Processing Pipeline

The evaluation system implements a two-stage process: answer extraction from model responses followed by normalization and matching against ground truth.

```mermaid
graph TB
    ModelResponse["Model Response Text"] --> ExtractAnswer["extract_answer()"]
    ExtractAnswer --> RegexMatch["Regex Pattern Matching"]
    RegexMatch -->|"Match Found"| ExtractLetter["Extract Option Letter"]
    RegexMatch -->|"No Match"| FallbackExtract["Fallback Extraction"]
    
    ExtractLetter --> NormalizeAnswer["normalize_extracted_answer()"]
    FallbackExtract --> NormalizeAnswer
    
    NormalizeAnswer --> CheckOptions["Check Against Options"]
    CheckOptions -->|"Valid Option"| MapToIndex["Map to Choice Index"]
    CheckOptions -->|"Invalid"| FindSimilar["find_most_similar_choice()"]
    
    MapToIndex --> SafeEqual["safe_equal()"]
    FindSimilar --> SafeEqual
    SafeEqual --> Score["Calculate Score"]
    Score --> ResultData["Return Result Data"]
```

Sources: [textgrad/tasks/multimodal/scienceqa.py:60-95](), [textgrad/tasks/multimodal/scienceqa.py:200-218]()

### Evaluation Functions

The `ScienceQADataset` creates two types of evaluation functions for each instance:

1. **Test-time Objective**: Uses `ImageQALoss` for gradient-based optimization
2. **Instance Evaluation**: Performs exact matching against ground truth answers

**Test-time Objective Function:**
- Creates `Variable` instances for image and question inputs
- Applies `ImageQALoss` with custom evaluation instructions
- Enables gradient computation for response optimization

**Instance Evaluation Function:**
- Extracts answers using regex patterns
- Normalizes extracted answers to choice indices
- Computes binary accuracy scores

Sources: [textgrad/tasks/multimodal/scienceqa.py:191-198](), [textgrad/tasks/multimodal/scienceqa.py:220-227]()

## Integration Patterns

### Factory Pattern Usage

The ScienceQA integration follows the factory pattern established in the multimodal task system. The `load_multimodal_instance_task` function serves as the entry point for creating dataset instances.

**Factory Function Call Pattern:**
```python
test_set = load_multimodal_instance_task(
    task_name="scienceqa", 
    evaluation_api=engine,
    split="test"
)
```

### Default Instructions

The dataset provides sensible defaults for both task and evaluation instructions:

**Default Task Instruction:**
"You will answer a scientific question based on an image. Please ensure you accurately interpret the image and think step by step. The last line of your answer should be formatted as follows: 'Answer: (X) Your Option.'"

**Default Evaluation Instruction:**
"Please evaluate the existing answer to the visual scientific problem without solving it yourself. Verify that the answer accurately understands the image, provides appropriate knowledge and reasoning logic to address the question."

Sources: [textgrad/tasks/multimodal/scienceqa.py:159-165](), [textgrad/tasks/multimodal/scienceqa.py:183-189](), [textgrad/tasks/multimodal/__init__.py:10-13]()

---

# Page: Multimodal Workflows

# Multimodal Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/TextGrad-Vision-MathVista.ipynb](examples/notebooks/TextGrad-Vision-MathVista.ipynb)
- [examples/notebooks/assets/176.png](examples/notebooks/assets/176.png)

</details>



This page covers the implementation patterns and architectural components for building end-to-end multimodal optimization workflows in TextGrad. It focuses on the general workflow structure and core components that enable optimization across both text and image modalities.

For specific dataset integrations, see [MathVista Integration](#4.1) and [ScienceQA Integration](#4.2). For practical usage examples, see [Multimodal Optimization](#5.4).

## Core Components Overview

Multimodal workflows in TextGrad combine several key components to enable gradient-based optimization across text and image inputs. The framework treats both modalities as differentiable variables within a unified computational graph.

```mermaid
graph TB
    subgraph "Input Layer"
        ImageVar["Variable(image_data, requires_grad=False)"]
        TextVar["Variable(question_text, requires_grad=False)"]
        ResponseVar["Variable(response_text, requires_grad=True)"]
    end
    
    subgraph "Processing Layer"
        MultimodalCall["MultimodalLLMCall(engine)"]
        LossFunction["ImageQALoss(evaluation_instruction, engine)"]
    end
    
    subgraph "Optimization Layer"
        Optimizer["TGD(parameters=[response])"]
        BackwardEngine["SingletonBackwardEngine"]
    end
    
    ImageVar --> MultimodalCall
    TextVar --> MultimodalCall
    MultimodalCall --> ResponseVar
    
    TextVar --> LossFunction
    ImageVar --> LossFunction
    ResponseVar --> LossFunction
    
    LossFunction --> ResponseVar
    ResponseVar --> Optimizer
    BackwardEngine --> Optimizer
    
    style ImageVar fill:#e1f5fe
    style TextVar fill:#e1f5fe
    style ResponseVar fill:#fff3e0
    style MultimodalCall fill:#e8f5e8
    style LossFunction fill:#f3e5f5
```

**Sources:** [examples/notebooks/TextGrad-Vision-MathVista.ipynb:31-34](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:137-173](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:225-226]()

## Variable System for Multimodal Data

The `Variable` class in TextGrad handles both text and binary image data within the same computational framework. Image data is typically stored as binary content while maintaining gradient tracking capabilities.

| Variable Type | Data Format | Gradient Tracking | Role Description |
|---------------|-------------|-------------------|------------------|
| Image Variable | `bytes` | `requires_grad=False` | Image input for analysis |
| Text Variable | `str` | `requires_grad=False` | Question or instruction text |
| Response Variable | `str` | `requires_grad=True` | Generated response to optimize |

```mermaid
graph LR
    subgraph "Variable Creation Pattern"
        ImageFile["image_data = file.read()"] --> ImageVar["Variable(image_data, role_description='image to answer a question about', requires_grad=False)"]
        QuestionText["question_text = 'Find RS if...'"] --> TextVar["Variable(question_text, role_description='question', requires_grad=False)"]
        LLMCall["MultimodalLLMCall(engine)([image_var, question_var])"] --> ResponseVar["Variable(response_text, requires_grad=True)"]
    end
    
    style ImageVar fill:#e1f5fe
    style TextVar fill:#e1f5fe
    style ResponseVar fill:#fff3e0
```

**Sources:** [examples/notebooks/TextGrad-Vision-MathVista.ipynb:107-112](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:137-146](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:172-174]()

## Multimodal Processing Architecture

The `MultimodalLLMCall` function serves as the bridge between multimodal inputs and text generation. It accepts a list of `Variable` objects containing both image and text data, routing them appropriately to multimodal-capable language models.

```mermaid
graph TB
    subgraph "MultimodalLLMCall Processing"
        Input["List[Variable]<br/>[image_variable, question_variable]"]
        Engine["LLM Engine<br/>(gpt-4o, claude-3-5-sonnet, etc.)"]
        Output["Variable<br/>(generated response)"]
        
        Input --> Engine
        Engine --> Output
    end
    
    subgraph "Supported Engines"
        GPT4O["gpt-4o"]
        Claude["claude-3-5-sonnet-20240620"]
        Other["Other multimodal engines"]
    end
    
    Engine -.-> GPT4O
    Engine -.-> Claude
    Engine -.-> Other
    
    style Input fill:#e1f5fe
    style Output fill:#fff3e0
    style Engine fill:#e8f5e8
```

**Sources:** [examples/notebooks/TextGrad-Vision-MathVista.ipynb:33](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:225-226](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:279-280]()

## Loss Function Architecture

The `ImageQALoss` class provides specialized evaluation for multimodal question-answering tasks. It accepts image, question, and response variables to generate gradient feedback for optimization.

```mermaid
graph TB
    subgraph "ImageQALoss Structure"
        LossInit["ImageQALoss(evaluation_instruction, engine)"]
        LossCall["loss_fn(question=question_var, image=image_var, response=response_var)"]
        Evaluation["Variable<br/>(evaluation feedback)"]
    end
    
    subgraph "Loss Function Inputs"
        QuestionInput["question: Variable"]
        ImageInput["image: Variable"] 
        ResponseInput["response: Variable"]
    end
    
    subgraph "Configuration"
        EvalInstruction["evaluation_instruction: str<br/>'Does this seem like a complete and good answer for the image? Criticize heavily.'"]
        LossEngine["engine: str<br/>'gpt-4o'"]
    end
    
    QuestionInput --> LossCall
    ImageInput --> LossCall
    ResponseInput --> LossCall
    
    EvalInstruction --> LossInit
    LossEngine --> LossInit
    
    LossCall --> Evaluation
    
    style Evaluation fill:#f3e5f5
    style LossCall fill:#fff3e0
```

**Sources:** [examples/notebooks/TextGrad-Vision-MathVista.ipynb:277-282](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:372-373]()

## End-to-End Workflow Implementation

A complete multimodal workflow follows this pattern: data preparation, model inference, loss computation, gradient calculation, and parameter optimization.

```mermaid
graph TD
    subgraph "Workflow Steps"
        Step1["1. Load and prepare image data<br/>image_data = file.read()"]
        Step2["2. Create Variables<br/>image_var, question_var, response_var"]
        Step3["3. Generate initial response<br/>MultimodalLLMCall(engine)([image_var, question_var])"]
        Step4["4. Compute loss<br/>ImageQALoss(evaluation_instruction, engine)"]
        Step5["5. Backward propagation<br/>loss.backward()"]
        Step6["6. Optimize response<br/>TGD.step()"]
    end
    
    subgraph "Code Entities"
        FileRead["with open(image_path, 'rb') as file:<br/>    image_data = file.read()"]
        VarCreation["tg.Variable(data, role_description, requires_grad)"]
        MultimodalCall["MultimodalLLMCall('gpt-4o')"]
        LossComp["ImageQALoss(evaluation_instruction, engine)"]
        BackwardPass["loss.backward()"]
        OptimizerStep["tg.TGD(parameters=[response])<br/>optimizer.step()"]
    end
    
    Step1 --> FileRead
    Step2 --> VarCreation
    Step3 --> MultimodalCall
    Step4 --> LossComp
    Step5 --> BackwardPass
    Step6 --> OptimizerStep
    
    style Step1 fill:#e1f5fe
    style Step3 fill:#e8f5e8
    style Step4 fill:#f3e5f5
    style Step6 fill:#fff3e0
```

**Sources:** [examples/notebooks/TextGrad-Vision-MathVista.ipynb:107-112](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:225-226](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:277-282](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:398-399](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:447-449]()

## Implementation Pattern

The standard implementation pattern for multimodal workflows involves several key setup steps and execution phases:

### Setup Phase
```python
# Engine configuration
tg.set_backward_engine("gpt-4o", override=True)

# Variable creation
image_variable = tg.Variable(image_data, role_description="image to answer a question about", requires_grad=False)
question_variable = tg.Variable(question_text, role_description="question", requires_grad=False)

# Loss function initialization  
loss_fn = ImageQALoss(
    evaluation_instruction="Does this seem like a complete and good answer for the image? Criticize heavily.",
    engine="gpt-4o"
)

# Optimizer setup
optimizer = tg.TGD(parameters=[response])
```

### Execution Phase
```python
# Generate initial response
response = MultimodalLLMCall("gpt-4o")([image_variable, question_variable])

# Compute loss and optimize
loss = loss_fn(question=question_variable, image=image_variable, response=response)
loss.backward()
optimizer.step()
```

**Sources:** [examples/notebooks/TextGrad-Vision-MathVista.ipynb:66](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:137-174](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:277-282](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:398-399](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:447-449]()

## Best Practices

### Image Data Handling
- Load images as binary data using `file.read()` in binary mode
- Set `requires_grad=False` for image variables as they are typically fixed inputs
- Use descriptive `role_description` parameters to help the optimization process

### Engine Selection
- Use multimodal-capable engines like `gpt-4o` or `claude-3-5-sonnet-20240620`
- Configure the backward engine to match or exceed the capabilities of the forward engine
- Consider engine-specific multimodal capabilities when designing workflows

### Loss Function Design
- Provide clear, specific evaluation instructions that focus on the optimization target
- Use the same engine for loss evaluation as the backward engine when possible
- Design evaluation criteria that provide actionable feedback for improvement

**Sources:** [examples/notebooks/TextGrad-Vision-MathVista.ipynb:107-112](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:277-282](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:66]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Tutorial-Solution-Optimization.ipynb](examples/notebooks/Tutorial-Solution-Optimization.ipynb)
- [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb](examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb)

</details>



This page provides practical examples demonstrating how to use TextGrad for various optimization tasks. TextGrad enables gradient-based optimization of text by treating language models as differentiable functions. We'll cover common usage patterns and concrete examples of how TextGrad can be applied to different scenarios.

For detailed information about specific components referenced in these examples, see [Core Components](#2).

## Common Usage Pattern

All TextGrad optimization tasks follow a similar pattern, inspired by PyTorch's workflow:

### Core TextGrad Workflow

```mermaid
flowchart LR
    A["tg.Variable(requires_grad=True)"] --> B["tg.get_engine() + tg.set_backward_engine()"]
    B --> C["tg.TextLoss() or tg.autograd.FormattedLLMCall()"]
    C --> D["tg.TGD(parameters=[...])"]
    D --> E["loss.backward() + optimizer.step()"]
    E --> F["Optimized Variable.value"]
```

The basic workflow involves:

1. **Create Variables** - Define `tg.Variable` instances with text to optimize, setting `requires_grad=True` for ones you want to update
2. **Configure Engine** - Use `tg.get_engine()` to create an LLM engine and `tg.set_backward_engine()` to configure gradient computation
3. **Define Loss** - Create a `tg.TextLoss` for simple evaluation or `tg.autograd.FormattedLLMCall` for structured prompting
4. **Create Optimizer** - Initialize a `tg.TGD` (Textual Gradient Descent) optimizer with your variables
5. **Optimization Loop** - Compute the loss, calculate gradients with `loss.backward()`, and update with `optimizer.step()`

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:44-66](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:218-232]()

## Solution Optimization

TextGrad can optimize solutions to problems by iteratively improving them based on feedback from a language model. This example demonstrates optimizing a mathematical solution.

```mermaid
flowchart TD
    A["Initial Math Solution"] --> B["Variable(solution, requires_grad=True)"]
    B --> C["Define Loss Function"]
    C --> D["Compute Loss"]
    D --> E["loss.backward()"]
    E --> F["optimizer.step()"]
    F --> G["Improved Solution"]
```

### Example: Mathematical Solution Optimization

The following example optimizes a solution to a quadratic equation:

1. First, create a variable with an initial solution:

```python
initial_solution = """To solve the equation 3x^2 - 7x + 2 = 0, we use the quadratic formula:
x = (-b ± √(b^2 - 4ac)) / 2a
a = 3, b = -7, c = 2
x = (7 ± √((-7)^2 + 4(3)(2))) / 6
x = (7 ± √73) / 6
The solutions are:
x1 = (7 + √73)
x2 = (7 - √73)"""

solution = tg.Variable(initial_solution, 
                      requires_grad=True,
                      role_description="solution to the math question")
```

2. Create a loss function to evaluate the solution:

```python
loss_system_prompt = tg.Variable("""You will evaluate a solution to a math question. 
Do not attempt to solve it yourself, do not give a solution, only identify errors. Be super concise.""",
                                requires_grad=False,
                                role_description="system prompt")
                             
loss_fn = tg.TextLoss(loss_system_prompt)
optimizer = tg.TGD([solution])
```

3. Perform the optimization:

```python
loss = loss_fn(solution)
loss.backward()
optimizer.step()
```

4. The solution is now improved, with errors corrected:

```
To solve the equation 3x^2 - 7x + 2 = 0, we use the quadratic formula:
x = (-b ± √(b^2 - 4ac)) / 2a

Given:
a = 3, b = -7, c = 2

Substitute the values into the formula:
x = (7 ± √((-7)^2 - 4(3)(2))) / 6
x = (7 ± √(49 - 24)) / 6
x = (7 ± √25) / 6
x = (7 ± 5) / 6

The solutions are:
x1 = (7 + 5) / 6 = 12 / 6 = 2
x2 = (7 - 5) / 6 = 2 / 6 = 1/3
```

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:46-125]()

## Code Optimization

TextGrad can optimize code snippets to improve efficiency, readability, or correctness. This example demonstrates optimizing a function to improve its time complexity.

```mermaid
flowchart TD
    A["Initial Code Implementation"] --> B["Variable(code, requires_grad=True)"]
    C["Problem Description"] --> D["FormattedLLMCall"]
    B --> D
    D --> E["loss = loss_fn(problem, code)"]
    E --> F["loss.backward()"]
    F --> G["optimizer.step()"]
    G --> H["Optimized Code"]
```

### Example: Optimizing a Longest Increasing Subsequence Algorithm

This example demonstrates how to optimize a code implementation for finding the longest increasing subsequence:

1. First, define the problem and initial code implementation:

```python
problem_text = """Longest Increasing Subsequence (LIS)

Problem Statement:
Given a sequence of integers, find the length of the longest subsequence that is strictly increasing..."""

initial_solution = """
def longest_increasing_subsequence(nums):
    n = len(nums)
    dp = [1] * n
    
    for i in range(1, n):
        for j in range(i):
            if nums[i] > nums[j]:
                dp[i] = max(dp[i], dp[j] + 1)
    
    max_length = max(dp)
    lis = []
    
    for i in range(n - 1, -1, -1):
        if dp[i] == max_length:
            lis.append(nums[i])
            max_length -= 1
    
    return len(lis[::-1])
"""
```

2. Create variables and optimizer:

```python
code = tg.Variable(value=initial_solution,
                  requires_grad=True,
                  role_description="code instance to optimize")

problem = tg.Variable(problem_text, 
                     requires_grad=False, 
                     role_description="the coding problem")

optimizer = tg.TGD(parameters=[code])
```

3. Define a structured loss function using `FormattedLLMCall`:

```python
loss_system_prompt = "You are a smart language model that evaluates code snippets..."
loss_system_prompt = tg.Variable(loss_system_prompt, requires_grad=False, 
                                role_description="system prompt to the loss function")

instruction = """Think about the problem and the code snippet. Does the code solve the problem? What is the runtime complexity?"""

format_string = "{instruction}\nProblem: {problem}\nCurrent Code: {code}"
format_string = format_string.format(instruction=instruction)

fields = {"problem": None, "code": None}
formatted_llm_call = tg.autograd.FormattedLLMCall(engine=llm_engine,
                                                 format_string=format_string,
                                                 fields=fields,
                                                 system_prompt=loss_system_prompt)

def loss_fn(problem: tg.Variable, code: tg.Variable) -> tg.Variable:
    inputs = {"problem": problem, "code": code}
    
    return formatted_llm_call(inputs=inputs,
                             response_role_description=f"evaluation of the {code.get_role_description()}")
```

4. Perform optimization:

```python
loss = loss_fn(problem, code)
loss.backward()
optimizer.step()
```

5. The result is an optimized implementation with O(n log n) time complexity:

```python
import bisect

def longest_increasing_subsequence(nums):
    if not nums:
        return 0
    
    tails = []
    
    for num in nums:
        pos = bisect.bisect_left(tails, num)
        if pos == len(tails):
            tails.append(num)
        else:
            tails[pos] = num
    
    return len(tails)
```

This optimization results in significantly improved performance, with runtime reduced from several seconds to milliseconds for large inputs.

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:126-622]()

## TextGrad Variable and Computation Graph

When working with TextGrad, it's important to understand how variables form a computation graph that allows gradients to flow backward. The following diagram illustrates a typical computation graph for the code optimization example:

```mermaid
graph TD
    subgraph "Variables"
        CodeVar["Variable: code\nrequires_grad=True"] 
        ProblemVar["Variable: problem\nrequires_grad=False"]
        SystemVar["Variable: system_prompt\nrequires_grad=False"]
    end
    
    subgraph "Processing"
        FormattedCall["FormattedLLMCall"]
        LLMEngine["LLM Engine\n(e.g., gpt-4o)"]
    end
    
    subgraph "Results"
        LossVar["Variable: loss/evaluation\ncontains model critique"]
        Gradients["Gradients on 'code' variable\nsuggestions for improvement"]
    end
    
    CodeVar --> FormattedCall
    ProblemVar --> FormattedCall
    SystemVar --> FormattedCall
    FormattedCall --> LLMEngine
    LLMEngine --> LossVar
    LossVar --> |"backward()"|Gradients
    Gradients --> |"optimizer.step()"|CodeVar
```

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:268-283](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:327-456]()

## Additional Usage Examples

TextGrad supports a variety of optimization tasks beyond the examples shown above. For detailed information on these use cases, refer to the following pages:

- **Solution Optimization**: For more advanced examples of optimizing solutions, see [Solution Optimization](#5.1)
- **Code Optimization**: For more techniques on test-time code optimization, see [Code Optimization](#5.2)
- **Prompt Optimization**: For examples of optimizing prompts for LLMs, see [Prompt Optimization](#5.3)
- **Multimodal Optimization**: For optimizing text responses to multimodal inputs, see [Multimodal Optimization](#5.4)
- **Local Model Usage**: For using TextGrad with locally hosted models, see [Local Model Usage](#5.5)

## Optimization Process Visualization

The following diagram illustrates the complete optimization process in TextGrad, from initialization to obtaining optimized text:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Var as "Variable"
    participant LLM as "BlackboxLLM"
    participant Loss as "TextLoss"
    participant TGD as "TGD Optimizer"
    
    User->>Var: Create Variable(text, requires_grad=True)
    User->>LLM: Create BlackboxLLM(engine)
    User->>Loss: Create TextLoss(system_prompt)
    User->>TGD: Create TGD([variable])
    
    loop Optimization
        User->>Loss: loss = loss_fn(variable)
        Loss->>LLM: Forward pass through LLM
        LLM-->>Loss: LLM evaluation/critique
        User->>Loss: loss.backward()
        Loss->>Var: Compute gradients
        User->>TGD: optimizer.step()
        TGD->>Var: Update variable value
    end
    
    User->>Var: Get optimized text
```

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:90-125](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:493-622]()

## Conclusion

TextGrad provides a flexible framework for optimizing text using gradient-based methods, similar to how traditional deep learning frameworks optimize numerical parameters. The examples above demonstrate the core usage patterns, but TextGrad can be applied to many other text optimization scenarios as well.

For most applications, you'll follow a consistent pattern of creating variables, defining loss functions, calculating gradients with `backward()`, and updating variables with the optimizer's `step()` method.

---

# Page: Solution Optimization

# Solution Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Tutorial-Solution-Optimization.ipynb](examples/notebooks/Tutorial-Solution-Optimization.ipynb)
- [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb](examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb)

</details>



This document covers the optimization of mathematical solutions and problem-solving approaches using TextGrad's gradient-based text optimization framework. Solution optimization enables automatic refinement of mathematical derivations, code implementations, and problem-solving strategies through iterative feedback and improvement.

For prompt optimization techniques, see [5.4](#5.4). For code-specific optimization patterns, see [5.2](#5.2).

## Overview

Solution optimization in TextGrad treats solutions as differentiable text variables that can be systematically improved through gradient-based feedback. The framework supports optimization of mathematical proofs, algorithmic solutions, and problem-solving approaches by leveraging LLM-based evaluation and iterative refinement.

The core workflow involves defining the solution as a `Variable` with gradient tracking enabled, creating evaluation functions using loss components, and applying the `TextualGradientDescent` optimizer to iteratively improve the solution quality.

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:1-158](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:1-654]()

## Core Solution Optimization Workflow

```mermaid
graph TB
    subgraph "Solution Definition"
        InitSol["initial_solution: str"]
        SolVar["tg.Variable(initial_solution, requires_grad=True)"]
    end
    
    subgraph "Evaluation Setup"
        SysPrompt["loss_system_prompt: tg.Variable"]
        LossFn["tg.TextLoss(loss_system_prompt)"]
        FormLLM["tg.autograd.FormattedLLMCall"]
    end
    
    subgraph "Optimization Process"
        TGDOpt["tg.TGD([solution])"]
        Forward["loss_fn(solution)"]
        Backward["loss.backward()"]
        Step["optimizer.step()"]
    end
    
    subgraph "Engine Integration"
        Engine["tg.get_engine('gpt-4o')"]
        BackEngine["tg.set_backward_engine(engine)"]
    end
    
    InitSol --> SolVar
    SysPrompt --> LossFn
    SolVar --> TGDOpt
    SolVar --> Forward
    LossFn --> Forward
    Forward --> Backward
    Backward --> Step
    TGDOpt --> Step
    
    Engine --> BackEngine
    BackEngine --> Forward
    BackEngine --> Backward
    
    Step --> SolVar
```

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:44-66](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:218-232]()

## Mathematical Solution Optimization

### Basic Mathematical Problem Solving

Mathematical solution optimization focuses on correcting errors in mathematical derivations and improving solution clarity. The process identifies computational mistakes, formula errors, and presentation issues.

```mermaid
graph LR
    subgraph "Problem Components"
        InitSol["initial_solution"]
        Problem["math_problem"]
    end
    
    subgraph "TextGrad Variables"
        SolVar["tg.Variable(initial_solution, requires_grad=True, role_description='solution to the math question')"]
        SysVar["tg.Variable(system_prompt, requires_grad=False, role_description='system prompt')"]
    end
    
    subgraph "Evaluation Process"
        TextLoss["tg.TextLoss(system_prompt)"]
        LossCall["loss_fn(solution)"]
        ErrorId["Error Identification"]
    end
    
    subgraph "Optimization Loop"
        Backward["loss.backward()"]
        TGDStep["tg.TGD([solution]).step()"]
        Updated["Updated Solution"]
    end
    
    InitSol --> SolVar
    Problem --> SysVar
    SysVar --> TextLoss
    SolVar --> LossCall
    TextLoss --> LossCall
    LossCall --> ErrorId
    ErrorId --> Backward
    Backward --> TGDStep
    TGDStep --> Updated
    Updated --> SolVar
```

The mathematical optimization example demonstrates correction of quadratic formula errors:

| Component | Initial State | After Optimization |
|-----------|---------------|-------------------|
| Discriminant | `b^2 + 4ac` (incorrect) | `b^2 - 4ac` (correct) |
| Denominator | `6` (incorrect) | `2a` (correct) |
| Final Solutions | Missing division | Proper calculation with division |

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:47-126]()

### Error Detection and Correction

The system prompt guides error identification without providing solutions:

```
"You will evaluate a solution to a math question. 
Do not attempt to solve it yourself, do not give a solution, only identify errors. Be super concise."
```

This approach ensures the optimization process focuses on correction rather than replacement, maintaining the original solution structure while fixing specific errors.

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:60-63]()

## Code Solution Optimization

### Test-Time Loss Implementation

Code optimization uses `FormattedLLMCall` for structured evaluation combining problem context with code analysis:

```mermaid
graph TB
    subgraph "Code Components"
        ProbText["problem_text: str"]
        InitCode["initial_solution: str"]
        TestCases["test_cases: list"]
    end
    
    subgraph "TextGrad Setup"
        CodeVar["tg.Variable(initial_solution, requires_grad=True, role_description='code instance to optimize')"]
        ProbVar["tg.Variable(problem_text, requires_grad=False, role_description='the coding problem')"]
        SysVar["loss_system_prompt: tg.Variable"]
    end
    
    subgraph "FormattedLLMCall Structure"
        FormatStr["format_string: '{instruction}\\nProblem: {problem}\\nCurrent Code: {code}'"]
        Fields["fields: {'problem': None, 'code': None}"]
        FormCall["tg.autograd.FormattedLLMCall(engine, format_string, fields, system_prompt)"]
    end
    
    subgraph "Optimization Results"
        Runtime["Runtime: 4.23s → 0.00383s"]
        Complexity["O(n²) → O(n log n)"]
        Algorithm["DP approach → Binary search with bisect"]
    end
    
    InitCode --> CodeVar
    ProbText --> ProbVar
    FormatStr --> FormCall
    Fields --> FormCall
    SysVar --> FormCall
    
    CodeVar --> FormCall
    ProbVar --> FormCall
    FormCall --> Runtime
    FormCall --> Complexity
    FormCall --> Algorithm
```

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:254-283](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:570-581]()

### Performance Optimization Example

The code optimization example demonstrates significant algorithmic improvements for the Longest Increasing Subsequence problem:

**Initial Implementation:**
- Time complexity: O(n²) dynamic programming approach
- Runtime: 4.23 seconds for 10,000 elements
- Unnecessary sequence reconstruction

**Optimized Implementation:**
- Time complexity: O(n log n) using binary search
- Runtime: 0.00383 seconds for 10,000 elements  
- Uses `bisect.bisect_left()` for efficient tail maintenance
- Simplified return logic

The optimization process identified and implemented the following improvements: simplification of return statements, algorithmic complexity reduction, removal of unnecessary operations, and adoption of Python built-in functions.

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:126-167](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:601-617]()

## Implementation Patterns

### Variable Configuration

Solution optimization requires specific `Variable` configurations:

```python
# Solution variable - requires gradient tracking
solution = tg.Variable(initial_solution,
                      requires_grad=True,
                      role_description="solution to optimize")

# Context variables - no gradient tracking needed  
problem = tg.Variable(problem_text,
                     requires_grad=False,
                     role_description="problem context")
```

The `role_description` parameter provides context for gradient computation and helps the LLM understand the optimization target.

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:56-58](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:222-229]()

### Loss Function Design

Two primary approaches for loss function implementation:

**Simple TextLoss:**
- Direct evaluation using system prompt
- Suitable for straightforward error detection
- Used in mathematical solution optimization

**FormattedLLMCall:**
- Structured input formatting
- Multiple variable integration  
- Complex evaluation criteria
- Used in code optimization scenarios

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:65](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:272-275]()

### Optimization Loop Structure

```mermaid
graph LR
    subgraph "Standard Optimization Cycle"
        ZeroGrad["optimizer.zero_grad()"]
        Forward["loss = loss_fn(variables)"]
        Backward["loss.backward()"]
        Step["optimizer.step()"]
    end
    
    subgraph "Iterative Improvement"
        Evaluate["Evaluate Current Solution"]
        Update["Update Based on Gradients"]
        Test["Test Improved Solution"]
    end
    
    ZeroGrad --> Forward
    Forward --> Backward  
    Backward --> Step
    Step --> ZeroGrad
    
    Forward --> Evaluate
    Step --> Update
    Update --> Test
    Test --> Evaluate
```

The optimization loop follows standard gradient descent patterns with LLM-based gradient computation replacing numerical derivatives.

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:547-551](), [examples/notebooks/Tutorial-Solution-Optimization.ipynb:123-125]()

## Integration with TextGrad Components

Solution optimization leverages core TextGrad components:

| Component | Role in Solution Optimization | Key Classes |
|-----------|-------------------------------|-------------|
| Variables | Solution representation and tracking | `tg.Variable` |
| Loss Functions | Solution evaluation and feedback | `tg.TextLoss`, `tg.autograd.FormattedLLMCall` |
| Optimizers | Iterative solution improvement | `tg.TGD` |
| Engines | LLM backend for evaluation | `tg.get_engine()`, `tg.set_backward_engine()` |
| Autograd | Gradient computation and backpropagation | `loss.backward()` |

The modular design enables flexible combination of evaluation strategies with different optimization targets, supporting both mathematical and algorithmic solution refinement.

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:44-45](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:218-219]()

---

# Page: Code Optimization

# Code Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Tutorial-Solution-Optimization.ipynb](examples/notebooks/Tutorial-Solution-Optimization.ipynb)
- [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb](examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb)

</details>



This document covers test-time optimization of code solutions and programming tasks using TextGrad's gradient-based approach. Code optimization focuses specifically on improving algorithmic implementations through iterative refinement based on performance metrics, correctness evaluation, and efficiency analysis.

For mathematical solution optimization, see [Solution Optimization](#5.1). For multimodal task optimization involving code, see [Multimodal Optimization](#5.4).

## Overview

Code optimization in TextGrad treats source code as differentiable variables that can be iteratively improved through gradient-based feedback. The system evaluates code quality across multiple dimensions including correctness, performance, readability, and algorithmic complexity, then generates textual gradients to guide improvements.

```mermaid
graph TB
    InitialCode["initial_solution<br/>Variable(requires_grad=True)"]
    Problem["problem_text<br/>Variable(requires_grad=False)"]
    
    TestCases["Test Cases<br/>Validation Functions"]
    LossFunction["FormattedLLMCall<br/>Code Evaluation"]
    
    Optimizer["TGD<br/>optimizer.step()"]
    OptimizedCode["Improved Code<br/>Better Performance"]
    
    InitialCode --> LossFunction
    Problem --> LossFunction  
    TestCases --> LossFunction
    
    LossFunction --> Optimizer
    Optimizer --> OptimizedCode
    OptimizedCode --> LossFunction
    
    subgraph "Evaluation Metrics"
        Runtime["Runtime Performance"]
        Complexity["Algorithmic Complexity"]
        Correctness["Test Case Validation"]
    end
    
    LossFunction --> Runtime
    LossFunction --> Complexity
    LossFunction --> Correctness
```

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:126-232]()

## Variable Setup for Code Optimization

Code optimization requires careful variable initialization to distinguish between elements that should be optimized versus those that remain fixed during the optimization process.

| Variable Type | `requires_grad` | Role | Example |
|---------------|-----------------|------|---------|
| Code Solution | `True` | Target for optimization | Algorithm implementation |
| Problem Statement | `False` | Fixed context | Problem description |
| System Prompt | `False` | Evaluation guidance | Loss function instructions |
| Test Cases | `False` | Validation criteria | Input/output pairs |

The code variable represents the primary optimization target:

```python
code = tg.Variable(value=initial_solution,
                   requires_grad=True,
                   role_description="code instance to optimize")

problem = tg.Variable(problem_text, 
                      requires_grad=False, 
                      role_description="the coding problem")
```

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:222-232]()

## Test-Time Loss Functions

### FormattedLLMCall Structure

The `FormattedLLMCall` operation provides structured evaluation by combining multiple input variables into a formatted prompt template. This enables consistent code assessment across optimization iterations.

```mermaid
graph LR
    subgraph "Input Variables"
        ProblemVar["problem<br/>Variable"]
        CodeVar["code<br/>Variable"] 
        SystemPrompt["loss_system_prompt<br/>Variable"]
    end
    
    subgraph "FormattedLLMCall"
        FormatString["format_string<br/>'{instruction}\\nProblem: {problem}\\nCurrent Code: {code}'"]
        Fields["fields<br/>{'problem': None, 'code': None}"]
        Engine["llm_engine<br/>gpt-4o"]
    end
    
    subgraph "Output"
        Evaluation["Code Evaluation<br/>Runtime Analysis<br/>Correctness Assessment"]
    end
    
    ProblemVar --> FormatString
    CodeVar --> FormatString
    SystemPrompt --> Engine
    
    FormatString --> Evaluation
    Fields --> Evaluation
    Engine --> Evaluation
```

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:267-283]()

### Loss Function Implementation

The loss function combines structured prompting with role-based evaluation:

```python
formatted_llm_call = tg.autograd.FormattedLLMCall(
    engine=llm_engine,
    format_string=format_string,
    fields=fields,
    system_prompt=loss_system_prompt
)

def loss_fn(problem: tg.Variable, code: tg.Variable) -> tg.Variable:
    inputs = {"problem": problem, "code": code}
    return formatted_llm_call(
        inputs=inputs,
        response_role_description=f"evaluation of the {code.get_role_description()}"
    )
```

The system prompt guides evaluation focus:
- Runtime complexity analysis
- Correctness verification
- Code quality assessment
- Optimization suggestions

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:260-283]()

## Optimization Workflow

### Gradient Computation and Optimization Loop

The optimization process follows the standard TextGrad pattern with code-specific evaluation criteria:

```mermaid
graph TB
    StartCode["Initial Code<br/>O(n²) Implementation"]
    
    subgraph "Optimization Iteration"
        ForwardPass["loss = loss_fn(problem, code)<br/>Code Evaluation"]
        BackwardPass["loss.backward()<br/>Gradient Generation"]
        UpdateStep["optimizer.step()<br/>Code Improvement"]
        ZeroGrad["optimizer.zero_grad()<br/>Reset Gradients"]
    end
    
    TestValidation["Test Case Validation<br/>Performance Measurement"]
    
    Decision{"Performance<br/>Improved?"}
    
    FinalCode["Optimized Code<br/>O(n log n) Implementation"]
    
    StartCode --> ForwardPass
    ForwardPass --> BackwardPass
    BackwardPass --> UpdateStep
    UpdateStep --> TestValidation
    TestValidation --> Decision
    
    Decision -->|"Yes, Continue"| ZeroGrad
    ZeroGrad --> ForwardPass
    
    Decision -->|"Satisfactory"| FinalCode
```

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:314-551]()

### Performance Measurement Integration

Code optimization typically integrates runtime performance measurement with correctness validation:

```python
# Performance evaluation
start_time = time.time()
result = optimized_function(test_input)
end_time = time.time()
runtime = end_time - start_time

# Correctness validation
test_longest_increasing_subsequence(optimized_function)
```

The optimization process achieved significant performance improvements in the provided example:
- Initial runtime: ~4.24 seconds
- After first optimization: ~4.28 seconds  
- After second optimization: ~0.00383 seconds (1000x improvement)
- Algorithmic complexity: O(n²) → O(n log n)

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:187-199](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:570-581]()

## Engine and Optimizer Configuration

### Engine Setup

Code optimization requires careful engine configuration for consistent evaluation:

```python
llm_engine = tg.get_engine("gpt-4o")
tg.set_backward_engine(llm_engine)
optimizer = tg.TGD(parameters=[code])
```

The backward engine handles gradient computation through LLM-based feedback, while TGD performs parameter updates on the code variable.

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:218-232]()

### System Prompt Design

Effective system prompts focus evaluation on specific code quality dimensions:

```python
loss_system_prompt = """You are a smart language model that evaluates code snippets. 
You do not solve problems or propose new code snippets, only evaluate existing 
solutions critically and give very concise feedback."""
```

The prompt constrains the evaluator to provide focused feedback rather than alternative implementations, ensuring gradients guide incremental improvements.

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:261-262]()

## Best Practices

### Validation Strategy

Code optimization should always include comprehensive test case validation to ensure correctness is maintained during performance improvements:

1. **Functional Correctness**: Validate algorithm output against expected results
2. **Edge Case Handling**: Test boundary conditions and special cases  
3. **Performance Measurement**: Quantify runtime improvements objectively
4. **Complexity Analysis**: Verify algorithmic complexity improvements

### Optimization Targets

Effective code optimization targets multiple quality dimensions:

- **Algorithmic Efficiency**: Complexity reduction (O(n²) → O(n log n))
- **Implementation Quality**: Code readability and maintainability
- **Resource Usage**: Memory consumption and space complexity
- **Error Handling**: Robustness and edge case coverage

### Iterative Refinement

The optimization process benefits from multiple iterations, as each step can address different aspects of code quality. The example demonstrates progressive improvement from basic correctness feedback to advanced algorithmic optimization.

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:76-107](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:547-581]()

---

# Page: Chameleon Agent Applications

# Chameleon Agent Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/chameleon/README.md](examples/notebooks/chameleon/README.md)
- [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb](examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb)

</details>



This document covers the integration of TextGrad with Chameleon, a complex agentic AI system that performs multi-step reasoning and tool execution. The Chameleon agent demonstrates how TextGrad can optimize entire chains of reasoning in multi-modal tasks, particularly focusing on scientific question answering with image analysis.

For basic TextGrad optimization concepts, see [Optimization (TGD)](#2.4). For multimodal task handling, see [Multimodal Capabilities](#4).

## System Overview

The Chameleon agent represents a sophisticated application of TextGrad's optimization capabilities to multi-step reasoning systems. Unlike simple prompt optimization, Chameleon optimizes complex workflows involving multiple interconnected modules that must work together to solve multimodal scientific problems.

```mermaid
graph TB
    subgraph "Agent Architecture"
        ChameleonAgent["ChameleonAgent"]
        PolicyModule["Policy Module (Planner)"]
        ModuleSequence["Module Sequence Execution"]
    end
    
    subgraph "Core Modules"
        TextDetector["text_detector"]
        KnowledgeRetrieval["knowledge_retrieval"] 
        SolutionGenerator["solution_generator"]
        AnswerGenerator["answer_generator"]
    end
    
    subgraph "TextGrad Integration"
        Variables["tg.Variable instances"]
        LossFn["ImageQALoss"]
        Optimization["Multi-module optimization"]
    end
    
    ChameleonAgent --> PolicyModule
    PolicyModule --> ModuleSequence
    ModuleSequence --> TextDetector
    TextDetector --> KnowledgeRetrieval
    KnowledgeRetrieval --> SolutionGenerator
    SolutionGenerator --> AnswerGenerator
    
    Variables --> LossFn
    LossFn --> Optimization
    Optimization --> KnowledgeRetrieval
    Optimization --> SolutionGenerator
```

Sources: [examples/notebooks/chameleon/README.md:3-7](), [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:210-282]()

## Core Components

### ChameleonAgent Class

The `ChameleonAgent` serves as the main orchestrator for the multi-step reasoning process. It maintains state across module executions and provides optimization capabilities.

| Component | Role | TextGrad Integration |
|-----------|------|---------------------|
| `ChameleonAgent` | Main agent class | Provides `optimize()` method for gradient-based improvements |
| `agent.state` | Internal state management | Stores `tg.Variable` instances for each module output |
| Module execution | Sequential tool invocation | Each module output becomes a `tg.Variable` with gradients |

The agent maintains several key state variables:
- `agent.state["solution"]` - Solution generated by solution_generator module
- `agent.state["tool_tape_variables"]` - List of all module outputs
- `agent.state["optimized_solution"]` - Final optimized solution after TextGrad

Sources: [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:280-282](), [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:860-862]()

### Module Pipeline Architecture

```mermaid
graph LR
    Input["Multimodal Input<br/>(image + question)"] --> Policy["Policy Module"]
    Policy --> ModuleList["['text_detector',<br/>'knowledge_retrieval',<br/>'solution_generator',<br/>'answer_generator']"]
    
    ModuleList --> TD["text_detector<br/>Extract text from image"]
    TD --> KR["knowledge_retrieval<br/>Retrieve domain knowledge"]
    KR --> SG["solution_generator<br/>Generate reasoning steps"]
    SG --> AG["answer_generator<br/>Extract final answer"]
    
    AG --> Output["Final Answer<br/>tg.Variable"]
```

Each module in the pipeline operates on `tg.Variable` instances, allowing gradients to flow backward through the entire reasoning chain.

Sources: [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:224-275]()

## Optimization Workflow

### Loss Function Integration

The Chameleon optimization uses `ImageQALoss` to evaluate the quality of generated solutions across the entire reasoning chain.

```python
# Loss function setup from notebook
loss_fn = ImageQALoss(evaluation_instruction=evaluation_instruction, engine=args.eval_engine)
image_variable = tg.Variable(image_bytes, role_description="image to answer a question about", requires_grad=False)
query_variable = tg.Variable(query, role_description=query_role, requires_grad=False)
loss_fn_instance = lambda solution: loss_fn(question=query_variable, image=image_variable, response=solution)
```

Sources: [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:725-735]()

### Multi-Module Gradient Flow

```mermaid
graph TB
    subgraph "Forward Pass"
        Input["Input Question + Image"] --> M1["Module 1: text_detector"]
        M1 --> M2["Module 2: knowledge_retrieval"]
        M2 --> M3["Module 3: solution_generator"]  
        M3 --> M4["Module 4: answer_generator"]
        M4 --> Output["Final Answer"]
    end
    
    subgraph "Backward Pass"
        Loss["ImageQALoss evaluation"] --> Grad4["∇L/∂answer_generator"]
        Grad4 --> Grad3["∇L/∂solution_generator"]
        Grad3 --> Grad2["∇L/∂knowledge_retrieval"]
        Grad2 --> Update2["Update knowledge_retrieval"]
        Grad3 --> Update3["Update solution_generator"]
    end
    
    Output --> Loss
    Update2 --> M2
    Update3 --> M3
```

The optimization process selectively updates specific modules based on their contribution to the final loss. In the example, only `knowledge_retrieval` and `solution_generator` modules are optimized.

Sources: [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:589-740]()

## Implementation Details

### Variable Management

Each module output is wrapped as a `tg.Variable` with specific role descriptions and gradient tracking:

```python
# Example variable creation patterns from the notebook
Variable(value="Knowledge: - Magnets exert forces...", 
         role="knowledge retrieved by the knowledge retrieval module", 
         requires_grad=True)

Variable(value="Solution: To determine which statement...", 
         role="solution generated by the solution generator module", 
         requires_grad=True)
```

### State Persistence

The `ChameleonAgent` maintains comprehensive state information including:
- `solution` - Current solution variable
- `tool_tape_variables` - All intermediate module outputs  
- `optimized_solution` - Final optimized solution
- `final_output` - Generated answer

Sources: [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:750-852]()

### Optimization Loop

The agent's `optimize()` method performs iterative improvement:

1. Execute loss function on current solution
2. Compute gradients for optimizable modules
3. Update module outputs based on gradient feedback
4. Re-execute downstream modules with updated inputs
5. Return final optimized prediction

Sources: [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:737-740]()

## Usage Example: ScienceQA Task

### Setup and Configuration

```python
# Core setup from notebook
args = config()  # Parse arguments
llm_engine = tg.get_engine(engine_name=args.engine, check_cache=False)
tg.set_backward_engine(llm_engine, override=True)
eval_engine = tg.get_engine(engine_name=args.eval_engine, check_cache=False)
test_set = load_multimodal_instance_task(args.task, evaluation_api=eval_engine)
```

### Agent Execution

```python
# Agent instantiation and execution
agent = ChameleonAgent(args)
output = agent(pid=pid, example=ques_data, image_bytes=image_bytes)
```

### Optimization Process

The optimization demonstrates how TextGrad improves reasoning quality:

| Phase | Module | Before Optimization | After Optimization |
|-------|--------|-------------------|-------------------|
| Knowledge Retrieval | `knowledge_retrieval` | Generic magnetic force principles | Specific inverse square law with examples |
| Solution Generation | `solution_generator` | Vague conclusion about equal forces | Precise analysis with distance measurements |
| Final Answer | - | "The strength of the magnetic force is the same in both pairs" | "The magnetic force is stronger in Pair 2" |

Sources: [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:593-740](), [examples/notebooks/chameleon/TextGrad_Chemeleon_ScienceQA.ipynb:872-924]()

## Installation Requirements

Additional dependencies beyond standard TextGrad installation:

```bash
pip install matplotlib
pip install easyocr
sudo apt install graphviz  # For computational graph visualization
```

Sources: [examples/notebooks/chameleon/README.md:11-27]()

---

# Page: Multimodal Optimization

# Multimodal Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/TextGrad-Vision-MathVista.ipynb](examples/notebooks/TextGrad-Vision-MathVista.ipynb)
- [examples/notebooks/assets/176.png](examples/notebooks/assets/176.png)

</details>



This document covers practical examples and applications of TextGrad's multimodal optimization capabilities, focusing on image and text tasks. It demonstrates how to optimize responses that involve both visual and textual inputs using TextGrad's autograd framework.

For information about the underlying multimodal dataset integrations, see [MathVista Integration](#4.1) and [ScienceQA Integration](#4.2). For broader multimodal workflow patterns, see [Multimodal Workflows](#4.3).

## Core Multimodal Components

TextGrad provides several key components for handling multimodal optimization tasks that combine images and text:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `MultimodalLLMCall` | Execute LLM calls with image and text inputs | `__call__([image_var, text_var])` |
| `ImageQALoss` | Evaluate image question-answering responses | `__call__(question, image, response)` |
| `Variable` | Handle binary image data as computational graph nodes | `value`, `requires_grad`, `role_description` |

```mermaid
graph TB
    subgraph "Multimodal Input Processing"
        ImageData["image_data: bytes"]
        ImageVar["`Variable`<br/>image_data, requires_grad=False"]
        QuestionText["question_text: str"]
        QuestionVar["`Variable`<br/>question_text, requires_grad=False"]
    end
    
    subgraph "Multimodal LLM Call"
        MultimodalCall["`MultimodalLLMCall`<br/>engine='gpt-4o'"]
        Response["`Variable`<br/>generated response, requires_grad=True"]
    end
    
    subgraph "Loss and Optimization"
        ImageQALoss["`ImageQALoss`<br/>evaluation_instruction"]
        Loss["`Variable`<br/>loss value"]
        TGD["`TextualGradientDescent`<br/>optimizer"]
    end
    
    ImageData --> ImageVar
    QuestionText --> QuestionVar
    ImageVar --> MultimodalCall
    QuestionVar --> MultimodalCall
    MultimodalCall --> Response
    
    QuestionVar --> ImageQALoss
    ImageVar --> ImageQALoss
    Response --> ImageQALoss
    ImageQALoss --> Loss
    
    Loss --> TGD
    Response --> TGD
```

Sources: [examples/notebooks/TextGrad-Vision-MathVista.ipynb:31-35](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:277-282]()

## Image and Text Variable Creation

The foundation of multimodal optimization in TextGrad involves creating `Variable` objects that can handle both binary image data and text content within the same computational graph.

```mermaid
graph LR
    subgraph "Image Processing"
        ImageFile["image_path = '.assets/176.png'"]
        BinaryRead["open(image_path, 'rb')"]
        ImageBytes["image_data: bytes"]
        ImageVariable["`Variable`<br/>value=image_data<br/>role_description='image to answer a question about'<br/>requires_grad=False"]
    end
    
    subgraph "Text Processing"
        QuestionString["question_text: str"]
        QuestionVariable["`Variable`<br/>value=question_text<br/>role_description='question'<br/>requires_grad=False"]
    end
    
    ImageFile --> BinaryRead
    BinaryRead --> ImageBytes
    ImageBytes --> ImageVariable
    QuestionString --> QuestionVariable
```

The image data is loaded as binary content and wrapped in a `Variable` with `requires_grad=False` since we typically don't optimize the input image itself. The text question is similarly wrapped but remains as string content.

Sources: [examples/notebooks/TextGrad-Vision-MathVista.ipynb:107-109](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:137-146](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:173-174]()

## Multimodal Response Generation

The `MultimodalLLMCall` function handles the coordination between image and text inputs to generate responses from vision-language models.

```mermaid
graph TB
    subgraph "Input Variables"
        ImageVar["`image_variable`<br/>Binary image data"]
        QuestionVar["`question_variable`<br/>Question text"]
    end
    
    subgraph "Multimodal Processing"
        LLMCall["`MultimodalLLMCall('gpt-4o')`"]
        Engine["`ChatOpenAI`<br/>Vision-enabled model"]
    end
    
    subgraph "Response Generation"
        ResponseVar["`response: Variable`<br/>Generated answer text<br/>requires_grad=True"]
    end
    
    ImageVar --> LLMCall
    QuestionVar --> LLMCall
    LLMCall --> Engine
    Engine --> ResponseVar
    
    ResponseVar -.-> GradTracking["Gradient tracking enabled<br/>for optimization"]
```

The generated response `Variable` has `requires_grad=True` by default, making it available for optimization through the TextGrad framework.

Sources: [examples/notebooks/TextGrad-Vision-MathVista.ipynb:225-226]()

## Loss Function for Multimodal Evaluation

The `ImageQALoss` function provides specialized evaluation for image question-answering tasks, taking into account both the visual content and the generated textual response.

```mermaid
graph TB
    subgraph "Loss Function Inputs"
        Question["`question: Variable`<br/>Question text"]
        Image["`image: Variable`<br/>Image data"]
        Response["`response: Variable`<br/>Generated answer"]
    end
    
    subgraph "ImageQALoss Configuration"
        LossConfig["`ImageQALoss`<br/>evaluation_instruction<br/>engine='gpt-4o'"]
        EvalInstruction["'Does this seem like a complete<br/>and good answer for the image?<br/>Criticize heavily.'"]
    end
    
    subgraph "Evaluation Process"
        LossValue["`loss: Variable`<br/>Detailed critique and feedback"]
    end
    
    Question --> LossConfig
    Image --> LossConfig
    Response --> LossConfig
    EvalInstruction --> LossConfig
    LossConfig --> LossValue
    
    LossValue -.-> BackwardPass["Used in loss.backward()<br/>for gradient computation"]
```

The loss function generates detailed critiques that serve as gradients for optimizing the response quality in subsequent iterations.

Sources: [examples/notebooks/TextGrad-Vision-MathVista.ipynb:277-282](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:372-373]()

## Optimization Workflow

The complete multimodal optimization process follows TextGrad's standard gradient-based approach, adapted for vision-language tasks.

| Step | Component | Action |
|------|-----------|--------|
| 1 | Data Loading | Load image as binary data, create text question |
| 2 | Variable Creation | Wrap inputs in `Variable` objects |
| 3 | Response Generation | Use `MultimodalLLMCall` to generate initial response |
| 4 | Loss Evaluation | Apply `ImageQALoss` to critique the response |
| 5 | Backward Pass | Call `loss.backward()` to compute gradients |
| 6 | Optimization Step | Use `TextualGradientDescent.step()` to improve response |

```mermaid
graph TD
    subgraph "Optimization Loop"
        InitResponse["`MultimodalLLMCall`<br/>Generate initial response"]
        EvaluateResponse["`ImageQALoss`<br/>Evaluate response quality"]
        ComputeGrads["`loss.backward()`<br/>Compute gradients"]
        OptimizeResponse["`optimizer.step()`<br/>Improve response"]
        CheckConvergence{"Response<br/>satisfactory?"}
    end
    
    InitResponse --> EvaluateResponse
    EvaluateResponse --> ComputeGrads
    ComputeGrads --> OptimizeResponse
    OptimizeResponse --> CheckConvergence
    CheckConvergence -->|No| EvaluateResponse
    CheckConvergence -->|Yes| FinalResponse["Optimized Response"]
```

The optimization typically improves response clarity, completeness, and accuracy based on the loss function's feedback.

Sources: [examples/notebooks/TextGrad-Vision-MathVista.ipynb:398-399](), [examples/notebooks/TextGrad-Vision-MathVista.ipynb:447-449]()

## Mathematical Problem Example

The notebook demonstrates optimization on a MathVista geometry problem involving an equilateral triangle. The optimization process transforms a basic mathematical solution into a more comprehensive and well-explained answer.

**Initial Response** (truncated):
```
Since △QRS is an equilateral triangle, all sides are equal...
RS = 2x + 1 = 2(1/2) + 1 = 1 + 1 = 2
Therefore, the length of RS is 2. The correct option is (D).
```

**Optimized Response** (after one step):
```
Since △QRS is an equilateral triangle, all sides are equal. Therefore, we can set up 
the following equations based on the equality of the sides QR, QS, and RS...
Both equations give the same value for x, confirming the consistency...
```

The optimization adds explanatory context about equation setup, verification of consistency, and clearer step-by-step reasoning.

Sources: [examples/notebooks/TextGrad-Vision-MathVista.ipynb:415-449]()

---

# Page: Local Model Usage

# Local Model Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Local-Model-With-LMStudio.ipynb](examples/notebooks/Local-Model-With-LMStudio.ipynb)
- [textgrad/engine/local_model_openai_api.py](textgrad/engine/local_model_openai_api.py)

</details>



This document covers how to use TextGrad with local language models through OpenAI-compatible API servers. It demonstrates the `ChatExternalClient` engine implementation and provides practical examples for integrating local models into TextGrad optimization workflows.

For information about cloud-based engines, see [Cloud Provider Engines](#3.3). For the broader engine architecture, see [Engine System](#3).

## Overview

TextGrad supports local model integration through the `ChatExternalClient` class, which extends the standard OpenAI engine to work with any OpenAI-compatible API endpoint. This enables use of locally hosted models while maintaining full TextGrad functionality including gradient computation and optimization.

```mermaid
graph TB
    subgraph "Local Model Integration Architecture"
        LocalServer["Local Server<br/>(LM Studio, Ollama, etc.)"]
        OpenAIClient["OpenAI Client<br/>base_url=localhost"]
        ChatExternalClient["ChatExternalClient<br/>extends ChatOpenAI"]
        TextGradCore["TextGrad Core<br/>(Variables, TGD, Loss)"]
    end
    
    LocalServer --> OpenAIClient
    OpenAIClient --> ChatExternalClient
    ChatExternalClient --> TextGradCore
    
    style LocalServer fill:#f9f9f9
    style ChatExternalClient fill:#e8f4f8
```

**Local Model Integration Flow**
Sources: [textgrad/engine/local_model_openai_api.py:1-50](), [examples/notebooks/Local-Model-With-LMStudio.ipynb:1-204]()

## ChatExternalClient Engine

The `ChatExternalClient` class provides the core interface for local model integration. It inherits from `ChatOpenAI` but accepts an external OpenAI client configured for local endpoints.

```mermaid
graph TB
    subgraph "ChatExternalClient Class Structure"
        ChatOpenAI["ChatOpenAI<br/>(Base Class)"]
        ChatExternalClient["ChatExternalClient<br/>client: OpenAI<br/>model_string: str<br/>system_prompt: str"]
        OpenAIClientObj["OpenAI Client Object<br/>base_url: str<br/>api_key: str"]
    end
    
    ChatOpenAI --> ChatExternalClient
    OpenAIClientObj --> ChatExternalClient
    
    style ChatExternalClient fill:#e8f4f8
```

**ChatExternalClient Implementation**
Sources: [textgrad/engine/local_model_openai_api.py:9-50]()

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `client` | OpenAI client object pointing to local server | `base_url`, `api_key` |
| `model_string` | Model identifier for cache and API calls | Any string identifier |
| `system_prompt` | Default system prompt for the model | Customizable prompt text |

The class automatically handles OpenAI API key configuration and inherits all caching and generation capabilities from the base `ChatOpenAI` class.

Sources: [textgrad/engine/local_model_openai_api.py:17-49]()

## LM Studio Integration

LM Studio provides a popular interface for running local models with OpenAI-compatible APIs. The integration follows a straightforward setup pattern.

### Setup Process

```mermaid
graph LR
    subgraph "LM Studio Setup Flow"
        InstallLM["Install LM Studio"]
        DownloadModel["Download Model<br/>(e.g., NeuralBeagle14-7B)"]
        StartServer["Start Local Server<br/>localhost:1234"]
        CreateClient["Create OpenAI Client<br/>base_url=localhost:1234"]
        InitEngine["Initialize ChatExternalClient"]
        ConfigureTextGrad["Set TextGrad Backend"]
    end
    
    InstallLM --> DownloadModel
    DownloadModel --> StartServer
    StartServer --> CreateClient
    CreateClient --> InitEngine
    InitEngine --> ConfigureTextGrad
```

**LM Studio Integration Workflow**
Sources: [examples/notebooks/Local-Model-With-LMStudio.ipynb:7-29]()

### Code Implementation

The notebook demonstrates the complete setup:

1. **Client Creation**: [examples/notebooks/Local-Model-With-LMStudio.ipynb:25-26]()
   - Creates OpenAI client with `base_url="http://localhost:1234/v1"`
   - Uses placeholder API key `"lm-studio"`

2. **Engine Initialization**: [examples/notebooks/Local-Model-With-LMStudio.ipynb:28]()
   - Instantiates `ChatExternalClient` with the local client
   - Specifies model string for identification

3. **TextGrad Configuration**: [examples/notebooks/Local-Model-With-LMStudio.ipynb:44]()
   - Sets the local engine as the backward engine using `tg.set_backward_engine()`

Sources: [examples/notebooks/Local-Model-With-LMStudio.ipynb:20-44]()

## Complete Optimization Example

The notebook provides a full optimization workflow using a local model for mathematical solution improvement.

```mermaid
graph TB
    subgraph "Local Model Optimization Workflow"
        InitialSolution["Initial Solution<br/>Variable with math problem"]
        LossSystemPrompt["Loss System Prompt<br/>Error identification prompt"]  
        TextLoss["TextLoss Function<br/>Evaluates solution quality"]
        TGDOptimizer["TGD Optimizer<br/>Optimizes solution text"]
        LocalEngine["Local Model Engine<br/>ChatExternalClient"]
    end
    
    InitialSolution --> TextLoss
    LossSystemPrompt --> TextLoss
    TextLoss --> TGDOptimizer
    TGDOptimizer --> InitialSolution
    LocalEngine --> TextLoss
    LocalEngine --> TGDOptimizer
    
    style LocalEngine fill:#e8f4f8
    style InitialSolution fill:#f0f8ff
```

**Local Model Optimization Components**
Sources: [examples/notebooks/Local-Model-With-LMStudio.ipynb:44-84]()

### Workflow Components

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Solution Variable | `tg.Variable(initial_solution, requires_grad=True)` | Text to be optimized |
| Loss System Prompt | Static prompt for evaluation | Guides loss computation |  
| TextLoss Function | `tg.TextLoss(loss_system_prompt)` | Evaluates solution quality |
| TGD Optimizer | `tg.TGD([solution])` | Performs gradient-based updates |

The example demonstrates:
- **Loss Evaluation**: [examples/notebooks/Local-Model-With-LMStudio.ipynb:82-83]() - Computing initial loss
- **Gradient Computation**: [examples/notebooks/Local-Model-With-LMStudio.ipynb:170]() - Backward pass through local model
- **Parameter Update**: [examples/notebooks/Local-Model-With-LMStudio.ipynb:171]() - TGD optimization step

Sources: [examples/notebooks/Local-Model-With-LMStudio.ipynb:46-172]()

## Configuration Details

### Environment Setup

The `ChatExternalClient` automatically handles OpenAI API key configuration when not present in the environment:

```python
if os.getenv("OPENAI_API_KEY") is None:
    logger.warning("OPENAI_API_KEY not set. Setting it from client.")
    os.environ["OPENAI_API_KEY"] = client.api_key
```

This ensures compatibility with the parent `ChatOpenAI` class while using local credentials.

Sources: [textgrad/engine/local_model_openai_api.py:42-44]()

### Model String Usage

The `model_string` parameter serves multiple purposes:
- **Cache File Naming**: Used for disk-based response caching
- **API Requests**: Sent to the local server for model selection
- **Identification**: Helps track which model generated specific outputs

Sources: [textgrad/engine/local_model_openai_api.py:26]()

## Other Local Model Options

While the example focuses on LM Studio, the `ChatExternalClient` works with any OpenAI-compatible local server:

| Platform | Typical Base URL | Notes |
|----------|------------------|-------|
| LM Studio | `http://localhost:1234/v1` | GUI-based model management |
| Ollama | `http://localhost:11434/v1` | Command-line focused |
| Custom Servers | Varies | Any OpenAI-compatible endpoint |

The implementation comment explicitly states: "any client that follows the OpenAI API will work" [textgrad/engine/local_model_openai_api.py:29]().

Sources: [textgrad/engine/local_model_openai_api.py:29-38]()

## Performance Considerations

The notebook includes a warning about local model performance: "this will take a while on CPU" [examples/notebooks/Local-Model-With-LMStudio.ipynb:169](). Local models typically:

- Run slower than cloud APIs, especially on CPU
- May require GPU acceleration for reasonable performance
- Benefit from smaller, optimized models for faster iteration
- Support offline operation and data privacy

Users should balance performance requirements with the benefits of local execution when choosing between local and cloud-based engines.

Sources: [examples/notebooks/Local-Model-With-LMStudio.ipynb:169]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/autograd/string_based_ops.py](textgrad/autograd/string_based_ops.py)
- [textgrad/engine/guidance.py](textgrad/engine/guidance.py)
- [textgrad/optimizer/guidance_optimizer.py](textgrad/optimizer/guidance_optimizer.py)

</details>



This page documents advanced capabilities and extensions of TextGrad that enable more sophisticated optimization scenarios. TextGrad offers several advanced features beyond its core functionality, allowing users to create more powerful and flexible text optimization workflows.

For basic usage, please refer to the [Core Components](#2) section. For application-specific examples, see the [Usage Examples](#5) section.

## Guided Optimization

TextGrad supports guided optimization through integration with the `guidance` package, allowing for more structured generation and optimization processes.

### GuidedTextualGradientDescent

The `GuidedTextualGradientDescent` optimizer extends the standard `TextualGradientDescent` class to leverage the structured generation capabilities of the guidance package. This enables more controlled optimization steps with explicit reasoning and structured output.

```mermaid
graph TD
    subgraph "TextGrad Optimizers"
        TGD["TextualGradientDescent"]
        GTGD["GuidedTextualGradientDescent"]
    end
    
    subgraph "Guided Optimization Components"
        GEngine["GuidanceEngine"]
        GFunc["@guidance functions"]
        SGR["structured_tgd_response()"]
    end
    
    subgraph "Transformation Process"
        Reasoning["Reasoning Step"]
        VarGen["Variable Generation"]
    end
    
    TGD --> GTGD
    GTGD --> GEngine
    GEngine --> GFunc
    GTGD --> SGR
    SGR --> Reasoning
    Reasoning --> VarGen
    VarGen --> GTGD
```

Sources: [textgrad/optimizer/guidance_optimizer.py:22-90](), [textgrad/engine/guidance.py:11-68]()

### Using Guided Optimization

To use guided optimization, you must first install the guidance package:

```bash
pip install guidance
```

Then you can instantiate the guided optimizer with:

```python
optimizer = GuidedTextualGradientDescent(
    parameters=[variable],
    engine="guidance",  # Or a GuidanceEngine instance
    constraints=["Keep the text concise", "Maintain a formal tone"],
    verbose=1
)
```

The guided optimization uses a structured approach for each step:

1. Constructs a prompt for variable updating
2. Defines a structured response flow using the `@guidance` decorator
3. Explicitly separates reasoning from the improved variable generation
4. Updates the variable with structured output

### GuidanceEngine Implementation

The `GuidanceEngine` class bridges TextGrad with the guidance library's structured generation capabilities, supporting both standard and structured text generation.

#### GuidanceEngine Architecture

```mermaid
graph TD
    subgraph "GuidanceEngine Components"
        GE["GuidanceEngine"]
        Generate["generate()"]
        GenStructured["generate_structured()"]
        Client["guidance.models.Transformers"]
    end
    
    subgraph "Inheritance Hierarchy" 
        EngineLM["EngineLM"]
        CachedEngine["CachedEngine"]
    end
    
    subgraph "Guidance Integration"
        GuidanceLib["guidance library"]
        GuidanceDecorator["@guidance decorator"]
        GuidanceContext["guidance.system/user/assistant"]
    end
    
    EngineLM <|-- GE
    CachedEngine <|-- GE
    GE --> Generate
    GE --> GenStructured
    GE --> Client
    Client --> GuidanceLib
    GenStructured --> GuidanceDecorator
    GuidanceDecorator --> GuidanceContext
```

Sources: [textgrad/engine/guidance.py:11-71]()

#### Structured Generation Flow

The `generate_structured()` method enables complex, multi-step generation patterns:

```mermaid
sequenceDiagram
    participant GTGD as "GuidedTextualGradientDescent"
    participant GE as "GuidanceEngine"
    participant Client as "guidance.models.Transformers"
    participant LLM as "Language Model"

    GTGD->>GTGD: "Define structured_tgd_response()"
    GTGD->>GE: "generate_structured(structured_tgd_response)"
    GE->>Client: "Execute guidance function"
    Client->>LLM: "System prompt"
    LLM-->>Client: "System acknowledgment"
    Client->>LLM: "User prompt (TGD prompt)"
    LLM-->>Client: "Reasoning step"
    Client->>LLM: "Variable generation prompt"
    LLM-->>Client: "Improved variable"
    Client-->>GE: "_variables dict"
    GE-->>GTGD: "{'reasoning': '...', 'improved_variable': '...'}"
```

Sources: [textgrad/optimizer/guidance_optimizer.py:63-78](), [textgrad/engine/guidance.py:57-68]()

#### Key Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `generate()` | Standard text generation with caching | `str` |
| `generate_structured()` | Execute guidance-decorated functions | `Dict[str, Any]` |
| `__call__()` | Alias for generate() | `str` |

The engine supports caching through inheritance from `CachedEngine`, using a cache path based on the model string: `cache_guidance_{model_string}.db`.

Sources: [textgrad/engine/guidance.py:31-68]()

## Custom Loss Functions

TextGrad provides a flexible framework for creating custom autograd operations through the `StringBasedFunction` class, enabling custom evaluation criteria and text processing operations.

### StringBasedFunction Architecture

The `StringBasedFunction` class is the core mechanism for creating custom autograd operations in TextGrad. It wraps any callable function and provides automatic differentiation through LLM-based backward passes.

#### StringBasedFunction Architecture

```mermaid
graph TD
    subgraph "StringBasedFunction Components"
        SBF["StringBasedFunction"]
        Forward["forward()"]
        Backward["backward()"]
        BackwardStatic["backward_static()"]
    end
    
    subgraph "Backward Pass Types"
        ChainBwd["_backward_through_string_fn_chain()"]
        BaseBwd["_backward_through_string_fn_base()"]
    end
    
    subgraph "Prompt Construction"
        ChainPrompt["_construct_string_fn_chain_backward_prompt()"]
        BasePrompt["_construct_string_fn_base_backward_prompt()"]
    end
    
    SBF --> Forward
    SBF --> Backward
    Forward --> Variable["Variable (with grad_fn)"]
    Variable --> Backward
    Backward --> ChainBwd
    Backward --> BaseBwd
    ChainBwd --> ChainPrompt
    BaseBwd --> BasePrompt
    ChainPrompt --> BackwardEngine["EngineLM.generate()"]
    BasePrompt --> BackwardEngine
```

Sources: [textgrad/autograd/string_based_ops.py:43-219]()

### Forward Pass Implementation

The forward pass of `StringBasedFunction` executes the wrapped function and creates a response `Variable` with gradient tracking:

```python
def forward(self, inputs: Dict[str, Variable], response_role_description: str = None) -> Variable
```

Key aspects:
- Takes a dictionary of input `Variable` objects
- Executes the wrapped function with variable values
- Creates output `Variable` with `predecessors` for gradient tracking
- Sets gradient function using `BackwardContext`

Sources: [textgrad/autograd/string_based_ops.py:57-87]()

### Backward Pass Mechanisms  

`StringBasedFunction` implements two backward pass strategies based on whether the output variable has accumulated gradients:

#### Chain Backward Pass
Used when the output variable has existing gradients (chain rule application):

```mermaid
sequenceDiagram
    participant V as "Variable"
    participant SBF as "StringBasedFunction"
    participant Engine as "EngineLM"
    
    V->>SBF: backward() with gradients
    SBF->>SBF: _backward_through_string_fn_chain()
    SBF->>SBF: _construct_string_fn_chain_backward_prompt()
    SBF->>Engine: Generate gradient feedback
    Engine-->>SBF: Gradient text
    SBF->>V: Add gradient to predecessors
```

#### Base Backward Pass
Used when the output variable has no existing gradients (terminal evaluation):

```python
def _backward_through_string_fn_base(variables, response, inputs, function_purpose, backward_engine)
```

Sources: [textgrad/autograd/string_based_ops.py:89-219]()

### Creating Custom Autograd Operations

To create custom string-based operations:

```python
def custom_evaluator(text, criteria):
    # Your custom evaluation logic
    return evaluation_result

# Wrap in StringBasedFunction
eval_fn = StringBasedFunction(
    fn=custom_evaluator,
    function_purpose="Evaluate text quality based on criteria"
)

# Use in computation graph
result = eval_fn.forward(
    inputs={"text": text_variable, "criteria": criteria_variable},
    response_role_description="Quality evaluation score"
)
```

The `StringBasedFunction` automatically handles:
- Gradient propagation through the computational graph
- Context preservation for meaningful gradient messages
- LLM-based backward pass prompt construction using predefined templates

Sources: [textgrad/autograd/string_based_ops.py:7-41]()

## Evaluation Techniques

TextGrad provides sophisticated evaluation and feedback mechanisms through its gradient system and structured optimization approaches.

### Gradient Context and Memory

The framework maintains rich context information for gradient computation, enabling more meaningful feedback during optimization:

#### Gradient Context Structure

```mermaid
graph TD
    subgraph "Variable Gradient System"
        Var["Variable"]
        Gradients["gradients: Set[Variable]"]
        GradContext["gradients_context: Dict"]
    end
    
    subgraph "Context Information"
        Context["context: conversation"]
        ResponseDesc["response_desc"]
        VariableDesc["variable_desc"]
    end
    
    subgraph "Metadata Tracking"
        ReduceMeta["_reduce_meta"]
        Predecessors["predecessors"]
    end
    
    Var --> Gradients
    Var --> GradContext
    Var --> ReduceMeta
    Var --> Predecessors
    GradContext --> Context
    GradContext --> ResponseDesc
    GradContext --> VariableDesc
```

Sources: [textgrad/autograd/string_based_ops.py:160-170](), [textgrad/autograd/string_based_ops.py:208-218]()

### Backward Pass Prompt Templates

TextGrad uses sophisticated prompt templates for generating meaningful gradients:

#### Template System Architecture

| Template Type | Usage | Key Components |
|---------------|-------|----------------|
| `CONVERSATION_TEMPLATE_STRING` | Function evaluation context | function_purpose, inputs_string, response_value |
| `CONVERSATION_START_INSTRUCTION_STRING_FN_CHAIN` | Chain rule backward pass | variable_desc, conversation |
| `CONVERSATION_START_INSTRUCTION_STRING_FN_BASE` | Terminal backward pass | variable_desc, conversation |
| `OBJECTIVE_INSTRUCTION_CHAIN` | Chain optimization objective | response_desc, response_gradient |
| `OBJECTIVE_INSTRUCTION_BASE` | Base optimization objective | Generic improvement instruction |

Sources: [textgrad/autograd/string_based_ops.py:7-41]()

### Gradient Memory in Optimizers

Advanced optimizers support gradient memory for tracking optimization history:

```python
optimizer = TextualGradientDescent(
    parameters=[variable], 
    gradient_memory=5  # Keep last 5 gradients
)
```

This enables:
- Analysis of optimization convergence patterns
- Detection of oscillatory behavior
- Historical context for gradient computation

Sources: [textgrad/optimizer/guidance_optimizer.py:88-89]()

## Advanced Engine Configurations

TextGrad supports various advanced engine configurations to optimize performance and functionality.

### Caching Mechanism

TextGrad engines include a caching mechanism that stores responses to avoid redundant API calls and reduce costs.

```mermaid
flowchart TD
    Query["Query/Prompt"] --> Hash["Hash Query"]
    Hash --> CheckCache{"In Cache?"}
    CheckCache -->|Yes| ReturnCached["Return Cached Response"]
    CheckCache -->|No| CallAPI["Call API"]
    CallAPI --> SaveCache["Save to Cache"]
    SaveCache --> ReturnNew["Return New Response"]
```

Sources: [textgrad/engine/base.py:16-43]()

### Multimodal Support

TextGrad engines support multimodal inputs, particularly in platforms like Anthropic's Claude:

```mermaid
graph TD
    subgraph "Multimodal Engine Flow"
        TextInput["Text Input"]
        ImageInput["Image Input (bytes)"]
        Format["Format Content"]
        Combined["Combined Input"]
        API["API Call"]
        Response["Text Response"]
    end
    
    TextInput --> Format
    ImageInput --> Base64["Base64 Encoding"]
    Base64 --> TypeDetect["Image Type Detection"]
    TypeDetect --> Format
    Format --> Combined
    Combined --> API
    API --> Response
```

Sources: [textgrad/engine/anthropic.py:84-133]()

## Evaluation Techniques

TextGrad offers various approaches for evaluating optimization results.

### Gradient Memory

The optimizers support gradient memory to maintain a history of past gradients, which can be useful for analyzing optimization trends and stability.

```python
optimizer = TextualGradientDescent(parameters=[variable], gradient_memory=5)
```

### Structured Output Evaluation

With guided optimization, you can obtain structured feedback about the optimization process, including explicit reasoning alongside the improved variable:

```python
# Example response structure from guided optimization
{
    "reasoning": "The original text was too verbose and contained redundant information...",
    "improved_variable": "The revised, more concise text that addresses the issues."
}
```

This structured approach provides more transparency into the optimization decisions and enables more sophisticated evaluation of the results.

Sources: [textgrad/optimizer/guidance_optimizer.py:63-77]()

## Summary of Advanced Features

TextGrad's advanced features provide powerful extensions to the core framework, enabling more sophisticated and controlled text optimization:

| Feature | Description | Key Classes/Files |
|---------|-------------|-------------------|
| Guided Optimization | Structured generation with explicit reasoning | `GuidedTextualGradientDescent`, `GuidanceEngine` |
| Custom Loss Functions | Flexible evaluation criteria | `FormattedLLMCall`, `StringBasedFunction` |
| In-Context Examples | Optimization through demonstration | `LLMCall_with_in_context_examples` |
| Advanced Engine Configs | Caching and multimodal support | `CachedEngine`, `ChatAnthropic` |
| Evaluation Techniques | Gradient memory and structured output | Various optimizer classes |

These advanced features enable TextGrad to address complex optimization scenarios and provide greater control and transparency in the optimization process.

---

# Page: Guided Optimization

# Guided Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/engine/guidance.py](textgrad/engine/guidance.py)
- [textgrad/optimizer/guidance_optimizer.py](textgrad/optimizer/guidance_optimizer.py)

</details>



This document covers TextGrad's guided optimization capabilities, specifically the `GuidedTextualGradientDescent` optimizer and its integration with the guidance library for structured text generation. Guided optimization enables constrained optimization with structured output formatting, ensuring generated text adheres to specific patterns or templates during the optimization process.

For information about basic text optimization without structural constraints, see [Optimization (TGD)](#2.4). For custom loss function development, see [Custom Loss Functions](#6.2).

## Overview

Guided optimization in TextGrad leverages the guidance library to provide structured generation capabilities during text optimization. Unlike standard `TextualGradientDescent`, which relies on free-form LLM responses, guided optimization enforces specific output formats and constraints through programmatic templates.

The system consists of two main components:
- `GuidanceEngine`: An engine wrapper that interfaces with guidance models
- `GuidedTextualGradientDescent`: An optimizer that uses structured generation for parameter updates

```mermaid
graph TB
    subgraph "Guided Optimization Architecture"
        GTGD["GuidedTextualGradientDescent"]
        GE["GuidanceEngine"]
        GL["guidance library"]
        TGD["TextualGradientDescent"]
        Variable["Variable"]
    end
    
    subgraph "Structured Generation Flow"
        Template["guidance template"]
        Gen["gen() functions"]
        Response["structured_response"]
    end
    
    GTGD --> GE
    GTGD --|inherits from|--> TGD
    GE --> GL
    GL --> Template
    Template --> Gen
    Gen --> Response
    Response --> Variable
    
    Variable --> GTGD
```

Sources: [textgrad/optimizer/guidance_optimizer.py:1-90](), [textgrad/engine/guidance.py:1-71]()

## GuidanceEngine Architecture

The `GuidanceEngine` class extends the standard `EngineLM` interface to support structured generation through the guidance library. It manages model loading, caching, and provides both standard generation and structured generation capabilities.

### Engine Initialization

The `GuidanceEngine` initializes with a Transformers model and sets up caching:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_string` | `str` | Model identifier for guidance.models |
| `system_prompt` | `str` | Default system prompt |
| `device` | `str` | Device for model execution |

```mermaid
graph TB
    subgraph "GuidanceEngine Implementation"
        Init["__init__()"]
        Client["guidance.models.Transformers"]
        Cache["CachedEngine"]
        Generate["generate()"]
        GenStruct["generate_structured()"]
    end
    
    subgraph "guidance Library Integration"
        System["guidance.system()"]
        User["guidance.user()"]
        Assistant["guidance.assistant()"]
        GenFunc["guidance.gen()"]
    end
    
    Init --> Client
    Init --> Cache
    Generate --> System
    Generate --> User
    Generate --> Assistant
    Generate --> GenFunc
    GenStruct --> System
    GenStruct --> User
    GenStruct --> Assistant
```

Sources: [textgrad/engine/guidance.py:11-30](), [textgrad/engine/guidance.py:57-68]()

### Structured Generation

The `generate_structured` method accepts guidance-decorated functions that define output structure:

- **Template Functions**: Python functions decorated with `@guidance` that specify generation patterns
- **Variable Extraction**: Extracts named variables from the structured response
- **Model Reset**: Automatically resets the guidance model state after generation

Sources: [textgrad/engine/guidance.py:57-68]()

## GuidedTextualGradientDescent Implementation

The `GuidedTextualGradientDescent` class inherits from `TextualGradientDescent` but replaces the standard optimization step with structured generation.

### Key Features

| Feature | Description |
|---------|-------------|
| **Structured Templates** | Uses guidance templates for consistent output formatting |
| **Variable Tags** | Enforces specific delimiter tags around generated content |
| **Reasoning Extraction** | Captures optimization reasoning separate from variable updates |
| **Token Limits** | Configurable token limits for reasoning and variable content |

### Optimization Step

The `step()` method implements structured generation for parameter updates:

```mermaid
graph TB
    subgraph "GuidedTextualGradientDescent.step() Flow"
        Start["step()"]
        Param["for parameter in parameters"]
        Prompt["_update_prompt(parameter)"]
        Template["structured_tgd_response()"]
        Generate["engine.generate_structured()"]
        Extract["extract improved_variable"]
        Update["parameter.set_value()"]
        Memory["update_gradient_memory()"]
    end
    
    subgraph "Guidance Template Structure"
        SysPrompt["guidance.system(): optimizer_system_prompt"]
        UserPrompt["guidance.user(): tgd_prompt"]
        AssistPrompt["guidance.assistant()"]
        Reasoning["gen(name='reasoning')"]
        Variable["gen(name='improved_variable')"]
    end
    
    Start --> Param
    Param --> Prompt
    Prompt --> Template
    Template --> SysPrompt
    Template --> UserPrompt
    Template --> AssistPrompt
    AssistPrompt --> Reasoning
    AssistPrompt --> Variable
    Template --> Generate
    Generate --> Extract
    Extract --> Update
    Update --> Memory
```

Sources: [textgrad/optimizer/guidance_optimizer.py:52-90]()

### Template Definition

The structured response template enforces a specific format:

1. **System Context**: Uses the optimizer system prompt to establish context
2. **User Input**: Presents the optimization prompt with gradient information  
3. **Assistant Response**: Generates structured output with:
   - `reasoning`: Explanation of the optimization approach (max 1024 tokens)
   - `improved_variable`: The updated variable content wrapped in specified tags

Sources: [textgrad/optimizer/guidance_optimizer.py:63-77]()

## Integration Requirements

Guided optimization requires specific dependencies and engine configuration:

### Dependencies

The guidance library must be installed separately:
```
pip install guidance
```

The import handling provides clear error messages for missing dependencies.

### Engine Validation

The optimizer validates that a `GuidanceEngine` is provided:
- **Type Checking**: Ensures the engine is an instance of `GuidanceEngine`
- **Error Handling**: Provides descriptive error messages for incorrect engine types

Sources: [textgrad/optimizer/guidance_optimizer.py:10-16](), [textgrad/optimizer/guidance_optimizer.py:50]()

## Benefits and Use Cases

Guided optimization provides several advantages for structured text generation:

### Consistent Formatting
- **Template Enforcement**: Ensures all generated content follows specified patterns
- **Tag Compliance**: Guarantees proper delimiter usage around variable content
- **Format Validation**: Reduces malformed outputs that could break downstream processing

### Controlled Generation
- **Token Budgets**: Separate limits for reasoning and variable content
- **Stop Sequences**: Reliable stopping at specified delimiters
- **Variable Extraction**: Clean separation of reasoning from updated parameters

### Enhanced Debugging
- **Structured Logging**: Separate tracking of reasoning and variable updates
- **Verbose Output**: Optional detailed logging of optimization steps
- **Variable Tracking**: Clear visibility into parameter evolution

Sources: [textgrad/optimizer/guidance_optimizer.py:78-89]()

---

# Page: Custom Loss Functions

# Custom Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [textgrad/autograd/string_based_ops.py](textgrad/autograd/string_based_ops.py)

</details>



This document covers the creation of custom loss functions and autograd operations in TextGrad using the `StringBasedFunction` framework. Custom loss functions allow users to define domain-specific evaluation criteria and optimization objectives that go beyond the built-in loss functions.

For information about the built-in loss functions like `TextLoss` and `ImageQALoss`, see [Loss Functions](#2.2). For details about the optimization process using these loss functions, see [Optimization (TGD)](#2.4).

## Overview

TextGrad enables users to create custom differentiable operations through the `StringBasedFunction` class, which serves as the foundation for building custom loss functions. This system allows any Python function that operates on strings to be integrated into TextGrad's computational graph with automatic gradient computation powered by LLMs.

## StringBasedFunction Architecture

The `StringBasedFunction` class provides the core mechanism for creating custom autograd operations. It wraps any callable function and handles the forward pass execution and LLM-based backward pass gradient computation.

```mermaid
graph TB
    subgraph "Custom Loss Function Creation"
        UserFn["User Function<br/>Python callable"]
        Purpose["Function Purpose<br/>String description"]
        StringBasedFn["StringBasedFunction<br/>Autograd wrapper"]
    end
    
    subgraph "Forward Pass"
        Inputs["Input Variables<br/>Dict[str, Variable]"]
        Forward["forward()<br/>Execute function"]
        Output["Output Variable<br/>With gradient function"]
    end
    
    subgraph "Backward Pass System"
        BackwardCtx["BackwardContext<br/>Gradient function container"]
        ChainBackward["_backward_through_string_fn_chain<br/>With output gradient"]
        BaseBackward["_backward_through_string_fn_base<br/>Without output gradient"]
        GradientCompute["LLM Gradient Computation<br/>backward_engine()"]
    end
    
    UserFn --> StringBasedFn
    Purpose --> StringBasedFn
    
    StringBasedFn --> Forward
    Inputs --> Forward
    Forward --> Output
    
    Output --> BackwardCtx
    BackwardCtx --> ChainBackward
    BackwardCtx --> BaseBackward
    ChainBackward --> GradientCompute
    BaseBackward --> GradientCompute
```

Sources: [textgrad/autograd/string_based_ops.py:43-87]()

## Creating Custom Autograd Operations

### Basic StringBasedFunction Usage

The `StringBasedFunction` constructor takes two parameters: a callable function and a purpose description that guides the LLM during gradient computation.

```mermaid
graph LR
    subgraph "StringBasedFunction Constructor"
        Callable["fn: Callable<br/>User-defined function"]
        Purpose["function_purpose: str<br/>Description for LLM"]
        Constructor["StringBasedFunction.__init__"]
    end
    
    Callable --> Constructor
    Purpose --> Constructor
    
    subgraph "Function Properties"
        FnAttr["self.fn<br/>Stored callable"]
        PurposeAttr["self.function_purpose<br/>Stored description"]
    end
    
    Constructor --> FnAttr
    Constructor --> PurposeAttr
```

The function purpose serves as analogous to role descriptions for Variables - it provides context to the LLM about what the function is intended to accomplish, enabling more accurate gradient computation.

Sources: [textgrad/autograd/string_based_ops.py:44-55]()

### Forward Pass Implementation

The forward pass executes the wrapped function and creates a new Variable with appropriate gradient tracking:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `inputs` | Function arguments as Variables | `Dict[str, Variable]` |
| `response_role_description` | Output Variable role | Optional string parameter |
| Function execution | Call wrapped function | `self.fn(**inputs)` |
| Variable creation | Create output Variable | With predecessors and gradient function |

The forward method automatically sets up the computational graph by:
1. Executing the user function with Variable inputs
2. Creating an output Variable with the function result
3. Setting predecessors to track dependencies
4. Attaching a `BackwardContext` for gradient computation

Sources: [textgrad/autograd/string_based_ops.py:57-87]()

## Backward Pass and Gradient Computation

### Dual Backward Pass Strategy

TextGrad uses two different backward pass strategies depending on whether the output Variable has gradient information:

```mermaid
graph TB
    subgraph "Backward Pass Decision"
        ResponseGrad["response.get_gradient_text()"]
        GradCheck{"Gradient exists?"}
        ChainPath["_backward_through_string_fn_chain<br/>Uses response gradient"]
        BasePath["_backward_through_string_fn_base<br/>Direct evaluation"]
    end
    
    subgraph "Chain Backward Components"
        ChainTemplate["CONVERSATION_START_INSTRUCTION_STRING_FN_CHAIN"]
        ObjectiveChain["OBJECTIVE_INSTRUCTION_CHAIN"]
        ResponseDesc["response_desc, response_gradient"]
    end
    
    subgraph "Base Backward Components"
        BaseTemplate["CONVERSATION_START_INSTRUCTION_STRING_FN_BASE"] 
        ObjectiveBase["OBJECTIVE_INSTRUCTION_BASE"]
        DirectEval["Direct variable evaluation"]
    end
    
    ResponseGrad --> GradCheck
    GradCheck -->|"gradient.strip() != ''"| ChainPath
    GradCheck -->|"gradient.strip() == ''"| BasePath
    
    ChainPath --> ChainTemplate
    ChainPath --> ObjectiveChain
    ChainPath --> ResponseDesc
    
    BasePath --> BaseTemplate
    BasePath --> ObjectiveBase
    BasePath --> DirectEval
```

Sources: [textgrad/autograd/string_based_ops.py:89-121]()

### Chain Backward Pass

When the output Variable has gradient information, the chain backward pass propagates this gradient to input Variables using structured prompts:

| Prompt Component | Purpose | Template Variable |
|------------------|---------|-------------------|
| Function context | Describe the operation | `function_purpose`, `inputs_string` |
| Output information | Current function output | `response_value`, `response_desc` |
| Gradient target | What to optimize for | `response_gradient` |
| Variable context | Current input to optimize | `variable_desc`, `variable_short` |

The chain method constructs detailed prompts that help the LLM understand how changes to input Variables might address feedback on the output.

Sources: [textgrad/autograd/string_based_ops.py:132-171]()

### Base Backward Pass

When no gradient exists on the output, the base backward pass performs direct evaluation of the function result:

```mermaid
graph LR
    subgraph "Base Backward Prompt Construction"
        FuncContext["Function evaluation context<br/>CONVERSATION_TEMPLATE_STRING"]
        BaseInstruction["Base instruction template<br/>CONVERSATION_START_INSTRUCTION_STRING_FN_BASE"]
        BaseObjective["Direct optimization objective<br/>OBJECTIVE_INSTRUCTION_BASE"]
        EvalInstruction["Variable evaluation instruction<br/>EVALUATE_VARIABLE_INSTRUCTION"]
    end
    
    FuncContext --> BaseInstruction
    BaseInstruction --> BaseObjective
    BaseObjective --> EvalInstruction
```

This approach focuses on improving the metric represented by the function output without specific gradient guidance.

Sources: [textgrad/autograd/string_based_ops.py:181-218]()

## Gradient Context and Metadata

### Gradient Storage System

The backward pass creates gradient Variables and stores them with rich contextual information:

| Storage Component | Purpose | Content |
|-------------------|---------|---------|
| `variable.gradients` | Gradient collection | Set of gradient Variables |
| `variable.gradients_context` | Context mapping | Dict mapping gradients to context |
| Context information | LLM prompt context | Conversation, descriptions, metadata |
| Reduce metadata | Propagation tracking | `_reduce_meta` from response |

### Context Structure

Each gradient Variable is associated with context information that preserves the reasoning chain:

```mermaid
graph TB
    subgraph "Gradient Context Structure"
        GradVar["Gradient Variable<br/>LLM-generated feedback"]
        Context["gradients_context[grad_var]"]
        
        subgraph "Context Contents"
            Conv["context: conversation<br/>Function evaluation details"]
            RespDesc["response_desc<br/>Output Variable role"]
            VarDesc["variable_desc<br/>Input Variable role"]
        end
    end
    
    GradVar --> Context
    Context --> Conv
    Context --> RespDesc
    Context --> VarDesc
```

This context preservation enables the optimization process to maintain coherent reasoning across multiple gradient steps.

Sources: [textgrad/autograd/string_based_ops.py:159-170](), [textgrad/autograd/string_based_ops.py:208-218]()

## Integration with TextGrad Ecosystem

### Engine Integration

Custom loss functions integrate with TextGrad's engine system through the `backward_engine` parameter, which provides the LLM interface for gradient computation:

```mermaid
graph TB
    subgraph "Engine Integration"
        BackwardEngine["backward_engine: EngineLM<br/>LLM interface"]
        SystemPrompt["BACKWARD_SYSTEM_PROMPT<br/>Standard system instruction"]
        UserPrompt["Constructed backward prompt<br/>Function-specific context"]
        LLMCall["backward_engine(user_prompt, system_prompt)<br/>Gradient generation"]
    end
    
    BackwardEngine --> LLMCall
    SystemPrompt --> LLMCall
    UserPrompt --> LLMCall
    
    subgraph "Prompt Templates"
        ConvTemplate["CONVERSATION_TEMPLATE_STRING"]
        ChainInstruct["CONVERSATION_START_INSTRUCTION_STRING_FN_CHAIN"]
        BaseInstruct["CONVERSATION_START_INSTRUCTION_STRING_FN_BASE"]
        EvalInstruct["EVALUATE_VARIABLE_INSTRUCTION"]
    end
    
    ConvTemplate --> UserPrompt
    ChainInstruct --> UserPrompt
    BaseInstruct --> UserPrompt
    EvalInstruct --> UserPrompt
```

The system uses shared prompt templates imported from `llm_backward_prompts` to ensure consistency with other TextGrad operations.

Sources: [textgrad/autograd/string_based_ops.py:38-41](), [textgrad/autograd/string_based_ops.py:156](), [textgrad/autograd/string_based_ops.py:204]()

---

# Page: Evaluation Techniques

# Evaluation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/results/solution_optimization_mm/README.md](evaluation/results/solution_optimization_mm/README.md)

</details>



This document covers TextGrad's evaluation framework, including performance metrics tracking, result analysis methods, and experimental evaluation workflows for optimization processes. The evaluation system provides comprehensive monitoring of optimization trajectories, loss function evolution, and performance metrics across different tasks and datasets.

For information about creating custom loss functions, see [Custom Loss Functions](#6.2). For task-specific optimization examples, see [Multimodal Optimization](#5.4).

## Evaluation Data Structure

TextGrad's evaluation system captures comprehensive optimization data through structured result tracking. The evaluation framework stores detailed information about each optimization step, enabling thorough analysis of the optimization process.

```mermaid
graph TB
    subgraph "Evaluation Data Pipeline"
        ResultDict["result_data<br/>Dictionary Structure"]
        QuestionData["ques_data<br/>Question Metadata"]
        Predictions["predictions<br/>Solution Trajectory"]
        LossHistory["loss_history<br/>Loss Evolution"]
        PerformanceHistory["performance_history<br/>Score Tracking"]
    end
    
    subgraph "Data Components"
        Question["question<br/>Question Text"]
        GroundTruth["answer<br/>Ground Truth"]
        Trajectory["optimization_steps<br/>Iteration History"]
        Metrics["evaluation_metrics<br/>Performance Scores"]
    end
    
    ResultDict --> Question
    ResultDict --> GroundTruth
    QuestionData --> ResultDict
    Predictions --> Trajectory
    LossHistory --> Metrics
    PerformanceHistory --> Metrics
    
    Trajectory --> ResultDict
    Metrics --> ResultDict
```

The evaluation data structure includes several key components as documented in [evaluation/results/solution_optimization_mm/README.md:5-13]():

- `question`: The original question text
- `answer`: Ground truth answer for comparison
- `predictions`: Complete trajectory of solutions during optimization
- `loss_history`: Evolution of loss function values across iterations
- `performance_history`: Binary performance scores (1 for correct, 0 for incorrect)
- `result_data`: Intermediate prediction results
- `ques_data`: Question metadata for fine-grained analysis

Sources: [evaluation/results/solution_optimization_mm/README.md:5-13]()

## Performance Tracking System

TextGrad implements comprehensive performance tracking throughout the optimization process, enabling detailed analysis of how solutions evolve and improve over iterations.

```mermaid
graph TB
    subgraph "Performance Monitoring"
        OptimizationLoop["Optimization Loop<br/>TGD Iterations"]
        LossTracking["Loss Tracking<br/>loss_history"]
        ScoreTracking["Score Tracking<br/>performance_history"]
        TrajectoryCapture["Trajectory Capture<br/>predictions"]
    end
    
    subgraph "Metrics Collection"
        BinaryScore["Binary Performance<br/>0/1 Correctness"]
        LossValues["Loss Function Values<br/>Continuous Scores"]
        IntermediateResults["Intermediate Results<br/>Step-by-step Data"]
        MetadataCapture["Metadata Capture<br/>Question Context"]
    end
    
    subgraph "Analysis Components"
        MajorityVoting["Majority Voting<br/>Final Prediction"]
        TrajectoryAnalysis["Trajectory Analysis<br/>Optimization Patterns"]
        PerformanceAggregation["Performance Aggregation<br/>Overall Metrics"]
    end
    
    OptimizationLoop --> LossTracking
    OptimizationLoop --> ScoreTracking
    OptimizationLoop --> TrajectoryCapture
    
    LossTracking --> LossValues
    ScoreTracking --> BinaryScore
    TrajectoryCapture --> IntermediateResults
    OptimizationLoop --> MetadataCapture
    
    BinaryScore --> MajorityVoting
    IntermediateResults --> TrajectoryAnalysis
    LossValues --> PerformanceAggregation
```

The performance tracking system captures optimization dynamics through multiple metrics:

| Metric Type | Description | Storage Format |
|-------------|-------------|----------------|
| `loss_history` | Evolution of loss function values | List of numerical values per iteration |
| `performance_history` | Binary correctness scores | List of 0/1 values per iteration |
| `predictions` | Complete solution trajectory | List of solution strings per iteration |
| `result_data` | Intermediate prediction results | Structured data per step |

Sources: [evaluation/results/solution_optimization_mm/README.md:10-12]()

## Experimental Evaluation Workflows

TextGrad provides standardized evaluation workflows for different task types, particularly multimodal tasks like MathVista and ScienceQA. These workflows demonstrate comprehensive evaluation practices and result collection strategies.

### MathVista Evaluation Pipeline

The MathVista evaluation workflow implements mathematical reasoning assessment within visual contexts, as referenced in [evaluation/results/solution_optimization_mm/README.md:22-32]():

```bash
python solution_optimization_mm.py --task mathvista \
--engine=gpt-4o \
--eval_engine=gpt-4o \
--max_iterations 4 \
--num_threads 10 \
--majority_voting
```

### ScienceQA Evaluation Pipeline

The ScienceQA evaluation workflow handles multiple-choice scientific reasoning tasks, as shown in [evaluation/results/solution_optimization_mm/README.md:42-50]():

```bash
python solution_optimization_mm.py --task scienceqa \
--engine=gpt-4o \
--eval_engine=gpt-4o \
--max_iterations 8 \
--num_threads 20
```

```mermaid
graph TB
    subgraph "Evaluation Command Structure"
        TaskSelection["--task<br/>mathvista|scienceqa"]
        EngineConfig["--engine<br/>Primary Optimization Engine"]
        EvalEngine["--eval_engine<br/>Evaluation Engine"]
        IterationConfig["--max_iterations<br/>Optimization Steps"]
        ThreadingConfig["--num_threads<br/>Parallel Processing"]
        VotingStrategy["--majority_voting<br/>Final Prediction Method"]
    end
    
    subgraph "Evaluation Execution"
        solution_optimization_mm_py["solution_optimization_mm.py<br/>Main Evaluation Script"]
        TaskDataset["Task Dataset<br/>MathVista/ScienceQA"]
        OptimizationEngine["Optimization Engine<br/>TGD Implementation"]
        ResultCollection["Result Collection<br/>JSON Output"]
    end
    
    TaskSelection --> solution_optimization_mm_py
    EngineConfig --> solution_optimization_mm_py
    EvalEngine --> solution_optimization_mm_py
    IterationConfig --> solution_optimization_mm_py
    ThreadingConfig --> solution_optimization_mm_py
    VotingStrategy --> solution_optimization_mm_py
    
    solution_optimization_mm_py --> TaskDataset
    solution_optimization_mm_py --> OptimizationEngine
    solution_optimization_mm_py --> ResultCollection
```

Sources: [evaluation/results/solution_optimization_mm/README.md:22-32](), [evaluation/results/solution_optimization_mm/README.md:42-50]()

## Test-Time Optimization Evaluation

TextGrad's evaluation framework emphasizes test-time optimization strategies, where the optimization process itself becomes part of the evaluation methodology. This approach recognizes that solution quality depends heavily on the test-time objective function.

The evaluation framework supports multiple prediction strategies:

- **Trajectory-based evaluation**: Analyzing the complete optimization path
- **Majority voting**: Aggregating multiple optimization runs for robust predictions
- **Iterative refinement**: Evaluating improvement across optimization steps

As noted in [evaluation/results/solution_optimization_mm/README.md:16](), the framework acknowledges that "solution optimization in general depends heavily on the test-time objective" and enables exploration of different test-time training strategies.

```mermaid
graph TB
    subgraph "Test-Time Evaluation Strategy"
        TestObjective["Test-Time Objective<br/>Loss Function Design"]
        OptimizationExploration["Optimization Exploration<br/>Solution Space Search"]
        MajorityVoting["Majority Voting<br/>Prediction Aggregation"]
        TrajectoryAnalysis["Trajectory Analysis<br/>Path Evaluation"]
    end
    
    subgraph "Evaluation Outcomes"
        FinalPrediction["Final Prediction<br/>Aggregated Result"]
        OptimizationInsights["Optimization Insights<br/>Strategy Analysis"]
        PerformanceMetrics["Performance Metrics<br/>Accuracy Assessment"]
        ResultData["Result Data<br/>JSON Structure"]
    end
    
    TestObjective --> OptimizationExploration
    OptimizationExploration --> MajorityVoting
    OptimizationExploration --> TrajectoryAnalysis
    
    MajorityVoting --> FinalPrediction
    TrajectoryAnalysis --> OptimizationInsights
    FinalPrediction --> PerformanceMetrics
    OptimizationInsights --> ResultData
    PerformanceMetrics --> ResultData
```

Sources: [evaluation/results/solution_optimization_mm/README.md:16]()

## Result Analysis and Interpretation

The evaluation framework provides structured data formats that enable comprehensive analysis of optimization results. The JSON output structure supports both quantitative performance assessment and qualitative trajectory analysis.

### Performance Analysis Components

| Analysis Type | Data Source | Purpose |
|---------------|-------------|---------|
| Accuracy Assessment | `performance_history` | Binary correctness tracking |
| Loss Evolution | `loss_history` | Optimization convergence analysis |
| Solution Quality | `predictions` | Trajectory quality assessment |
| Context Analysis | `ques_data` | Task-specific performance patterns |

### Fine-Grained Analysis Support

The evaluation framework supports detailed analysis through metadata collection, as referenced in [evaluation/results/solution_optimization_mm/README.md:13](). The `ques_data` component provides question metadata that enables fine-grained analysis of performance patterns across different question types, difficulty levels, and subject areas.

This structured approach to evaluation enables researchers to:
- Track optimization convergence patterns
- Analyze solution quality evolution
- Identify effective test-time optimization strategies
- Compare performance across different engine configurations
- Conduct detailed error analysis and pattern recognition

Sources: [evaluation/results/solution_optimization_mm/README.md:13]()

---

# Page: Development & Extension

# Development & Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/merge_queue.yml](.github/workflows/merge_queue.yml)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_basics.py](tests/test_basics.py)

</details>



This document covers the development infrastructure, testing framework, and extension guidelines for the TextGrad codebase. It provides essential information for contributors, maintainers, and developers who want to extend TextGrad's capabilities.

For information about advanced TextGrad features and customization, see [Advanced Features](#6). For usage examples and tutorials, see [Usage Examples](#5).

## Testing Infrastructure

TextGrad employs a multi-tiered testing strategy that separates basic functionality tests from API-dependent integration tests. The testing framework is designed to enable rapid development while ensuring code quality through comprehensive validation.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Organization"
        BasicTests[test_basics.py]
        APITests[test_api.py]
    end
    
    subgraph "Test Engine Infrastructure"
        DummyEngine["DummyEngine"]
        DummyMultimodalEngine["DummyMultimodalEngine"]
        IdempotentEngine["IdempotentEngine"]
    end
    
    subgraph "Core Component Testing"
        VariableTests["test_variable_creation<br/>test_variable_object_passing<br/>test_sum_function"]
        EngineTests["test_openai_engine<br/>test_set_backward_engine<br/>test_get_engine"]
        AutogradTests["test_llmcall<br/>test_formattedllmcall<br/>test_multimodal"]
    end
    
    subgraph "Integration Testing"
        APIValidation["test_api<br/>test_bugged"]
        RealEngineTests["OPENAI_API_KEY required<br/>Merge queue only"]
    end
    
    BasicTests --> VariableTests
    BasicTests --> EngineTests
    BasicTests --> AutogradTests
    
    APITests --> APIValidation
    APIValidation --> RealEngineTests
    
    DummyEngine --> VariableTests
    DummyMultimodalEngine --> AutogradTests
    IdempotentEngine --> AutogradTests
```

**Sources:** [tests/test_basics.py:1-250](), [tests/test_api.py:1-205]()

### Test Engine Implementation

The testing framework includes several mock engines that simulate LLM behavior without requiring API calls:

| Engine Class | Purpose | Return Behavior |
|--------------|---------|-----------------|
| `DummyEngine` | Basic functionality testing | Always returns "Hello World" |
| `DummyMultimodalEngine` | Multimodal capability testing | Returns different responses for text vs image inputs |
| `IdempotentEngine` | Input validation testing | Returns the input prompt unchanged |

These engines implement the `EngineLM` interface and provide deterministic responses for reliable testing. The `DummyMultimodalEngine` includes conditional multimodal support to test error handling for non-multimodal engines.

**Sources:** [tests/test_basics.py:14-48]()

### Core Component Validation

The basic test suite validates fundamental TextGrad components:

- **Variable System**: Tests variable creation, attribute handling, and gradient requirements [tests/test_basics.py:145-158]()
- **Engine Management**: Validates engine factory patterns, backward engine configuration, and caching [tests/test_basics.py:88-120]()
- **Autograd Operations**: Tests `LLMCall`, `FormattedLLMCall`, and multimodal operations [tests/test_basics.py:171-235]()
- **Optimization**: Validates `TextualGradientDescent` parameter handling [tests/test_basics.py:51-61]()

## CI/CD Pipeline Architecture

TextGrad uses a sophisticated CI/CD pipeline that separates public pull request validation from secure integration testing through GitHub's merge queue feature.

### Workflow Structure

```mermaid
graph TB
    subgraph "Event Triggers"
        PR["pull_request<br/>branches: main"]
        Push["push<br/>branches: main"]
        MergeGroup["merge_group<br/>checks_requested"]
    end
    
    subgraph "Public Testing (No Secrets)"
        PublicTest["test job<br/>ubuntu-latest<br/>python 3.x"]
        PublicSteps["Install dependencies<br/>Run pytest --ignore=tests/test_api.py"]
    end
    
    subgraph "Secure Testing (With Secrets)"
        SecureTest["merge-queue-only-test<br/>environment: test<br/>OPENAI_API_KEY access"]
        SecureSteps["Install dependencies + ipython<br/>Run pytest tests/test_api.py"]
    end
    
    PR --> PublicTest
    Push --> PublicTest
    MergeGroup --> SecureTest
    
    PublicTest --> PublicSteps
    SecureTest --> SecureSteps
```

**Sources:** [.github/workflows/merge_queue.yml:1-54]()

### Security Model

The CI/CD pipeline implements a two-stage security model:

1. **Public Stage**: All pull requests and pushes trigger basic functionality tests that exclude API-dependent tests [.github/workflows/merge_queue.yml:31]()
2. **Secure Stage**: Only merge queue events have access to the `test` environment with `OPENAI_API_KEY` secrets [.github/workflows/merge_queue.yml:37-39]()

This approach ensures that:
- Contributors can validate basic functionality without API keys
- Integration tests with real LLM services only run on approved changes
- API keys are never exposed to arbitrary pull requests

### Test Execution Strategy

The pipeline separates test execution based on security requirements:

```bash
# Public tests (no API keys required)
pytest --ignore=tests/test_api.py

# Secure tests (API keys required)  
pytest tests/test_api.py
```

The secure tests include comprehensive integration validation with real LLM engines, including code optimization scenarios using the Longest Increasing Subsequence problem as a benchmark.

**Sources:** [.github/workflows/merge_queue.yml:30-31](), [.github/workflows/merge_queue.yml:52-54]()

## Development Workflow

### Local Development Setup

For local development, developers should:

1. Install dependencies from `requirements.txt`
2. Set up API keys for engine testing (optional for basic development)
3. Run the basic test suite to validate functionality
4. Use mock engines for rapid iteration during development

### Engine Integration Pattern

When adding new engines, follow the established pattern demonstrated in the test suite:

```python
# Engine must implement EngineLM interface
class CustomEngine(EngineLM):
    def generate(self, prompt, system_prompt=None, **kwargs):
        # Implementation here
        return response
    
    def __call__(self, prompt, system_prompt=None):
        return self.generate(prompt)
```

The engine factory pattern in `get_engine()` should be extended to include new engines with appropriate validation and caching support.

**Sources:** [tests/test_basics.py:88-120]()

### Testing New Components

When extending TextGrad, ensure comprehensive testing:

1. **Unit Tests**: Use mock engines for isolated component testing
2. **Integration Tests**: Add API-dependent tests for real engine validation
3. **Multimodal Support**: Include tests for both text and image inputs when applicable
4. **Error Handling**: Validate appropriate exceptions for invalid inputs

The test suite provides examples for all these scenarios, including multimodal testing with image data fetched from external URLs.

**Sources:** [tests/test_basics.py:201-250](), [tests/test_api.py:115-205]()

## Extension Points

### Custom Loss Functions

Developers can extend TextGrad by implementing custom loss functions using the `FormattedLLMCall` pattern. The test suite demonstrates this approach with structured evaluation prompts and field-based formatting.

### Engine Implementations

New LLM providers can be integrated by:
1. Implementing the `EngineLM` interface
2. Adding factory support in `get_engine()`
3. Including caching capabilities where appropriate
4. Adding comprehensive tests for the new engine

### Optimization Algorithms

The `TextualGradientDescent` optimizer can be extended or replaced with custom optimization strategies. The testing framework provides scaffolding for validating optimizer behavior with parameter updates and gradient accumulation.

**Sources:** [tests/test_api.py:143-152](), [tests/test_basics.py:51-86]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/merge_queue.yml](.github/workflows/merge_queue.yml)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_basics.py](tests/test_basics.py)

</details>



## Purpose and Scope

The TextGrad testing framework provides comprehensive test coverage for the core framework functionality, engine integrations, and API interactions. This document covers the test structure, organization, and execution patterns used to validate TextGrad components. For information about the CI/CD pipeline implementation, see [CI/CD Pipeline](#7.2). For package distribution and setup validation, see [Package Structure](#7.3).

## Test Architecture Overview

The testing framework is organized into two main categories: basic functionality tests that can run without external API dependencies, and API integration tests that require authentication credentials.

```mermaid
graph TB
    subgraph "Test Organization"
        TestBasics["test_basics.py<br/>• Basic functionality<br/>• Mock engines<br/>• Core component validation"]
        TestAPI["test_api.py<br/>• Real API integration<br/>• End-to-end workflows<br/>• Optimization validation"]
    end
    
    subgraph "Mock Infrastructure"
        DummyEngine["DummyEngine<br/>• Always returns 'Hello World'<br/>• Basic engine interface"]
        DummyMultimodalEngine["DummyMultimodalEngine<br/>• Multimodal capability testing<br/>• Image/text handling"]
        IdempotentEngine["IdempotentEngine<br/>• Returns input as output<br/>• Testing data flow"]
    end
    
    subgraph "Test Execution Context"
        PRTests["Pull Request Tests<br/>• pytest --ignore=tests/test_api.py<br/>• No API keys required"]
        MergeQueueTests["Merge Queue Tests<br/>• pytest tests/test_api.py<br/>• OPENAI_API_KEY required"]
    end
    
    TestBasics --> DummyEngine
    TestBasics --> DummyMultimodalEngine
    TestBasics --> IdempotentEngine
    
    TestBasics --> PRTests
    TestAPI --> MergeQueueTests
    
    PRTests --> TestBasics
    MergeQueueTests --> TestAPI
```

Sources: [.github/workflows/merge_queue.yml:1-54](), [tests/test_basics.py:1-250](), [tests/test_api.py:1-205]()

## Test Categories

### Basic Functionality Tests

The `test_basics.py` module contains unit and integration tests that validate core TextGrad functionality without requiring external API calls.

| Test Function | Purpose | Key Components |
|---------------|---------|----------------|
| `test_variable_object_passing` | Variable state management in optimizers | `Variable`, `TextualGradientDescent` |
| `test_openai_engine` | Engine initialization validation | `ChatOpenAI`, environment variables |
| `test_set_backward_engine` | Backward engine configuration | `set_backward_engine`, `SingletonBackwardEngine` |
| `test_get_engine` | Engine factory functionality | `get_engine`, engine type validation |
| `test_import_main_components` | Module import validation | Core TextGrad imports |
| `test_simple_forward_pass_engine` | Forward pass execution | `BlackboxLLM`, `DummyEngine` |
| `test_variable_creation` | Variable initialization | `Variable` attributes and validation |
| `test_sum_function` | Variable combination operations | `sum` function behavior |
| `test_llmcall` | Basic LLM call functionality | `LLMCall`, predecessor tracking |
| `test_formattedllmcall` | Formatted LLM operations | `FormattedLLMCall`, template processing |
| `test_multimodal` | Multimodal content handling | `MultimodalLLMCall`, image processing |

Sources: [tests/test_basics.py:50-250]()

### API Integration Tests

The `test_api.py` module contains end-to-end tests that require real LLM API access and validate complete optimization workflows.

```mermaid
graph TB
    subgraph "API Test Workflow"
        ProblemSetup["Problem Setup<br/>• PROBLEM_TEXT<br/>• INITIAL_SOLUTION<br/>• BUGGED_SOLUTION"]
        
        TestExecution["Test Execution<br/>• run_function_in_interpreter()<br/>• eval_function_with_asserts()"]
        
        OptimizationFlow["Optimization Flow<br/>• tg.get_engine('experimental:gpt-4o-mini')<br/>• tg.set_backward_engine()<br/>• tg.TGD optimizer"]
        
        LossFunction["Loss Function<br/>• FormattedLLMCall<br/>• SYSTEM_PROMPT<br/>• INSTRUCTION template"]
    end
    
    subgraph "Test Cases"
        TestAPI["test_api()<br/>• Optimize working solution<br/>• Validate improvement"]
        TestBugged["test_bugged()<br/>• Fix buggy solution<br/>• Validate correction"]
    end
    
    ProblemSetup --> TestExecution
    TestExecution --> OptimizationFlow
    OptimizationFlow --> LossFunction
    
    LossFunction --> TestAPI
    LossFunction --> TestBugged
    
    TestAPI --> TestExecution
    TestBugged --> TestExecution
```

Sources: [tests/test_api.py:115-205]()

## Test Infrastructure

### Mock Engine Implementation

The testing framework provides several mock engines to isolate component testing from external dependencies:

**DummyEngine Class**
- Implementation: [tests/test_basics.py:14-21]()
- Purpose: Always returns "Hello World"
- Usage: Basic engine interface validation

**DummyMultimodalEngine Class**
- Implementation: [tests/test_basics.py:22-41]()
- Features: Configurable multimodal support, content type detection
- Usage: Multimodal functionality testing

**IdempotentEngine Class**
- Implementation: [tests/test_basics.py:42-49]()
- Behavior: Returns input prompt unchanged
- Usage: Data flow and formatting validation

### Test Utilities

The API tests include specialized utilities for code execution and validation:

```mermaid
graph LR
    subgraph "Test Utilities"
        GenerateTestCase["generate_random_test_case()<br/>• size, min_value, max_value<br/>• Random test data generation"]
        
        RunFunction["run_function_in_interpreter()<br/>• InteractiveShell.instance()<br/>• Dynamic function execution"]
        
        EvalAsserts["eval_function_with_asserts()<br/>• Predefined test cases<br/>• Algorithm correctness validation"]
    end
    
    GenerateTestCase --> EvalAsserts
    RunFunction --> EvalAsserts
```

Sources: [tests/test_api.py:67-114]()

## CI/CD Integration

### GitHub Actions Workflow

The testing framework integrates with GitHub Actions through a two-tier approach:

**Standard Tests (`test` job)**
- Trigger: Pull requests and pushes to main
- Command: `pytest --ignore=tests/test_api.py`
- Dependencies: Basic requirements + pytest
- Environment: No API keys required

**Protected Tests (`merge-queue-only-test` job)**
- Trigger: Merge group events
- Command: `pytest tests/test_api.py`
- Dependencies: Full requirements + ipython + pytest
- Environment: `OPENAI_API_KEY` from secrets

```mermaid
graph TB
    subgraph "GitHub Actions Flow"
        PREvent["Pull Request Event<br/>• github.event_name == 'pull_request'<br/>• github.event_name == 'push'"]
        
        MergeEvent["Merge Group Event<br/>• github.event_name == 'merge_group'<br/>• types: [checks_requested]"]
        
        StandardJob["Standard Test Job<br/>• runs-on: ubuntu-latest<br/>• python-version: '3.x'"]
        
        ProtectedJob["Protected Test Job<br/>• environment: test<br/>• OPENAI_API_KEY access"]
    end
    
    subgraph "Test Execution"
        BasicTests["Basic Tests<br/>• pytest --ignore=tests/test_api.py<br/>• Mock engines only"]
        
        APITests["API Tests<br/>• pytest tests/test_api.py<br/>• Real LLM integration"]
    end
    
    PREvent --> StandardJob
    MergeEvent --> ProtectedJob
    
    StandardJob --> BasicTests
    ProtectedJob --> APITests
```

Sources: [.github/workflows/merge_queue.yml:13-54]()

## Writing Tests

### Basic Test Pattern

Tests in `test_basics.py` follow a consistent pattern for component validation:

1. **Setup**: Create mock engines and test data
2. **Execution**: Invoke the component under test
3. **Validation**: Assert expected behavior and state

Example pattern from variable testing:
- Variable creation: [tests/test_basics.py:145-159]()
- State validation: Assert value, role_description, requires_grad
- Error handling: Test invalid inputs with `pytest.raises`

### API Test Pattern

Tests in `test_api.py` implement end-to-end optimization workflows:

1. **Problem Definition**: Define optimization target and initial state
2. **Engine Setup**: Configure real LLM engine with API credentials
3. **Optimization Loop**: Execute forward pass, backward pass, and parameter update
4. **Validation**: Verify optimization improved the solution

Example workflow:
- Engine configuration: [tests/test_api.py:121-122]()
- Variable setup: [tests/test_api.py:124-131]()
- Loss function definition: [tests/test_api.py:148-153]()
- Optimization execution: [tests/test_api.py:154-158]()

Sources: [tests/test_basics.py:1-250](), [tests/test_api.py:115-205]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/merge_queue.yml](.github/workflows/merge_queue.yml)
- [tests/test_api.py](tests/test_api.py)
- [textgrad/engine/vllm.py](textgrad/engine/vllm.py)

</details>



This page documents the GitHub Actions-based CI/CD pipeline that validates TextGrad functionality through automated testing. The pipeline defines two distinct workflow jobs in `merge_queue.yml` that handle different testing scenarios based on GitHub event triggers.

For information about contributing to the project, see [Contributing Guidelines](#7.4).

## Workflow Architecture

The CI/CD pipeline is implemented through a single GitHub Actions workflow file that defines two jobs: `test` and `merge-queue-only-test`. These jobs are triggered by different GitHub events and execute different test suites.

### Workflow Job Structure
```mermaid
flowchart TD
    subgraph "GitHub Events"
        PREvent["pull_request"]
        PushEvent["push"]
        MergeGroupEvent["merge_group"]
    end

    subgraph "merge_queue.yml Jobs"
        TestJob["test job"]
        MergeQueueJob["merge-queue-only-test job"]
    end

    subgraph "Test Execution"
        PytestExclude["pytest --ignore=tests/test_api.py"]
        PytestAPI["pytest tests/test_api.py"]
    end

    PREvent --> TestJob
    PushEvent --> TestJob
    MergeGroupEvent --> MergeQueueJob

    TestJob --> PytestExclude
    MergeQueueJob --> PytestAPI
```

Sources: [.github/workflows/merge_queue.yml:3-16](), [.github/workflows/merge_queue.yml:31](), [.github/workflows/merge_queue.yml:54]()

## Job Configuration

### test Job

The `test` job executes on `pull_request` and `push` events targeting the main branch. It runs all test files except `test_api.py` to avoid requiring API credentials.

**Job Configuration:**
- **Condition**: `github.event_name == 'pull_request' || github.event_name == 'push'`
- **Runner**: `ubuntu-latest`
- **Python Version**: `3.x`
- **Dependencies**: `requirements.txt` + `pytest`
- **Test Command**: `pytest --ignore=tests/test_api.py`

### test Job Execution Flow
```mermaid
flowchart TD
    CheckoutAction["actions/checkout@v3"]
    SetupPython["actions/setup-python@v4"]
    InstallDeps["pip install -r requirements.txt\npip install pytest"]
    RunPytest["pytest --ignore=tests/test_api.py"]

    CheckoutAction --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> RunPytest
```

Sources: [.github/workflows/merge_queue.yml:14-31]()

### merge-queue-only-test Job

The `merge-queue-only-test` job executes only on `merge_group` events and requires API credentials from the `test` environment. It specifically runs `test_api.py` which contains LLM integration tests.

**Job Configuration:**
- **Condition**: `github.event_name == 'merge_group'`
- **Runner**: `ubuntu-latest`
- **Environment**: `test` (for accessing `OPENAI_API_KEY` secret)
- **Dependencies**: `requirements.txt` + `ipython` + `pytest`
- **Test Command**: `pytest tests/test_api.py`

### merge-queue-only-test Job Execution Flow
```mermaid
flowchart TD
    CheckoutAction["actions/checkout@v3"]
    SetupPython["actions/setup-python@v4"]
    InstallDeps["pip install -r requirements.txt\npip install ipython\npip install pytest"]
    SetAPIKey["Environment: test\nOPENAI_API_KEY secret"]
    RunAPITests["pytest tests/test_api.py"]

    CheckoutAction --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> SetAPIKey
    SetAPIKey --> RunAPITests
```

Sources: [.github/workflows/merge_queue.yml:33-54](), [.github/workflows/merge_queue.yml:37-39]()

## API Test Implementation

The `test_api.py` file contains two primary test functions that validate TextGrad's optimization capabilities using the Longest Increasing Subsequence problem as a test case.

### Test Functions and TextGrad Components
```mermaid
flowchart TD
    subgraph "test_api.py Functions"
        TestAPI["test_api()"]
        TestBugged["test_bugged()"]
    end

    subgraph "TextGrad Classes Used"
        TGEngine["tg.get_engine('experimental:gpt-4o-mini')"]
        TGVariable["tg.Variable"]
        TGOptimizer["tg.TGD"]
        FormattedLLM["tg.autograd.FormattedLLMCall"]
    end

    subgraph "Test Workflow"
        RunFunction["run_function_in_interpreter()"]
        EvalAsserts["eval_function_with_asserts()"]
        BackwardPass["loss.backward()"]
        OptimizerStep["optimizer.step()"]
    end

    TestAPI --> TGEngine
    TestBugged --> TGEngine
    TGEngine --> TGVariable
    TGVariable --> TGOptimizer
    TGOptimizer --> FormattedLLM
    FormattedLLM --> BackwardPass
    BackwardPass --> OptimizerStep
    OptimizerStep --> RunFunction
    RunFunction --> EvalAsserts
```

### API Test Execution Flow
The tests use specific TextGrad API calls to perform code optimization:

1. **Engine Initialization**: `tg.get_engine("experimental:gpt-4o-mini")` and `tg.set_backward_engine()`
2. **Variable Creation**: `tg.Variable()` instances for code, problem text, and system prompts
3. **Optimizer Setup**: `tg.TGD(parameters=[code])` for gradient descent
4. **Loss Function**: `tg.autograd.FormattedLLMCall()` with custom format strings
5. **Optimization Loop**: `loss.backward()` followed by `optimizer.step()`

Sources: [tests/test_api.py:115-159](), [tests/test_api.py:161-205](), [tests/test_api.py:121-122](), [tests/test_api.py:144-147]()

## Merge Group Event Handling

The workflow responds to GitHub's `merge_group` event type `checks_requested` to execute API tests only when PRs are queued for merging. This event-driven approach ensures API credentials are only exposed during final integration validation.

### Event-Job Mapping
```mermaid
flowchart TD
    subgraph "GitHub Events"
        PullRequest["pull_request: branches: [main]"]
        Push["push: branches: [main]"]
        MergeGroup["merge_group: types: [checks_requested]"]
    end

    subgraph "Job Conditions"
        TestCondition["if: github.event_name == 'pull_request' || github.event_name == 'push'"]
        MergeCondition["if: github.event_name == 'merge_group'"]
    end

    subgraph "Job Execution"
        TestJob["test job\n(no secrets)"]
        MergeQueueJob["merge-queue-only-test job\n(with OPENAI_API_KEY)"]
    end

    PullRequest --> TestCondition
    Push --> TestCondition
    MergeGroup --> MergeCondition

    TestCondition --> TestJob
    MergeCondition --> MergeQueueJob
```

Sources: [.github/workflows/merge_queue.yml:3-16](), [.github/workflows/merge_queue.yml:34-35]()

## Environment and Secrets Management

The pipeline uses GitHub Environments to restrict secret access to specific workflow contexts. Only the `merge-queue-only-test` job has access to secrets through the `test` environment.

| Job Name | Environment | Secrets Available | Trigger Events |
|----------|-------------|-------------------|----------------|
| `test` | none | none | `pull_request`, `push` |
| `merge-queue-only-test` | `test` | `OPENAI_API_KEY` | `merge_group` |

### Environment Security Model
```mermaid
flowchart TD
    subgraph "External Contributors"
        ForkPR["Fork Pull Request"]
    end

    subgraph "Internal Contributors"
        DirectPR["Direct Pull Request"]
        MainPush["Push to main"]
    end

    subgraph "Merge Process"
        MergeQueue["Merge Queue"]
    end

    subgraph "Job Security"
        PublicJob["test job\n(no secrets)"]
        SecureJob["merge-queue-only-test job\n(environment: test)"]
    end

    ForkPR --> PublicJob
    DirectPR --> PublicJob
    MainPush --> PublicJob
    MergeQueue --> SecureJob

    SecureJob -->|"Access to"| APIKey["OPENAI_API_KEY"]
```

Sources: [.github/workflows/merge_queue.yml:37-39]()

## Local Development Testing

Developers can replicate the CI pipeline behavior locally using the same `pytest` commands executed by the workflow jobs.

### Replicating CI Commands

**Standard Tests (equivalent to `test` job):**
```bash
pytest --ignore=tests/test_api.py
```

**API Integration Tests (equivalent to `merge-queue-only-test` job):**
```bash
OPENAI_API_KEY=your_api_key pytest tests/test_api.py
```

### Local Engine Testing

For testing engines like `ChatVLLM`, additional dependencies may be required that are not installed by the CI pipeline:

```bash
pip install textgrad[vllm]  # For ChatVLLM engine testing
```

The `ChatVLLM` class requires the `vllm` package and will raise an `ImportError` if not available, as defined in the engine implementation.

Sources: [.github/workflows/merge_queue.yml:31](), [.github/workflows/merge_queue.yml:54](), [textgrad/engine/vllm.py:1-6]()

## Engine Testing Considerations

The CI pipeline's API tests specifically use the `experimental:gpt-4o-mini` engine. When testing other engines like VLLM locally, additional dependencies may be required.

```mermaid
graph TD
    subgraph "Engine Testing Strategy"
        Standard["Standard CI Tests"]
        API["API Tests\n(Merge Queue Only)"]
        Local["Local Engine Tests"]
    end

    Standard -->|"Tests basic functionality"| Coverage["Test Coverage"]
    API -->|"Tests with OpenAI API"| Coverage
    Local -->|"Tests with custom engines"| Coverage
    
    Local -->|"Requires"| VLLM["VLLM Dependencies"]
    Local -->|"Requires"| Other["Other Engine Requirements"]
```

Sources: [textgrad/engine/vllm.py:1-7](), [tests/test_api.py:121-122]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)
- [textgrad/__init__.py](textgrad/__init__.py)

</details>



This document covers the organization, distribution setup, and manifest configuration of the TextGrad package. It details how the package is structured for distribution, what files are included, and how the main module initializes its exports and configuration.

For information about development practices and contribution workflows, see [Contributing Guidelines](#7.4). For details about the CI/CD pipeline and automated testing, see [CI/CD Pipeline](#7.2).

## Package Organization

The TextGrad package follows a standard Python package structure with the main `textgrad` module containing all core functionality. The package is organized as a single-level namespace with submodules for different components.

### Package Structure Overview

```mermaid
graph TB
    root["textgrad/"]
    init["__init__.py"]
    variable["variable.py"]
    loss["loss.py"]
    model["model.py"]
    engine["engine/"]
    optimizer["optimizer.py"]
    config["config.py"]
    autograd["autograd.py"]
    
    root --> init
    root --> variable
    root --> loss
    root --> model
    root --> engine
    root --> optimizer
    root --> config
    root --> autograd
    
    init --> exports["Core Exports:<br/>Variable, TextLoss<br/>BlackboxLLM, EngineLM<br/>get_engine, TGD<br/>set_backward_engine"]
```

The package uses `find_packages(include=["textgrad", "textgrad.*"])` in [setup.py:27]() to automatically discover and include all submodules within the textgrad namespace.

**Sources:** [setup.py:27](), [textgrad/__init__.py:29-36]()

## Distribution Configuration

The package distribution is configured through `setup.py` with comprehensive metadata and dependency management.

### Setup Configuration Components

```mermaid
graph TB
    setup["setup()"]
    metadata["Package Metadata"]
    deps["Dependencies"]
    extras["Optional Extras"]
    classifiers["Classifiers"]
    
    setup --> metadata
    setup --> deps  
    setup --> extras
    setup --> classifiers
    
    metadata --> name["name: 'textgrad'"]
    metadata --> version["version: '0.1.8'"]
    metadata --> author["author: 'Zou Group'"]
    metadata --> license["license: 'MIT'"]
    metadata --> url["url: github.com/zou-group/textgrad"]
    
    deps --> requirements["requirements.txt"]
    deps --> python_req["python_requires: '>=3.9'"]
    
    extras --> vllm["vllm: ['vllm']"]
    
    classifiers --> dev_status["Development Status: Pre-Alpha"]
    classifiers --> audience["Intended Audience: Developers"]
    classifiers --> license_class["License: MIT"]
    classifiers --> python_ver["Programming Language: Python 3.9"]
```

The setup configuration includes:

| Component | Value | Description |
|-----------|-------|-------------|
| Package Name | `textgrad` | PyPI package identifier |
| Version | `0.1.8` | Current package version |
| Python Requirement | `>=3.9` | Minimum Python version |
| License | MIT | Open source license |
| Development Status | Pre-Alpha | Current maturity level |

**Sources:** [setup.py:9-34]()

## Package Manifest

The `MANIFEST.in` file controls which files are included in the source distribution beyond the standard Python files.

### File Inclusion Rules

```mermaid
graph TB
    manifest["MANIFEST.in"]
    include["Include Rules"]
    exclude["Exclude Rules"]
    
    manifest --> include
    manifest --> exclude
    
    include --> readme["include README.md"]
    include --> requirements["include requirements.txt"] 
    include --> license["include LICENSE"]
    include --> textgrad_py["recursive-include textgrad *.py"]
    include --> docs["recursive-include docs *.rst *.py *.jpg *.png *.gif"]
    
    exclude --> pycache["recursive-exclude * __pycache__"]
    exclude --> pyc["recursive-exclude * *.py[co]"]
    exclude --> env["recursive-exclude * .env"]
```

The manifest ensures that:
- Documentation files (`README.md`, `LICENSE`) are included
- All Python files in the `textgrad` package are included
- Documentation assets and Sphinx files are included
- Compiled Python files and cache directories are excluded
- Environment files are excluded for security

**Sources:** [MANIFEST.in:1-13]()

## Module Initialization

The main `textgrad/__init__.py` file handles package initialization, logging setup, and core module exports.

### Initialization Flow

```mermaid
graph TB
    init_start["__init__.py Load"]
    logging_setup["Logging Configuration"]
    version_set["Version Definition"]
    imports["Core Imports"]
    singleton["Singleton Creation"]
    
    init_start --> logging_setup
    logging_setup --> version_set
    version_set --> imports
    imports --> singleton
    
    logging_setup --> log_dir["LOG_DIR from env"]
    logging_setup --> json_formatter["CustomJsonFormatter"]
    logging_setup --> file_handler["FileHandler setup"]
    
    version_set --> version_const["__version__ = '0.1.8'"]
    
    imports --> variable_import["from .variable import Variable"]
    imports --> loss_import["from .loss import TextLoss"]
    imports --> model_import["from .model import BlackboxLLM"]
    imports --> engine_import["from .engine import EngineLM, get_engine"]
    imports --> optimizer_import["from .optimizer import TextualGradientDescent, TGD"]
    imports --> config_import["from .config import set_backward_engine, SingletonBackwardEngine"]
    imports --> autograd_import["from .autograd import sum, aggregate"]
    
    singleton --> backward_engine["singleton_backward_engine = SingletonBackwardEngine()"]
```

### Core Exports

The package exports the following core components through its `__init__.py`:

| Export | Source Module | Purpose |
|--------|---------------|---------|
| `Variable` | `variable` | Core text variable class |
| `TextLoss` | `loss` | Primary loss function |
| `BlackboxLLM` | `model` | LLM wrapper interface |
| `EngineLM`, `get_engine` | `engine` | Engine management |
| `TextualGradientDescent`, `TGD` | `optimizer` | Text optimization |
| `set_backward_engine`, `SingletonBackwardEngine` | `config` | Configuration management |
| `sum`, `aggregate` | `autograd` | Autograd operations |

**Sources:** [textgrad/__init__.py:29-37]()

## Logging Configuration

The package includes a sophisticated logging system that can be configured through environment variables.

### Logging Setup

The logging system features:
- **JSON-formatted logs** using `CustomJsonFormatter` [textgrad/__init__.py:11-15]()
- **Environment-based configuration** via `TEXTGRAD_LOG_DIR` and `TEXTGRAD_DISABLE_LOGGING` [textgrad/__init__.py:6-7]()
- **Timestamped log files** in the format `YYYY-MM-DD_HH-MM-SS.jsonl` [textgrad/__init__.py:24]()
- **Automatic log directory creation** [textgrad/__init__.py:23]()

The logging can be disabled by setting `TEXTGRAD_DISABLE_LOGGING` to `"true"`, `"1"`, or `"yes"`.

**Sources:** [textgrad/__init__.py:6-28]()

## Version Management

Version information is maintained in two locations:
- `setup.py` for package distribution [setup.py:11]()
- `textgrad/__init__.py` for runtime access [textgrad/__init__.py:9]()

Both locations currently specify version `0.1.8`. The version can be accessed programmatically via `textgrad.__version__`.

**Sources:** [setup.py:11](), [textgrad/__init__.py:9]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)

</details>



This document outlines the processes and standards for contributing to the TextGrad project. It serves as a guide for developers who want to add features, fix bugs, or improve documentation in the TextGrad framework.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Environment Setup](#development-environment-setup)
- [Project Structure](#project-structure)
- [Contribution Workflow](#contribution-workflow)
- [Testing Guidelines](#testing-guidelines)
- [Code Style and Standards](#code-style-and-standards)
- [Pull Request Process](#pull-request-process)
- [CI/CD Pipeline](#cicd-pipeline)

## Getting Started

TextGrad is an open-source framework for automatic "differentiation" via text, enabling gradient-based optimization of textual content using Large Language Models (LLMs). Before contributing, familiarize yourself with the core concepts and usage patterns in the [Introduction to TextGrad](#1) and [Core Components](#2) documentation.

Sources: [README.md:23-33]()

## Development Environment Setup

### Prerequisites

- Python 3.9 or higher
- Git

### Installation for Development

1. Fork the TextGrad repository on GitHub
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR-USERNAME/textgrad.git
   cd textgrad
   ```
3. Install the package in development mode:
   ```bash
   pip install -e .
   ```
4. Install development dependencies:
   ```bash
   pip install -r requirements.txt
   pip install pytest
   ```

Sources: [setup.py:9-34](), [README.md:173-203]()

## Project Structure

TextGrad follows a modular architecture with clearly defined components. Understanding this structure is essential before making contributions.

### Core Architecture Overview

```mermaid
graph TD
    subgraph "TextGrad Development Areas"
        Core["Core Framework Components"]
        Engines["Engine Implementations"]
        Testing["Testing Framework"]
        Examples["Examples & Notebooks"]
        Documentation["Documentation"]
    end
    
    subgraph "Core Components"
        Variable["Variable Class"]
        TextLoss["TextLoss Class"]
        BlackboxLLM["BlackboxLLM Class"]
        TGD["TextualGradientDescent Class"]
    end
    
    subgraph "Engine System"
        EngineFactory["Engine Factory"]
        EngineImplementations["Engine Implementations"]
    end
    
    Core --> Variable
    Core --> TextLoss
    Core --> BlackboxLLM
    Core --> TGD
    
    Engines --> EngineFactory
    Engines --> EngineImplementations
    
    Testing --> UnitTests["Unit Tests"]
    Testing --> IntegrationTests["Integration Tests"]
    Testing --> APITests["API Tests"]
```

The major components you might contribute to include:

1. **Core Framework**: Enhancing the Variable, TextLoss, BlackboxLLM, or TGD classes
2. **Engine System**: Adding support for new LLM providers or optimizing existing ones
3. **Testing**: Creating tests for existing or new functionality
4. **Examples**: Developing new examples or tutorials
5. **Documentation**: Improving existing documentation or writing new documentation

Sources: [textgrad/__init__.py:26-33](), [README.md:23-33]()

## Contribution Workflow

The following diagram illustrates the standard contribution workflow for TextGrad:

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork
    participant Main as "zou-group/textgrad main"
    participant CI as "CI/CD Pipeline"
    
    Contributor->>Main: 1. Fork Repository
    Main-->>Fork: Create Fork
    Contributor->>Fork: 2. Clone Fork Locally
    Contributor->>Fork: 3. Create Feature Branch
    Note over Contributor, Fork: Implement changes, run tests locally
    Contributor->>Fork: 4. Commit Changes
    Contributor->>Fork: 5. Push to Fork
    Contributor->>Main: 6. Create Pull Request
    Main->>CI: 7. Triggers CI Tests
    CI-->>Main: 8. Reports Test Results
    Note over Main, CI: If tests pass, PR can be reviewed
    Main->>Contributor: 9. Request Changes (if needed)
    Contributor->>Fork: 10. Make Requested Changes
    Fork->>Main: 11. Update Pull Request
    Main->>Main: 12. Merge Pull Request
```

### Step-by-Step Guide:

1. **Fork & Clone**: Fork the repository and clone it locally
2. **Create Branch**: Create a branch for your feature or fix
3. **Implement Changes**: Make your changes, following code style guidelines
4. **Test**: Run tests locally to verify your changes
5. **Commit & Push**: Commit your changes with descriptive messages and push to your fork
6. **Pull Request**: Open a pull request against the main repository
7. **Review Process**: Address any feedback from maintainers
8. **Merge**: Once approved, your PR will be merged

Sources: [.github/workflows/merge_queue.yml:1-54](), [README.md:362-451]()

## Testing Guidelines

Testing is crucial for maintaining the quality and reliability of TextGrad. All contributions should include appropriate tests.

### Testing Framework

TextGrad uses pytest for testing. Tests are organized in the `tests/` directory.

```mermaid
graph TD
    subgraph "Testing Framework"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        APITests["API Tests (test_api.py)"]
    end
    
    subgraph "Test Types"
        ModelTests["Model Functionality Tests"]
        EngineTests["Engine Integration Tests"]
        GradientTests["Gradient Computation Tests"]
        OptimizationTests["Optimization Process Tests"]
    end
    
    UnitTests --> ModelTests
    UnitTests --> GradientTests
    IntegrationTests --> EngineTests
    IntegrationTests --> OptimizationTests
    APITests --> E2E["End-to-End Workflows"]
```

### Writing Tests

1. **Unit Tests**: For individual components
2. **Integration Tests**: For interactions between components
3. **API Tests**: For end-to-end functionality

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_specific_file.py

# Run API tests (requires API keys)
pytest tests/test_api.py
```

Note: API tests require valid API keys for the relevant LLM providers.

Sources: [.github/workflows/merge_queue.yml:13-54](), [tests/test_api.py:115-205]()

## Code Style and Standards

TextGrad follows standard Python conventions for code style. We recommend:

1. **PEP 8**: Follow Python's PEP 8 style guide
2. **Type Hints**: Use type hints where appropriate
3. **Docstrings**: Include docstrings for all public classes and methods
4. **Comments**: Add comments for complex logic or non-obvious implementation details

### Example of well-formatted code:

```python
def loss_fn(problem: tg.Variable, code: tg.Variable) -> tg.Variable:
    """
    Creates a loss based on code evaluation.
    
    Args:
        problem: The problem description
        code: The code to evaluate
        
    Returns:
        A Variable containing the evaluation feedback
    """
    inputs = {"problem": problem, "code": code}
    
    return formatted_llm_call(
        inputs=inputs,
        response_role_description=f"evaluation of the {code.get_role_description()}"
    )
```

Sources: [tests/test_api.py:148-152](), [evaluation/prompt_optimization.py:32-43]()

## Pull Request Process

All contributions to TextGrad are made through pull requests.

1. **PR Title**: Use a clear, descriptive title
2. **Description**: Include a detailed description of changes
3. **Related Issues**: Reference any related issues
4. **Testing**: Describe how you tested your changes

### PR Review Process

Pull requests go through automated testing in our CI pipeline and are reviewed by maintainers. Changes may be requested before merging.

```mermaid
graph TD
    PR["Pull Request Created"] --> CITests["CI Tests Run"]
    CITests --> |"Pass"| Review["Maintainer Review"]
    CITests --> |"Fail"| FixIssues["Fix Issues"]
    FixIssues --> PR
    Review --> |"Changes Requested"| MakeChanges["Make Changes"]
    MakeChanges --> PR
    Review --> |"Approved"| MergeQueue["Merge Queue"]
    MergeQueue --> Merged["Changes Merged"]
```

Sources: [.github/workflows/merge_queue.yml:1-54]()

## CI/CD Pipeline

TextGrad uses GitHub Actions for continuous integration and testing.

### Pipeline Stages

1. **Standard Tests**: Run on all PRs and pushes to main
2. **Merge Queue Tests**: Additional tests run before merging to main

### Test Environment

The CI environment uses Ubuntu with Python and installs all dependencies before running tests.

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request or Push"] --> StandardTests["Standard Tests"]
        MergeGroup["Merge Queue"] --> MergeQueueTests["Merge Queue Tests"]
    end
    
    subgraph "Standard Tests"
        Checkout1["Checkout Code"] --> Setup1["Setup Python"]
        Setup1 --> InstallDeps1["Install Dependencies"]
        InstallDeps1 --> RunTests1["Run Tests (excl. API tests)"]
    end
    
    subgraph "Merge Queue Tests"
        Checkout2["Checkout Code"] --> Setup2["Setup Python"]
        Setup2 --> InstallDeps2["Install Dependencies"]
        InstallDeps2 --> RunAPITests["Run API Tests"]
    end
```

Note: API tests in the merge queue require API keys stored as GitHub Actions secrets.

Sources: [.github/workflows/merge_queue.yml:1-54]()

## Additional Resources

- For information about extending TextGrad with new engines, see [Engine System](#3)
- For guidance on testing specific components, see [Testing Framework](#7.1)
- For details about the continuous integration setup, see [CI/CD Pipeline](#7.2)

We welcome your contributions to TextGrad and look forward to your involvement in the project!