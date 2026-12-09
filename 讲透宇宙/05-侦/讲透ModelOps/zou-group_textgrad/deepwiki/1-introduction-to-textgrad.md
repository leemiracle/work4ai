<!-- source: DeepWiki mcp.deepwiki.com · repo zou-group/textgrad · page 1 Introduction to TextGrad · fetched 2026-11-28 -->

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

