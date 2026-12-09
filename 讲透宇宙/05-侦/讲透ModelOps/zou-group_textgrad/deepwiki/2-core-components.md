<!-- source: DeepWiki mcp.deepwiki.com · repo zou-group/textgrad · page 2 Core Components · fetched 2026-11-28 -->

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

