<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/nlp_course · page 4 Special Topics · fetched 2026-11-19 -->

# Special Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the supplementary topics that extend the core NLP curriculum. The Special Topics section covers advanced techniques and methodologies that build upon the foundational concepts and address specialized aspects of NLP systems. These topics are designed to provide practical applications and optimizations for real-world NLP scenarios.

The Special Topics include Domain Adaptation, Efficient Inference, and Retrieval Augmented Generation. These areas represent cutting-edge developments in NLP that address specific challenges encountered when deploying language models in production environments.

For core NLP fundamentals, see [Core NLP Fundamentals](#2). For advanced techniques like transfer learning and large language models, see [Advanced NLP Techniques](#3).

Sources: [README.md:46-55]()

## Domain Adaptation

Domain Adaptation addresses the challenge of adapting NLP models trained on one domain to perform effectively on data from a different domain. This is particularly important in real-world applications where training data often comes from domains different from the target application domain.

### Key Domain Adaptation Methods

```mermaid
flowchart TD
    subgraph "Domain_Adaptation_Methods"
        A["domainAdaptation"] --> B["reweighting"]
        A --> C["proxyLabels"]
        A --> D["adversarialDA"]
    end
    
    subgraph "Applications"
        E["namedEntityRecognition"]
        F["textClassification"]
    end
    
    B & C & D --> E
    B & C & D --> F
    
    subgraph "Implementation"
        G["BERT_finetuning"]
        H["domainClassifier"]
    end
    
    D --> H
    A --> G
```

The course covers three primary methods for domain adaptation:

1. **Reweighting**: Adjusts the importance of training samples based on their similarity to the target domain
2. **Proxy Labels**: Generates pseudo-labels for unlabeled target domain data to supplement training
3. **Adversarial Domain Adaptation**: Trains the model to be domain-invariant by including an adversarial domain classifier

The domain adaptation techniques are applied primarily to Named Entity Recognition tasks, demonstrating how models can maintain performance when applied to texts from different domains (e.g., news articles vs. scientific papers).

The implementation involves fine-tuning BERT models with domain adaptation strategies, allowing for better transfer of knowledge between domains.

Sources: [README.md:46-48]()

## Efficient Inference

Efficient Inference techniques address the computational challenges of deploying large language models in resource-constrained environments. As language models grow in size, these optimization methods become critical for practical applications.

### Quantization Methods

```mermaid
flowchart TD
    subgraph "quantizationMethods"
        A["modelQuantization"] --> B["roundToNearest"]
        A --> C["GPTQ"]
        A --> D["QUIK"]
    end
    
    subgraph "bitRepresentation"
        E["4bit"]
        F["8bit"]
    end
    
    B & C & D --> E
    B & C & D --> F
    
    subgraph "benefits"
        G["memorySavings"]
        H["speedImprovement"]
    end
    
    E & F --> G
    E & F --> H
    
    subgraph "implementation"
        I["RTN_GPTQ_implementation"]
        J["LLM_7B_models"]
    end
    
    A --> I
    I --> J
```

The quantization methods covered in the course include:

1. **Round-To-Nearest (RTN)**: A simple quantization technique that rounds floating-point values to the nearest representable value in the quantized space
2. **GPTQ**: A more sophisticated quantization approach designed specifically for transformer-based language models
3. **QUIK**: An advanced quantization technique that further optimizes model weights

These techniques allow for representing model weights and activations using 4-bit or 8-bit precision instead of the standard 32-bit floating-point format, resulting in significant memory savings and inference speed improvements.

### Other Optimization Techniques

Beyond quantization, the course covers additional optimization approaches:

- **Sparsification**: Reducing the number of non-zero parameters in the model
- **ACT (Adaptive Computation Time)**: Dynamically adjusting the amount of computation based on input complexity
- **Deployment Strategies**: Including containerization for easier deployment
- **Speculative Decoding**: A technique to accelerate generation by predicting multiple tokens in parallel

The practical component involves implementing RTN and GPTQ quantization methods for 4-bit compression of Large Language Models, enabling 7B parameter models to run efficiently on consumer-grade GPUs.

Sources: [README.md:50-52]()

## Retrieval Augmented Generation

Retrieval Augmented Generation (RAG) combines the generative capabilities of language models with the ability to retrieve and incorporate external knowledge, enhancing response accuracy and factuality.

### RAG Architecture and Components

```mermaid
flowchart LR
    subgraph "RAG_System"
        A["retrievalAugmentedGeneration"] --> B["documentRetrieval"]
        A --> C["languageModel"]
        B --> D["relevanceScoring"]
        D --> E["contextIntegration"]
        E --> C
    end
    
    subgraph "retrievalMethods"
        F["tokenLevelRetrieval"]
        G["KNNLM"]
        H["denseRetrieval"]
    end
    
    B --> F & G & H
    
    subgraph "tools"
        I["langchain"]
        J["HF_Agents"]
    end
    
    A --> I & J
    
    subgraph "models"
        K["RETRO"]
    end
    
    A --> K
```

The key components of Retrieval Augmented Generation systems include:

1. **Token-level Retrieval**: Retrieving relevant information at the token level during text generation
2. **KNNLM**: K-nearest neighbors language models that integrate retrieval directly into the language modeling process
3. **Dense Retrieval**: Using dense vector representations to retrieve relevant documents or passages
4. **RETRO**: A retrieval-enhanced transformer model architecture

The course explores how these approaches can be implemented using tools like:
- **Langchain**: A framework for developing applications with LLMs through composability
- **Hugging Face Agents**: Tools for creating task-driven autonomous agents powered by LLMs

RAG techniques significantly improve language models' ability to access and incorporate factual information, reducing hallucinations and improving response quality for knowledge-intensive tasks like question answering.

Sources: [README.md:54-55]()

## Integration with Core Curriculum

The Special Topics build upon and extend the core NLP curriculum, particularly connecting to advanced techniques covered in the later weeks of the course.

```mermaid
flowchart TD
    subgraph "Core_Fundamentals"
        A["wordEmbeddings"]
        B["textClassification"]
        C["languageModeling"]
        D["seq2seqAttention"]
    end
    
    subgraph "Advanced_Techniques"
        E["transferLearning"]
        F["LLMsPrompting"]
        G["PEFT"]
        H["RLHF"]
    end
    
    subgraph "Special_Topics"
        I["domainAdaptation"]
        J["efficientInference"]
        K["retrievalAugmentedGeneration"]
    end
    
    A --> B --> C --> D --> E --> F --> G --> H
    
    E --> I
    F --> J
    F --> K
    
    I --> G
    J --> F
    K --> F
```

The diagram illustrates how the Special Topics connect to and extend the core curriculum:

- **Domain Adaptation** builds upon Transfer Learning techniques, applying them to domain-specific challenges
- **Efficient Inference** addresses practical deployment concerns for Large Language Models
- **Retrieval Augmented Generation** enhances LLM capabilities with external knowledge retrieval

These topics represent practical applications and optimizations of the theoretical concepts covered in the main course track, preparing students for real-world NLP system implementation.

Sources: [README.md:29-55]()

## Practical Implementation and Resources

Each Special Topic includes practical components that allow students to implement and experiment with the techniques covered:

| Topic | Practical Component | Location | Key Techniques |
|-------|---------------------|----------|----------------|
| Domain Adaptation | Optional homework: implement domain adaptation when fine-tuning BERT models | ./week_extra/domain_adaptation | Reweighting, Proxy Labels, Adversarial Domain Adaptation |
| Efficient Inference | Practice: implement RTN and GPTQ for 4-bit LLM quantization | ./week10_efficiency | Quantization, Sparsification, Adaptive Computation Time |
| Retrieval Augmented Generation | Guest lecture materials on integrating retrieval with LMs | ./week_extra/retrieval | KNNLM, RAG, RETRO, Langchain, HF Agents |

These practical exercises provide hands-on experience with implementing cutting-edge NLP techniques, bridging the gap between theoretical understanding and practical application.

Sources: [README.md:46-55]()

---

