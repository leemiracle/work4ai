# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/moa.jpg](assets/moa.jpg)
- [moa.py](moa.py)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to the Mixture-of-Agents (MoA) architecture, a novel approach that leverages the collective strengths of multiple Large Language Models (LLMs) to enhance performance beyond what individual models can achieve. This page explains the fundamental concepts, high-level architecture, key components, and workflow of the MoA system. For detailed implementation specifics, please refer to the dedicated pages for [Core Architecture](#2), [Basic Implementation](#2.1), and [Advanced Implementation](#2.2).

Sources: [README.md:23-25]()

## What is MoA?

Mixture-of-Agents is a layered architecture that orchestrates multiple LLMs to work together to produce high-quality responses. By combining the outputs from different models and using additional models to synthesize these outputs, MoA achieves state-of-the-art performance, significantly outperforming individual models including proprietary ones like GPT-4 Omni on benchmarks such as AlpacaEval 2.0.

The key innovation of MoA is its ability to leverage the diverse strengths of different models while mitigating their individual weaknesses through a structured aggregation process.

Sources: [README.md:23-25](), [README.md:128-130]()

## Architectural Overview

MoA employs a layered architecture where each layer serves a specific purpose in the overall workflow:

```mermaid
flowchart TD
    subgraph "MoA Architecture"
        UserInput["User Input"] --> ReferenceLayer["Layer 1: Reference Models"]
        
        subgraph "ReferenceLayer"
            Model1["Reference Model 1"]
            Model2["Reference Model 2"]
            Model3["Reference Model 3"]
            Model4["Reference Model 4"]
        end
        
        UserInput --> Model1
        UserInput --> Model2
        UserInput --> Model3
        UserInput --> Model4
        
        Model1 --> Responses["Model Responses"]
        Model2 --> Responses
        Model3 --> Responses
        Model4 --> Responses
        
        Responses --> AggregatorLayer["Layer 2: Aggregator Model"]
        UserInput --> AggregatorLayer
        
        AggregatorLayer --> FinalResponse["Final Response"]
        
        %% Optional additional layers
        FinalResponse -.-> RefinerLayer["Layer 3+: Additional Refinement (Advanced MoA)"]
        RefinerLayer -.-> EnhancedResponse["Enhanced Response"]
    end
```

The basic MoA implementation consists of:
1. **Layer 1 (Reference Models)**: Multiple LLMs process the user query independently
2. **Layer 2 (Aggregator Model)**: A model that synthesizes the outputs from reference models into a unified response

The advanced implementation extends this with:
3. **Layer 3+ (Refinement)**: Additional layers that further enhance the response through iterative refinement

Sources: [README.md:34-35](), [README.md:45](), [moa.py:10-16]()

## Code Structure and Components

The MoA repository contains several key components that implement the architecture:

```mermaid
graph TD
    subgraph "Core Components"
        moa["moa.py: Basic 2-layer MoA Implementation"]
        advanced["advanced-moa.py: Multi-layer MoA Implementation"]
        utils["utils.py: Utility Functions"]
    end
    
    subgraph "User Interface"
        bot["bot.py: Interactive CLI Demo"]
    end
    
    subgraph "Evaluation Framework"
        eval_alpaca["run_eval_alpaca_eval.sh: AlpacaEval Benchmark"]
        eval_mt["run_eval_mt_bench.sh: MT-Bench Benchmark"]
        eval_flask["run_eval_flask.sh: FLASK Benchmark"]
    end
    
    moa --> utils
    advanced --> utils
    bot --> moa
    bot --> advanced
    
    moa --> eval_alpaca
    moa --> eval_mt
    moa --> eval_flask
    
    advanced --> eval_alpaca
    advanced --> eval_mt
    advanced --> eval_flask
```

Key files and their roles:
- **moa.py**: Minimal implementation of the 2-layer MoA architecture (~50 lines of code)
- **advanced-moa.py**: Extended implementation with 3+ layers for enhanced refinement
- **bot.py**: Interactive CLI demo for testing MoA with multi-turn conversations
- **Evaluation scripts**: Tools for benchmarking MoA performance on standard datasets

Sources: [README.md:27-33](), [README.md:37-43](), [README.md:47-75]()

## Data Flow in MoA

The following sequence diagram illustrates how data flows through the MoA system:

```mermaid
sequenceDiagram
    participant User
    participant RefModels as "Reference Models"
    participant Aggregator as "Aggregator Model"
    
    User->>RefModels: Send prompt
    activate RefModels
    Note right of RefModels: Multiple models process<br>the same prompt in parallel
    
    par Process in parallel
        RefModels->>RefModels: Model 1 generates response
        RefModels->>RefModels: Model 2 generates response
        RefModels->>RefModels: Model 3 generates response
        RefModels->>RefModels: Model 4 generates response
    end
    
    RefModels->>Aggregator: Send all model responses
    deactivate RefModels
    
    User->>Aggregator: Send original prompt
    activate Aggregator
    Note right of Aggregator: Synthesize reference outputs<br>into a coherent response
    
    Aggregator->>User: Return final response
    deactivate Aggregator
```

This process occurs in the basic implementation, while the advanced implementation adds further iterations through additional aggregator/refiner layers.

Sources: [moa.py:21-49]()

## Code-to-Concept Mapping

The following diagram maps the conceptual components of MoA to the actual code implementation:

```mermaid
graph TD
    subgraph "Conceptual Architecture"
        L1["Layer 1: Reference Models"]
        L2["Layer 2: Aggregator"]
        L3["Layer 3+: Refiners (Advanced)"]
    end
    
    subgraph "Code Implementation"
        RM["reference_models List<br>in moa.py"]
        AM["aggregator_model Variable<br>in moa.py"]
        ASP["aggreagator_system_prompt<br>in moa.py"]
        run_llm["run_llm() Function<br>in moa.py"]
        main["main() Function<br>in moa.py"]
    end
    
    L1 --> RM
    L1 --> run_llm
    L2 --> AM
    L2 --> ASP
    L2 --> main
    
    RM -.-> run_llm
    run_llm -.-> main
    AM -.-> main
    ASP -.-> main
```

The reference models are defined in `reference_models` list [moa.py:10-15](), while the aggregator model is specified in `aggregator_model` [moa.py:16](). The system prompt for the aggregator (`aggreagator_system_prompt`) [moa.py:17-19]() provides instructions for synthesizing the reference outputs.

The actual execution flow is handled by the `run_llm()` function [moa.py:21-35]() for reference models and the `main()` function [moa.py:37-48]() for coordinating the entire process.

Sources: [moa.py:10-48]()

## Performance Highlights

MoA has demonstrated impressive results on multiple benchmarks:

| Benchmark | MoA Performance | Comparison |
|-----------|----------------|------------|
| AlpacaEval 2.0 | 65.1% | 7.6% better than GPT-4 Omni (57.5%) |
| MT-Bench | Top performance | Among the best performing systems |
| FLASK | Superior in multiple dimensions | Outperforms Qwen1.5-110B-Chat in 8 dimensions |

MoA achieves these results using only open-source models, making it a powerful and accessible alternative to proprietary systems.

Sources: [README.md:128-137]()

## Relation to Other Wiki Pages

This Overview provides the foundation for understanding the MoA system. For more detailed information about specific aspects, refer to:

- [Core Architecture](#2): Detailed explanation of the architectural design
- [Basic Implementation](#2.1): Deep dive into the 2-layer implementation in `moa.py`
- [Advanced Implementation](#2.2): Explanation of the multi-layer implementation in `advanced-moa.py`
- [Interactive Demo](#3): Documentation for the CLI demo in `bot.py`
- [Evaluation Framework](#4): Overview of benchmarking tools and results

Sources: [README.md:11-18]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [moa.py](moa.py)

</details>



This document details the architectural design of the Mixture-of-Agents (MoA) system, focusing on its layered approach, reference models, and aggregator model. It explains the fundamental structure that enables multiple Large Language Models (LLMs) to work together to produce enhanced outputs. For specific implementation details, see [Basic Implementation (moa.py)](#2.1), [Advanced Implementation (advanced-moa.py)](#2.2), and [Utility Functions](#2.3).

## Architectural Overview

MoA employs a layered architecture where different LLMs collaborate to generate high-quality responses. The system consists of multiple "layers," with each layer serving a specific purpose in the response generation pipeline.

```mermaid
graph TD
    subgraph "MoA Core Architecture"
        direction TB
        Input["User Input Query"] --> Layer1
        
        subgraph "Layer1"
            direction LR
            RefModel1["Reference Model 1"]
            RefModel2["Reference Model 2"]
            RefModelN["Reference Model N"]
        end
        
        Input --> RefModel1
        Input --> RefModel2
        Input --> RefModelN
        
        RefModel1 --> Responses["Reference Responses"]
        RefModel2 --> Responses
        RefModelN --> Responses
        
        Responses --> Layer2["Aggregator Layer"]
        Input --> Layer2
        
        Layer2 --> Output["Final Response"]
    end
```

In this architecture:
1. **Input Layer**: Receives the user query
2. **Reference Layer (Layer 1)**: Multiple LLMs process the same input in parallel
3. **Aggregation Layer (Layer 2)**: Combines and synthesizes the outputs from the reference models

Sources: [moa.py:10-16](), [README.md:25-26]()

## Key Components

### Reference Models

Reference models are the foundation of the MoA architecture. These are diverse LLMs that process the user input independently and generate their own responses.

Key characteristics:
- Multiple models run in parallel
- Models can have different architectures, sizes, and specializations
- Each model provides a unique perspective on the input query
- Models are typically high-quality, open-source LLMs

The default implementation uses the following reference models:

```
- meta-llama/Llama-3.3-70B-Instruct-Turbo
- Qwen/Qwen2.5-72B-Instruct-Turbo
- Qwen/Qwen2.5-Coder-32B-Instruct
- microsoft/WizardLM-2-8x22B
```

Sources: [moa.py:10-15]()

### Aggregator Model

The aggregator model is responsible for synthesizing the outputs from the reference models into a single, coherent response. This model:

- Receives all reference model outputs as context
- Also receives the original user query
- Critically evaluates the information provided by reference models
- Produces a refined, comprehensive response

The aggregator uses a system prompt that instructs it to:
1. Synthesize multiple responses into a single high-quality response
2. Critically evaluate information from reference models
3. Not simply replicate given answers
4. Produce a well-structured, coherent response

```
Default Aggregator Model: Qwen/Qwen2.5-72B-Instruct-Turbo
```

Sources: [moa.py:16-19]()

## Layered Architecture

```mermaid
graph TD
    subgraph "MoA Layered Architecture"
        direction TB
        Input["User Input"] --> Layer1["Layer 1: Reference Models"]
        
        Layer1 --> Responses1["Reference Responses"]
        Input --> Agg1["Layer 2: Aggregator"]
        Responses1 --> Agg1
        
        Agg1 --> Output1["Intermediate Output"]
        
        subgraph "Optional Additional Layers"
            Output1 --> Layer3["Layer 3: Additional Reference Models"]
            Layer3 --> Responses2["Additional Responses"]
            Output1 --> Agg2["Layer 4: Final Aggregator"]
            Responses2 --> Agg2
            Agg2 --> FinalOutput["Final Output"]
        end
    end
```

### Basic Two-Layer Architecture

The simplest MoA implementation uses a two-layer architecture:

1. **Layer 1 (Reference Layer)**: Multiple LLMs process the user input in parallel
2. **Layer 2 (Aggregation Layer)**: A single LLM synthesizes the reference outputs

This architecture is implemented in `moa.py` and provides significant improvements over single-model approaches.

Sources: [moa.py:21-48](), [README.md:27-35]()

### Multi-Layer Architecture

The advanced implementation extends the basic architecture with additional layers:

1. **Layer 1**: Initial reference models
2. **Layer 2**: First aggregator
3. **Layer 3**: Additional reference models (processing the output from Layer 2)
4. **Layer 4**: Final aggregator

This multi-layer approach allows for further refinement of the response, potentially leading to higher quality outputs.

Sources: [README.md:37-45]()

## Data Flow

The data flows through the MoA system in a structured way:

```mermaid
sequenceDiagram
    participant User
    participant RefModels as "Reference Models"
    participant Aggregator as "Aggregator Model"
    
    User->>RefModels: Send user query
    activate RefModels
    Note right of RefModels: Multiple models process<br>the query in parallel
    RefModels-->>Aggregator: Send reference responses
    deactivate RefModels
    
    User->>Aggregator: Send original query
    activate Aggregator
    Note right of Aggregator: Synthesize reference outputs<br>with original query context
    Aggregator-->>User: Return final response
    deactivate Aggregator
```

The key steps in the data flow are:

1. **Input Processing**: The user query is sent to multiple reference models simultaneously
2. **Parallel Execution**: Each reference model generates its response independently
3. **Response Collection**: All reference model outputs are collected
4. **Aggregation**: The aggregator model receives:
   - The original user query
   - All reference model outputs (formatted as numbered responses)
5. **Final Response**: The aggregator produces the final response

Sources: [moa.py:21-48]()

## Implementation Details

### Asynchronous Processing

The MoA architecture leverages asynchronous processing to run reference models in parallel, improving efficiency:

```mermaid
graph TD
    subgraph "Asynchronous Execution"
        direction TB
        main["main() Function"] --> asyncGather["asyncio.gather()"]
        asyncGather --> runLLM1["run_llm(model1)"]
        asyncGather --> runLLM2["run_llm(model2)"]
        asyncGather --> runLLMn["run_llm(modelN)"]
        
        runLLM1 --> results["Collection of Results"]
        runLLM2 --> results
        runLLMn --> results
        
        results --> aggregator["Aggregator Model"]
        aggregator --> finalResponse["Final Response"]
    end
```

The system uses Python's `asyncio` library to execute multiple LLM calls concurrently, which:
- Reduces overall response time
- Efficiently utilizes resources
- Allows for easy scaling to more reference models

Sources: [moa.py:21-39]()

### API Integration

MoA interfaces with external LLM providers through APIs:

- Uses the Together AI API for both reference and aggregator models
- Implements retry logic with exponential backoff for handling rate limits
- Supports streaming responses for a better user experience

The system is designed to be API-provider agnostic and can be extended to support other providers like OpenAI.

Sources: [moa.py:6-9](), [moa.py:21-35]()

## System Prompt Engineering

A critical aspect of the MoA architecture is the system prompt provided to the aggregator model:

```
You have been provided with a set of responses from various open-source models to the latest user query. Your task is to synthesize these responses into a single, high-quality response. It is crucial to critically evaluate the information provided in these responses, recognizing that some of it may be biased or incorrect. Your response should not simply replicate the given answers but should offer a refined, accurate, and comprehensive reply to the instruction. Ensure your response is well-structured, coherent, and adheres to the highest standards of accuracy and reliability.

Responses from models:
```

This prompt:
- Informs the aggregator about its role
- Emphasizes critical evaluation of information
- Encourages synthesis rather than repetition
- Sets expectations for response quality

Sources: [moa.py:17-19]()

## Memory and Context Management

The MoA architecture provides context to the aggregator model in a structured format:

1. System prompt describing the task
2. Numbered list of reference model responses
3. Original user query

This structure ensures the aggregator has all necessary information to produce a high-quality response while maintaining clarity about the source of each input.

```
System: [Aggregator System Prompt]
1. [Response from Reference Model 1]
2. [Response from Reference Model 2]
...
N. [Response from Reference Model N]

User: [Original User Query]
```

Sources: [moa.py:40-44]()

## Summary

The MoA Core Architecture provides a flexible framework for combining the strengths of multiple LLMs. By using a layered approach with reference models and an aggregator, the system produces higher quality responses than any single model could achieve alone. The architecture can be extended with additional layers for further refinement and can be implemented with various LLM providers.

Sources: [README.md:25-26](), [moa.py:1-50]()

---

# Page: Basic Implementation (moa.py)

# Basic Implementation (moa.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moa.py](moa.py)

</details>



## Purpose and Scope

This document details the core implementation of the Mixture-of-Agents (MoA) architecture in its most basic form, as defined in `moa.py`. This implementation represents a streamlined, 2-layer approach where multiple reference models process a prompt in parallel, and an aggregator model synthesizes their outputs into a final response. The page covers the code structure, architecture, data flow, and API interactions of this basic implementation.

For the extended multi-layer implementation, see [Advanced Implementation (advanced-moa.py)](#2.2).

Sources: [moa.py:1-50]()

## Code Overview

The basic MoA implementation is remarkably concise, containing the complete functionality in approximately 50 lines of code. It demonstrates the fundamental concept of combining multiple models' outputs to generate a higher-quality response.

```mermaid
graph TD
    subgraph "moa.py Components"
        imports["Imports & Setup"]
        ref_models["Reference Models Definition"]
        agg_model["Aggregator Model Definition"]
        run_llm["run_llm() Function"]
        main["main() Function"]
        execution["Execution (asyncio.run)"]
    end

    imports --> ref_models
    imports --> agg_model
    ref_models --> run_llm
    agg_model --> main
    run_llm --> main
    main --> execution

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [moa.py:1-50]()

## Two-Layer Architecture

The MoA implementation follows a two-layer architecture:

1. **Reference Layer**: Multiple LLMs process the same user prompt independently
2. **Aggregation Layer**: A single model synthesizes the reference outputs into a coherent final response

```mermaid
graph TD
    prompt["User Prompt"] --> ref1["meta-llama/Llama-3.3-70B-Instruct-Turbo"]
    prompt --> ref2["Qwen/Qwen2.5-72B-Instruct-Turbo"]
    prompt --> ref3["Qwen/Qwen2.5-Coder-32B-Instruct"]
    prompt --> ref4["microsoft/WizardLM-2-8x22B"]
    
    ref1 --> responses["Collected Responses"]
    ref2 --> responses
    ref3 --> responses
    ref4 --> responses
    
    responses --> aggregator["Qwen/Qwen2.5-72B-Instruct-Turbo"]
    prompt --> aggregator
    
    aggregator --> final["Final Response"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [moa.py:9-19]()

## Key Components

### Reference Models

The implementation defines an array of reference models that represent the first layer of the MoA architecture. These models receive the same user prompt and generate independent responses.

```
reference_models = [
    "meta-llama/Llama-3.3-70B-Instruct-Turbo",
    "Qwen/Qwen2.5-72B-Instruct-Turbo",
    "Qwen/Qwen2.5-Coder-32B-Instruct",
    "microsoft/WizardLM-2-8x22B"
]
```

Sources: [moa.py:10-15]()

### Aggregator Model and System Prompt

The aggregator model receives all reference model outputs along with a system prompt that guides its synthesis task:

```
aggregator_model = "Qwen/Qwen2.5-72B-Instruct-Turbo"
aggreagator_system_prompt = """You have been provided with a set of responses from various open-source models to the latest user query. Your task is to synthesize these responses into a single, high-quality response. It is crucial to critically evaluate the information provided in these responses, recognizing that some of it may be biased or incorrect. Your response should not simply replicate the given answers but should offer a refined, accurate, and comprehensive reply to the instruction. Ensure your response is well-structured, coherent, and adheres to the highest standards of accuracy and reliability.

Responses from models:"""
```

The system prompt instructs the aggregator model to:
- Synthesize multiple responses into one
- Critically evaluate the information
- Avoid simply replicating the given answers
- Provide a refined, accurate, and comprehensive reply

Sources: [moa.py:16-19]()

## Implementation Functions

### run_llm Function

The `run_llm` function handles individual LLM calls to reference models:

```mermaid
flowchart TD
    start["Start run_llm(model)"] --> attempt["Attempt API call to model"]
    attempt --> success{"Success?"}
    success -->|Yes| return["Return model response"]
    success -->|No| retry{"Retry needed?"}
    retry -->|Yes| sleep["Sleep (exponential backoff)"]
    sleep --> attempt
    retry -->|No| error["Return error"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key features of `run_llm`:
- Asynchronous execution with `async/await`
- Exponential backoff retry mechanism (1s, 2s, 4s)
- Error handling for rate limits from the API provider
- Returns the text content of the model's response

Sources: [moa.py:21-35]()

### main Function

The `main` function orchestrates the entire MoA workflow:

```mermaid
flowchart TD
    start["Start main()"] --> parallel["Run all reference models in parallel\n(asyncio.gather)"]
    parallel --> collect["Collect all model responses"]
    collect --> prepare["Prepare aggregator prompt\n(system prompt + all responses)"]
    prepare --> stream["Stream aggregator model response"]
    stream --> print["Print response chunks"]
    print --> end["End"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key operations:
1. Runs all reference models in parallel using `asyncio.gather`
2. Prepares the prompt for the aggregator model by combining:
   - System prompt
   - Numbered list of all reference model responses
   - Original user prompt
3. Streams the aggregator model's response for real-time output

Sources: [moa.py:37-50]()

## Data Flow

The following sequence diagram illustrates the data flow through the basic MoA implementation:

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant RefModels as "Reference Models"
    participant RunLLM as "run_llm()"
    participant Aggregator as "Aggregator Model"
    
    User->>Main: Execute script with prompt
    activate Main
    
    Main->>RefModels: Parallel execution (asyncio.gather)
    activate RefModels
    
    loop For each reference model
        RefModels->>RunLLM: Call run_llm(model)
        activate RunLLM
        RunLLM-->>RefModels: Return model response
        deactivate RunLLM
    end
    
    RefModels-->>Main: Return all responses
    deactivate RefModels
    
    Main->>Aggregator: Send system prompt + references + user prompt
    activate Aggregator
    
    loop For each chunk
        Aggregator-->>Main: Stream response chunks
        Main-->>User: Print chunk
    end
    
    deactivate Aggregator
    deactivate Main
```

Sources: [moa.py:21-50]()

## API Interactions

The implementation interacts with Together AI's API through two client instances:

1. **Synchronous client** (`client`): Used for the aggregator model with streaming
2. **Asynchronous client** (`async_client`): Used for parallel reference model calls

### API Call Parameters

| Parameter | Reference Models | Aggregator Model |
|-----------|------------------|------------------|
| Model | One of the 4 reference models | Qwen/Qwen2.5-72B-Instruct-Turbo |
| Messages | Only user prompt | System prompt with references + user prompt |
| Temperature | 0.7 | Default |
| Max Tokens | 512 | Default |
| Stream | No | Yes |

Sources: [moa.py:7-8](), [moa.py:25-30](), [moa.py:39-46]()

## Error Handling

The implementation includes basic error handling for API rate limits:

```mermaid
flowchart LR
    call["API Call"] --> error{"RateLimitError?"}
    error -->|Yes| backoff["Exponential Backoff\n(1s, 2s, 4s)"]
    backoff --> retry["Retry API Call"]
    error -->|No| continue["Continue Execution"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

When a `RateLimitError` occurs:
1. The error is caught and printed
2. The code waits for a progressively longer time (1s, 2s, 4s)
3. The API call is retried

Sources: [moa.py:23-34]()

## Usage Example

The basic MoA implementation comes with a default example:
- User prompt: "What are 3 fun things to do in SF?"
- 4 reference models process this prompt
- The aggregator combines their responses into a final answer

To run the implementation:
1. Set the `TOGETHER_API_KEY` environment variable
2. Execute the script: `python moa.py`

To customize the implementation:
1. Modify the `user_prompt` variable for a different query
2. Adjust the `reference_models` list to use different models
3. Change the `aggregator_model` if desired

Sources: [moa.py:9-16](), [moa.py:50]()

## Relationship to Other Components

The basic implementation in `moa.py` serves as the foundation for more advanced implementations:

```mermaid
graph LR
    moa["moa.py\n(Basic 2-layer MoA)"] --> advanced["advanced-moa.py\n(Multi-layer MoA)"]
    moa --> utils["utils.py\n(Shared Utilities)"]
    moa --> eval["Evaluation Scripts\n(Benchmarks)"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

For more detailed information on these related components:
- Advanced multi-layer implementation: see [Advanced Implementation](#2.2)
- Utility functions: see [Utility Functions](#2.3)
- Evaluation framework: see [Evaluation Framework](#4)

Sources: [moa.py:1-50]()

---

# Page: Advanced Implementation (advanced-moa.py)

# Advanced Implementation (advanced-moa.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced-moa.py](advanced-moa.py)
- [moa.py](moa.py)

</details>



This document covers the advanced implementation of the Mixture-of-Agents (MoA) architecture found in `advanced-moa.py`. While the [Basic Implementation (moa.py)](#2.1) describes a standard two-layer approach, this advanced implementation extends the architecture to support multiple refinement layers between the reference models and final aggregation.

## Overview

The advanced MoA implementation enhances the basic architecture by introducing intermediate refinement layers, allowing for iterative improvement of responses. This multi-layered approach creates a cascade of refinements where each layer builds upon the outputs of the previous layer.

```mermaid
graph TD
    subgraph "Advanced MoA Architecture"
        input["User Prompt"] --> layer1["Layer 1: Reference Models"]
        layer1 --> layer2["Layer 2: Refinement"]
        layer2 --> layer3["Layer 3: Final Aggregation"]
        layer3 --> output["Final Response"]
        
        input -..-> layer2
        input -..-> layer3
    end
```

Sources: [advanced-moa.py:1-22]()

## Key Components

The advanced implementation contains the following key components:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| Reference Models | Collection of different LLMs used to generate initial responses | [advanced-moa.py:11-16]() |
| Aggregator Model | Model responsible for synthesizing responses | [advanced-moa.py:17]() |
| System Prompt | Instructs the aggregator how to synthesize responses | [advanced-moa.py:18-20]() |
| Layers Configuration | Defines the number of processing layers (default: 3) | [advanced-moa.py:21]() |
| Helper Functions | Functions for prompt construction and model execution | [advanced-moa.py:24-61]() |
| Main Function | Orchestrates the multi-layer execution flow | [advanced-moa.py:64-88]() |

Sources: [advanced-moa.py:1-88]()

## Multi-Layer Architecture Detail

### Layer Definition and Control

The advanced implementation introduces a variable `layers` to control the depth of the architecture:

```mermaid
graph TD
    subgraph "Layer Configuration"
        layersVar["layers = 3"] --> layerLogic["Controls number of processing stages"]
        layerLogic --> if1{{"layers > 2?"}}
        if1 -- "Yes" --> refine["Execute intermediate refinement layers"]
        if1 -- "No" --> skip["Skip to final aggregation"]
    end
```

Sources: [advanced-moa.py:21](), [advanced-moa.py:68-71]()

### Helper Functions

Two key helper functions enable the multi-layer processing:

1. **getFinalSystemPrompt**: Constructs system prompts that incorporate previous layer responses
2. **run_llm**: Executes model calls with appropriate context based on layer position

```mermaid
flowchart TD
    subgraph "Helper Functions"
        getFinalSystemPrompt["getFinalSystemPrompt()"] --> formatResults["Format previous responses"]
        run_llm["run_llm()"] --> checkPrev{{"Previous responses exist?"}}
        checkPrev -- "Yes" --> includeSystem["Include system prompt with previous responses"]
        checkPrev -- "No" --> simplePrompt["Use simple user prompt"]
    end
```

Sources: [advanced-moa.py:24-61]()

## Execution Flow

The execution flow of the advanced MoA implementation follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Layer1 as "Layer 1: Reference Models"
    participant Layer2 as "Layer 2+: Refinement Layers"
    participant Layer3 as "Final Layer: Aggregator"
    
    User->>Layer1: Send user prompt
    activate Layer1
    Note right of Layer1: Run in parallel across all reference models
    Layer1-->>Layer2: Initial responses
    deactivate Layer1
    
    activate Layer2
    Note right of Layer2: Process each model with all previous responses
    Layer2-->>Layer3: Refined responses
    deactivate Layer2
    
    User->>Layer3: Original prompt
    activate Layer3
    Note right of Layer3: Synthesize all responses into final output
    Layer3-->>User: Stream final response
    deactivate Layer3
```

Sources: [advanced-moa.py:64-88]()

## Code Architecture Mapping

The following diagram maps the conceptual architecture to actual code components:

```mermaid
graph TD
    subgraph "Code Components"
        userPrompt["user_prompt"] --> runLLM["run_llm()"]
        refModels["reference_models[]"] --> runLLM
        
        runLLM --> asyncGather["asyncio.gather()"]
        asyncGather --> results["results[]"]
        
        results --> refinementLoop["for _ in range(1, layers-1)"]
        refinementLoop --> moreResults["Updated results[]"]
        
        moreResults --> finalSystem["getFinalSystemPrompt()"]
        finalSystem --> finalStream["client.chat.completions.create()"]
        finalStream --> output["Final streamed output"]
    end
```

Sources: [advanced-moa.py:10-88]()

## Implementation Details

### Model Execution with Previous Context

A key difference from the basic implementation is how models process previous layer outputs:

```mermaid
flowchart TD
    subgraph "Model Execution Logic"
        entry["run_llm() called"] --> checkPrevious{{"prev_response parameter exists?"}}
        checkPrevious -- "No (Layer 1)" --> L1["Execute with only user prompt"]
        checkPrevious -- "Yes (Layer 2+)" --> L2["Construct messages with system prompt including previous responses"]
        
        L1 --> callAPI["Call Together API"]
        L2 --> callAPI
        callAPI --> handleRateLimit["Handle rate limiting with retries"]
        handleRateLimit --> returnResponse["Return model response"]
    end
```

Sources: [advanced-moa.py:33-61]()

### Multi-Layer Processing Loop

The advanced implementation uses a loop to process multiple layers of refinement:

```mermaid
flowchart TD
    subgraph "Multi-Layer Processing"
        start["main() function"] --> initialCall["Get initial responses from reference models"]
        initialCall --> checkLayers{{"layers > 2?"}}
        checkLayers -- "Yes" --> refineLoop["Loop through intermediate layers"]
        refineLoop --> refinedResults["Intermediate refined results"]
        checkLayers -- "No" --> skipLoop["Skip refinement loop"]
        
        refinedResults --> finalAgg["Final aggregation"]
        skipLoop --> finalAgg
        finalAgg --> stream["Stream final response"]
    end
```

Sources: [advanced-moa.py:64-85]()

## Comparison with Basic Implementation

The key differences between the basic and advanced implementations are:

| Feature | Basic MoA | Advanced MoA |
|---------|-----------|-------------|
| Number of Layers | Fixed at 2 | Configurable (3+ by default) |
| Flow Pattern | Linear | Cascading refinement |
| Reference Model Execution | Once per model | Once per model per layer |
| Context Management | No previous layer context | Includes responses from previous layer |
| Implementation Complexity | Simpler | More complex with additional logic for layer management |

Sources: [moa.py:1-50](), [advanced-moa.py:1-88]()

## Technical Considerations

When working with the advanced MoA implementation, keep in mind:

1. **API Rate Limiting**: The code includes retries for rate limit errors
2. **Response Handling**: Each layer's responses are collected before proceeding to the next layer
3. **System Prompt Construction**: System prompts incorporate the outputs from previous layers
4. **Parallel Execution**: Each layer uses `asyncio.gather()` to run models in parallel
5. **Final Streaming**: Only the final response is streamed to the user

Sources: [advanced-moa.py:33-61](), [advanced-moa.py:64-85]()

## Usage Example

The advanced MoA architecture processes a user query through multiple refinement layers:

```mermaid
graph TD
    subgraph "Example Query Flow"
        query["What are 3 fun things to do in SF?"] --> L1["Layer 1: Generate initial responses"]
        L1 --> responses1["4 different responses from reference models"]
        responses1 --> L2["Layer 2: Refine with awareness of other responses"]
        L2 --> responses2["4 refined responses"]
        responses2 --> L3["Layer 3: Final synthesis"]
        L3 --> finalAnswer["Comprehensive final answer"]
    end
```

Sources: [advanced-moa.py:10](), [advanced-moa.py:64-88]()

## Integration with Other Components

The advanced MoA implementation can be integrated with other components in the repository:

- For utility functions used in text generation, see [Utility Functions](#2.3)
- For interactive use of MoA, see [Interactive Demo](#3)
- For evaluation methodologies, see [Evaluation Framework](#4)

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests.py](tests.py)
- [utils.py](utils.py)

</details>



This document details the utility functions used throughout the MoA (Mixture-of-Agents) system, focusing on text generation functions and reference injection mechanisms. These utilities form the core infrastructure for communication with external LLM APIs and for implementing the reference aggregation pattern that is central to MoA's architecture. For information about the basic and advanced implementations that use these utilities, see [Basic Implementation (moa.py)](#2.1) and [Advanced Implementation (advanced-moa.py)](#2.2).

## Overview of Utility Functions

The utility module provides essential functionality for:
1. Text generation using external LLM APIs (Together AI and OpenAI)
2. Reference injection for implementing the MoA pattern
3. Error handling and retry logic for API communication

```mermaid
flowchart TD
    subgraph "Reference Handling"
        inject["inject_references_to_messages()"]
        genRef["generate_with_references()"]
    end
    
    subgraph "API Communication"
        genTgt["generate_together()"]
        genTgtStm["generate_together_stream()"]
        genOAI["generate_openai()"]
    end
    
    genRef --> inject
    genRef --> |"calls one of"|API["API Generation Functions"]
    
    API --> genTgt
    API --> genTgtStm
    API --> genOAI
```

*Diagram: Utility Function Relationships*

Sources: [utils.py:14-181]()

## Text Generation Functions

MoA provides three main functions for generating text from LLMs through external APIs:

### Together AI API Functions

#### generate_together

This function handles non-streaming text generation through the Together AI API.

**Function Signature:**
```python
def generate_together(
    model,
    messages,
    max_tokens=2048,
    temperature=0.7,
    streaming=False,
)
```

**Key Features:**
- Supports chat completion format with messages array
- Implements exponential backoff retry logic (1s, 2s, 4s, 8s, 16s, 32s)
- Handles error conditions and API failures
- Requires `TOGETHER_API_KEY` environment variable

Sources: [utils.py:14-74]()

#### generate_together_stream

This function enables streaming text generation through the Together AI API.

**Function Signature:**
```python
def generate_together_stream(
    model,
    messages,
    max_tokens=2048,
    temperature=0.7,
)
```

**Key Features:**
- Returns a stream response that can be iterated for tokens
- Uses the OpenAI client with custom base URL to connect to Together API
- Simplifies streaming implementation with standard OpenAI client interfaces

Sources: [utils.py:77-96]()

### OpenAI API Function

#### generate_openai

This function handles text generation through the OpenAI API.

**Function Signature:**
```python
def generate_openai(
    model,
    messages,
    max_tokens=2048,
    temperature=0.7,
)
```

**Key Features:**
- Uses the official OpenAI Python client
- Implements exponential backoff retry logic
- Requires `OPENAI_API_KEY` environment variable
- Returns stripped text output

Sources: [utils.py:99-134]()

```mermaid
sequenceDiagram
    participant App as "MoA Application"
    participant GenFn as "Generation Function"
    participant API as "External API (Together/OpenAI)"
    
    App->>GenFn: Call with model, messages, parameters
    activate GenFn
    GenFn->>API: Make API request
    activate API
    
    alt API Success
        API-->>GenFn: Return content
        GenFn-->>App: Return processed output
    else API Failure
        API-->>GenFn: Return error
        GenFn->>GenFn: Wait (exponential backoff)
        GenFn->>API: Retry request
        API-->>GenFn: Return content
        GenFn-->>App: Return processed output
    end
    
    deactivate API
    deactivate GenFn
```

*Diagram: Text Generation Function Flow*

Sources: [utils.py:14-134]()

## Reference Injection Functions

These functions are central to implementing the MoA pattern by injecting reference outputs from different models.

### inject_references_to_messages

**Function Signature:**
```python
def inject_references_to_messages(
    messages,
    references,
)
```

**Purpose:**
This function takes a list of chat messages and a list of reference outputs, then injects these references into the system message with a specific prompt that instructs the model to synthesize the references.

**Behavior:**
1. Creates a deep copy of the input messages to avoid modifying the original
2. Constructs a system message with instructions for synthesizing references
3. Adds each reference with a numeric identifier
4. Either appends to an existing system message or creates a new one

Sources: [utils.py:137-160]()

### generate_with_references

**Function Signature:**
```python
def generate_with_references(
    model,
    messages,
    references=[],
    max_tokens=2048,
    temperature=0.7,
    generate_fn=generate_together,
)
```

**Purpose:**
This high-level function combines reference injection with text generation, forming the core of the MoA pattern.

**Behavior:**
1. If references are provided, injects them into the messages
2. Calls the specified generation function (defaults to `generate_together`)
3. Returns the generated output

This function enables the Layer 2 aggregator model to access and synthesize outputs from Layer 1 reference models.

Sources: [utils.py:163-181]()

```mermaid
flowchart TD
    subgraph "MoA Pattern Implementation"
        input["User Input"]
        refModels["Reference Models (Layer 1)"]
        refs["Reference Outputs"]
        inject["inject_references_to_messages()"]
        genRef["generate_with_references()"]
        agg["Aggregator Model (Layer 2)"]
        output["Final Output"]
    end
    
    input --> refModels
    refModels --> refs
    refs --> inject
    input --> genRef
    inject --> genRef
    genRef --> agg
    agg --> output
```

*Diagram: Reference Injection in MoA Architecture*

Sources: [utils.py:137-181]()

## System Message Format

When references are injected, a specific system message is created to guide the aggregator model. This message follows this format:

```
You have been provided with a set of responses from various open-source models to the latest user query. 
Your task is to synthesize these responses into a single, high-quality response. 
It is crucial to critically evaluate the information provided in these responses, recognizing that some of it may be biased or incorrect. 
Your response should not simply replicate the given answers but should offer a refined, accurate, and comprehensive reply to the instruction. 
Ensure your response is well-structured, coherent, and adheres to the highest standards of accuracy and reliability.

Responses from models:
1. [Reference response 1]
2. [Reference response 2]
...
```

This templated instruction ensures the aggregator model understands its role in synthesizing and improving upon the reference outputs rather than simply reproducing them.

Sources: [utils.py:144-150]()

## Usage Example

The following table illustrates the typical usage pattern for these utility functions in the MoA architecture:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | Call multiple `generate_together` or `generate_openai` | Generate Layer 1 reference outputs |
| 2 | `inject_references_to_messages` | Prepare references for the aggregator |
| 3 | `generate_with_references` | Generate the final synthesized output |

A concrete example from the test code shows this pattern:

```python
# Generate with references
messages = [{"role": "user", "content": "hello!"}]
output = generate_with_references(
    "meta-llama/Llama-3-8b-chat-hf",
    messages,
    references=[
        "Hello! How can I help you today?",
        "Hello! How can I assist you today?",
    ],
    temperature=0,
)
```

This example demonstrates how references from multiple models can be injected and used by an aggregator model to generate a more refined response.

Sources: [tests.py:53-68]()

## Integration with MoA Architecture

The utility functions serve as the critical infrastructure connecting the conceptual MoA architecture to the actual implementation:

```mermaid
flowchart TD
    subgraph "MoA Implementation"
        direction TB
        subgraph "Layer1"
            direction LR
            refMod1["Reference Model 1"]
            refMod2["Reference Model 2"]
            refModN["Reference Model N"]
        end
        
        subgraph "Utility Layer"
            direction LR
            genTgt["generate_together()"]
            genOAI["generate_openai()"]
            genRef["generate_with_references()"]
            inject["inject_references_to_messages()"]
        end
        
        subgraph "Layer2"
            direction LR
            agg["Aggregator Model"]
        end
        
        input["User Input"]
        output["Final Output"]
    end
    
    input --> Layer1
    
    refMod1 --> genTgt
    refMod2 --> genTgt
    refModN --> genOAI
    
    genTgt --> inject
    genOAI --> inject
    
    inject --> genRef
    input --> genRef
    
    genRef --> agg
    agg --> output
```

*Diagram: Utility Functions in MoA Architecture*

Sources: [utils.py:14-181](), [tests.py:1-68]()

## Error Handling and Resilience

The utility functions implement robust error handling and retry mechanisms:

1. **Exponential Backoff**: Both `generate_together` and `generate_openai` use exponential backoff retry logic (1s, 2s, 4s, 8s, 16s, 32s)
2. **Error Logging**: Uses the `loguru` library for structured logging of errors
3. **Context Preservation**: Debug mode logs part of the input and output to aid in diagnosing issues
4. **Specific Error Handling**: Special handling for cases like exceeding token limits

These reliability features ensure that the MoA system can handle temporary API outages or rate limiting without failing completely.

Sources: [utils.py:24-64](), [utils.py:110-130]()

## Conclusion

The utility functions in MoA form the essential infrastructure that enables the entire mixture-of-agents architecture. They handle communication with external LLM APIs, implement the reference injection mechanism, and provide error handling capabilities. These functions abstract away the complexities of API interaction and reference handling, allowing the higher-level components to focus on the core MoA logic.

---

# Page: Interactive Demo

# Interactive Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bot.py](bot.py)
- [requirements.txt](requirements.txt)

</details>



The Interactive Demo is a command-line interface (CLI) application that allows users to directly interact with the MoA (Mixture-of-Agents) system. This page documents how to use the interactive demo, its available configuration options, and explains how it supports multi-turn conversations with the MoA architecture.

For information about the core MoA architecture, see [Core Architecture](#2). For details on the evaluation framework, see [Evaluation Framework](#4).

## Overview

The Interactive Demo (`bot.py`) provides a user-friendly way to experience MoA's capabilities through a text-based interface. It demonstrates how MoA leverages multiple reference models to generate a high-quality aggregated response, allowing users to engage in either single-turn or multi-turn conversations.

```mermaid
graph TD
    User["User Input"] --> CLI["CLI Interface (bot.py)"]
    CLI --> RefModels["Reference Models"]
    RefModels --> Aggregation["Aggregation Process"]
    Aggregation --> FinalResponse["Final Response"]
    FinalResponse --> CLI
    CLI --> User

    subgraph "MoA Process"
        RefModels
        Aggregation
    end
```

Sources: [bot.py:85-215]()

## Getting Started

To run the interactive demo, you need to have the required dependencies installed and then execute the `bot.py` script:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the interactive demo
python bot.py
```

When launched, the demo displays a welcome message explaining the MoA concept and lists the default reference models used in the demo. It then prompts you to configure your session before starting the conversation.

Sources: [bot.py:21-32](), [requirements.txt:1-6]()

## User Interface Components

The interactive demo uses the `rich` library to provide an enhanced command-line interface with formatting, colors, and markdown support.

```mermaid
flowchart TD
    subgraph "UI Components"
        Console["Console\n(rich.console.Console)"]
        Markdown["Markdown Renderer\n(rich.markdown.Markdown)"]
        Prompt["Interactive Prompt\n(rich.prompt.Prompt)"]
        Status["Status Indicator\n(console.status)"]
    end

    subgraph "User Interaction Flow"
        Welcome["Welcome Message"]
        Config["Configuration Prompts"]
        UserInput["User Prompt Input"]
        ProcessingStatus["Model Query Status"]
        OutputDisplay["Response Display"]
    end

    Console --> Welcome
    Console --> OutputDisplay
    Markdown --> Welcome
    Prompt --> Config
    Prompt --> UserInput
    Status --> ProcessingStatus
```

Sources: [bot.py:9-14](), [bot.py:19-32](), [bot.py:104-139](), [bot.py:169-170](), [bot.py:185-204]()

## Configuration Options

The interactive demo provides several configuration options that can be set at startup:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model` | The primary model used as the aggregator | "Qwen/Qwen2-72B-Instruct" |
| `reference_models` | List of models to use as references | Qwen2-72B, Qwen1.5-72B, Mixtral-8x22B, DBRX |
| `temperature` | Controls randomness in generation (0-1) | 0.7 |
| `max_tokens` | Maximum response length | 512 |
| `rounds` | Number of refinement rounds | 1 |
| `multi_turn` | Enable conversation context | True |

Users can configure these options when starting the demo through the CLI prompts or by passing arguments when running `bot.py`.

Sources: [bot.py:85-103](), [bot.py:119-139]()

## Conversation Flow

The interactive demo supports both single-turn interactions and multi-turn conversations where context is maintained between turns.

```mermaid
sequenceDiagram
    participant User
    participant CLI as bot.py CLI
    participant RefModels as Reference Models
    participant Aggregator as Aggregator Model
    
    User->>CLI: Enter prompt
    CLI->>RefModels: Query with prompt
    Note over RefModels: Process in parallel
    RefModels-->>CLI: Reference responses
    CLI->>Aggregator: Query with prompt + references
    Aggregator-->>CLI: Stream final response
    CLI-->>User: Display response
    
    Note over CLI,Aggregator: If multi_turn=True
    CLI->>CLI: Store conversation history
    
    User->>CLI: Enter next prompt
    CLI->>RefModels: Query with context + new prompt
    Note over RefModels: Process with conversation history
```

Sources: [bot.py:141-215]()

## Implementation Details

### Data Structure

The interactive demo maintains conversation state in a dictionary structure that is converted to a dataset for processing:

```mermaid
classDiagram
    class ConversationData {
        instruction: List[List[Dict]]
        references: List[String]
        model: List[String]
    }
    
    class InstructionTurn {
        role: String
        content: String
    }
    
    ConversationData "1" -- "*" InstructionTurn : contains
```

For multi-turn conversations, the system appends both user inputs and assistant responses to the conversation history, allowing context to be maintained across turns.

Sources: [bot.py:111-115](), [bot.py:155-165](), [bot.py:210-214]()

### Processing Pipeline

The interactive demo follows a processing pipeline for each user input:

1. Collect user input through the CLI prompt
2. Prepare data structure with the prompt for each reference model
3. Query all reference models in parallel using `process_fn`
4. Collect all reference model outputs
5. Query the aggregator model with the original prompt and reference outputs
6. Stream and display the final response to the user
7. If in multi-turn mode, update the conversation history

Sources: [bot.py:141-215](), [bot.py:42-82]()

## Code Architecture

The following diagram maps the main components of the interactive demo to their corresponding code entities:

```mermaid
graph TD
    subgraph "Core Functions"
        process_fn["process_fn\n(bot.py:42-82)"]
        main["main\n(bot.py:85-215)"]
    end
    
    subgraph "External Utilities"
        generate_with_references["generate_with_references\n(utils.py)"]
        generate_together_stream["generate_together_stream\n(utils.py)"]
    end
    
    subgraph "Data Handling"
        Dataset["datasets.Dataset"]
        map_function["Dataset.map()"]
    end
    
    main --> process_fn
    process_fn --> generate_with_references
    main --> generate_with_references
    main --> generate_together_stream
    main --> Dataset
    Dataset --> map_function
    map_function --> process_fn
```

Sources: [bot.py:1-8](), [bot.py:42-82](), [bot.py:85-215](), [bot.py:171-182]()

## Usage Example

Here's a typical usage example of the interactive demo:

1. Launch the demo with `python bot.py`
2. The welcome message appears with information about MoA
3. Configure session parameters (or accept defaults):
   - Main model: "Qwen/Qwen2-72B-Instruct"
   - Temperature: 0.7
   - Max tokens: 512
4. Enter your first prompt (e.g., "Top things to do in NYC")
5. The system shows a status message while querying reference models
6. Once all reference models have responded, the system aggregates their outputs
7. The final answer is streamed to the console
8. Enter your next prompt to continue the conversation

To exit the demo, type "exit" or "quit" at the prompt, or use the keyboard interrupt (Ctrl+C).

Sources: [bot.py:104-154](), [bot.py:169-215]()

## Key Features

1. **Parallel Model Querying**: The demo queries all reference models simultaneously using parallel processing
2. **Streaming Response**: The final response is streamed in real-time as it's generated
3. **Rich Text Formatting**: Markdown support for better readability
4. **Multi-turn Conversations**: Maintains context across conversation turns
5. **Configurable Parameters**: Allows customization of model, temperature, and token limits

Sources: [bot.py:171-182](), [bot.py:186-204](), [bot.py:155-165]()

## Command-Line Arguments

When running `bot.py`, you can also pass command-line arguments to configure the session without interactive prompts:

```bash
python bot.py --model "Qwen/Qwen2-72B-Instruct" --temperature 0.5 --max-tokens 1024 --multi-turn False
```

All parameters defined in the `main` function can be passed as command-line arguments using the `typer` library's automatic CLI generation.

Sources: [bot.py:85-103](), [bot.py:217-218]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_eval_alpaca_eval.sh](run_eval_alpaca_eval.sh)

</details>



## Purpose and Overview

The Evaluation Framework provides a structured methodology for assessing the performance of the Mixture-of-Agents (MoA) architecture across multiple benchmarks. It enables systematic evaluation of MoA implementations against state-of-the-art language models, allowing researchers and developers to quantify the benefits of the MoA approach.

This page provides an overview of the evaluation framework, including the benchmarks used, how to run evaluations, and how to interpret results. For details about specific benchmarks, see [AlpacaEval Benchmark](#4.1), [MT-Bench Benchmark](#4.2), and [FLASK Benchmark](#4.3).

Sources: [README.md:76-81]()

## Evaluation Architecture

The evaluation framework integrates three major benchmarks: AlpacaEval, MT-Bench, and FLASK. Each benchmark assesses different aspects of language model performance, providing a comprehensive evaluation of the MoA system.

```mermaid
graph TD
    subgraph "Evaluation Framework"
        MoA["MoA System"]
        
        subgraph "Benchmarks"
            AE["AlpacaEval Benchmark"]
            MTB["MT-Bench Benchmark"]
            FLASK["FLASK Benchmark"]
        end
        
        subgraph "Evaluation Scripts"
            AES["run_eval_alpaca_eval.sh"]
            MTBS["run_eval_mt_bench.sh"]
            FLASKS["run_eval_flask.sh"]
        end
        
        subgraph "Generation Scripts"
            AEG["generate_for_alpaca_eval.py"]
            MTBG["generate_for_mt_bench.py"]
            FLASKG["generate_for_flask.py"]
        end
        
        MoA --> AES
        MoA --> MTBS
        MoA --> FLASKS
        
        AES --> AEG
        MTBS --> MTBG
        FLASKS --> FLASKG
        
        AEG --> AE
        MTBG --> MTB
        FLASKG --> FLASK
        
        AE --> Results["Evaluation Results"]
        MTB --> Results
        FLASK --> Results
    end
```

The evaluation workflow follows these general steps:
1. The MoA system is evaluated using shell scripts for each benchmark
2. Generation scripts create outputs for each benchmark
3. The benchmark tools compare MoA outputs against reference models
4. Results are aggregated to provide comprehensive performance metrics

Sources: [README.md:76-81](), [run_eval_alpaca_eval.sh:1-15]()

## Benchmarks Overview

### AlpacaEval 2.0

AlpacaEval is a benchmark that evaluates language model outputs by comparing them against reference outputs, typically from a strong baseline model like GPT-4. It uses a win-rate metric to determine how often the evaluated model's responses are preferred over the reference model's responses.

### MT-Bench

MT-Bench (Multi-Turn Benchmark) evaluates language models on multi-turn conversations, focusing on their ability to maintain context and provide coherent responses across conversation turns. It tests various aspects like reasoning, creativity, and instruction following.

### FLASK

FLASK provides fine-grained evaluation across multiple dimensions including harmlessness, robustness, correctness, efficiency, factuality, commonsense, insightfulness, completeness, and metacognition. It offers a more detailed assessment of model capabilities compared to other benchmarks.

Sources: [README.md:132-137]()

## Evaluation Workflow

```mermaid
sequenceDiagram
    participant User
    participant EvalScript as Evaluation Script
    participant GenScript as Generation Script
    participant MoA as MoA System
    participant Benchmark as Benchmark Tool
    
    User->>EvalScript: Execute script
    EvalScript->>GenScript: Run with parameters
    GenScript->>MoA: Generate responses
    MoA-->>GenScript: Model outputs
    GenScript->>GenScript: Save outputs to file
    GenScript-->>EvalScript: Output file path
    EvalScript->>Benchmark: Compare with reference
    Benchmark-->>EvalScript: Evaluation results
    EvalScript-->>User: Display scores
```

The evaluation process involves:
1. Running the appropriate evaluation script (`run_eval_*.sh`)
2. The script executes a generation script that applies MoA to create responses
3. Responses are saved to an output file
4. The benchmark tool compares these outputs against reference models
5. Results are calculated and reported

Sources: [run_eval_alpaca_eval.sh:1-15]()

## Preparation and Setup

Before running evaluations, you need to set up your environment with the required dependencies and API keys:

```bash
# Install requirements
pip install -r requirements.txt
cd alpaca_eval
pip install -e .
cd FastChat
pip install -e ".[model_worker,llm_judge]"
cd ..

# Setup API keys
export TOGETHER_API_KEY=<TOGETHER_API_KEY>
export OPENAI_API_KEY=<OPENAI_API_KEY>
```

The evaluation framework requires:
- Together API key for accessing Together AI models
- OpenAI API key for certain benchmarks and reference models
- Installed dependencies for each benchmark tool

Sources: [README.md:83-97]()

## Running Evaluations

### AlpacaEval

To evaluate MoA using AlpacaEval 2.0, run:

```bash
bash run_eval_alpaca_eval.sh
```

The script:
1. Sets a debug environment variable
2. Defines reference models to use in the MoA architecture
3. Runs `generate_for_alpaca_eval.py` to create responses
4. Uses the `alpaca_eval` command to evaluate responses against references

For AlpacaEval, the key metric is the win rate against GPT-4, indicating how often MoA responses are preferred over the baseline model.

Sources: [README.md:99-105](), [run_eval_alpaca_eval.sh:1-15]()

### MT-Bench

To evaluate using MT-Bench, run:

```bash
bash run_eval_mt_bench.sh
```

MT-Bench evaluates multi-turn conversation capabilities, with scoring typically on a scale of 1-10 across various dimensions.

Sources: [README.md:107-113]()

### FLASK

To evaluate using FLASK, run:

```bash
bash run_eval_flask.sh
```

FLASK provides a multi-dimensional evaluation, scoring the model across various aspects of language model performance like factuality, robustness, and reasoning.

Sources: [README.md:115-121]()

## Configuring Evaluations

The evaluation scripts can be customized with various parameters. For example, in the AlpacaEval script:

```bash
python generate_for_alpaca_eval.py \
    --model="Qwen/Qwen1.5-72B-Chat" \
    --output-path="outputs/Qwen-72B-round-1_MoA-Lite.json" \
    --reference-models=${reference_models} \
    --rounds 1 \
    --num-proc 1
```

Key parameters include:
- `--model`: The aggregator model used in the MoA architecture
- `--output-path`: Where to save the generated responses
- `--reference-models`: The models used as references in the first layer
- `--rounds`: Number of refinement rounds (corresponding to MoA layers - 1)
- `--num-proc`: Number of parallel processes to use for generation

Sources: [run_eval_alpaca_eval.sh:7-12]()

## Interpreting Results

The evaluation framework produces results that can be compared with state-of-the-art models on established leaderboards.

### AlpacaEval Results

For AlpacaEval 2.0, the primary metric is win rate against GPT-4. The MoA approach achieved 65.1% win rate, compared to GPT-4 Omni's 57.5%, representing a 7.6% absolute improvement using only open-source models.

### MT-Bench Results

MT-Bench provides numeric scores for model performance. MoA achieved top positions on the MT-Bench leaderboard, demonstrating strong multi-turn conversation capabilities.

### FLASK Results

FLASK provides fine-grained evaluation across multiple dimensions. MoA significantly outperforms the original Qwen1.5-110B-Chat on harmlessness, robustness, correctness, efficiency, factuality, commonsense, insightfulness, and completeness. It also outperforms GPT-4 Omni in terms of correctness, factuality, insightfulness, completeness, and metacognition.

Sources: [README.md:123-137]()

## Technical Architecture Details

The evaluation framework integrates with the core MoA implementation to test its performance across standardized benchmarks:

```mermaid
graph TD
    subgraph "MoA Implementation"
        MOA["moa.py"] --> Utils["utils.py"]
        AdvMOA["advanced-moa.py"] --> Utils
    end
    
    subgraph "Evaluation Framework"
        EvalScripts["Evaluation Scripts"]
        GenScripts["Generation Scripts"]
        Benchmarks["Benchmark Tools"]
    end
    
    MOA --> GenScripts
    AdvMOA --> GenScripts
    Utils --> GenScripts
    
    GenScripts --> Benchmarks
    EvalScripts --> GenScripts
    
    Benchmarks --> Results["Performance Metrics"]
```

The framework uses the MoA implementation to generate responses for benchmark datasets. The evaluation scripts orchestrate the process, while generation scripts interface directly with the MoA code to produce responses. The benchmark tools then evaluate these responses according to their specific methodologies.

Sources: [README.md:76-81]()

## Summary

The Evaluation Framework provides a robust methodology for assessing MoA performance across multiple dimensions. By leveraging established benchmarks (AlpacaEval, MT-Bench, FLASK), it enables comprehensive evaluation of MoA's capabilities compared to state-of-the-art models. The framework demonstrates that MoA significantly outperforms both open-source models and proprietary models like GPT-4 Omni across various metrics.

For detailed information about each benchmark and specific evaluation procedures, see the dedicated pages for [AlpacaEval Benchmark](#4.1), [MT-Bench Benchmark](#4.2), and [FLASK Benchmark](#4.3).

Sources: [README.md:76-139]()

---

# Page: AlpacaEval Benchmark

# AlpacaEval Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate_for_alpaca_eval.py](generate_for_alpaca_eval.py)
- [run_eval_alpaca_eval.sh](run_eval_alpaca_eval.sh)

</details>



## Purpose and Scope

This document explains the AlpacaEval benchmark and how to evaluate MoA (Mixture-of-Agents) systems using it. AlpacaEval is one of three benchmarks in the MoA evaluation framework, alongside MT-Bench (see [MT-Bench Benchmark](#4.2)) and FLASK (see [FLASK Benchmark](#4.3)).

## What is AlpacaEval?

AlpacaEval is a benchmark for evaluating language model outputs by comparing model-generated responses against reference responses (typically from GPT-4). In the MoA context, it helps quantify how effectively the MoA architecture synthesizes responses compared to individual models.

## AlpacaEval Workflow in MoA

```mermaid
graph TD
    A["MoA System"] --> B["generate_for_alpaca_eval.py"]
    B --> C["Generated Outputs<br>JSON File"]
    D["GPT-4 Reference<br>Outputs"] --> E["alpaca_eval Command"]
    C --> E
    E --> F["Evaluation Results<br>Leaderboard"]
    
    subgraph "Generation Phase"
        A
        B
        C
    end
    
    subgraph "Evaluation Phase"
        D
        E
        F
    end
```

Sources: [run_eval_alpaca_eval.sh:1-16](), [generate_for_alpaca_eval.py:1-156]()

## Running the Evaluation

The repository provides a shell script (`run_eval_alpaca_eval.sh`) that automates the entire evaluation process:

```mermaid
sequenceDiagram
    participant Script as "run_eval_alpaca_eval.sh"
    participant Generator as "generate_for_alpaca_eval.py"
    participant Evaluator as "alpaca_eval"
    
    Script->>Script: Set DEBUG=1
    Script->>Script: Define reference_models
    Note over Script: Include models like WizardLM-2-8x22B, Qwen1.5-110B-Chat, etc.
    Script->>Generator: Run with Qwen/Qwen1.5-72B-Chat model
    Generator->>Generator: Generate responses using MoA architecture
    Generator->>Script: Save outputs to JSON
    Script->>Evaluator: Compare against GPT-4 reference outputs
    Evaluator->>Script: Return evaluation results in leaderboard
```

Sources: [run_eval_alpaca_eval.sh:3-14]()

### Script Configuration

The evaluation script specifies:

1. Debug mode: `DEBUG=1` for verbose output
2. Reference models: A list of models used as reference generators
3. Main model: The model used for final generation (Qwen/Qwen1.5-72B-Chat)
4. Output path: Where to save the generated responses
5. Evaluation settings: Comparison against standard GPT-4 outputs

| Parameter | Value in Example Script |
|-----------|-------------------------|
| Main model | `Qwen/Qwen1.5-72B-Chat` |
| Reference models | WizardLM-2-8x22B, Qwen1.5-110B-Chat, Qwen1.5-72B-Chat, Llama-3-70b-chat-hf, Mixtral-8x22B-Instruct-v0.1, dbrx-instruct |
| Rounds | 1 |
| Number of processes | 1 |
| Output path | `outputs/Qwen-72B-round-1_MoA-Lite.json` |

Sources: [run_eval_alpaca_eval.sh:5-12]()

## Generation Process

The `generate_for_alpaca_eval.py` script handles response generation for the benchmark. It implements the MoA approach to generate high-quality responses using multiple reference models.

```mermaid
graph TD
    A["main() function"] --> B["Load AlpacaEval Dataset<br>tatsu-lab/alpaca_eval"]
    B --> C{"Reference<br>paths provided?"}
    C -->|"Yes"| D["Load Reference<br>Responses"]
    C -->|"No"| E{"Reference<br>models provided?"}
    E -->|"Yes"| F["Note: Will generate references<br>on-the-fly"]
    E -->|"No"| G["No References Used"]
    D --> H["Map process_fn to<br>Each Dataset Item"]
    F --> H
    G --> H
    H --> I["Save Outputs to<br>JSON File"]
    
    class A,B,C,D,E,F,G,H,I node
```

Sources: [generate_for_alpaca_eval.py:71-151]()

### Key Function: `process_fn`

The `process_fn` function processes each example in the dataset:

```mermaid
graph TD
    A["process_fn(item, model, reference_models, ...)"] --> B["Create messages from instruction"]
    B --> C{"References<br>available?"}
    C -->|"Yes"| F["Use Provided References"]
    C -->|"No"| D{"Reference<br>models available?"}
    D -->|"Yes"| E["Generate References<br>from Each Reference Model"]
    D -->|"No"| F
    E --> F
    F --> G["Call generate_with_references<br>for Final Output"]
    G --> H["Return Output and Generator Info"]
    
    class A,B,C,D,E,F,G,H node
```

Sources: [generate_for_alpaca_eval.py:16-68]()

### Multi-round Reference Generation

The script supports multi-round reference generation, where references from earlier rounds inform later rounds:

```mermaid
sequenceDiagram
    participant P as "process_fn"
    participant R as "Reference Models"
    participant G as "generate_with_references"
    
    P->>P: Initialize empty prev_references
    loop For each round (i_round)
        P->>P: Initialize empty references list
        loop For each reference_model
            P->>G: Call with model=reference_model, references=prev_references
            G->>R: Generate response using model and previous references
            R->>G: Return generated response
            G->>P: Return reference
            P->>P: Add reference to references list
        end
        alt Not last round
            P->>P: prev_references = references
            P->>P: Clear references list
        end
    end
    P->>G: Call with final model and final references
    G->>P: Return final aggregated output
```

Sources: [generate_for_alpaca_eval.py:31-65]()

## Command-line Parameters

The `generate_for_alpaca_eval.py` script accepts several parameters to customize the evaluation:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `model` | string | The model to use for final output generation | Required |
| `output_path` | string | Path to save the generated outputs | Required |
| `reference_paths` | string | Comma-separated list of paths to reference outputs | None |
| `reference_models` | string | Comma-separated list of models to use as references | None |
| `temperature` | float | Temperature parameter for generation | 0.7 |
| `max_tokens` | integer | Maximum number of tokens to generate | 2048 |
| `rounds` | integer | Number of rounds to collect reference responses | 1 |
| `num_proc` | integer | Number of processes to use for parallel generation | 16 |

Sources: [generate_for_alpaca_eval.py:71-80]()

## MoA Integration

The script integrates with the core MoA architecture through utility functions that handle the generation with references:

```mermaid
graph TD
    A["generate_for_alpaca_eval.py"] --> B["utils.py Functions"]
    B --> C["generate_together()"]
    B --> D["generate_openai()"]
    B --> E["generate_with_references()"]
    
    E --> F["Reference Model<br>Outputs"]
    E --> G["Final<br>Aggregated Output"]
    
    H["process_fn()"] --> E
    I["main()"] --> H
    
    class A,B,C,D,E,F,G,H,I node
```

Sources: [generate_for_alpaca_eval.py:8-13](), [generate_for_alpaca_eval.py:44-49](), [generate_for_alpaca_eval.py:62-66]()

## Output Format

The script generates a JSON file compatible with the AlpacaEval evaluator:

```json
[
  {
    "instruction": "User instruction from benchmark dataset",
    "output": "Generated response using MoA approach",
    "generator": "model-name-together"
  },
  ...
]
```

This format includes the original instruction, the generated response from the MoA system, and generator identification information.

Sources: [generate_for_alpaca_eval.py:142-150]()

## Complete Evaluation Flow

```mermaid
graph TD
    A["Dataset<br>tatsu-lab/alpaca_eval"] --> B["generate_for_alpaca_eval.py"]
    C["Reference Models<br>(WizardLM, Qwen, Llama, etc.)"] --> B
    B --> D["process_fn()"]
    D --> E["generate_with_references()"]
    E --> F["MoA Generated Outputs<br>JSON File"]
    F --> G["alpaca_eval Command"]
    H["GPT-4 Reference Outputs<br>model_outputs.json"] --> G
    G --> I["Evaluation Results<br>Leaderboard"]
    
    class A,B,C,D,E,F,G,H,I node
```

Sources: [run_eval_alpaca_eval.sh:1-16](), [generate_for_alpaca_eval.py:1-156]()

## Conclusion

The AlpacaEval benchmark provides a standardized way to evaluate the MoA system's performance in generating high-quality responses. The repository includes scripts that automate the process of generating responses using the MoA approach and comparing them against reference outputs. By running these scripts, you can quantitatively assess how well your MoA implementation performs relative to other language models.

---

# Page: MT-Bench Benchmark

# MT-Bench Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_mt_bench.py](eval_mt_bench.py)
- [generate_for_mt_bench.py](generate_for_mt_bench.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the MT-Bench benchmark implementation within the MoA (Mixture-of-Agents) framework. MT-Bench is a multi-turn benchmarking tool that evaluates language model performance across various question categories. For information about other evaluation methods, see [AlpacaEval Benchmark](#4.1) or [FLASK Benchmark](#4.3).

## Overview of MT-Bench

MT-Bench (Multi-Turn Benchmark) is designed to assess language model capabilities across different question categories and conversational scenarios. It supports both single-turn and multi-turn evaluations, making it particularly useful for testing the MoA architecture's performance in conversational contexts.

```mermaid
flowchart TD
    subgraph "MT-Bench Benchmark Process"
        A["Load Questions from MT-Bench Dataset"] --> B["Generate Model Answers"]
        B --> C["Evaluate Generated Answers"]
        C --> D["Produce Evaluation Results"]
    end

    subgraph "Components"
        E["generate_for_mt_bench.py"] --> A
        E --> B
        F["eval_mt_bench.py"] --> C
        F --> D
    end
```

Sources: [generate_for_mt_bench.py:1-251](), [eval_mt_bench.py:1-326]()

## MT-Bench in MoA Architecture

The MT-Bench benchmark integrates with the MoA system as part of its evaluation framework, allowing for systematic assessment of model performance. Here's how it fits into the overall architecture:

```mermaid
flowchart TD
    subgraph "MoA System"
        MoA["MoA Core Implementation"]
    end

    subgraph "MT-Bench Evaluation Pipeline"
        GenScript["generate_for_mt_bench.py"] 
        EvalScript["eval_mt_bench.py"]
        Questions["MT-Bench Question Dataset"]
        ModelAnswers["Generated Model Answers"]
        JudgementResults["Evaluation Results"]
    end

    MoA --> GenScript
    Questions --> GenScript
    GenScript --> ModelAnswers
    ModelAnswers --> EvalScript
    Questions --> EvalScript
    EvalScript --> JudgementResults
```

Sources: [generate_for_mt_bench.py:60-172](), [eval_mt_bench.py:27-138]()

## Key Components

### Question Dataset

MT-Bench uses a set of questions stored in a JSONL file format, categorized by type and difficulty. The questions include both single-turn and multi-turn conversation scenarios.

```
FastChat/fastchat/llm_judge/data/mt_bench/question.jsonl
```

Sources: [generate_for_mt_bench.py:215-216]()

### Answer Generation

The `generate_for_mt_bench.py` script handles the generation of model answers. It supports:

1. Using different model providers (Together AI or OpenAI)
2. Multiple reference models for MoA-style generation
3. Configurable generation parameters like temperature and max tokens
4. Multi-round generation for iterative refinement

```mermaid
sequenceDiagram
    participant User
    participant Generator as "generate_for_mt_bench.py"
    participant RefModels as "Reference Models"
    participant MainModel as "Main Model"
    participant OutputFile as "Answer File"
    
    User->>Generator: Run with parameters
    Generator->>Generator: Load questions
    
    loop For each question
        alt If reference models specified
            loop For each reference model
                Generator->>RefModels: Generate reference response
                RefModels-->>Generator: Return reference
            end
        end
        
        Generator->>MainModel: Generate answer with references
        MainModel-->>Generator: Return final answer
        Generator->>OutputFile: Save answer
    end
```

Sources: [generate_for_mt_bench.py:62-172]()

### Evaluation System

The `eval_mt_bench.py` script evaluates the generated answers using different modes:

1. `single`: Evaluates individual model answers
2. `pairwise-baseline`: Compares models against a baseline model
3. `pairwise-all`: Performs pairwise comparison between all model pairs

```mermaid
flowchart TD
    subgraph "Evaluation Modes"
        S["single"]
        PB["pairwise-baseline"]
        PA["pairwise-all"]
    end
    
    subgraph "Judge Types"
        D["default: Regular questions"]
        M["math: Math questions requiring references"]
        DMT["default-mt: Multi-turn regular questions"]
        MMT["math-mt: Multi-turn math questions"]
    end
    
    E["eval_mt_bench.py"] --> S
    E --> PB
    E --> PA
    
    S --> D
    S --> M
    S --> DMT
    S --> MMT
    
    PB --> D
    PB --> M
    PB --> DMT
    PB --> MMT
    
    PA --> D
    PA --> M
    PA --> DMT
    PA --> MMT
```

Sources: [eval_mt_bench.py:138-167](), [eval_mt_bench.py:172-205]()

## Data Structures

### Question Format

Questions in MT-Bench are structured as follows:

```json
{
  "question_id": "unique-id",
  "category": "question-category",
  "turns": ["first turn prompt", "optional second turn prompt"]
}
```

### Match Structures

Evaluation uses two primary structures:

1. `MatchSingle`: For evaluating a single model's answer
2. `MatchPair`: For comparing answers from two different models

Sources: [eval_mt_bench.py:109-135](), [eval_mt_bench.py:27-67]()

### Judge Structure

The `Judge` class encapsulates the evaluation model and associated prompts:

```mermaid
classDiagram
    class Judge {
        +model_name: string
        +prompt_template: dict
        +ref_based: boolean
        +multi_turn: boolean
        +evaluate(question, model_a, model_b, answer_a, answer_b): result
    }
```

Sources: [eval_mt_bench.py:138-167]()

## Usage Instructions

### Generating Answers for MT-Bench

To generate answers for the MT-Bench benchmark:

```bash
python generate_for_mt_bench.py \
  --model [MODEL_NAME] \
  --reference-models [COMMA_SEPARATED_REFERENCE_MODELS] \
  --rounds [NUMBER_OF_ROUNDS] \
  --provider [together|openai] \
  --max-tokens [MAX_TOKENS] \
  --parallel [CONCURRENCY]
```

Key parameters:
- `--model`: The main model to evaluate
- `--reference-models`: Comma-separated list of reference models (for MoA)
- `--rounds`: Number of refinement rounds
- `--provider`: API provider (together or openai)
- `--parallel`: Number of concurrent API calls

Sources: [generate_for_mt_bench.py:174-248]()

### Evaluating Generated Answers

To evaluate the generated answers:

```bash
python eval_mt_bench.py \
  --judge-model [JUDGE_MODEL] \
  --mode [single|pairwise-baseline|pairwise-all] \
  --model-list [MODELS_TO_EVALUATE] \
  --baseline-model [BASELINE_MODEL_IF_NEEDED] \
  --parallel [CONCURRENCY]
```

Key parameters:
- `--judge-model`: Model used for judging (typically gpt-4)
- `--mode`: Evaluation mode
- `--model-list`: Models to evaluate
- `--baseline-model`: Reference model for pairwise-baseline mode

Sources: [eval_mt_bench.py:170-305]()

## Output Formats

### Generated Answer Format

The answer file follows this structure:

```json
{
  "question_id": "unique-id",
  "answer_id": "generated-uuid",
  "model_id": "model-name",
  "choices": [
    {
      "index": 0,
      "turns": ["first turn response", "optional second turn response"]
    }
  ],
  "tstamp": 1234567890
}
```

Sources: [generate_for_mt_bench.py:161-167]()

### Evaluation Output Format

The evaluation results include:

1. For single mode: A score and explanation for each model response
2. For pairwise modes: A preference between two models and explanation

The results are stored in JSONL format in the specified output directory:

```
outputs/mt_bench/model_judgment/[JUDGE_MODEL]_[MODE].jsonl
```

Sources: [eval_mt_bench.py:242-249]()

## Integration with MoA

MT-Bench is particularly valuable for evaluating MoA models because:

1. It tests multi-turn capabilities, which is important for conversational agents
2. It covers diverse question categories, allowing for comprehensive assessment
3. The reference model approach in MoA can be evaluated with multiple rounds of refinement

To evaluate an MoA model with MT-Bench, use the reference models parameter to specify the models used in the first layer:

```bash
python generate_for_mt_bench.py \
  --model "your-aggregator-model" \
  --reference-models "model1,model2,model3,model4" \
  --rounds 1
```

Sources: [generate_for_mt_bench.py:107-139]()

## Implementation Details

The benchmark implementation relies on FastChat's LLM Judge framework, which provides the infrastructure for model evaluation. Key dependencies include:

- FastChat's question loading and judge prompting system
- ThreadPoolExecutor for parallel API calls
- JSON handling for data processing

The integration with MoA is achieved through the reference model mechanism, which allows multiple models' outputs to be aggregated by an aggregator model.

Sources: [generate_for_mt_bench.py:40-46](), [eval_mt_bench.py:12-24]()

---

# Page: FLASK Benchmark

# FLASK Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/alpaca_and_mtbench.png](assets/alpaca_and_mtbench.png)
- [assets/flask.png](assets/flask.png)
- [generate_for_flask.py](generate_for_flask.py)

</details>



## Purpose and Scope

This document describes the FLASK (Feedback Loop Assessment System of Knowledge) benchmark and how it's integrated with the MoA (Mixture-of-Agents) system. FLASK is one of three benchmarks used to evaluate MoA's performance, alongside AlpacaEval (see [AlpacaEval Benchmark](#4.1)) and MT-Bench (see [MT-Bench Benchmark](#4.2)). This document covers the FLASK benchmark structure, how to run evaluations using FLASK, and how to interpret the results.

## FLASK Benchmark Overview

FLASK is a benchmark designed to evaluate language models on various complex tasks. The MoA repository implements tools to evaluate models using this benchmark through a dedicated generation script.

### FLASK Dataset Structure

The FLASK evaluation dataset is stored in a JSONL file format, with each line containing a JSON object representing an evaluation task. Each task includes:

- An index identifier (`idx`)
- An instruction prompt (`instruction`) 

The dataset covers a diverse range of tasks that test models' abilities to handle complex reasoning, factual knowledge, and instruction following.

```mermaid
graph TD
    subgraph "FLASK Dataset"
        FLASKFile["FLASK/evaluation_set/flask_evaluation.jsonl"]
        FLASKFile --> Task1["Task 1: {idx, instruction}"]
        FLASKFile --> Task2["Task 2: {idx, instruction}"]
        FLASKFile --> TaskN["Task N: {idx, instruction}"]
    end
```

Sources: [generate_for_flask.py:105-111]()

## Running FLASK Evaluations

FLASK evaluations in the MoA system are performed using the `generate_for_flask.py` script, which takes a model and generates responses for all tasks in the FLASK evaluation set.

### Evaluation Process Flow

The evaluation process has several components:

```mermaid
flowchart TD
    Start["Start FLASK Evaluation"] --> Load["Load FLASK Evaluation Set"]
    Load --> HasRefs{"Reference Paths\nProvided?"}
    HasRefs -- "Yes" --> LoadRefs["Load Reference Responses"]
    HasRefs -- "No" --> CheckRefModels{"Reference Models\nProvided?"}
    CheckRefModels -- "Yes" --> GenRefs["Generate Reference Responses"]
    CheckRefModels -- "No" --> Skip["Skip References"]
    LoadRefs --> Map["Map Process Function to Each Task"]
    GenRefs --> Map
    Skip --> Map
    Map --> Generate["Generate Responses\nwith Target Model"]
    Generate --> Save["Save Results to Output Path"]
    Save --> End["End FLASK Evaluation"]
```

Sources: [generate_for_flask.py:83-163]()

### Command-Line Interface

The FLASK evaluation script provides a command-line interface with the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | The target model to evaluate | [Required] |
| `output_path` | Path to save the evaluation results | [Required] |
| `reference_paths` | Comma-separated list of paths to reference responses | None |
| `reference_models` | Comma-separated list of models to generate reference responses | None |
| `temperature` | Sampling temperature for generation | 0.7 |
| `max_tokens` | Maximum number of tokens to generate | 2048 |
| `rounds` | Number of rounds for collecting reference responses | 1 |
| `num_proc` | Number of parallel processes | 16 |
| `provider` | Model provider ("together" or "openai") | "together" |

Example usage:

```bash
python generate_for_flask.py \
  --model="together/llama-2-70b-chat" \
  --output_path="results/llama_flask_results.json" \
  --reference_models="together/llama-2-7b-chat,together/falcon-40b-instruct" \
  --temperature=0.7 \
  --rounds=1
```

Sources: [generate_for_flask.py:83-93]()

## Integration with MoA

FLASK benchmark is integrated into the MoA system as part of the evaluation framework to assess model performance.

### MoA Evaluation with FLASK

```mermaid
graph TD
    MoA["MoA System"] --> Evaluation["Evaluation Framework"]
    Evaluation --> FLASK["FLASK Benchmark"]
    
    subgraph "FLASK Evaluation"
        ScriptFile["generate_for_flask.py"]
        DataFile["FLASK/evaluation_set/flask_evaluation.jsonl"]
        RefModels["Reference Models"]
        TargetModel["Target Model"]
        Results["Evaluation Results"]
        
        ScriptFile --> DataFile
        ScriptFile --> RefModels
        ScriptFile --> TargetModel
        DataFile --> GenerateResponses["Generate Responses"]
        RefModels --> GenerateResponses
        TargetModel --> GenerateResponses
        GenerateResponses --> Results
    end
```

Sources: [generate_for_flask.py]()

### Response Generation Process

The response generation process for FLASK involves multiple steps, particularly when reference models are used:

```mermaid
sequenceDiagram
    participant Script as "generate_for_flask.py"
    participant RefModels as "Reference Models"
    participant TargetModel as "Target Model"
    participant Utils as "utils.py Functions"
    
    Script->>Utils: Load FLASK evaluation tasks
    
    loop For each task
        alt Reference models provided
            Script->>RefModels: Request reference responses
            loop For each reference model
                RefModels->>Utils: generate_with_references()
                Utils->>RefModels: Return reference response
            end
            RefModels->>Script: Collect all reference responses
        end
        
        Script->>TargetModel: Request response with references
        TargetModel->>Utils: generate_with_references()
        Utils->>TargetModel: Return final response
        TargetModel->>Script: Return response for task
    end
    
    Script->>Script: Save all responses to output path
```

Sources: [generate_for_flask.py:16-80]()

## Response Generation Details

The core of the FLASK evaluation is the `process_fn` function, which handles generation of responses for each task:

1. It determines whether to use OpenAI or Together API based on the provider
2. It constructs messages from the input task
3. If reference models are provided but references aren't already available:
   - It collects reference responses from each reference model
   - It can collect references in multiple rounds if specified
4. It generates the final output using the target model and any available references

### Reference-Augmented Generation

A key feature of MoA's FLASK evaluation is the ability to use reference model outputs to enhance the target model's responses. This is implemented through:

```mermaid
graph LR
    subgraph "Reference-Augmented Generation"
        Task["Task"] --> RefModels["Reference Models"]
        Task --> TargetModel["Target Model"]
        RefModels --> Responses["Reference Responses"]
        Responses --> TargetModel
        TargetModel --> Output["Final Output"]
    end
```

The `generate_with_references` function passes both the original task and reference responses to the target model, allowing it to synthesize a better response based on multiple sources.

Sources: [generate_for_flask.py:38-70](), [generate_for_flask.py:71-76]()

## Result Interpretation

The output of the FLASK evaluation is saved as a JSON file, containing:

- The question ID
- The original prompt text
- The generated response

These results can then be used for:

1. Qualitative assessment of model responses
2. Automated scoring with FLASK evaluation metrics
3. Comparison between different models or model configurations
4. Evaluating the impact of using reference models in the MoA architecture

The evaluation results help determine the effectiveness of the MoA architecture in handling complex tasks from the FLASK benchmark.

## Code Structure

The main components involved in FLASK evaluation are:

```mermaid
graph TD
    MainScript["generate_for_flask.py"] -->|imports| Utils["utils.py"]
    MainScript --> ProcessFn["process_fn()"]
    MainScript --> MainFn["main()"]
    ProcessFn -->|uses| GenerateFn["generate_fn"]
    ProcessFn -->|calls| GenerateWithRefs["generate_with_references()"]
    Utils -->|provides| GenerateTogether["generate_together()"]
    Utils -->|provides| GenerateOpenAI["generate_openai()"]
    Utils -->|provides| GenerateWithRefs
    GenerateFn -->|selects| GenerateTogether
    GenerateFn -->|selects| GenerateOpenAI
```

Sources: [generate_for_flask.py:1-13](), [generate_for_flask.py:16-80]()

## Running a Complete FLASK Evaluation

To run a complete FLASK evaluation with the MoA system:

1. Decide on the target model to evaluate
2. Optionally, select reference models to enhance generation
3. Run the `generate_for_flask.py` script with appropriate parameters
4. Analyze the resulting JSON output file

The evaluation results can be used to compare different configurations of the MoA system or to benchmark against other models.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing dependencies, configuring API keys, and setting up the Mixture-of-Agents (MoA) system for use. It covers the basic requirements for running the different MoA implementations as well as the evaluation benchmarks.

For information about the core architecture of MoA, see [Core Architecture](#2). For details on running the interactive demo, see [Interactive Demo](#3).

## System Requirements

MoA is a Python-based system that requires:
- Python 3.7 or higher
- Access to Together AI API (required for all examples)
- Access to OpenAI API (optional, required only for certain evaluations)

## Installation Steps

```mermaid
graph TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Configure API Keys"]
    C --> D["Choose MoA Implementation"]
    D --> E1["Basic MoA"]
    D --> E2["Advanced MoA"]
    D --> E3["Interactive CLI Demo"]
    D --> E4["Evaluation Benchmarks"]
    E4 --> F1["AlpacaEval"]
    E4 --> F2["MT-Bench"]
    E4 --> F3["FLASK"]
```

### 1. Clone the Repository

Clone the MoA repository to your local machine using git:

```
git clone https://github.com/togethercomputer/MoA.git
cd MoA
```

### 2. Install Dependencies

Install the required Python packages using pip:

```
pip install -r requirements.txt
```

The main dependencies include:

| Package | Purpose |
|---------|---------|
| openai | Interaction with OpenAI API |
| fire | Command-line interfaces |
| loguru | Logging functionality |
| datasets | Data handling for evaluations |
| typer | CLI application building |
| rich | Rich text formatting in terminal |

Sources: [requirements.txt:1-6]()

### 3. Configure API Keys

MoA requires API keys to function properly. The primary requirement is a Together API key.

#### Together API Key

1. Obtain your API key from [Together AI](https://api.together.xyz/settings/api-keys)
2. Export the key as an environment variable:

```
export TOGETHER_API_KEY=your_together_api_key
```

#### OpenAI API Key (Optional)

Required only for certain evaluation benchmarks:

```
export OPENAI_API_KEY=your_openai_api_key
```

```mermaid
graph TD
    subgraph "API Keys"
        together["Together API Key"]
        openai["OpenAI API Key"]
    end
    
    subgraph "MoA Components"
        basic["moa.py: Basic MoA"]
        advanced["advanced-moa.py: Advanced MoA"]
        cli["bot.py: Interactive CLI"]
        eval["Evaluation Scripts"]
    end
    
    together --> basic
    together --> advanced
    together --> cli
    together --> eval
    openai -.-> eval
    
    classDef required fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef optional fill:#f9f9f9,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    
    class together required
    class openai optional
```

Sources: [README.md:32-33](), [README.md:95-97]()

## Running MoA

The MoA repository provides several implementation options, each with its own setup and execution process.

```mermaid
graph LR
    subgraph "MoA Implementation Options"
        basic["Basic MoA (moa.py)"]
        advanced["Advanced MoA (advanced-moa.py)"]
        cli["Interactive CLI (bot.py)"]
    end
    
    subgraph "Evaluation Options"
        alpaca["AlpacaEval (run_eval_alpaca_eval.sh)"]
        mtbench["MT-Bench (run_eval_mt_bench.sh)"]
        flask["FLASK (run_eval_flask.sh)"]
    end
```

### Running Basic MoA Implementation

The basic implementation provides a simple 2-layer MoA with 4 reference models and 1 aggregator model:

1. Ensure your Together API key is exported
2. Run the script:

```
python moa.py
```

This will execute the basic 2-layer MoA implementation with default parameters.

Sources: [README.md:29-33]()

### Running Advanced MoA Implementation

The advanced implementation extends MoA with 3 or more layers for improved performance:

1. Ensure your Together API key is exported
2. Run the script:

```
python advanced-moa.py
```

This will execute the multi-layer MoA implementation with default parameters.

Sources: [README.md:38-43]()

### Running the Interactive CLI Demo

The interactive CLI demo provides a conversational interface to MoA:

1. Ensure your Together API key is exported
2. Run the script:

```
python bot.py
```

Follow the prompts to interact with the MoA system.

#### Optional Configuration Parameters

The CLI demo accepts several optional parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| --aggregator | The primary model for response generation | --aggregator="meta-llama/Llama-3-70b-chat" |
| --reference_models | List of models used as references | --reference_models="meta-llama/Llama-3-8b-chat,mistralai/Mixtral-8x7B-Instruct-v0.1" |
| --temperature | Controls response randomness | --temperature=0.7 |
| --max_tokens | Maximum tokens in the response | --max_tokens=1024 |
| --rounds | Number of refinement rounds | --rounds=2 |
| --num_proc | Number of parallel processes | --num_proc=4 |
| --multi_turn | Enable multi-turn interaction | --multi_turn=True |

Sources: [README.md:51-74]()

## Setting Up Evaluation Environment

For running evaluations, additional setup is required.

### Preparation

Install additional dependencies for the evaluation benchmarks:

```
pip install -r requirements.txt
cd alpaca_eval
pip install -e .
cd FastChat
pip install -e ".[model_worker,llm_judge]"
cd ..
```

Ensure both API keys are exported:

```
export TOGETHER_API_KEY=your_together_api_key
export OPENAI_API_KEY=your_openai_api_key
```

Sources: [README.md:85-97]()

### Running Evaluations

Three benchmark evaluations are available:

1. **AlpacaEval 2**:
   ```
   bash run_eval_alpaca_eval.sh
   ```

2. **MT-Bench**:
   ```
   bash run_eval_mt_bench.sh
   ```

3. **FLASK**:
   ```
   bash run_eval_flask.sh
   ```

```mermaid
graph TD
    subgraph "Evaluation Process"
        prep["Preparation Steps"]
        prep --> keys["Configure API Keys"]
        
        keys --> benchmarks["Run Benchmarks"]
        
        benchmarks --> alpaca["AlpacaEval (run_eval_alpaca_eval.sh)"]
        benchmarks --> mtbench["MT-Bench (run_eval_mt_bench.sh)"]
        benchmarks --> flask["FLASK (run_eval_flask.sh)"]
        
        alpaca --> results["Evaluation Results"]
        mtbench --> results
        flask --> results
    end
```

Sources: [README.md:99-121]()

## Troubleshooting

Below are common issues that may arise during installation and setup:

- **API Key Not Recognized**: Ensure that the environment variables are properly exported. You may need to add them to your profile configuration file (e.g., `.bashrc` or `.bash_profile`) for persistence.

- **Package Installation Failures**: Ensure you have the correct Python version and pip is up to date (`pip install --upgrade pip`).

- **Parallel Processing Issues**: If you encounter errors with parallel processing, try lowering the `--num_proc` value when running the interactive CLI.

Sources: [README.md:29-121]()

---

# Page: License Information

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides detailed information about the licensing terms and conditions that govern the MoA (Mixture-of-Agents) repository. Understanding these licenses is essential for users who intend to use, modify, distribute, or contribute to the MoA codebase.

## License Overview

The MoA repository uses a dual-licensing approach:

1. The main codebase is licensed under the **Apache License 2.0**
2. Training code components are licensed under the **MIT License**

```mermaid
graph TD
    subgraph "MoA Repository"
        subgraph "Main Codebase"
            direction LR
            core["Core Components"] 
            utils["Utility Functions"]
            demo["Interactive Demo"]
            eval["Evaluation Framework"]
        end
        
        subgraph "Training Code"
            direction LR
            train["Training Components"]
        end
    end
    
    apache["Apache License 2.0"] --> core
    apache --> utils
    apache --> demo
    apache --> eval
    
    mit["MIT License"] --> train
```

Sources: [LICENSE:1-203](), [LICENSE:204-224]()

## Apache License 2.0 (Main Codebase)

The primary components of the MoA repository, including the core implementation files, utilities, interactive demo, and evaluation framework, are licensed under the Apache License 2.0.

### Key Permissions

The Apache License 2.0 grants users the following rights:

| Permission | Description |
|------------|-------------|
| Use | Right to use the software for any purpose |
| Modification | Right to modify the software |
| Distribution | Right to distribute original or modified versions |
| Sublicensing | Right to apply different license terms to your modifications |
| Patent Use | Express grant of patent rights from contributors |

### Key Conditions

Using the Apache-licensed portions of MoA requires compliance with these conditions:

| Condition | Requirement |
|-----------|-------------|
| License Notice | Include a copy of the license with any distribution |
| State Changes | Include notices of any changes you made to files |
| Retain Attributions | Retain all copyright, patent, and attribution notices |
| Include NOTICE | If a NOTICE file exists, include its contents with distributions |

### Components Covered by Apache License 2.0

```mermaid
graph LR
    subgraph "Apache License 2.0 Coverage"
        direction TB
        moa["moa.py: Basic 2-layer MoA"]
        advanced["advanced-moa.py: Multi-layer MoA"]
        utilities["utils.py: Generation Utilities"]
        interactive["bot.py: Interactive CLI Demo"]
        eval["Evaluation Scripts"]
    end
```

Sources: [LICENSE:1-203]()

## MIT License (Training Code)

Training code components within the MoA repository are licensed under the MIT License, which is more permissive than the Apache License 2.0.

### Key Permissions and Conditions

| Permission | Description |
|------------|-------------|
| Commercial Use | May use the software for commercial purposes |
| Modification | May modify the software |
| Distribution | May distribute original or modified versions |
| Private Use | May use and modify the software privately |

| Condition | Requirement |
|-----------|-------------|
| License Notice | Include the original license and copyright notice with any distribution |

### Liability and Warranty

The MIT License explicitly states that the software is provided "AS IS", without warranty of any kind, and the authors or copyright holders cannot be held liable for any claims or damages.

Sources: [LICENSE:204-224]()

## License Compliance Guidelines

### Using MoA in Your Projects

When incorporating MoA into your own projects:

1. **For Apache-licensed components:**
   - Include a copy of the Apache License 2.0
   - State any modifications you've made to the files
   - Retain all copyright, patent, and attribution notices

2. **For MIT-licensed training code:**
   - Include the MIT license text and copyright notice

### Contributing to MoA

When contributing to the MoA repository:

1. Ensure your contributions comply with the appropriate license based on which part of the codebase you're modifying
2. By submitting contributions, you agree that your work will be licensed under the same terms as the files you're modifying

```mermaid
flowchart TD
    start["Want to use MoA?"]
    purpose{"What for?"}
    mainCode["Use Main Codebase"]
    trainCode["Use Training Code"]
    apacheLicense["Follow Apache License 2.0 Requirements"]
    mitLicense["Follow MIT License Requirements"]
    
    start --> purpose
    purpose -->|"Core Components, Utils, Demo, or Evaluation"| mainCode
    purpose -->|"Training Components"| trainCode
    mainCode --> apacheLicense
    trainCode --> mitLicense
    
    apacheLicense --> compliance["License Compliance"]
    mitLicense --> compliance
```

Sources: [LICENSE:1-224]()

## License Text References

The full text of both licenses can be found in the [LICENSE]() file at the root of the repository:

- Apache License 2.0: [LICENSE:1-203]()
- MIT License for training code: [LICENSE:204-224]()

It's recommended to review these licenses in full before using or contributing to the MoA repository.