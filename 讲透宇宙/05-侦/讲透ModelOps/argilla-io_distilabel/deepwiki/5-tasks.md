<!-- source: DeepWiki mcp.deepwiki.com · repo argilla-io/distilabel · page 5 Tasks · fetched 2026-11-28 -->

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [src/distilabel/steps/tasks/base.py](src/distilabel/steps/tasks/base.py)
- [src/distilabel/steps/tasks/text_generation.py](src/distilabel/steps/tasks/text_generation.py)
- [src/distilabel/utils/chat.py](src/distilabel/utils/chat.py)
- [tests/integration/test_branching_missaligmnent.py](tests/integration/test_branching_missaligmnent.py)
- [tests/integration/test_offline_batch_generation.py](tests/integration/test_offline_batch_generation.py)
- [tests/unit/steps/columns/test_group.py](tests/unit/steps/columns/test_group.py)
- [tests/unit/steps/columns/test_utils.py](tests/unit/steps/columns/test_utils.py)
- [tests/unit/steps/tasks/evol_instruct/test_base.py](tests/unit/steps/tasks/evol_instruct/test_base.py)
- [tests/unit/steps/tasks/evol_instruct/test_generator.py](tests/unit/steps/tasks/evol_instruct/test_generator.py)
- [tests/unit/steps/tasks/evol_quality/test_base.py](tests/unit/steps/tasks/evol_quality/test_base.py)
- [tests/unit/steps/tasks/test_base.py](tests/unit/steps/tasks/test_base.py)
- [tests/unit/steps/tasks/test_improving_text_embeddings.py](tests/unit/steps/tasks/test_improving_text_embeddings.py)
- [tests/unit/steps/tasks/test_instruction_backtranslation.py](tests/unit/steps/tasks/test_instruction_backtranslation.py)
- [tests/unit/steps/tasks/test_structured_generation.py](tests/unit/steps/tasks/test_structured_generation.py)
- [tests/unit/steps/tasks/test_text_generation.py](tests/unit/steps/tasks/test_text_generation.py)
- [tests/unit/steps/tasks/test_ultrafeedback.py](tests/unit/steps/tasks/test_ultrafeedback.py)
- [tests/unit/test_imports.py](tests/unit/test_imports.py)
- [tests/unit/utils/test_chat.py](tests/unit/utils/test_chat.py)

</details>



Tasks are LLM-powered operations that form the core computational units in distilabel pipelines. They handle the orchestration of Large Language Model (LLM) interactions, including input formatting, output parsing, and metadata management. Tasks extend the Step abstraction to provide specialized functionality for AI-driven data processing and generation.

For information about the broader step ecosystem, see [Steps](#4). For details about LLM integration patterns, see [LLM Integration](#6).

## Task Architecture Overview

Tasks implement a three-phase processing model: input formatting, LLM generation, and output formatting. This architecture enables consistent handling of LLM interactions across different use cases while maintaining flexibility for specialized implementations.

```mermaid
graph TB
    subgraph "Task Execution Flow"
        Input["Input Data"] --> FormatInput["format_input()"]
        FormatInput --> LLMCall["LLM.generate()"]
        LLMCall --> FormatOutput["format_output()"]
        FormatOutput --> Output["Output Data"]
        
        subgraph "Metadata Management"
            RawInput["Raw Input Storage"]
            RawOutput["Raw Output Storage"]
            Statistics["Token Statistics"]
        end
        
        FormatInput --> RawInput
        LLMCall --> RawOutput
        LLMCall --> Statistics
    end
```

Sources: [src/distilabel/steps/tasks/base.py:147-159](), [src/distilabel/steps/tasks/base.py:437-473]()

## Core Task Classes

The task system is built around a hierarchy of abstract and concrete classes that provide different execution patterns and capabilities.

```mermaid
classDiagram
    class _Task {
        <<abstract>>
        +LLM llm
        +bool group_generations
        +bool add_raw_output
        +bool add_raw_input
        +int num_generations
        +format_output()* 
        +_format_outputs()
        +load()
        +unload()
    }
    
    class Task {
        +format_input()*
        +process()
    }
    
    class GeneratorTask {
        +format_input()*
        +process()
    }
    
    class GlobalTask {
        +format_input()*
        +process()
    }
    
    class ImageTask {
        +ImageGenerationModel image_generation_model
        +format_input()*
        +process()
    }
    
    _Task <|-- Task
    _Task <|-- GeneratorTask  
    _Task <|-- GlobalTask
    _Task <|-- ImageTask
    
    Step <|-- Task
    GeneratorStep <|-- GeneratorTask
    GlobalStep <|-- GlobalTask
```

Sources: [src/distilabel/steps/tasks/base.py:46-158](), [src/distilabel/steps/tasks/base.py:408-474](), [src/distilabel/steps/tasks/base.py:476-487](), [src/distilabel/steps/tasks/base.py:490-496](), [src/distilabel/steps/tasks/base.py:499-593]()

### Base Task Functionality

The `_Task` class provides core functionality shared across all task types:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| LLM Management | Loads, configures, and unloads LLM instances | `load()`, `unload()` methods |
| Output Formatting | Converts raw LLM outputs to structured data | `format_output()` abstract method |
| Metadata Handling | Manages raw inputs/outputs and statistics | `_create_metadata()` method |
| Generation Control | Configures number of generations per input | `num_generations` parameter |
| Error Handling | Gracefully handles LLM failures | `_output_on_failure()` method |

Sources: [src/distilabel/steps/tasks/base.py:61-96](), [src/distilabel/steps/tasks/base.py:113-124](), [src/distilabel/steps/tasks/base.py:225-262]()

## Task Types and Execution Patterns

Different task classes provide specialized execution patterns for various use cases:

### Standard Tasks (`Task`)
Regular processing tasks that transform input batches through LLM interactions:

```python
# Example: Text generation task
def format_input(self, input: Dict[str, Any]) -> ChatType:
    return [{"role": "user", "content": input["instruction"]}]

def format_output(self, output: str, input: Dict[str, Any]) -> Dict[str, Any]:
    return {"response": output}
```

### Generator Tasks (`GeneratorTask`)
Tasks that generate data without requiring input data:

```mermaid
graph LR
    GeneratorTask --> Batch1["Batch 1"]
    GeneratorTask --> Batch2["Batch 2"] 
    GeneratorTask --> BatchN["Batch N"]
    
    Batch1 --> LLM1["LLM Generate"]
    Batch2 --> LLM2["LLM Generate"]
    BatchN --> LLMN["LLM Generate"]
```

### Global Tasks (`GlobalTask`)
Tasks that require access to the entire dataset for processing:

```mermaid
graph TB
    AllInputs["All Input Data"] --> GlobalTask
    GlobalTask --> LLM["LLM Processing"]
    LLM --> AllOutputs["All Output Data"]
```

Sources: [src/distilabel/steps/tasks/base.py:408-474](), [src/distilabel/steps/tasks/base.py:476-487](), [src/distilabel/steps/tasks/base.py:490-496]()

## LLM Integration and Configuration

Tasks integrate tightly with the LLM abstraction layer to provide consistent interfaces across different LLM providers and configurations.

### Structured Output Support

Tasks can automatically configure structured output generation based on LLM capabilities:

```mermaid
graph TB
    Task --> HasStructuredOutput{"has structured output?"}
    HasStructuredOutput -->|Yes| SetStructuredOutput["set LLM structured_output"]
    HasStructuredOutput -->|No| DirectGeneration["direct generation"]
    
    SetStructuredOutput --> LLMType{"LLM Type?"}
    LLMType -->|AsyncLLM| InstructorFormat["Instructor format"]
    LLMType -->|InferenceEndpointsLLM| OutlinesFormat["Outlines format"]
    LLMType -->|Other| DefaultFormat["Default format"]
    
    InstructorFormat --> Generate["LLM.generate()"]
    OutlinesFormat --> Generate
    DefaultFormat --> Generate
    DirectGeneration --> Generate
```

Sources: [src/distilabel/steps/tasks/base.py:273-318]()

### Offline Batch Generation

Tasks support offline batch generation for compatible LLMs, automatically switching to global execution mode:

| Property | Standard Mode | Offline Batch Mode |
|----------|---------------|-------------------|
| Execution Pattern | Per-batch processing | Global processing |
| `is_global` | `False` | `True` |
| Input Handling | Streaming batches | All inputs at once |
| Compatibility | All LLMs | Selected LLMs only |

Sources: [src/distilabel/steps/tasks/base.py:98-111](), [src/distilabel/steps/tasks/base.py:86-94]()

## Input/Output Processing Pipeline

Tasks implement a standardized pipeline for processing data through LLM interactions:

```mermaid
sequenceDiagram
    participant Input as "Input Data"
    participant Task as "Task"
    participant LLM as "LLM"
    participant Output as "Output Data"
    
    Input->>Task: Raw input batch
    Task->>Task: format_input()
    Task->>LLM: Formatted prompts
    LLM->>Task: Generated responses
    Task->>Task: format_output()
    Task->>Task: _create_metadata()
    Task->>Output: Structured output
    
    Note over Task,LLM: num_generations controls<br/>response quantity
    Note over Task,Output: Raw inputs/outputs<br/>stored in metadata
```

### Metadata Management

Tasks automatically enrich outputs with comprehensive metadata:

```python
{
    "distilabel_metadata": {
        f"raw_input_{task_name}": formatted_input,
        f"raw_output_{task_name}": raw_llm_output,
        f"statistics_{task_name}": {
            "input_tokens": token_counts,
            "output_tokens": token_counts
        }
    }
}
```

Sources: [src/distilabel/steps/tasks/base.py:225-262](), [src/distilabel/steps/tasks/base.py:160-205]()

## Specific Task Categories

The distilabel framework includes several categories of specialized tasks for different AI workflows:

### Conversation Generation Tasks

**Magpie Tasks** generate conversations using the autoregressive capabilities of instruct-tuned LLMs:

```mermaid
graph TB
    subgraph "Magpie Execution"
        EmptyPrompt["Empty/System Prompt"] --> PreQuery["Pre-query Template"]
        PreQuery --> UserGen["Generate User Message"]
        UserGen --> AssistantGen["Generate Assistant Response"]
        AssistantGen --> TurnCheck{"More turns?"}
        TurnCheck -->|Yes| UserGen
        TurnCheck -->|No| Conversation["Complete Conversation"]
    end
```

Sources: [src/distilabel/steps/tasks/magpie/base.py:365-604](), [src/distilabel/steps/tasks/magpie/generator.py:30-320]()

### Instruction Evolution Tasks

**EvolInstruct** and **EvolQuality** tasks evolve existing instructions and responses to increase complexity:

```mermaid
graph LR
    OriginalInstruction --> MutationTemplate["Mutation Template"]
    MutationTemplate --> LLM["LLM Generation"]
    LLM --> EvolvedInstruction
    
    subgraph "Mutation Types"
        Constraints["Add Constraints"]
        Deepening["Increase Depth"]
        Concretizing["Add Specificity"] 
        Reasoning["Multi-step Reasoning"]
    end
```

Sources: [tests/unit/steps/tasks/evol_instruct/test_base.py:60-106](), [tests/unit/steps/tasks/evol_quality/test_base.py:50-71]()

### Evaluation Tasks

**UltraFeedback** tasks provide structured evaluation of generated content:

| Aspect | Output Fields | Description |
|--------|---------------|-------------|
| Simple (instruction-following) | `ratings`, `rationales` | Basic rating and reasoning |
| Complex (truthfulness, helpfulness) | `types`, `rationales`, `ratings`, `rationales-for-ratings` | Multi-dimensional evaluation |

Sources: [tests/unit/steps/tasks/test_ultrafeedback.py:52-110]()

### Embedding and Retrieval Tasks

Tasks for generating training data for embedding models:

- `GenerateTextRetrievalData` - Creates query/document pairs
- `GenerateTextClassificationData` - Generates classification examples  
- `BitextRetrievalGenerator` - Cross-lingual retrieval pairs
- `MonolingualTripletGenerator` - Monolingual similarity triplets

Sources: [tests/unit/steps/tasks/test_improving_text_embeddings.py:58-522]()

### Structured Generation Tasks

**StructuredGeneration** tasks enable controlled output generation with schemas:

```python
# Input with structured output specification
{
    "instruction": "Generate a person's profile",
    "structured_output": {
        "format": "json",
        "schema": {
            "type": "object", 
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"}
            }
        }
    }
}
```

Sources: [tests/unit/steps/tasks/test_structured_generation.py:53-138]()

---

