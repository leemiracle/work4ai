<!-- source: DeepWiki mcp.deepwiki.com · repo zou-group/textgrad · page 6 Advanced Features · fetched 2026-11-28 -->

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

