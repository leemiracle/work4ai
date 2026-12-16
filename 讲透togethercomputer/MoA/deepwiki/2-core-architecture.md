<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/MoA · page 2 Core Architecture · fetched 2026-12-02 -->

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

