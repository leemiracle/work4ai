<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 5 Generation Techniques · fetched 2026-11-19 -->

# Generation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/Chapter 6 - Prompt Engineering.ipynb](chapter06/Chapter 6 - Prompt Engineering.ipynb)
- [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb](chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb)

</details>



## Purpose and Scope

This document provides an overview of the various techniques used for text generation with Large Language Models (LLMs) in the Hands-On Large Language Models codebase. Generation techniques encompass the methods, strategies, and parameters used to control how LLMs produce text output from given inputs. This page serves as a high-level introduction to generation approaches, while more detailed implementations are covered in the child pages [Prompt Engineering](#5.1) and [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:9-10](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:9-10]()

## Generation Pipeline Overview

Text generation with LLMs follows a structured pipeline that transforms user input into model output. The generation process requires attention to several key components that affect the quality, relevance, and style of the generated text.

```mermaid
flowchart LR
    subgraph "Input Processing"
        Input["User Input"] --> Tokenization["AutoTokenizer"]
        Tokenization --> PromptTemplate["apply_chat_template()"]
    end
    
    subgraph "Generation Parameters"
        Temperature["temperature"]
        TopP["top_p"]
        MaxTokens["max_new_tokens"]
    end
    
    subgraph "Model Inference"
        PromptTemplate --> ModelProcessing["AutoModelForCausalLM"]
        Temperature --> ModelProcessing
        TopP --> ModelProcessing
        MaxTokens --> ModelProcessing
        ModelProcessing --> TokenGeneration["pipeline('text-generation')"]
        TokenGeneration --> Output["Generated Text"]
    end
    
    subgraph "Advanced Techniques"
        CoT["Chain-of-Thought"]
        LangChain["LangChain Chains"]
        CoT --> ModelProcessing
        LangChain --> TokenGeneration
    end
```

The generation pipeline involves several stages:

1.  **Input Processing**: Converting user input to model-ready format using `AutoTokenizer` [chapter06/Chapter 6 - Prompt Engineering.ipynb:147-147]().
2.  **Generation Parameters**: Setting controls that influence text generation behavior like `do_sample` and `max_new_tokens` [chapter06/Chapter 6 - Prompt Engineering.ipynb:155-156]().
3.  **Model Inference**: Running the input through the model using `pipeline` or `llm.invoke()` [chapter06/Chapter 6 - Prompt Engineering.ipynb:150-157](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:133-133]().
4.  **Advanced Techniques**: Applying specialized methods to improve generation quality, such as using `PromptTemplate` and `LlamaCpp` [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:83-93](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:153-162]().

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:137-158](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:83-93]()

## Key Generation Parameters

Generation parameters provide fine-grained control over how models generate text. These parameters affect aspects like creativity, coherence, and predictability of the output.

| Parameter | Description | Code Parameter | Effect |
| :--- | :--- | :--- | :--- |
| Temperature | Controls randomness | `temperature=` | Higher values (e.g., 1.0) produce more creative responses; lower values produce more deterministic responses |
| Top-p (nucleus sampling) | Filters low-probability tokens | `top_p=` | Lower values reduce randomness by selecting from only the highest probability tokens |
| Max tokens | Limits output length | `max_new_tokens=` | Sets the maximum number of tokens to generate |
| Sampling | Enables token sampling | `do_sample=` | When `True`, enables probabilistic sampling; when `False`, uses greedy decoding |

In the codebase, these parameters are used with `pipeline` as shown below:

```python
pipe = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    return_full_text=False,
    max_new_tokens=500,
    do_sample=False,
)
```

For details on how these parameters influence decoding strategies, see [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:149-157](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:274-278](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:309-313]()

## Prompt Construction Techniques

Prompts are the instructions given to LLMs that guide the generation process. Effective prompt construction is essential for obtaining desired outputs.

```mermaid
flowchart TD
    subgraph "PromptComponents"
        Persona["Persona Definition"]
        Instruction["Clear Instructions"]
        Context["Contextual Information"]
        DataFormat["Output Format Specification"]
        Data["Input Data"]
    end
    
    subgraph "Pipeline"
        Persona & Instruction & Context & DataFormat & Data --> FullPrompt["PromptTemplate"]
        FullPrompt --> Invoke["llm.invoke() / basic_chain.invoke()"]
        Invoke --> Output["Generated Text"]
    end
    
    subgraph "PromptTypes"
        ZeroShot["Zero-Shot"]
        FewShot["Few-Shot"]
        CoT["Chain-of-Thought"]
        
        ZeroShot & FewShot & CoT --> PromptTechniques["Prompt Engineering Strategies"]
        PromptTechniques --> FullPrompt
    end
```

The codebase demonstrates various prompt construction techniques:

1.  **Simple Prompts**: Basic single-instruction prompts passed via `messages` [chapter06/Chapter 6 - Prompt Engineering.ipynb:197-204]().
2.  **Complex Structured Prompts**: Combining persona, context, and formatting instructions [chapter06/Chapter 6 - Prompt Engineering.ipynb:380-391]().
3.  **In-Context Learning**: Providing examples (One-shot/Few-shot) to guide the model [chapter06/Chapter 6 - Prompt Engineering.ipynb:538-552]().
4.  **Prompt Templates**: Using `langchain.PromptTemplate` to create reusable structures with variables like `{input_prompt}` [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:153-162]().

For details on crafting effective prompts, see [Prompt Engineering](#5.1).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:197-204](), [chapter06/Chapter 6 - Prompt Engineering.ipynb:538-552](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:153-162]()

## Reasoning and Tool-Augmented Generation

Beyond simple text generation, LLMs can be guided through complex reasoning tasks or augmented with external tools.

*   **Reasoning Techniques**: Methods like **Chain-of-Thought (CoT)** encourage the model to generate intermediate steps before reaching a final answer [chapter06/Chapter 6 - Prompt Engineering.ipynb:783-792]().
*   **Chains**: Using LangChain to link prompts and models together (`basic_chain = prompt | llm`) [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:173-173]().
*   **Agents and Tools**: Augmenting LLMs with capabilities like search (e.g., `DuckDuckGoSearchRun`) to access real-time information [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:50-50]().

For details on agents and tool integration, see [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:783-792](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:173-173]()

## Relationship to Other Components

Generation techniques form a bridge between the foundational model capabilities and practical applications.

```mermaid
flowchart TD
    subgraph "Foundational Models"
        Phi3["Phi-3-mini"]
        LlamaCpp["LlamaCpp (GGUF)"]
    end
    
    subgraph "Generation Techniques"
        PE["Prompt Engineering\n(Zero-shot, Few-shot)"]
        ATG["Advanced Generation\n(Chains, Memory, Agents)"]
    end
    
    subgraph "Applications"
        RAG["RAG Pipelines"]
        Agents["Tool-Augmented Agents"]
    end
    
    Phi3 --> PE
    LlamaCpp --> ATG
    PE --> RAG
    ATG --> Agents
```

Generation techniques build upon model fundamentals (covered in [Foundational Concepts](#3)) and enable various applications (covered in [Basic Applications](#4) and [Advanced Applications](#6)).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:141-146](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:86-93]()

## Summary

Generation techniques represent the interface between a raw language model and a functional AI system. They encompass:

1.  **Decoding Controls**: Managing how the model selects tokens via `temperature`, `top_p`, and `do_sample`.
2.  **Prompt Engineering**: Structuring instructions to maximize model performance.
3.  **Advanced Tooling**: Using frameworks like LangChain to manage state, memory, and external tool access.

For detailed strategies on guiding model output, refer to [Prompt Engineering](#5.1). For information on complex chains and agents, refer to [Advanced Text Generation](#5.2).

Sources: [chapter06/Chapter 6 - Prompt Engineering.ipynb:1-25](), [chapter07/Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb:1-25]()

---

