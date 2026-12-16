# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to InternLM, a multilingual large language model with 104B parameters. It explains what InternLM is, its key features, technical architecture, and intended applications. For detailed information about the model architecture, see [Model Architecture](#2), and for training methodology details, see [Training Methodology](#3).

## What is InternLM?

InternLM is a state-of-the-art multilingual large language model (LLM) jointly developed by Shanghai AI Lab and SenseTime (with equal contribution), in collaboration with the Chinese University of Hong Kong, Fudan University, and Shanghai Jiao Tong University. The model contains 104 billion parameters and has been pre-trained on a massive corpus of 1.6 trillion tokens using a multi-phase progressive process, followed by fine-tuning to align with human preferences.

**Key Organizational Structure**

```mermaid
graph TB
    subgraph "Primary Development"
        ShAI["Shanghai AI Lab"]
        ST["SenseTime"]
    end
    
    subgraph "Collaborative Partners"
        CUHK["Chinese University of Hong Kong"]
        FU["Fudan University"]
        SJTU["Shanghai Jiao Tong University"]
    end
    
    ShAI --- InternLM
    ST --- InternLM
    CUHK --> InternLM
    FU --> InternLM
    SJTU --> InternLM
    
    InternLM["InternLM 104B"]
```

Sources: [README.md:3-3]()

## System Architecture Overview

InternLM consists of several interconnected components that work together to deliver a powerful language model. The system is built around a transformer-based architecture, enhanced with specialized training and evaluation capabilities.

**InternLM System Components**

```mermaid
graph TD
    subgraph "InternLM System"
        ModelArch["Model Architecture<br>(104B Parameters)"] --> Training
        Training["Training Pipeline<br>(Uniscale-LLM)"] --> Evaluation
        Evaluation["Evaluation Framework"]
    end
    
    subgraph "Data Processing"
        Corpus["1.6T Token Corpus"] --> Preprocess["Preprocessing"]
        Preprocess --> Training
    end
    
    subgraph "Benchmarking"
        Evaluation --> CompBench["Comprehensive Benchmarks<br>(MMLU, AGIEval, C-Eval, GAOKAO)"]
        Evaluation --> SpecBench["Specific Benchmarks<br>(Knowledge, Math, Coding, etc.)"]
    end
```

Sources: [README.md:12-13]()

## Key Features and Capabilities

InternLM demonstrates exceptional performance across a wide range of tasks and benchmarks:

| Feature Area | Capabilities | Benchmarks |
|--------------|--------------|------------|
| Knowledge Understanding | Comprehensive knowledge across domains | TriviaQA, NaturalQuestions |
| Reading Comprehension | Processing and understanding text | RACE |
| Mathematics | Solving complex mathematical problems | GSM8k, MATH |
| Coding | Code generation and understanding | HumanEval, MBP |
| Chinese Language | Strong Chinese language and cultural understanding | C-Eval, GAOKAO-Bench, CLUE, FewCLUE |
| Comprehensive Abilities | Performance on human-level exams | MMLU, AGIEval |

The model particularly excels at comprehensive exams designed for humans, outperforming many existing models including open-source alternatives and achieving competitive results compared to ChatGPT.

Sources: [README.md:13-13](), [README.md:71-77]()

## Training Methodology

InternLM was developed using a sophisticated training pipeline powered by the Uniscale-LLM training system, specifically designed for efficient large language model training.

**Training Pipeline**

```mermaid
flowchart LR
    data["1.6T Tokens<br>Corpus"] --> pretraining["Pre-training<br>Multi-phase Progressive"]
    pretraining --> model["InternLM Base Model"]
    model --> finetuning["Fine-tuning<br>Human Alignment"]
    finetuning --> finalmodel["InternLM 104B<br>Final Model"]
    
    UniscaleLLM["Uniscale-LLM<br>Training System"] -.-> pretraining
    UniscaleLLM -.-> finetuning
```

Sources: [README.md:13-13]()

## Evaluation Framework

InternLM undergoes rigorous evaluation across multiple benchmarks to assess its capabilities comprehensively. The evaluation framework is structured to test both general language understanding and specific capabilities.

**Evaluation Structure**

```mermaid
graph TD
    InternLM["InternLM 104B Model"] --> Eval["Evaluation Process"]
    
    subgraph "Comprehensive Benchmarks"
        Eval --> MMLU["MMLU<br>Multi-task Language Understanding"]
        Eval --> AGIEval["AGIEval<br>Human-oriented Exams"]
        Eval --> CEval["C-Eval<br>Chinese Evaluation Suite"]
        Eval --> Gaokao["GAOKAO-Bench<br>Chinese College Entrance Exams"]
    end
    
    subgraph "Specific Capability Benchmarks"
        Eval --> Knowledge["Knowledge QA<br>TriviaQA, NaturalQuestions"]
        Eval --> Reading["Reading Comprehension<br>RACE"]
        Eval --> ChineseUnd["Chinese Understanding<br>CLUE, FewCLUE"]
        Eval --> Mathematics["Mathematics<br>GSM8k, MATH"]
        Eval --> CodingSkills["Coding<br>HumanEval, MBP"]
    end
```

Sources: [README.md:23-77]()

### Comprehensive Exams Performance

InternLM has been extensively tested on four major comprehensive exam benchmarks:

1. **MMLU**: A multi-task benchmark based on US exams, covering mathematics, science, humanities, and social sciences
2. **AGIEval**: A benchmark of human-oriented exams from both China and the US, including professional qualification exams
3. **C-Eval**: A comprehensive Chinese language benchmark with 14,000 questions across 52 subjects
4. **GAOKAO-Bench**: A benchmark based on Chinese college entrance exams with various question types

These benchmarks serve as important indicators of the model's general capabilities and human-level reasoning abilities. For detailed results on these benchmarks, see [Evaluation Framework](#4).

Sources: [README.md:26-44]()

## Intended Applications

Based on its capabilities, InternLM is well-suited for a variety of applications:

1. **Multilingual Natural Language Processing**: Particularly strong in both English and Chinese language tasks
2. **Educational Assistance**: Given its performance on academic benchmarks
3. **Knowledge-intensive Applications**: Leveraging its strong performance on knowledge understanding
4. **Code Generation and Programming Support**: Demonstrated by its coding benchmark results
5. **Mathematical Problem Solving**: Shown by performance on math-specific benchmarks
6. **Chinese-oriented Language Applications**: Particularly suitable given its strong Chinese language understanding

InternLM represents a significant advancement in multilingual language models, offering a powerful foundation for various natural language processing applications across multiple domains and languages.

Sources: [README.md:13-13]()

## Technical Resources

A detailed technical report is available that provides comprehensive information about InternLM's architecture, training process, and evaluation results. For more in-depth technical details, see [Technical Resources](#6).

Sources: [README.md:5-5](), [README.md:79-81]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM.pdf](InternLM.pdf)
- [README.md](README.md)

</details>



This page describes the technical architecture of InternLM, a 104B parameter multilingual large language model. For information about how the model was trained, see [Training Methodology](#3) and for details on performance evaluation, see [Evaluation Framework](#4).

## Purpose and Scope

This document outlines the architectural design of InternLM, focusing on its transformer-based structure, component organization, and design decisions that enable its capabilities across diverse tasks. The architecture described here provides the foundation for InternLM's strengths in knowledge understanding, reading comprehension, mathematics, and coding, with particular emphasis on Chinese language processing.

## High-Level Architecture Overview

InternLM is a decoder-only transformer language model with 104 billion parameters. According to the technical documentation, it was pre-trained on a large corpus with 1.6T tokens using a multi-phase progressive process, followed by fine-tuning to align with human preferences.

### Core Architecture Diagram

```mermaid
flowchart TD
    input["Input Text"] --> tokenizer["Tokenizer"]
    tokenizer --> embeddings["TokenEmbeddings"]
    embeddings --> pos["PositionalEncoding"]
    pos --> decoder_stack["TransformerDecoderStack"]
    decoder_stack --> norm["FinalLayerNorm"]
    norm --> lm_head["LMHead"]
    lm_head --> output["Output Probabilities"]
    
    subgraph "TransformerDecoderBlock"
        block_in["Input"] --> ln1["LayerNorm1"]
        ln1 --> self_attn["SelfAttention"]
        block_in --> res1["ResidualConnection"]
        self_attn --> res1
        res1 --> ln2["LayerNorm2"]
        ln2 --> ffn["FeedForwardNetwork"]
        res1 --> res2["ResidualConnection"]
        ffn --> res2
        res2 --> block_out["Output"]
    end
```

Sources: README.md

## Model Scale and Parameters

InternLM features 104 billion parameters, positioning it between models like LLaMA (65B) and GPT-3 (175B). The parameters are likely distributed as follows:

| Component | Parameter Formula | Approximate Count | Percentage |
|-----------|-------------------|-------------------|------------|
| Token Embeddings | vocab_size × hidden_dim | ~2-3B | ~2-3% |
| Self-Attention | num_layers × 4 × hidden_dim² | ~30-40B | ~30-40% |
| Feed-Forward | num_layers × 2 × hidden_dim × ffn_dim | ~55-65B | ~55-65% |
| Layer Normalization | num_layers × 4 × hidden_dim | ~0.1-0.5B | <1% |
| LM Head | hidden_dim × vocab_size | ~2-3B | ~2-3% |

Sources: README.md

## Transformer Block Architecture

### Self-Attention Mechanism

The self-attention mechanism allows the model to weigh the importance of different tokens in the input sequence:

```mermaid
flowchart LR
    hidden["Hidden States"] --> qproj["QueryProjection"]
    hidden --> kproj["KeyProjection"]
    hidden --> vproj["ValueProjection"]
    
    qproj --> q["Queries"]
    kproj --> k["Keys"]
    vproj --> v["Values"]
    
    q --> scores["AttentionScores (Q·K^T/√d)"]
    k --> scores
    scores --> mask["AttentionMask (Causal)"]
    mask --> probs["AttentionProbabilities (softmax)"]
    probs --> weighted["WeightedValues"]
    v --> weighted
    weighted --> output_proj["OutputProjection"]
    output_proj --> attn_output["AttentionOutput"]
```

Sources: README.md

### Feed-Forward Network (FFN)

Each transformer block contains a feed-forward network that processes each position independently:

```mermaid
flowchart LR
    input["Hidden States"] --> fc1["FC1 (hidden_dim → ffn_dim)"]
    fc1 --> activation["ActivationFunction (GELU/SwiGLU)"]
    activation --> fc2["FC2 (ffn_dim → hidden_dim)"]
    fc2 --> output["Processed States"]
```

Sources: README.md

## Model Processing Pipeline

The following sequence diagram illustrates how text flows through the InternLM architecture:

```mermaid
sequenceDiagram
    participant Input as "Input Text"
    participant Tokenizer as "Tokenizer"
    participant Embeddings as "TokenEmbeddings"
    participant PosEnc as "PositionalEncoding"
    participant Blocks as "TransformerBlocks"
    participant LMHead as "LMHead"
    participant Output as "Output Probabilities"
    
    Input->>Tokenizer: Raw text input
    Tokenizer->>Embeddings: Token IDs
    Embeddings->>PosEnc: Embedded vectors
    PosEnc->>Blocks: Position-encoded vectors
    
    loop For each transformer block
        Blocks->>Blocks: Self-attention processing
        Blocks->>Blocks: Feed-forward processing
    end
    
    Blocks->>LMHead: Final hidden states
    LMHead->>Output: Next token probabilities
```

Sources: README.md

## Architecture for Multilingual Support

InternLM is designed with strong multilingual capabilities, with particular emphasis on Chinese language understanding. As stated in the README, the model "demonstrates excellent capability of understanding Chinese language and Chinese culture." This is likely achieved through:

1. A tokenizer optimized for both English and Chinese character sets
2. A robust embedding space that captures semantic relationships across languages
3. Architectural design choices that handle the unique characteristics of different languages
4. Training on a diverse multilingual corpus

Sources: README.md:13

## Progressive Model Architecture

The README mentions that InternLM was trained using a "multi-phase progressive process." This suggests an architectural approach that might involve:

```mermaid
flowchart LR
    initial["InitialPhaseModel"] --> intermediate["IntermediatePhaseModel"]
    intermediate --> final["FinalModel (104B)"]
    final --> aligned["AlignedModel"]
```

This progressive scaling approach likely helped in achieving the model's strong performance across various tasks.

Sources: README.md:13

## Model Capabilities from Architecture

InternLM's architecture enables strong performance across diverse tasks, as demonstrated by its results on various benchmarks mentioned in the README:

1. **Comprehensive Exams**: MMLU, AGIEval, C-Eval, and GAOKAO-Bench
2. **Knowledge QA**: TriviaQA and NaturalQuestions
3. **Reading Comprehension**: RACE
4. **Chinese Understanding**: CLUE and FewCLUE
5. **Mathematics**: GSM8k and MATH
6. **Coding**: HumanEval and MBP

The architecture has been designed to balance general language modeling capabilities with specialized processing for different types of tasks.

Sources: README.md:71-77

## Architecture Comparison

The following table compares InternLM's architecture with other prominent large language models:

| Model | Parameters | Architecture Type | Notable Features |
|-------|------------|-------------------|-----------------|
| InternLM | 104B | Decoder-only Transformer | Multilingual focus, Progressive training |
| GPT-3 | 175B | Decoder-only Transformer | Dense attention patterns |
| PaLM | 540B | Decoder-only Transformer | Pathways system, Scaling techniques |
| LLaMA | 65B | Decoder-only Transformer | Efficient training, RMS normalization |
| BLOOM | 176B | Decoder-only Transformer | Multilingual focus (46 languages) |

Sources: README.md

## Related Systems

The InternLM model architecture works in conjunction with other systems:

1. **Uniscale-LLM**: The training system developed specifically for efficient large language model training, mentioned in the README
2. **Tokenization System**: For processing raw text into model-readable tokens
3. **Inference Optimization**: Techniques for efficient model serving and deployment

For details on the training methodology, including the use of Uniscale-LLM, see [Training Methodology](#3).

Sources: README.md:13

## Model Performance and Scale Relationship

The following diagram illustrates how InternLM's 104B parameter count positions it relative to other models, and how this scale contributes to its performance on benchmarks:

```mermaid
graph TD
    subgraph "Model Scale Comparison"
        LLaMA["LLaMA (65B)"]
        InternLM["InternLM (104B)"]
        GPT3["GPT-3 (175B)"]
        PaLM["PaLM (540B)"]
    end
    
    subgraph "Performance Benchmarks"
        MMLU["MMLU"]
        AGIEval["AGIEval"]
        CEval["C-Eval"]
        Gaokao["GAOKAO-Bench"]
    end
    
    LLaMA --> InternLM
    InternLM --> GPT3
    GPT3 --> PaLM
    
    InternLM --> MMLU
    InternLM --> AGIEval
    InternLM --> CEval
    InternLM --> Gaokao
```

Sources: README.md:46-67

---

# Page: Training Methodology

# Training Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM.pdf](InternLM.pdf)
- [README.md](README.md)

</details>



This document outlines the comprehensive training process used to develop the InternLM model. It covers the pre-training methodology, alignment fine-tuning approach, and the Uniscale-LLM training system that enables efficient large language model training. For details about the model architecture itself, see [Model Architecture](#2).

## Overview of Training Process

InternLM was trained using a sophisticated multi-phase approach that combines large-scale pre-training with careful alignment fine-tuning. The entire training process involves processing 1.6 trillion tokens through the custom-built Uniscale-LLM training system, resulting in a 104B parameter multilingual language model with state-of-the-art capabilities.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        direction LR
        data["Data Collection & Processing"] --> pretraining["Pre-training Phase"]
        pretraining --> alignment["Alignment Fine-tuning"]
        alignment --> evaluation["Model Evaluation"]
    end
    
    subgraph "Uniscale-LLM System"
        direction TB
        distributed["Distributed Training Infrastructure"] --- optimizer["Optimized Parameter Management"]
        optimizer --- scheduling["Efficient Scheduling"]
    end
    
    Uniscale-LLM --- pretraining
    Uniscale-LLM --- alignment
```

Sources: [README.md:12-13](/)

## Pre-training Corpus

InternLM was pre-trained on a diverse multilingual corpus comprising 1.6 trillion tokens. The corpus was carefully curated to ensure high-quality training data across multiple domains and languages, with a particular emphasis on both English and Chinese content to support the model's multilingual capabilities.

### Data Composition

The training corpus was designed to include a wide range of knowledge domains:

- Academic and scientific literature
- General knowledge resources
- Mathematical and reasoning content
- Programming and code samples
- Multilingual text with strong Chinese representation

Sources: [README.md:13](/)

## Multi-phase Progressive Training

InternLM employs a multi-phase progressive training process that gradually builds the model's capabilities. This approach allows for more efficient and effective training compared to single-phase training methods.

```mermaid
flowchart TB
    subgraph "Progressive Training Process"
        direction TB
        init["Initial Training Phase"] --> intermediate["Intermediate Training Phase"]
        intermediate --> advanced["Advanced Training Phase"]
    end
    
    subgraph "Per-Phase Optimizations"
        direction LR
        batch["Batch Size Adjustments"] --- lr["Learning Rate Schedules"]
        lr --- tokenization["Tokenization Strategies"]
    end
    
    init --- batch
    intermediate --- lr
    advanced --- tokenization
```

Each phase of the training process focuses on different aspects of model capability development, with carefully tuned hyperparameters optimized for that particular stage.

Sources: [README.md:13](/)

## Uniscale-LLM Training System

To efficiently train a 104B parameter model, the InternLM team developed a specialized training system called Uniscale-LLM. This system addresses the computational challenges inherent in training large language models at scale.

### System Architecture

```mermaid
flowchart TB
    subgraph "Uniscale-LLM System"
        direction TB
        data["Data Pipeline"] --> training["Training Controller"]
        training --> distributed["Distributed Execution"]
        distributed --> checkpoint["Checkpoint Management"]
        
        subgraph "Optimization Components"
            direction LR
            memory["Memory Optimization"] --- parallel["Parallelism Strategies"]
            parallel --- communication["Communication Optimizations"]
        end
    end
    
    distributed --- memory
```

The Uniscale-LLM system is designed to scale efficiently across large computational clusters, with specialized components for handling distributed training, memory optimization, and communication between nodes.

Sources: [README.md:13](/)

## Human Preference Alignment

After pre-training, InternLM underwent a fine-tuning process to align its outputs with human preferences. This process is crucial for ensuring the model produces helpful, harmless, and honest responses.

### Alignment Methodology

The alignment process involves:

1. **Supervised Fine-Tuning (SFT)**: Training the model on demonstrations of desired behavior
2. **Preference Optimization**: Further refining the model based on human preference data
3. **Safety Alignment**: Special emphasis on ensuring responsible outputs

```mermaid
flowchart LR
    subgraph "Alignment Pipeline"
        direction LR
        pretrained["Pre-trained Model"] --> sft["Supervised Fine-Tuning"]
        sft --> preference["Preference Optimization"]
        preference --> safety["Safety Alignment"]
        safety --> final["Aligned Model"]
    end
    
    subgraph "Feedback Mechanisms"
        direction TB
        human["Human Feedback"] --- automated["Automated Evaluations"]
        automated --- criteria["Alignment Criteria"]
    end
    
    human --- sft
    human --- preference
    criteria --- safety
```

The alignment process transforms the raw capabilities of the pre-trained model into a system that can effectively interact with users while maintaining appropriate boundaries and helpfulness.

Sources: [README.md:13](/)

## Training Infrastructure

Training InternLM required substantial computational resources and infrastructure optimization. The 104B parameter model leveraged a large-scale distributed training environment with specially configured hardware.

### Hardware Configuration

The training infrastructure likely included:

- Multiple GPU/TPU clusters
- High-bandwidth interconnects for efficient parameter synchronization
- Optimized storage systems for handling the massive training corpus
- Checkpoint management systems for training resilience

Sources: [README.md:13](/)

## Training Performance Characteristics

The training methodology for InternLM resulted in strong performance across a wide range of benchmarks, demonstrating the effectiveness of the training approach:

| Capability Area | Performance Highlights |
|-----------------|------------------------|
| Knowledge Understanding | Strong results on TriviaQA and NaturalQuestions |
| Reading Comprehension | High performance on RACE benchmark |
| Mathematics | Effective reasoning on GSM8k and MATH |
| Coding | Strong capabilities on HumanEval and MBP |
| Chinese Understanding | Excellent results on C-Eval, CLUE, and FewCLUE |
| Comprehensive Exams | Outstanding performance on MMLU, AGIEval, C-Eval, and GAOKAO-Bench |

The multi-phase progressive training approach, combined with careful human alignment, produced a model that demonstrates well-rounded capabilities across diverse knowledge domains and tasks, with particular strength in Chinese language understanding.

Sources: [README.md:12-13](/) [README.md:46-67](/), [README.md:70-78](/)

## Conclusion

The training methodology for InternLM represents a significant advancement in large language model development. The combination of:

1. A large, diverse 1.6T token corpus
2. Multi-phase progressive training approach
3. Custom Uniscale-LLM training system
4. Careful human preference alignment

resulted in a 104B parameter model with state-of-the-art performance across multiple benchmarks and strong multilingual capabilities, particularly for Chinese language understanding and generation.

Sources: [README.md:11-13](/)

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM.pdf](InternLM.pdf)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the comprehensive evaluation framework used to assess the capabilities and performance of the InternLM model. It covers the overall approach, benchmark selection methodology, evaluation processes, and result analysis systems implemented for InternLM. For specific details about individual benchmark suites, see [Comprehensive Benchmarks](#4.1). For information about Chinese language evaluation specifically, see [Chinese Language Capabilities](#4.2). For details on specialized capability testing, see [Specific Capability Assessments](#4.3).

Sources: [README.md:17-23]()

## Evaluation Approach Overview

The InternLM evaluation framework employs a multi-faceted approach to thoroughly assess model capabilities across diverse domains and task types. The framework primarily focuses on two categories of evaluation:

1. **Comprehensive exam benchmarks**: Holistic assessments using standardized human exams that require integration of knowledge and reasoning across multiple domains
2. **Specific capability benchmarks**: Targeted assessments of individual capabilities such as knowledge retrieval, comprehension, and specialized skills

This approach enables both broad capability assessment and targeted performance analysis of specific model strengths and weaknesses.

```mermaid
graph TD
    subgraph "InternLM Evaluation Framework"
        internalEval["evaluationFramework"]
        
        internalEval --> compExams["comprehensiveExams"]
        internalEval --> specCap["specificCapabilities"]
        
        subgraph "Comprehensive Exams"
            compExams --> mmlu["MMLU"]
            compExams --> agieval["AGIEval"]
            compExams --> ceval["C-Eval"]
            compExams --> gaokao["GAOKAO-Bench"]
        end
        
        subgraph "Specific Capabilities"
            specCap --> knowledge["knowledgeQA"]
            specCap --> reading["readingComprehension"]
            specCap --> chinese["chineseUnderstanding"]
            specCap --> math["mathematics"]
            specCap --> coding["codingSkills"]
        end
    end
    
    style internalEval stroke-width:2px
```

Sources: [README.md:24-45](), [README.md:71-77]()

## Comprehensive Exam Benchmarks

The evaluation framework prioritizes human-designed exam benchmarks as key indicators of model performance. These benchmarks are particularly valuable because they:

1. Reflect human-level intelligence assessment standards
2. Cover diverse knowledge domains simultaneously
3. Require multi-step reasoning and knowledge integration
4. Provide standardized, objective evaluation metrics

The framework incorporates four primary comprehensive benchmarks:

| Benchmark | Description | Focus Areas |
|-----------|-------------|-------------|
| MMLU | Multi-task Language Understanding based on US exams | Elementary mathematics, physics, chemistry, computer science, US history, law, economics, etc. |
| AGIEval | Human-oriented exams from China and the US | College entrance exams, lawyer qualification exams, SAT, LSAT, GRE, GMAT, etc. |
| C-Eval | Chinese-focused comprehensive benchmark | 52 subjects across sciences, humanities, professional exams |
| GAOKAO-Bench | Chinese college entrance examination benchmark | All subjects from the Chinese college entrance exam |

Sources: [README.md:26-44]()

## Specific Capability Benchmarks

Beyond comprehensive exams, the evaluation framework incorporates specialized benchmarks that target specific model capabilities:

```mermaid
flowchart TD
    subgraph "Capability Assessment Structure"
        evalFramework["evaluationFramework"] --> knowledgeQA["knowledgeQA"]
        evalFramework --> readingComp["readingComprehension"]
        evalFramework --> chineseUnd["chineseUnderstanding"]
        evalFramework --> mathCap["mathematicsCapability"]
        evalFramework --> codingAbility["codingAbility"]
        
        knowledgeQA --> triviaQA["TriviaQA"]
        knowledgeQA --> natQuestions["NaturalQuestions"]
        
        readingComp --> race["RACE"]
        
        chineseUnd --> clue["CLUE"]
        chineseUnd --> fewCLUE["FewCLUE"]
        
        mathCap --> gsm8k["GSM8k"]
        mathCap --> math["MATH"]
        
        codingAbility --> humanEval["HumanEval"] 
        codingAbility --> mbp["MBP"]
    end
```

Each benchmark is selected to provide targeted insights into specific model capabilities:

1. **Knowledge QA**: Assesses factual knowledge retrieval and question answering
2. **Reading Comprehension**: Evaluates understanding and reasoning about text
3. **Chinese Understanding**: Tests language-specific capabilities for Chinese
4. **Mathematics**: Measures mathematical problem-solving abilities
5. **Coding**: Evaluates programming and algorithmic reasoning abilities

Sources: [README.md:71-77]()

## Evaluation Process

The evaluation framework implements a standardized process for assessing model performance. This process ensures consistency, reproducibility, and comparability with other language models.

```mermaid
flowchart LR
    subgraph "Evaluation Process Flow"
        benchmark["benchmarkSelection"] --> dataset["datasetPreparation"]
        dataset --> promptFormat["promptFormatting"]
        promptFormat --> modelInference["modelInference"]
        modelInference --> responseEval["responseEvaluation"]
        responseEval --> metricCalc["metricCalculation"]
        metricCalc --> resultVis["resultVisualization"]
    end
```

Key aspects of the evaluation process include:

1. **Dataset Preparation**: Standardizing benchmark datasets for consistent evaluation
2. **Prompt Formatting**: Converting benchmark questions into appropriate model prompts
3. **Model Inference**: Running the model on benchmark inputs under controlled conditions
4. **Response Evaluation**: Assessing model outputs against ground truth answers
5. **Metric Calculation**: Computing standard performance metrics (accuracy, F1, etc.)
6. **Result Visualization**: Presenting results in an interpretable format for comparison

Sources: [README.md:48-68]()

## Comparative Evaluation

A key feature of the evaluation framework is its emphasis on comparative assessment. InternLM results are systematically compared against other state-of-the-art language models to contextualize performance. The comparative approach:

1. Places InternLM results in context within the current LLM landscape
2. Highlights relative strengths and weaknesses
3. Provides objective performance metrics across model scales
4. Establishes benchmarks for measuring future improvements

```mermaid
graph TD
    subgraph "Comparative Evaluation Structure"
        benchmark["benchmarkTest"] --> modelA["InternLM"]
        benchmark --> modelB["otherOpenSourceModels"]
        benchmark --> modelC["proprietaryModels"]
        
        modelA --> resultComparison["resultComparison"]
        modelB --> resultComparison
        modelC --> resultComparison
        
        resultComparison --> analysis["performanceAnalysis"]
        analysis --> visualization["resultVisualization"]
    end
```

Sources: [README.md:48-68]()

## Results Visualization

The evaluation framework includes a standardized approach to visualizing benchmark results. Performance visualizations generally follow these formats:

1. **Bar charts**: Comparing model performance across different benchmarks
2. **Leaderboards**: Positioning InternLM relative to other models
3. **Performance tables**: Detailed breakdowns by category or task type

These visualizations make performance metrics accessible and comparable across models and benchmarks.

Sources: [README.md:46-67]()

## Integration with Development Process

The evaluation framework is tightly integrated with the overall development process of InternLM, providing feedback that guides model improvements.

```mermaid
flowchart TD
    subgraph "Evaluation-Development Feedback Loop"
        training["modelTraining"] --> evalFrame["evaluationFramework"]
        evalFrame --> benchResults["benchmarkResults"]
        benchResults --> analysis["performanceAnalysis"]
        analysis --> improvements["modelImprovements"]
        improvements --> training
    end
```

This integration creates a continuous improvement cycle where evaluation results directly inform model development priorities.

Sources: [README.md:11-23]()

## Summary

The InternLM evaluation framework provides a comprehensive, multi-faceted approach to assessing model performance. By combining broadly applicable exam benchmarks with targeted capability assessments, the framework enables both holistic performance measurement and detailed capability analysis. The standardized evaluation processes and comparative approach ensure that results are contextually relevant within the broader landscape of language models.

For detailed information about specific benchmark implementations and results, see the related pages:
- [Comprehensive Benchmarks](#4.1)
- [Chinese Language Capabilities](#4.2)
- [Specific Capability Assessments](#4.3)

Sources: [README.md:11-81]()

---

# Page: Comprehensive Benchmarks

# Comprehensive Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/AGIEval.png](images/AGIEval.png)
- [images/C-Eval.png](images/C-Eval.png)
- [images/MMLU.png](images/MMLU.png)
- [images/ceval-leaderboard.jpeg](images/ceval-leaderboard.jpeg)

</details>



## Purpose and Scope

This document details the major benchmark suites used to evaluate InternLM's capabilities as a 104B parameter multilingual large language model. Comprehensive benchmarks are standardized evaluation frameworks designed to assess a model's general intelligence and knowledge across diverse domains. These benchmarks serve as crucial metrics for comparing InternLM's performance against other state-of-the-art language models.

For information about InternLM's performance on specific capability assessments like knowledge QA, reading comprehension, mathematics, and coding, see [Specific Capability Assessments](#4.3).

Sources: [README.md:26-44]()

## Benchmark Overview

InternLM was evaluated on four major comprehensive benchmark suites that test its general knowledge and reasoning capabilities:

```mermaid
graph TD
    subgraph "Comprehensive Benchmarks"
        MMLU["MMLU<br>Multi-task Language Understanding"] 
        AGIEval["AGIEval<br>Human-oriented Exams"]
        CEval["C-Eval<br>Chinese Evaluation Suite"]
        GAOKAO["GAOKAO-Bench<br>Chinese College Entrance Exams"]
    end

    InternLM["InternLM 104B Model"] --> MMLU
    InternLM --> AGIEval
    InternLM --> CEval
    InternLM --> GAOKAO

    MMLU --> MMLU_Focus["English-focused<br>US exam format"]
    AGIEval --> AGI_Focus["Mixed Chinese/English<br>Professional exams"]
    AGIEval --> AGI_GK["AGIEval (GK)<br>Chinese Gaokao subset"]
    CEval --> CEval_Focus["Chinese-focused<br>Academic & professional"]
    GAOKAO --> GAOKAO_Focus["Chinese-focused<br>College entrance exams"]
```

Sources: [README.md:23-44]()

The following table summarizes the key characteristics of each benchmark suite:

| Benchmark | Primary Language | Format | Key Characteristics |
|-----------|-----------------|--------|---------------------|
| MMLU | English | Multiple-choice | Covers 57 subjects across STEM, humanities, social sciences, and more |
| AGIEval | Chinese & English | Multiple-choice & problem-solving | 19 task sets from Chinese and US exams including professional certifications |
| AGIEval (GK) | Chinese | Multiple-choice & problem-solving | 9 task sets based on Chinese college entrance exam (Gaokao) |
| C-Eval | Chinese | Multiple-choice | Nearly 14,000 questions across 52 subjects including professional exams |
| GAOKAO-Bench | Chinese | Multiple-choice, blank filling, Q&A | Comprehensive coverage of all Chinese college entrance exam subjects |

Sources: [README.md:26-44]()

## Major Benchmark Suites

### MMLU (Multi-task Language Understanding)

MMLU (Massive Multitask Language Understanding) is a benchmark constructed based on various US examinations, evaluating models across elementary mathematics, physics, chemistry, computer science, American history, law, economics, diplomacy, and numerous other fields.

MMLU is significant in the language model evaluation landscape because:
- It covers extremely diverse knowledge domains (57 subjects)
- It tests for both factual recall and reasoning capabilities
- It provides standardized scores that can be compared across different models

InternLM achieved state-of-the-art performance on MMLU among open-source models, demonstrating strong capabilities in English-centric academic and professional knowledge.

Sources: [README.md:26-28](), [README.md:48-50]()

### AGIEval

AGIEval is a benchmark developed by Microsoft Research specifically to evaluate the cognitive and problem-solving abilities of language models through human-oriented examinations. It comprises 19 distinct task sets derived from various professional and educational exams in both China and the United States.

Key characteristics of AGIEval include:
- Coverage of high-stakes professional examinations like lawyer qualification exams
- Inclusion of standardized tests such as SAT, LSAT, GRE, and GMAT from the US
- A special subset called AGIEval (GK) that focuses on 9 task sets based on the Chinese college entrance exam (Gaokao)

This benchmark is particularly valuable as it tests the model's ability to solve problems that humans encounter in high-stakes educational and professional assessment contexts.

InternLM's performance on AGIEval demonstrates its capabilities in handling complex reasoning tasks designed for human problem-solvers.

Sources: [README.md:30-33](), [README.md:52-54]()

### C-Eval

C-Eval is a comprehensive benchmark specifically devised to evaluate Chinese language models. It contains nearly 14,000 questions spanning 52 subjects, making it one of the most extensive Chinese evaluation frameworks available.

The benchmark covers:
- Core academic disciplines: mathematics, physics, chemistry, biology, history, and politics
- Professional examinations: civil service, certified accountant, lawyer, and doctor certification tests
- Computer science and other specialized fields

C-Eval is particularly important for assessing InternLM's capabilities in Chinese language understanding, as it provides a standardized framework for comparing Chinese language models.

The C-Eval benchmark maintains a live leaderboard, where InternLM has demonstrated superior performance compared to other models.

Sources: [README.md:34-38](), [README.md:56-63]()

### GAOKAO-Bench

GAOKAO-Bench (sometimes simply referred to as Gaokao in the documentation) is a comprehensive benchmark based on the Chinese college entrance examinations. Unlike other benchmarks that may focus on multiple-choice questions, GAOKAO-Bench incorporates diverse question types that more closely reflect the actual exam format:

- Multiple-choice questions
- Blank-filling problems
- Open-ended Q&A sections

The Chinese college entrance exam is known for its rigor and comprehensive assessment of student knowledge, making this benchmark particularly challenging for language models. Success on GAOKAO-Bench indicates strong capabilities in both Chinese language understanding and problem-solving across multiple subjects.

InternLM's performance on GAOKAO-Bench underscores its effectiveness in handling complex Chinese language tasks in an educational context.

Sources: [README.md:40-44](), [README.md:65-67]()

## Evaluation Methodology and Results

The evaluation of InternLM across these comprehensive benchmarks followed a standardized approach to ensure fair comparison with other models:

```mermaid
flowchart LR
    Model["InternLM 104B"] --> Testing["Benchmark Testing"]
    Testing --> Results["Raw Results"]
    Results --> Scoring["Standardized Scoring"]
    Scoring --> Comparison["Model Comparison"]
    Comparison --> Leaderboard["Benchmark Leaderboards"]
    
    subgraph "Testing Process"
        Testing
        BenchmarkA["MMLU<br>57 subjects"]
        BenchmarkB["AGIEval<br>19 task sets"]
        BenchmarkC["C-Eval<br>52 subjects"]
        BenchmarkD["GAOKAO-Bench<br>Multiple formats"]
        
        Testing --- BenchmarkA
        Testing --- BenchmarkB
        Testing --- BenchmarkC
        Testing --- BenchmarkD
    end
```

Sources: [README.md:48-67]()

### Performance Results

InternLM's performance on these benchmarks was compared against both open-source models and closed models like ChatGPT. The results demonstrated the following key outcomes:

1. **MMLU**: InternLM significantly outperformed other open-source models and achieved competitive results compared to ChatGPT.

2. **AGIEval**: Strong performance across the 19 task sets, with particularly notable results in the AGIEval (GK) subset focused on Chinese Gaokao tests.

3. **C-Eval**: InternLM ranked highly on the C-Eval leaderboard, demonstrating superior Chinese language understanding compared to other available models.

4. **GAOKAO-Bench**: Achieved impressive scores across multiple question formats, further validating its capabilities in Chinese language tasks.

The performance across these benchmarks collectively demonstrates InternLM's well-rounded capabilities and particular strengths in both English and Chinese language tasks.

Sources: [README.md:17-21](), [README.md:48-67]()

## Summary of Comprehensive Benchmark Results

The evaluation results across all comprehensive benchmarks indicate that InternLM:

1. Achieves state-of-the-art performance among open-source models on multiple benchmarks
2. Shows competitive or superior performance compared to ChatGPT on several measures
3. Demonstrates excellent capability in understanding both English and Chinese languages
4. Exhibits strong performance across diverse knowledge domains and question formats

These comprehensive benchmarks provide strong evidence of InternLM's capabilities as a multilingual foundation model, particularly highlighting its effectiveness in supporting both English and Chinese-oriented language applications.

The benchmark results are significant because they assess the model's performance without resorting to external tools, demonstrating the inherent capabilities of the 104B parameter architecture.

Sources: [README.md:11-13](), [README.md:15-21]()

---

# Page: Chinese Language Capabilities

# Chinese Language Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/C-Eval.png](images/C-Eval.png)
- [images/ceval-leaderboard.jpeg](images/ceval-leaderboard.jpeg)
- [images/exam.png](images/exam.png)
- [images/gaokao.png](images/gaokao.png)

</details>



This document describes InternLM's Chinese language understanding and generation capabilities, detailing its performance on various Chinese-specific benchmarks and the technical features that enable its strong performance in Chinese language tasks. For information about multilingual capabilities more broadly, see [Model Architecture](#2).

## Overview of Chinese Language Capabilities

InternLM demonstrates exceptional capabilities in Chinese language understanding and generation, outperforming both open-source models and commercial offerings like ChatGPT on various Chinese-specific benchmarks. The model's 104B parameters and training on 1.6T tokens have enabled it to develop a nuanced understanding of Chinese language patterns, idioms, cultural references, and domain-specific knowledge.

Chinese language presents unique challenges for large language models due to its character-based writing system, lack of explicit word boundaries, and complex semantic structures. InternLM addresses these challenges effectively through its architecture and comprehensive training.

Sources: README.md:3-13, README.md:33-44

## Chinese Benchmark Performance

InternLM has been evaluated extensively on Chinese-specific benchmarks, consistently demonstrating superior performance. Below is a detailed analysis of the model's performance on key Chinese language benchmarks.

### Chinese Evaluation Benchmarks

```mermaid
graph TD
    InternLM["InternLM 104B Model"]
    
    InternLM --> CEval["C-Eval Benchmark"]
    InternLM --> Gaokao["GAOKAO-Bench"]
    InternLM --> AGIEvalGK["AGIEval (GK)"]
    InternLM --> CLUE["CLUE & FewCLUE"]
    
    CEval --> CEvalDesc["14,000 questions, 52 subjects"]
    
    Gaokao --> GaokaoDesc["Chinese college entrance exams"]
    
    AGIEvalGK --> AGIEvalDesc["9 task sets from Chinese exams"]
    
    CLUE --> CLUEDesc["Chinese language understanding tasks"]
```

Sources: README.md:34-44, README.md:73-75

### C-Eval Performance

The C-Eval benchmark is a comprehensive Chinese evaluation suite containing nearly 14,000 questions across 52 subjects. These subjects span mathematics, physics, chemistry, biology, history, politics, computer science, and professional exams for civil servants, accountants, lawyers, and doctors.

InternLM achieved top performance on the C-Eval leaderboard, demonstrating its broad knowledge and reasoning capabilities in Chinese. The C-Eval results show that InternLM significantly outperforms other open-source language models and achieves superior performance compared to ChatGPT in Chinese language understanding.

The C-Eval leaderboard showcases InternLM's ability to handle domain-specific Chinese terminology and concepts across diverse fields, from science and engineering to humanities and professional disciplines.

Sources: README.md:34-38, README.md:56-63, images/C-Eval.png, images/ceval-leaderboard.jpeg

### GAOKAO-Bench Performance

GAOKAO-Bench is based on the Chinese college entrance examination (高考/Gaokao), which is known for its rigorous testing of knowledge, comprehension, and analytical skills. The benchmark includes multiple types of questions, including multiple-choice, blank filling, and open-ended Q&A formats.

InternLM's strong performance on GAOKAO-Bench demonstrates its ability to handle complex reasoning and knowledge application tasks in Chinese. The model can understand nuanced questions, apply knowledge appropriately to different contexts, and generate coherent answers in Chinese.

Sources: README.md:40-44, README.md:66-67

### AGIEval (Chinese Subset) Performance

AGIEval includes 9 task sets derived from Chinese college entrance exams (Gaokao), which InternLM handles exceptionally well. These tasks test the model's understanding of Chinese language, culture, and knowledge across different domains.

The model's performance on AGIEval (GK) further confirms its capabilities in tackling challenging Chinese language tasks that require both linguistic knowledge and reasoning abilities in a Chinese context.

Sources: README.md:30-33, README.md:52-54

### CLUE and FewCLUE Performance

CLUE (Chinese Language Understanding Evaluation) and FewCLUE (few-shot version) are benchmarks specifically designed to evaluate language models' understanding of Chinese. These benchmarks include various tasks focused on natural language understanding in Chinese.

InternLM's results on these benchmarks demonstrate its proficiency in Chinese language understanding tasks, even in scenarios with limited examples (few-shot learning).

Sources: README.md:75

## Comparative Performance Analysis

```mermaid
graph LR
    Benchmarks["Chinese Benchmarks"]
    
    Benchmarks --> CEval["C-Eval"]
    Benchmarks --> Gaokao["GAOKAO-Bench"]
    Benchmarks --> AGIEval["AGIEval (GK)"]
    
    CEval --> Models1["Model Comparison"]
    Models1 --> InternLM1["InternLM: Superior"]
    Models1 --> ChatGPT1["ChatGPT: Strong"]
    Models1 --> OpenSource1["Other Models: Lower"]
    
    Gaokao --> Models2["Model Comparison"]
    Models2 --> InternLM2["InternLM: Superior"]
    Models2 --> ChatGPT2["ChatGPT: Strong"]
    Models2 --> OpenSource2["Other Models: Lower"]
    
    AGIEval --> Models3["Model Comparison"]
    Models3 --> InternLM3["InternLM: Superior"]
    Models3 --> ChatGPT3["ChatGPT: Strong"]
    Models3 --> OpenSource3["Other Models: Lower"]
```

Across all Chinese language benchmarks, InternLM consistently outperforms both open-source models and in many cases exceeds the performance of ChatGPT. This superior performance can be attributed to:

1. Comprehensive training on diverse Chinese language materials
2. Effective representation of Chinese character-level and semantic information
3. Robust understanding of Chinese cultural context and domain-specific knowledge
4. Ability to process complex reasoning tasks in Chinese

The comparative analysis highlights InternLM's position as a state-of-the-art model for Chinese language understanding and generation.

Sources: README.md:11-13, README.md:46-67

## Technical Aspects of Chinese Language Understanding

The multilingual architecture of InternLM is well-suited for handling Chinese language. Several technical features contribute to its strong Chinese language capabilities:

### Chinese Text Processing

InternLM effectively processes Chinese text at both character and word levels. Chinese is a character-based language where each character carries semantic meaning, and word boundaries are not explicitly marked. The model's processing pipeline handles these characteristics effectively:

1. **Character-level understanding**: Captures the semantic richness of individual Chinese characters
2. **Contextual understanding**: Recognizes semantic relationships between characters in context
3. **Domain-specific knowledge**: Understands specialized terminology across different fields
4. **Cultural references**: Recognizes idioms, historical references, and cultural concepts

### Parameter Capacity for Chinese

The 104B parameter size provides sufficient capacity to encode the nuances of Chinese language:

- Supports the large character set of Chinese (thousands of commonly used characters)
- Enables representation of complex semantic relationships between characters
- Allows for encoding of domain-specific terminology across diverse fields
- Facilitates understanding of Chinese grammar and syntax patterns

Sources: README.md:3-13

## Applications for Chinese Language

InternLM's strong Chinese language capabilities make it suitable for a wide range of applications:

| Application Area | Example Use Cases |
|------------------|-------------------|
| Content Creation | Writing articles, reports, and creative content in Chinese |
| Education | Chinese language tutoring, educational content generation |
| Customer Service | Automated customer support in Chinese |
| Professional Services | Legal document analysis, medical consultation assistance |
| Cross-lingual Tasks | Chinese-English translation, multilingual content summarization |
| Research | Analysis of Chinese literature, historical texts, and research papers |

The model's nuanced understanding of Chinese language and culture makes it particularly valuable for applications requiring cultural sensitivity and domain expertise in Chinese-speaking contexts.

Sources: README.md:11-13

## Summary

InternLM demonstrates exceptional Chinese language capabilities, outperforming other models on benchmark tests. Its strengths include:

1. Comprehensive coverage of Chinese language knowledge across diverse domains
2. Strong reasoning abilities applied to Chinese contexts
3. Nuanced understanding of Chinese linguistic structures and cultural references
4. Superior performance on rigorous Chinese benchmarks including C-Eval and GAOKAO-Bench

These capabilities position InternLM as a powerful foundation model for Chinese language applications, suitable for both research and practical deployment in Chinese-speaking contexts.

Sources: README.md:11-13, README.md:74-81

---

# Page: Specific Capability Assessments

# Specific Capability Assessments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the specific capability benchmarks used to evaluate InternLM's performance in targeted domains. While [Comprehensive Benchmarks](#4.1) assess overall performance across broad knowledge areas and [Chinese Language Capabilities](#4.2) focus on Chinese-specific evaluations, this section examines performance on isolated skills and specific task domains.

## Overview of Specific Capability Evaluation

InternLM was evaluated on five distinct capability domains using established benchmarks:

1. Knowledge Question Answering
2. Reading Comprehension
3. Chinese Language Understanding
4. Mathematical Reasoning
5. Code Generation

These targeted evaluations provide deeper insights into the model's strengths in specific application areas, complementing the comprehensive benchmark results.

## Evaluation Framework Structure

```mermaid
flowchart TD
    subgraph "InternLM Evaluation Framework"
        eval["Evaluation Framework"]
        eval --> comprehensive["Comprehensive Benchmarks"]
        eval --> chinese["Chinese Language Capabilities"]
        eval --> specific["Specific Capability Assessments"]
        
        subgraph "Specific Capabilities"
            specific --> knowledgeQA["Knowledge QA"]
            specific --> readingComp["Reading Comprehension"]
            specific --> chineseUnder["Chinese Understanding"]
            specific --> mathematics["Mathematics"]
            specific --> coding["Coding"]
        end
    end
```

Sources: [README.md:69-78]()

## Knowledge Question Answering

Knowledge QA benchmarks test the model's ability to retrieve factual information and provide accurate answers to questions requiring specific real-world knowledge.

### Benchmarks Used

1. **TriviaQA**: A large-scale dataset containing over 650,000 question-answer pairs with evidence documents. Questions come from trivia enthusiasts and cover diverse domains.

2. **NaturalQuestions**: Developed by Google, this benchmark contains questions from real Google search queries and answers found in Wikipedia articles.

Sources: [README.md:73]()

## Reading Comprehension

Reading comprehension benchmarks assess how well the model understands written text and can extract or infer information from it.

### Benchmark Used

**RACE (ReAding Comprehension from Examinations)**: A dataset collected from English examinations in China for middle and high school students. It contains multiple-choice questions that require various levels of reasoning.

Sources: [README.md:74]()

## Chinese Understanding

These benchmarks assess the model's proficiency in understanding and processing Chinese language texts, which is a key focus area for InternLM.

### Benchmarks Used

1. **CLUE (Chinese Language Understanding Evaluation)**: A comprehensive benchmark collection for Chinese natural language understanding, including single-sentence classification, sentence pair classification, named entity recognition, and reading comprehension.

2. **FewCLUE**: A few-shot learning benchmark for Chinese understanding, testing the model's ability to learn from limited examples.

Sources: [README.md:75]()

## Mathematics

Mathematical benchmarks test the model's ability to understand mathematical concepts, solve problems, and follow logical reasoning steps.

### Benchmarks Used

1. **GSM8k (Grade School Math 8k)**: A dataset of 8,500 grade school math word problems that require multi-step reasoning.

2. **MATH**: A challenging dataset of 12,500 problems from mathematics competitions, covering algebra, geometry, calculus, probability, and number theory.

Sources: [README.md:76]()

## Coding

Coding benchmarks evaluate the model's capacity to understand programming concepts, generate functional code, and solve algorithmic problems.

### Benchmarks Used

1. **HumanEval**: Developed by OpenAI, this benchmark tests functional correctness of generated code by providing function signatures and docstrings and requiring the model to complete the implementation.

2. **MBP (Multiple Bimodal Problems)**: A diverse set of programming challenges that involve multiple modalities and tasks.

Sources: [README.md:77]()

## Benchmark Categories and Assessment Types

```mermaid
graph TD
    subgraph "Specific Capability Assessment Structure"
        SCA["Specific Capability Assessments"]
        
        subgraph "Knowledge-Based"
            SCA --> KQA["Knowledge QA"]
            KQA --> TriviaQA["TriviaQA - Factual retrieval"]
            KQA --> NQ["NaturalQuestions - Real query answering"]
        end
        
        subgraph "Text Understanding"
            SCA --> RC["Reading Comprehension"]
            RC --> RACE["RACE - Multiple-choice examination"]
            
            SCA --> CU["Chinese Understanding"]
            CU --> CLUE["CLUE - Comprehensive Chinese NLU"]
            CU --> FewCLUE["FewCLUE - Few-shot Chinese learning"]
        end
        
        subgraph "Reasoning and Generation"
            SCA --> MATH["Mathematical Reasoning"]
            MATH --> GSM8k["GSM8k - Word problems"]
            MATH --> MATHComp["MATH - Competition problems"]
            
            SCA --> CODE["Code Generation"]
            CODE --> HumanEval["HumanEval - Function completion"]
            CODE --> MBP["MBP - Multimodal programming"]
        end
    end
```

Sources: [README.md:69-78]()

## Benchmark to Capability Mapping

```mermaid
flowchart LR
    subgraph "Benchmarks"
        TriviaQA["TriviaQA"]
        NQ["NaturalQuestions"]
        RACE["RACE"]
        CLUE["CLUE"]
        FewCLUE["FewCLUE"]
        GSM8k["GSM8k"]
        MATH["MATH"]
        HumanEval["HumanEval"]
        MBP["MBP"]
    end
    
    subgraph "Core Capabilities"
        factRetrieval["Factual Knowledge Retrieval"]
        textComp["Text Comprehension"]
        chineseLang["Chinese Language Processing"]
        mathReason["Mathematical Reasoning"]
        codeGen["Code Generation"]
        stepReason["Step-by-step Reasoning"]
        fewShot["Few-shot Learning"]
    end
    
    TriviaQA --> factRetrieval
    NQ --> factRetrieval
    RACE --> textComp
    CLUE --> chineseLang
    CLUE --> textComp
    FewCLUE --> fewShot
    FewCLUE --> chineseLang
    GSM8k --> mathReason
    GSM8k --> stepReason
    MATH --> mathReason
    MATH --> stepReason
    HumanEval --> codeGen
    MBP --> codeGen
```

Sources: [README.md:69-78]()

## Performance Summary

InternLM was evaluated across all specific capability benchmarks, with detailed results available in the technical report. The model demonstrates strong performance in:

1. Retrieving factual knowledge
2. Understanding complex texts in both English and Chinese
3. Solving mathematical problems through multi-step reasoning
4. Generating functional code solutions

These capabilities contribute to InternLM's overall performance on comprehensive benchmarks while also highlighting its effectiveness for specialized applications.

For detailed performance metrics on each benchmark, please refer to the technical report.

Sources: [README.md:79-81]()

## Evaluation Methodology Table

| Capability Domain | Benchmarks | Evaluation Metrics | Key Skills Assessed |
|-------------------|------------|-------------------|---------------------|
| Knowledge QA | TriviaQA, NaturalQuestions | Answer accuracy, Factual correctness | Fact retrieval, World knowledge |
| Reading Comprehension | RACE | Multiple-choice accuracy | Text understanding, Inference |
| Chinese Understanding | CLUE, FewCLUE | Task-specific accuracy scores | Chinese language processing, Few-shot learning |
| Mathematics | GSM8k, MATH | Solution accuracy | Problem-solving, Step-by-step reasoning |
| Coding | HumanEval, MBP | Functional correctness, Pass@k | Code generation, Algorithmic thinking |

Sources: [README.md:69-78]()

---

# Page: Development Collaboration

# Development Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the collaborative development effort behind InternLM, outlining the organizations and institutions involved, their roles, and the structure of the collaboration. It focuses specifically on the partnerships that enabled the creation of the 104B parameter multilingual language model. For information about the model architecture, see [Model Architecture](#2), and for details on the training methodology, see [Training Methodology](#3).

## Collaborative Structure

InternLM was developed through a structured collaboration between industry and academic institutions, with specific roles and contributions from each partner.

```mermaid
graph TD
    subgraph "Primary Contributors"
        ShAI["Shanghai AI Lab"]
        ST["SenseTime"]
    end
    
    subgraph "Academic Collaborators"
        CUHK["Chinese University of Hong Kong"]
        FU["Fudan University"]
        SJTU["Shanghai Jiaotong University"]
    end
    
    ShAI --- |"Equal contribution"| InternLM["InternLM 104B"]
    ST --- |"Equal contribution"| InternLM
    CUHK --> |"Research collaboration"| InternLM
    FU --> |"Research collaboration"| InternLM
    SJTU --> |"Research collaboration"| InternLM
```

**Diagram: InternLM Collaboration Structure**

Sources: [README.md:3-3]()

## Primary Contributors

InternLM was jointly developed by two primary contributors with equal contribution:

| Organization | Contribution Type | Role |
|--------------|-------------------|------|
| Shanghai AI Lab | Primary Development | Co-led design, implementation, and training of the 104B parameter model |
| SenseTime | Primary Development | Co-led design, implementation, and training of the 104B parameter model |

The equal contribution designation in the official documentation highlights the balanced partnership between these two organizations in bringing InternLM to fruition.

Sources: [README.md:3-3]()

## Academic Collaborators

In addition to the primary contributors, three academic institutions collaborated on the development of InternLM:

| Institution | Collaboration Area |
|-------------|-------------------|
| Chinese University of Hong Kong | Research collaboration and evaluation |
| Fudan University | Research collaboration and evaluation |
| Shanghai Jiaotong University | Research collaboration and evaluation |

These academic partners likely provided theoretical insights, helped with evaluation methodologies, and contributed domain expertise to enhance specific capabilities of the model.

Sources: [README.md:3-3]()

## Technical Collaboration Elements

The collaborative effort focused on several key technical areas where the combined expertise of all partners was leveraged:

```mermaid
flowchart TD
    DevCollab["Development Collaboration"]
    
    DevCollab --> ModelArch["Model Architecture Design<br>104B Parameters"]
    DevCollab --> TrainSys["Training System Development<br>Uniscale-LLM"]
    DevCollab --> DataCollab["Data Collection & Processing<br>1.6T Tokens"]
    DevCollab --> EvalFrame["Evaluation Framework<br>Comprehensive Benchmarks"]
    
    subgraph "Technical Development Aspects"
        ModelArch
        TrainSys
        DataCollab
        EvalFrame
    end
    
    ModelArch --> Capability["State-of-the-art Performance"]
    TrainSys --> Capability
    DataCollab --> Capability
    EvalFrame --> Verification["Performance Verification"]
    
    Verification --> Benchmarks["Benchmark Results<br>MMLU, AGIEval, C-Eval, GAOKAO"]
```

**Diagram: Technical Collaboration Elements**

Sources: [README.md:13-13](), [README.md:17-24]()

### Uniscale-LLM Training System

A significant achievement of the collaboration was the development of the Uniscale-LLM training system, which enabled efficient training of the large language model. This system was essential for managing the massive computational requirements of training a 104B parameter model on 1.6T tokens.

Sources: [README.md:13-13]()

### Multi-phase Progressive Training Process

The collaboration implemented a multi-phase progressive training process, which involved:

1. Pre-training on large corpora (1.6T tokens)
2. Fine-tuning to align with human preferences

This process required coordination between all partners to ensure effective data selection, processing, and training methodology design.

Sources: [README.md:13-13]()

## Collaborative Evaluation

The collaborative team developed a comprehensive evaluation framework to assess InternLM's capabilities across multiple domains and benchmarks.

```mermaid
graph TD
    ColEval["Collaborative Evaluation Effort"]
    
    ColEval --> CompBench["Comprehensive Benchmarks"]
    ColEval --> SpecCap["Specific Capability Assessment"]
    
    CompBench --> MMLU["MMLU<br>Multi-task Language Understanding"]
    CompBench --> AGIEval["AGIEval<br>Human-oriented Exams"]
    CompBench --> CEval["C-Eval<br>Chinese Evaluation Suite"]
    CompBench --> Gaokao["GAOKAO-Bench<br>Chinese College Entrance Exams"]
    
    SpecCap --> Knowledge["Knowledge QA<br>TriviaQA, NaturalQuestions"]
    SpecCap --> Reading["Reading Comprehension<br>RACE"]
    SpecCap --> ChineseUnd["Chinese Understanding<br>CLUE, FewCLUE"]
    SpecCap --> Mathematics["Mathematics<br>GSM8k, MATH"]
    SpecCap --> CodingSkills["Coding<br>HumanEval, MBP"]
```

**Diagram: Collaborative Evaluation Framework**

Sources: [README.md:46-81]()

This collaborative evaluation approach leveraged the expertise of all partners to design and implement a diverse set of benchmarks that could holistically assess the model's capabilities, particularly in areas like Chinese language understanding, where the academic institutions brought specialized knowledge.

## Publication and Attribution

The collaborative nature of InternLM's development is recognized in the project's citation format, which attributes the work to the "InternLM Team" rather than individual organizations, highlighting the joint nature of the development effort.

```
@misc{2023internlm,
    title={InternLM: A Multilingual Language Model with Progressively Enhanced Capabilities},
    author={InternLM Team},
    howpublished = {\url{https://github.com/InternLM/InternLM-techreport}},
    year={2023}
}
```

Sources: [README.md:87-93]()

## Summary

The development of InternLM represents a successful collaboration between industry leaders (Shanghai AI Lab and SenseTime) and academic institutions (CUHK, Fudan University, and Shanghai Jiaotong University). This collaborative approach combined industrial-scale resources with academic expertise to create a state-of-the-art multilingual language model with 104B parameters.

The collaboration spanned multiple technical aspects, including model architecture design, development of the Uniscale-LLM training system, implementation of a multi-phase progressive training process, and creation of a comprehensive evaluation framework.

Sources: [README.md:3-3](), [README.md:13-13]()

---

# Page: Technical Resources

# Technical Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM.pdf](InternLM.pdf)
- [README.md](README.md)

</details>



This document provides a comprehensive index of technical resources related to the InternLM model. It covers the primary technical documentation, evaluation frameworks, and reference materials that researchers and developers can use to understand the model's architecture, capabilities, and benchmarks. For implementation details of the model, see [Model Architecture](#2), and for training procedures, see [Training Methodology](#3).

## Primary Technical Documentation

The main technical documentation for InternLM includes a comprehensive technical report that details the model's architecture, training methodology, and evaluation results.

### Technical Report

The official technical report is the primary reference document for InternLM:

- **PDF Document**: Available in the repository root directory [README.md:5-7]()
- **Access Method**: Right-click the PDF link in the README to download directly
- **Content Scope**: Complete technical specifications of the 104B parameter model, training process on 1.6T tokens, and comprehensive evaluation results

### Citation Information

When referencing InternLM in academic or research work, use the following citation format:

```BibTeX
@misc{2023internlm,
    title={InternLM: A Multilingual Language Model with Progressively Enhanced Capabilities},
    author={InternLM Team},
    howpublished = {\url{https://github.com/InternLM/InternLM-techreport}},
    year={2023}
}
```

Sources: [README.md:85-94]()

## Technical Resource Ecosystem

The diagram below illustrates the ecosystem of technical resources related to InternLM and how they interconnect:

### Resource Organization Diagram

```mermaid
graph TD
    subgraph "Primary Documentation"
        TechReport["Technical Report"]
        TechReport --> Architecture["Model Architecture Documentation"]
        TechReport --> TrainingDocs["Uniscale-LLM Training Documentation"]
        TechReport --> EvalResults["Evaluation Results"]
    end
    
    subgraph "Evaluation Resources"
        Benchmarks["Benchmark Documentation"]
        Leaderboards["Benchmark Leaderboards"]
        PerformanceViz["Performance Visualizations"]
        
        Benchmarks --> ComprehensiveBench["Comprehensive Benchmarks"]
        Benchmarks --> SpecificBench["Specific Capability Benchmarks"]
        
        ComprehensiveBench --> MMLU["MMLU Documentation"]
        ComprehensiveBench --> AGIEval["AGIEval Documentation"]
        ComprehensiveBench --> CEval["C-Eval Documentation"]
        ComprehensiveBench --> Gaokao["GAOKAO-Bench Documentation"]
        
        SpecificBench --> KnowledgeQA["Knowledge QA: TriviaQA, NaturalQuestions"]
        SpecificBench --> ReadingComp["Reading Comprehension: RACE"]
        SpecificBench --> ChineseUnderstanding["Chinese Understanding: CLUE, FewCLUE"]
        SpecificBench --> Mathematics["Mathematics: GSM8k, MATH"]
        SpecificBench --> Coding["Coding: HumanEval, MBP"]
        
        Leaderboards --> CEvalLeaderboard["C-Eval Leaderboard"]
    end
    
    subgraph "Reference Materials"
        Citations["Citation Format"]
        GitHubRepo["GitHub Repository Documentation"]
    end
    
    TechReport --> Benchmarks
    EvalResults --> PerformanceViz
    Benchmarks --> Leaderboards
```

Sources: [README.md:11-82]()

## Evaluation Resources

### Benchmark Documentation

InternLM has been evaluated on multiple benchmarks to assess its capabilities. The technical documentation provides detailed information about the following evaluation frameworks:

| Benchmark Type | Description | Documentation Location |
|----------------|-------------|------------------------|
| MMLU | Multi-task Language Understanding benchmark based on US exams | Technical Report, [README.md:26-28]() |
| AGIEval | Microsoft Research benchmark for human-oriented exams from China and US | Technical Report, [README.md:30-33]() |
| C-Eval | Comprehensive benchmark for Chinese language models (14,000 questions, 52 subjects) | Technical Report, [README.md:34-38]() |
| GAOKAO-Bench | Benchmark based on Chinese college entrance exams | Technical Report, [README.md:40-44]() |

#### Specific Capability Assessments

Additional benchmark documentation for specific capabilities:

| Capability | Benchmarks | Documentation Location |
|------------|------------|------------------------|
| Knowledge QA | TriviaQA, NaturalQuestions | Technical Report, [README.md:73]() |
| Reading Comprehension | RACE | Technical Report, [README.md:74]() |
| Chinese Understanding | CLUE, FewCLUE | Technical Report, [README.md:75]() |
| Mathematics | GSM8k, MATH | Technical Report, [README.md:76]() |
| Coding | HumanEval, MBP | Technical Report, [README.md:77]() |

Sources: [README.md:26-44](), [README.md:73-77]()

### Benchmark Leaderboards

The repository references the following benchmark leaderboards:

- **C-Eval Leaderboard**: Live leaderboard available at [https://cevalbenchmark.com/static/leaderboard.html](https://cevalbenchmark.com/static/leaderboard.html) [README.md:58-59]()

### Performance Visualizations

Visual resources demonstrating InternLM's performance on benchmarks:

| Visualization | Content | Location |
|---------------|---------|----------|
| Exam Benchmarks Overview | Comparison across comprehensive exams | [README.md:46]() |
| MMLU Results | Performance visualization on MMLU | [README.md:50]() |
| AGIEval Results | Performance visualization on AGIEval | [README.md:54]() |
| C-Eval Results | Performance visualization and leaderboard | [README.md:63]() |
| GAOKAO-Bench Results | Performance visualization on Chinese college entrance exams | [README.md:67]() |

Sources: [README.md:46-67]()

## Resource-Model Integration Diagram

The following diagram illustrates how technical resources relate to different aspects of the InternLM model system:

```mermaid
graph TB
    subgraph "InternLM System"
        InternLM["InternLM 104B Model"]
        Uniscale["Uniscale-LLM Training System"]
        TrainingPipeline["Training Pipeline"]
        EvalFramework["Evaluation Framework"]
    end
    
    subgraph "Technical Resources"
        TechReport["Technical Report (InternLM.pdf)"]
        BenchmarkDocs["Benchmark Documentation"]
        ResultsViz["Performance Visualizations"]
        Citation["Citation Information"]
    end
    
    InternLM --- TrainingPipeline
    TrainingPipeline --- Uniscale
    InternLM --- EvalFramework
    
    TechReport --> |"Documents"| InternLM
    TechReport --> |"Documents"| Uniscale
    TechReport --> |"Documents"| TrainingPipeline
    TechReport --> |"Documents"| EvalFramework
    
    BenchmarkDocs --> |"Describes"| EvalFramework
    EvalFramework --> |"Generates"| ResultsViz
    
    Citation --- |"References"| TechReport
```

Sources: [README.md:5-7](), [README.md:13](), [README.md:26-44](), [README.md:46-67](), [README.md:85-94]()

## Onboarding Resources

For new researchers and developers working with InternLM, this section outlines the recommended sequence for exploring the technical resources:

1. **Start with the Technical Report**: The comprehensive technical report ([InternLM.pdf]()) provides an overview of the entire system
2. **Review Benchmark Documentation**: Understand how InternLM's capabilities are measured
3. **Examine Performance Visualizations**: See how InternLM compares to other models
4. **Reference Leaderboards**: Check the current state-of-the-art performance

### Technical Resource Access Path

```mermaid
flowchart LR
    Start["New Developer/Researcher"] --> ReadTechReport["Read Technical Report"]
    ReadTechReport --> IdentifyFocus["Identify Area of Focus"]
    IdentifyFocus --> Architecture["Model Architecture"]
    IdentifyFocus --> Training["Training Methodology"]
    IdentifyFocus --> Evaluation["Evaluation Framework"]
    Architecture --> ArchitecturePage["Model Architecture Documentation"]
    Training --> TrainingPage["Training Methodology Documentation"]
    Evaluation --> EvaluationPage["Evaluation Framework Documentation"]
```

Sources: [README.md:5-7](), [README.md:11-13]()

## Additional Technical Resources

The InternLM team mentions ongoing work on additional evaluations and tests, with new results to be shared as work proceeds. Users should monitor the official repository for updates.

Sources: [README.md:81-82]()

## Related Documentation Pages

- [Overview](#1) - Introduction to InternLM
- [Model Architecture](#2) - Detailed technical architecture
- [Training Methodology](#3) - Training procedures and Uniscale-LLM system
- [Evaluation Framework](#4) - Comprehensive evaluation methodology
- [Development Collaboration](#5) - Development organizations and contributions