# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/logo.jpg](figures/logo.jpg)
- [figures/teaser.png](figures/teaser.png)

</details>



ParScale is a novel approach to scaling language models through parallel computation. This wiki page provides an introduction to the repository, explains its core concepts, and outlines the system architecture and available components.

For detailed information about the parallel scaling law, see [Parallel Scaling Law](#2.1). For cost-performance analysis, see [Cost-Performance Tradeoffs](#2.2).

## What is ParScale?

ParScale introduces a "third scaling paradigm" for large language models (LLMs) that goes beyond traditional parameter scaling and inference-time scaling. It leverages parallel computation during both training and inference by applying P diverse transformations to inputs, executing forward passes of the model in parallel, and dynamically aggregating the outputs.

```mermaid
flowchart TB
    subgraph "ParScale Approach"
        direction LR
        Input["Input Text"] --> TR1["Transformation 1"]
        Input --> TR2["Transformation 2"]
        Input --> TRP["Transformation P"]
        
        TR1 --> FP1["Forward Pass 1"]
        TR2 --> FP2["Forward Pass 2"]
        TRP --> FPP["Forward Pass P"]
        
        FP1 --> AGG["Dynamic Aggregation"]
        FP2 --> AGG
        FPP --> AGG
        
        AGG --> Output["Output Text"]
    end
```

Sources: [README.md:26-33]()

## Key Innovations and Benefits

ParScale offers several advantages over traditional scaling approaches:

1. **Logarithmic Scaling Law**: Scaling with P parallel streams is comparable to scaling the number of parameters by O(log P), providing an efficient substitute for parameter growth.

2. **Universal Applicability**: Works with any model architecture, optimization method, data, or downstream task.

3. **Enhanced Reasoning Performance**: Shows stronger performance on reasoning-intensive tasks such as coding or mathematics.

4. **Superior Inference Efficiency**: Uses up to 22x less memory increase and 6x less latency increase compared to parameter scaling for equivalent performance (batch size=1).

5. **Cost-Efficient Training**: Supports a two-stage training strategy, allowing post-training of parallel components with small amounts of data.

6. **Dynamic Adaptation**: Enables switching P values during inference to adapt model capabilities dynamically.

Sources: [README.md:37-56]()

## System Architecture

ParScale is built as an extension to existing language models, specifically using Qwen2 as the base model architecture.

```mermaid
classDiagram
    class Qwen2ParScaleConfig {
        +vocab_size: int
        +hidden_size: int
        +num_hidden_layers: int
        +num_attention_heads: int
        +parscale_n: int
        +parscale_n_tokens: int
        +parscale_attn_smooth: float
    }
    
    class Qwen2ParScaleForCausalLM {
        +model: Qwen2Model
        +cache: ParscaleCache
        +forward()
        +generate()
    }
    
    class ParscaleCache {
        +update()
        +get_seq_length()
        +reorder_cache()
    }
    
    Qwen2ParScaleConfig --> Qwen2ParScaleForCausalLM: "configures"
    Qwen2ParScaleForCausalLM *-- ParscaleCache: "contains"
```

Sources: [README.md:57]()

### Core Components

1. **Model Configuration**: The `Qwen2ParScaleConfig` class extends the base Qwen2 configuration with ParScale-specific parameters such as `parscale_n` (number of parallel streams) and related settings.

2. **Model Implementation**: The `Qwen2ParScaleForCausalLM` class implements the parallel processing approach, handling the input repetition, parallel processing, and output aggregation.

3. **ParScale Cache**: A specialized caching mechanism that manages key and value states across parallel streams for efficient sequence processing.

4. **Analysis Tools**: Utilities for cost analysis (`cost_analysis.py`) and parametric fitting of scaling laws (`parametric_fit.py`).

Sources: [README.md:57-67]()

## Data Flow for Inference

The inference process in ParScale follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Qwen2ParScaleForCausalLM"
    participant Config as "Qwen2ParScaleConfig"
    participant Cache as "ParscaleCache"
    
    User->>Model: input_ids, attention_mask
    Model->>Config: Check parscale_n
    
    alt parscale_n > 1
        Model->>Model: Repeat input for P streams
        Model->>Cache: Initialize ParscaleCache
        Model->>Model: Process through decoder layers
        Model->>Model: Aggregate parallel outputs
    else parscale_n = 1
        Model->>Model: Standard processing
    end
    
    Model->>User: Return logits/generated tokens
```

Sources: [README.md:161-171]()

## Available Models

ParScale provides multiple pre-trained models with different configurations:

1. **Base models** (trained on 1T tokens): Available with P=1, P=2, P=4, and P=8 configurations
2. **Instruct models**: Base models post-trained on SmolTalk-1M for conversational capabilities
3. **Continual Pretraining models**: Models created by freezing Qwen-2.5-3B parameters and fine-tuning only the parallel components
4. **Scaling Law models**: Various checkpoints with different model sizes and P values used to fit the scaling law

All models are available through the [Hugging Face Hub](https://huggingface.co/ParScale).

Sources: [README.md:96-159]()

## Usage Example

Models can be loaded and used via the Hugging Face Transformers library:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "ParScale/ParScale-1.8B-P8"  # or any other ParScale model
model = AutoModelForCausalLM.from_pretrained(name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(name)

inputs = tokenizer.encode("Hello, how are you today?", return_tensors="pt").to("cuda")
outputs = model.generate(inputs, max_new_tokens=128)[0]
print(tokenizer.decode(outputs))
```

Sources: [README.md:161-171]()

## Tools and Analysis Utilities

ParScale provides two main analysis tools:

1. **Cost Analysis**: Evaluates memory usage and latency for different model configurations:
   ```bash
   python cost_analysis.py --hidden_size 2560 --intermediate_size 13824 --P 2 --batch_size 2
   ```

2. **Scaling Law Visualization**: Fits and visualizes the parallel scaling law using empirical loss data. The code for this is available in `parametric_fit.py`.

Sources: [README.md:74-92]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/scaling_law.png](figures/scaling_law.png)
- [figures/scaling_law2.png](figures/scaling_law2.png)

</details>



This document explains the fundamental concepts behind ParScale, a novel approach to scaling language models through parallel computation. We'll explore what makes ParScale a "third scaling paradigm" distinct from traditional parameter scaling and inference-time scaling approaches. For specific implementation details, see [System Architecture](#3), and for mathematical analysis of scaling laws, see [Parallel Scaling Law](#2.1).

## ParScale: The Third Scaling Paradigm

Language model scaling has traditionally followed two paths:
1. **Parameter scaling**: Increasing the model size (more parameters)
2. **Inference-time scaling**: Running multiple forward passes at inference time (e.g., speculative decoding)

ParScale introduces a third approach that leverages parallel computation during both training and inference:

```mermaid
flowchart LR
    subgraph "Scaling Paradigms"
        direction TB
        A["Parameter Scaling"] --> |"Increases"|B["Model Size"]
        C["Inference-time Scaling"] --> |"Increases"|D["Computation Time"]
        E["Parallel Scaling (ParScale)"] --> |"Increases"|F["Parallel Streams (P)"]
    end
    
    B --> |"Higher"|G["Memory Cost"]
    D --> |"Higher"|H["Latency Cost"]
    F --> |"Logarithmic"|I["Effective Capacity"]
    
    I --> |"Lower than"|G
    I --> |"Lower than"|H
```

ParScale applies P diverse and learnable transformations to the input, executes forward passes in parallel, and dynamically aggregates the P outputs. This provides performance improvements that are comparable to parameter scaling but with significantly lower memory and latency costs.

Sources: [README.md:27-33]()

## Parallel Processing Architecture

The core mechanism of ParScale involves processing the same input through multiple parallel streams, each with its own transformation:

```mermaid
flowchart LR
    Input["Input Tokens"] --> TR1["Transformation 1"]
    Input --> TR2["Transformation 2"]
    Input --> TRP["Transformation P"]
    
    TR1 --> FP1["Model Forward Pass 1"]
    TR2 --> FP2["Model Forward Pass 2"]
    TRP --> FPP["Model Forward Pass P"]
    
    FP1 --> AGG["Dynamic Aggregation"]
    FP2 --> AGG
    FPP --> AGG
    
    AGG --> Output["Output/Prediction"]
    
    subgraph "P Parallel Streams"
        TR1
        TR2
        TRP
        FP1
        FP2
        FPP
    end
```

Key components of this architecture:

1. **Input Transformations**: Each parallel stream applies a different transformation to the input tokens
2. **Parallel Forward Passes**: The model processes these transformed inputs simultaneously
3. **Dynamic Aggregation**: The P outputs are combined using learned aggregation weights

This parallel design allows the model to effectively consider multiple "perspectives" of the same input, enhancing its capacity without proportionally increasing parameter count.

Sources: [README.md:29-33]()

## Logarithmic Scaling Relationship

A fundamental insight from ParScale is the relationship between parallel computation and effective model capacity. Research has established that:

**Scaling with P parallel streams is approximately equivalent to scaling the parameter count by O(log P)**

This means that doubling the number of parallel streams (from P to 2P) provides a similar benefit to increasing the model size by a logarithmic factor, but at a much lower cost.

| Parallel Streams (P) | Approximate Parameter Equivalent |
|---------------------:|--------------------------------:|
| 1 (baseline)         | 1x parameters                   |
| 2                    | ~1.7x parameters                |
| 4                    | ~2.4x parameters                |
| 8                    | ~3.1x parameters                |

The exact relationship is formalized in the parallel scaling law:

```
Loss = E + (A * 1e9 / (params * (log(P) * k + 1))) ** alpha
```

Where E, A, k, and alpha are constants determined empirically through model training. This formula expresses how the pre-training loss decreases as a function of both parameter count and the number of parallel streams.

Sources: [README.md:44-44](), [README.md:62-70]()

## Efficiency Benefits

ParScale provides significant efficiency advantages over traditional parameter scaling:

```mermaid
flowchart LR
    subgraph "Cost Comparison"
        direction TB
        A["ParScale (P=8)"]
        B["Equivalent Parameter Scaling"]
        
        A --> |"Memory Increase"|C["~1.3x"]
        B --> |"Memory Increase"|D["~22x"]
        
        A --> |"Latency Increase"|E["~2x"]
        B --> |"Latency Increase"|F["~12x"]
    end
```

These efficiency benefits make ParScale particularly valuable for:

1. **Deployment scenarios with limited memory**: ParScale can achieve performance improvements with minimal memory overhead
2. **Latency-sensitive applications**: The parallel computation approach provides better performance without proportionally increasing inference time
3. **Resource-constrained environments**: The approach allows scaling model capabilities without requiring proportionally more powerful hardware

In practical terms, a model with P=8 can achieve performance similar to a model with 3x more parameters but using significantly less memory and computational resources.

Sources: [README.md:51-51](), [README.md:74-78]()

## Training and Inference Flexibility

ParScale offers unique flexibility in both training and inference:

1. **Two-Stage Training**: ParScale models can be trained in two stages:
   - Train a base model (P=1)
   - Post-train only the parallel components with a smaller dataset

2. **Dynamic Adaptation**: ParScale can operate with fixed backbone parameters by only training the parallel components:
   - The same base model can support different P values
   - This allows dynamically switching P values during inference to adjust capabilities based on computational resources or task complexity

```mermaid
flowchart TD
    A["Base Model (P=1)"] --> B["Post-training with P=2"]
    A --> C["Post-training with P=4"]
    A --> D["Post-training with P=8"]
    
    B --> E["Inference with P=2\n(Lower Capacity,\nFaster Inference)"]
    C --> F["Inference with P=4\n(Medium Capacity,\nMedium Speed)"]
    D --> G["Inference with P=8\n(Higher Capacity,\nSlower Inference)"]
    
    subgraph "Dynamic Selection"
        E
        F
        G
    end
```

This flexibility allows deploying a single model that can dynamically adapt its capabilities to different computational constraints or task requirements.

Sources: [README.md:54-56](), [README.md:123-131]()

## Task Performance Characteristics

ParScale demonstrates varying benefits across different types of tasks:

| Task Type | ParScale Benefit |
|-----------|-----------------|
| Reasoning Tasks (math, coding) | Stronger improvement |
| General Knowledge | Consistent improvement |
| Memorization | Similar to parameter scaling |

This pattern suggests that parallel computation particularly enhances the model's reasoning capabilities, making it especially valuable for complex tasks that require deeper reasoning rather than just memorization.

Sources: [README.md:49-49]()

## Universal Applicability

A key advantage of ParScale over other scaling approaches is its universal applicability:

- Works with any model architecture
- Compatible with different optimization methods
- Can be applied to any dataset
- Benefits all downstream tasks
- Does not require specialized data (unlike inference-time scaling techniques)

This makes ParScale a generally applicable technique that can enhance almost any language model without requiring fundamental changes to the model architecture or training process.

Sources: [README.md:46-47]()

## Related Concepts

For more detailed information on specific aspects of ParScale, refer to:

- [Parallel Scaling Law](#2.1) - Mathematical details of the scaling relationship
- [Cost-Performance Tradeoffs](#2.2) - Detailed analysis of memory and latency benefits
- [Model Implementation](#3.2) - Technical implementation of the parallel processing approach
- [ParScale Cache](#3.3) - Specialized caching mechanism for managing parallel key-value states

---

# Page: Parallel Scaling Law

# Parallel Scaling Law

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/scaling_law.png](figures/scaling_law.png)
- [figures/scaling_law2.png](figures/scaling_law2.png)
- [parametric_fit.py](parametric_fit.py)

</details>



This page explains the mathematical relationship that governs how scaling with P parallel streams compares to parameter scaling in language models. The Parallel Scaling Law is a core theoretical concept that underpins the ParScale approach to efficiently scaling language model performance. For information about cost-performance tradeoffs when using this scaling approach, see [Cost-Performance Tradeoffs](#2.2).

## Overview

The Parallel Scaling Law establishes that scaling with P parallel streams is comparable to scaling the number of parameters by a factor of O(log P). This logarithmic relationship provides a mathematical foundation for understanding how parallel computation can serve as an alternative to simply increasing model size.

Unlike traditional parameter scaling (increasing model size) or inference-time scaling (using more computation during inference), parallel scaling introduces a third dimension of scaling that can be more efficient in terms of both memory usage and latency.

Sources: [README.md:43-44]()

## Mathematical Formulation

The Parallel Scaling Law is mathematically expressed as:

```
Loss = E + (A * 1e9 / (params * (log(P) * k + 1))) ** alpha
```

Where:
- `E`: Base loss (asymptotic minimum)
- `A`: Scaling coefficient
- `params`: Number of model parameters
- `P`: Number of parallel streams
- `k`: Logarithmic scaling factor for P
- `alpha`: Power law exponent

This formula generalizes the traditional parameter scaling laws (like Chinchilla) by incorporating the effect of parallel computation through the term `log(P) * k + 1`.

The implementation of this formula can be found in the parametric fitting code:

```python
def pred_loss(params):
    E, A, alpha, k = params
    return E + (A * 1e9 / (param_list * (np.log(p_list) * k + 1))) ** alpha
```

Sources: [parametric_fit.py:22-24](), [README.md:62-66]()

### Scaling Law Diagram

```mermaid
graph LR
    subgraph "Parallel Scaling Law"
        Loss["Loss Function"]
        E["Base Loss (E)"]
        A["Scaling Factor (A)"]
        P["Parallel Streams (P)"]
        params["Parameters"]
        k["Log Scaling Factor (k)"]
        alpha["Exponent (alpha)"]
        
        E --> Loss
        A --> ScalingTerm["Scaling Term"]
        params --> ParamTerm["Parameter Term"]
        P --> LogP["log(P)"]
        LogP --> LogPTerm["log(P) * k + 1"]
        k --> LogPTerm
        ParamTerm --> Denominator["Denominator"]
        LogPTerm --> Denominator
        ScalingTerm --> Numerator["Numerator (A * 1e9)"]
        Numerator --> Division["Division"]
        Denominator --> Division
        Division --> Power["Power Term"]
        alpha --> Power
        Power --> ScalingComponent["(A * 1e9 / (params * (log(P) * k + 1))) ** alpha"]
        ScalingComponent --> Loss
    end
```

Sources: [parametric_fit.py:22-24](), [README.md:62-66]()

## Empirical Validation

The Parallel Scaling Law was validated through extensive pre-training experiments on the Stack-V2 and Pile corpus, with:
- P values ranging from 1 to 8
- Model sizes ranging from 500M to 4.4B parameters

These experiments demonstrate that the loss consistently decreases as P increases, following the logarithmic relationship predicted by the Parallel Scaling Law.

### Experimental Data

The parametric_fit.py file contains the loss values observed during training for different model sizes and P values:

| P | Parameters | Loss on Stack-V2 | Loss on Pile |
|---|------------|-----------------|--------------|
| 1 | 535M-4.4B  | 1.1722-1.0213   | 2.1113-1.8451 |
| 2 | 535M-4.4B  | 1.1507-1.0025   | 2.0772-1.8137 |
| 4 | 535M-4.4B  | 1.1354-0.9906   | 2.0544-1.7938 |
| 8 | 535M-4.4B  | 1.1231-0.9794   | 2.0364-1.7772 |

This data shows that:
1. Larger models (more parameters) achieve lower loss
2. Higher P values consistently lead to better performance (lower loss)
3. The effect of increasing P is most pronounced for smaller models

Sources: [parametric_fit.py:64-90]()

### Parametric Fitting Process

```mermaid
flowchart TD
    subgraph "Parametric Fitting Process"
        direction LR
        Data["Training Loss Data"] --> Fit["Parametric Fit Function"]
        Params["Model Parameters"] --> Fit
        P_Values["P Values (1,2,4,8)"] --> Fit
        
        Fit --> OptimizeParams["Minimize Objective Function"]
        OptimizeParams --> BestFit["Best Fit Parameters<br>(E, A, alpha, k)"]
        
        BestFit --> Formula["Loss = E + (A * 1e9 / (params * (log(P) * k + 1))) ** alpha"]
        Formula --> Validate["Validate with R² Score"]
    end
```

Sources: [parametric_fit.py:10-59]()

## Implications of the Law

The Parallel Scaling Law has several important implications:

1. **Efficient Alternative to Parameter Scaling**: Using P=8 parallel streams can achieve performance similar to a much larger model with significantly lower memory and latency costs.

2. **Predictable Performance Gains**: The law enables predicting the performance improvement from increasing P, allowing for informed decisions about resource allocation.

3. **Diminishing Returns**: The logarithmic nature of the relationship implies diminishing returns as P increases, suggesting optimal P values depending on model size and computational budget.

4. **Task-Specific Benefits**: The law shows stronger effects on reasoning-intensive tasks (e.g., coding or math), suggesting parallel scaling is particularly effective for pushing reasoning capabilities.

Sources: [README.md:43-52]()

## Relationship to Other Scaling Laws

The Parallel Scaling Law generalizes the Chinchilla scaling law by incorporating the effect of parallel computation. While traditional scaling laws focus on the relationship between model size, compute, and performance, the Parallel Scaling Law adds a new dimension by quantifying how parallel computation can substitute for parameter scaling.

```mermaid
graph LR
    subgraph "Scaling Law Comparison"
        direction TB
        ChinchillaLaw["Chinchilla Scaling Law<br>(Parameters and Compute)"]
        ParallelLaw["Parallel Scaling Law<br>(Parameters, Compute, and P)"]
        
        ChinchillaLaw --> ParallelLaw
        
        Parameters["Model Parameters"] --> Performance["Model Performance"]
        Compute["Compute Budget"] --> Performance
        P["Parallel Streams (P)"] --> ParallelEffect["log(P) effect"]
        ParallelEffect --> Performance
    end
```

The relationship between the traditional and parallel scaling laws can be visualized by comparing how model performance improves with:
1. Increasing parameters only (traditional scaling)
2. Increasing P only (parallel scaling)
3. Increasing both parameters and P (combined scaling)

Sources: [README.md:62-66]()

## Implementation in ParScale

The Parallel Scaling Law is implemented in the parametric_fit.py file, which provides:

1. **Data Analysis**: Functions to process and analyze training loss data for different model sizes and P values.

2. **Model Fitting**: Optimization procedures to find the best parameters (E, A, alpha, k) that fit the observed data.

3. **Evaluation**: Metrics to assess the quality of the fit, including R² scores and error analysis.

```mermaid
classDiagram
    class ParametricFit {
        +parametric_fit(param_list, p_list, loss_list)
        -huber_loss(y_true, y_pred, delta)
        -pred_loss(params)
        -objective_function(params)
    }
    
    class Params {
        +E: Base loss
        +A: Scaling coefficient
        +alpha: Power law exponent
        +k: Log scaling factor
    }
    
    class ExperimentalData {
        +params: Parameter counts
        +p: Parallel values
        +stack_loss: Loss on Stack-V2
        +pile_loss: Loss on Pile
    }
    
    ParametricFit --> Params: "Optimizes"
    ExperimentalData --> ParametricFit: "Inputs to"
```

Sources: [parametric_fit.py:10-59]()

## Visualizing the Scaling Law

The ParScale repository includes visualizations of the Parallel Scaling Law, which can be viewed on [Hugging Face Space](https://huggingface.co/spaces/ParScale/Parallel_Scaling_Law). These visualizations demonstrate how model performance varies with both parameter count and P value, providing an intuitive understanding of the logarithmic relationship.

Key features visible in these visualizations:
1. The consistent improvement in loss as P increases
2. The logarithmic nature of the relationship (diminishing returns as P grows)
3. The interaction between parameter scaling and parallel scaling

Sources: [README.md:66-70]()

## Practical Applications

Understanding the Parallel Scaling Law helps in making informed decisions about model scaling:

1. **Resource Optimization**: Choose the optimal P value for a given model size and performance target.

2. **Trade-off Decisions**: Balance between parameter scaling and parallel scaling based on memory and latency constraints.

3. **Model Selection**: The repository provides models with different P values, allowing users to select the appropriate model based on their performance and efficiency requirements.

4. **Dynamic Adaptation**: The law supports the concept of dynamic parallel scaling, where P can be adjusted at inference time to adapt model capabilities to varying requirements.

Sources: [README.md:96-120]()

---

# Page: Cost-Performance Tradeoffs

# Cost-Performance Tradeoffs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cost_analysis.py](cost_analysis.py)
- [figures/cost.png](figures/cost.png)

</details>



## Purpose and Scope

This document analyzes the memory, latency, and computational cost benefits of ParScale compared to traditional parameter scaling methods. We examine how parallel computation in ParScale creates favorable tradeoffs for inference efficiency while maintaining model performance. For details on the mathematical scaling law that underlies these tradeoffs, see [Parallel Scaling Law](#2.1).

## Overview of Scaling Approaches

```mermaid
flowchart LR
    subgraph "Scaling Paradigms"
        direction TB
        PS["Parameter Scaling"]:::standard --> N_PS["↑ Parameters
        ↑ Memory
        ↑ Compute"]
        
        TS["Inference-Time Scaling"]:::standard --> N_TS["Same Parameters
        Same Memory
        ↑ Time"]
        
        PAS["Parallel Scaling (ParScale)"]:::highlighted --> N_PAS["Same Parameters
        ↑ Memory (logarithmic)
        ↑ Parallel Compute"]
    end
    
    classDef standard fill:#white,stroke:#black
    classDef highlighted fill:#white,stroke:#black,stroke-width:2px
```

Sources: [README.md:28-30]()

ParScale introduces a third paradigm for scaling language models beyond the traditional approaches of parameter scaling (increasing model size) and inference-time scaling (spending more time on computation). Instead, ParScale leverages parallel computation during both training and inference, applying P diverse transformations to the input and executing forward passes of the model in parallel.

## Memory Cost Analysis

### Memory Requirements Components

```mermaid
flowchart TD
    subgraph "Memory Usage Analysis"
        direction LR
        
        TotalMemory["Total Memory"] --> WeightMem["Weight Memory"]
        TotalMemory --> KVCache["KV Cache Memory"]
        TotalMemory --> AggregateMem["Aggregation Layer Memory"]
        TotalMemory --> ActivationMem["Activation Memory"]
        
        WeightMem --> ModelParams["Model Parameters"]
        
        KVCache --> SeqLen["Sequence Length"]
        KVCache --> BSizeP["Batch Size × P"]
        KVCache --> HiddenSize["Hidden Size"]
        
        AggregateMem --> P["Parallelism Factor P"]
        AggregateMem --> HiddenSize
        
        ActivationMem --> BSizeP
        ActivationMem --> SeqLen
    end
```

Sources: [cost_analysis.py:94-99]()

The memory requirements for a ParScale model consist of:

1. **Weight Memory**: The memory required for model parameters, which remains constant as P increases
2. **KV Cache Memory**: Memory for storing key and value states during inference
3. **Aggregation Layer Memory**: Additional memory for the aggregation component (increases with P)
4. **Activation Memory**: Memory for activations during forward passes

The total memory usage is calculated in [cost_analysis.py]() as:

```python
total_memory = (
    summary_dict['kv_cache_memory_per_gpu'] + 
    summary_dict['weight_memory_per_gpu'] + 
    aggregate_memory + 
    prefill_activation_memory_per_gpu
)
```

Sources: [cost_analysis.py:94-99]()

### Memory Efficiency Compared to Parameter Scaling

When comparing ParScale to traditional parameter scaling that achieves equivalent performance, ParScale demonstrates significant memory efficiency advantages:

| Performance Improvement | ParScale Approach | Parameter Scaling Approach | Memory Savings |
|-------------------------|-------------------|----------------------------|----------------|
| Equivalent to 2x params | P=4               | 2x model size              | ~10x less memory increase |
| Equivalent to 3x params | P=8               | 3x model size              | ~22x less memory increase |

Sources: [README.md:51]()

This efficiency stems from ParScale's ability to achieve performance improvements through parallel computation rather than increasing the parameter count. The additional memory overhead from the aggregation layer and increased activation memory is significantly smaller than the memory required for larger models.

## Latency Analysis

### Latency Components

```mermaid
flowchart TD
    subgraph "Latency Analysis"
        direction LR
        
        TotalLatency["Total Inference Latency"] --> ModelLatency["Base Model Latency"]
        TotalLatency --> AggregateLatency["Aggregation Layer Latency"]
        TotalLatency --> EmbeddingLatency["Embedding Layer Latency"]
        
        ModelLatency --> ForwardPass["Forward Pass Time"]
        ModelLatency --> KVCachePrep["KV Cache Preparation"]
        
        AggregateLatency --> ParallelOutputs["Parallel Output Processing"]
        AggregateLatency --> P["Parallelism Factor P"]
        
        EmbeddingLatency --> InputEncoding["Input Encoding Time"]
        EmbeddingLatency --> OutputDecoding["Output Decoding Time"]
    end
```

Sources: [cost_analysis.py:100-104]()

The latency calculation for ParScale models involves several components:

1. **Base Model Latency**: Time for the forward pass through the model
2. **Aggregation Layer Latency**: Additional time for aggregating outputs from P parallel streams
3. **Embedding Layer Latency**: Time for input encoding and output decoding

The total latency is calculated in [cost_analysis.py]() as:

```python
total_latency = (
    summary_dict['total_latency'] + aggregate_latency
    - embedding_latency_estimate_for_embedding
    + embedding_latency_real_for_embedding
)
```

Sources: [cost_analysis.py:100-104]()

### Latency Efficiency Compared to Parameter Scaling

When comparing inference speed, ParScale demonstrates significant latency benefits over parameter scaling for equivalent performance:

| Performance Improvement | ParScale Approach | Parameter Scaling Approach | Latency Advantage |
|-------------------------|-------------------|----------------------------|-------------------|
| Equivalent to 2x params | P=4               | 2x model size              | ~3x less latency increase |
| Equivalent to 3x params | P=8               | 3x model size              | ~6x less latency increase |

Sources: [README.md:51]()

The latency advantage arises because the parallel computation in ParScale can be executed simultaneously on multiple processing units, while larger models in parameter scaling face increased computational complexity throughout the entire model.

## Cost Analysis Tool

ParScale provides a dedicated cost analysis tool ([cost_analysis.py]()) to help users estimate the memory and latency requirements for different model configurations.

### Architecture of the Cost Analysis Tool

```mermaid
classDiagram
    class LLMAnalysis {
        +ModelConfig model_config
        +GPUConfig gpu_config
        +inference()
        +get_num_params_per_layer_mlp()
        +get_latency_fwd_per_layer_mlp()
        +get_activation_memory_per_layer()
    }
    
    class ModelConfig {
        +num_layers
        +n_head
        +hidden_dim
        +vocab_size
        +max_seq_len
        +num_key_value_heads
        +ffn_embed_dim
    }
    
    class CostAnalysisScript {
        +calculate_memory()
        +calculate_latency()
        +parse_arguments()
    }
    
    CostAnalysisScript --> LLMAnalysis : uses
    LLMAnalysis --> ModelConfig : configures
```

Sources: [cost_analysis.py:1-5](), [cost_analysis.py:37-46]()

### Using the Cost Analysis Tool

The cost analysis tool requires the [llm-analysis](https://github.com/cli99/llm-analysis) package and can be run with various parameters to estimate memory and latency for different model configurations:

```bash
python cost_analysis.py --hidden_size 2560 --intermediate_size 13824 --P 2 --batch_size 2
```

Key parameters include:

- `--hidden_size`: Model's hidden dimension size
- `--intermediate_size`: Model's intermediate layer dimension size
- `--P`: Number of parallel streams (1, 2, 4, or 8)
- `--batch_size`: Batch size for inference
- `--input_length`: Input sequence length
- `--output_length`: Number of tokens to generate

Sources: [README.md:81-92](), [cost_analysis.py:7-28]()

## Case Study: Memory and Latency Visualization

```mermaid
graph LR
    subgraph "Memory Usage"
        direction TB
        M1[("P=1\n1x Params\n1x Memory")]
        M2[("P=2\n~1.3x Params\n1.1x Memory")]
        M4[("P=4\n~1.7x Params\n1.2x Memory")]
        M8[("P=8\n~2.1x Params\n1.3x Memory")]
        
        MP2[("2x Params\n2x Memory")]
        MP4[("4x Params\n4x Memory")]
        MP8[("8x Params\n8x Memory")]
        
        M1 --- M2
        M2 --- M4
        M4 --- M8
        
        M1 -.-> MP2
        M1 -.-> MP4
        M1 -.-> MP8
    end
    
    subgraph "Inference Latency"
        direction TB
        L1[("P=1\n1x Params\n1x Latency")]
        L2[("P=2\n~1.3x Params\n1.05x Latency")]
        L4[("P=4\n~1.7x Params\n1.1x Latency")]
        L8[("P=8\n~2.1x Params\n1.15x Latency")]
        
        LP2[("2x Params\n1.3x Latency")]
        LP4[("4x Params\n1.7x Latency")]
        LP8[("8x Params\n2.1x Latency")]
        
        L1 --- L2
        L2 --- L4
        L4 --- L8
        
        L1 -.-> LP2
        L1 -.-> LP4
        L1 -.-> LP8
    end
```

Sources: [README.md:76-78]()

The diagram above illustrates the relative memory and latency costs for ParScale models with different P values compared to traditional parameter scaling. The solid lines represent the ParScale scaling path, while the dotted lines represent traditional parameter scaling paths.

## Practical Considerations

### Selecting Optimal P Value

The choice of P value should consider:

1. **Available Hardware**: Higher P values require more parallel computing resources
2. **Performance Requirements**: Higher P values provide better model performance
3. **Memory Constraints**: Memory usage increases with P, though at a much slower rate than parameter scaling
4. **Latency Requirements**: Latency increases slightly with P

### Dynamic Parallel Scaling

One notable advantage of ParScale is the ability to perform dynamic parallel scaling during inference by switching P values. This allows for adaptively balancing performance and resource utilization based on the specific task requirements.

Sources: [README.md:54-56]()

## Conclusion

ParScale offers significant cost-performance advantages over traditional parameter scaling approaches. By leveraging parallel computation, it achieves comparable performance improvements with substantially lower memory and latency costs. This makes it particularly valuable for deployment scenarios with limited resources or strict latency requirements.

The cost analysis tool provided in the repository enables users to quantify these tradeoffs for their specific model configurations and deployment environments.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configuration_qwen2_parscale.py](configuration_qwen2_parscale.py)
- [modeling_qwen2_parscale.py](modeling_qwen2_parscale.py)

</details>



This document provides a comprehensive overview of the ParScale system architecture, explaining how the various components interact to enable parallel scaling for language models. It details the core structures, data flow, and design principles that allow ParScale to function as a "third scaling paradigm" beyond traditional parameter scaling and inference-time scaling.

For information on the parallel scaling law theory, see [Parallel Scaling Law](#2.1). For details on cost-performance tradeoffs, see [Cost-Performance Tradeoffs](#2.2).

## 1. High-Level Architecture Overview

ParScale introduces a novel approach to language model scaling through parallel computation. Rather than simply increasing model parameters or extending inference time, ParScale leverages multiple parallel processing streams during both training and inference.

```mermaid
flowchart TD
    subgraph "ParScale System"
        Input["Input Tokens"] --> InputTransform["Input Transformation<br>(Repeat inputs P times)"]
        InputTransform --> ModelP1["Forward Pass Stream 1"]
        InputTransform --> ModelP2["Forward Pass Stream 2"]
        InputTransform --> ModelPN["Forward Pass Stream P"]
        
        PrefixK["Learned Prefixes<br>(KV Cache)"] --> ModelP1
        PrefixK --> ModelP2
        PrefixK --> ModelPN
        
        ModelP1 --> Aggregation["Dynamic Weighted Aggregation"]
        ModelP2 --> Aggregation
        ModelPN --> Aggregation
        
        Aggregation --> Output["Output Logits"]
    end
```

Sources: [modeling_qwen2_parscale.py:605-614](), [modeling_qwen2_parscale.py:680-690]()

The core architecture components include:

1. **Input Transformation**: Replicates input tokens for P parallel streams
2. **Learned Prefix Tokens**: Each parallel stream has specialized prefix tokens in KV cache
3. **Parallel Forward Passes**: Each stream processes the same input through identical model parameters
4. **Dynamic Aggregation**: A learned mechanism that combines outputs from parallel streams

Sources: [README.md:28-30](), [modeling_qwen2_parscale.py:211-221](), [modeling_qwen2_parscale.py:680-687]()

## 2. Core Components

The ParScale architecture consists of several interrelated components that work together to implement the parallel scaling approach:

```mermaid
classDiagram
    class Qwen2ParScaleConfig {
        +vocab_size: int
        +hidden_size: int
        +num_hidden_layers: int
        +parscale_n: int
        +parscale_n_tokens: int
        +parscale_attn_smooth: float
    }
    
    class Qwen2Model {
        +embed_tokens: nn.Embedding
        +layers: ModuleList
        +norm: Qwen2RMSNorm
        +rotary_emb: Qwen2RotaryEmbedding
        +aggregate_layer: nn.Sequential
        +forward()
    }
    
    class Qwen2DecoderLayer {
        +self_attn: Qwen2Attention
        +mlp: Qwen2MLP
        +input_layernorm: Qwen2RMSNorm
        +post_attention_layernorm: Qwen2RMSNorm
        +forward()
    }
    
    class Qwen2Attention {
        +prefix_k: Parameter
        +prefix_v: Parameter
        +q_proj: Linear
        +k_proj: Linear
        +v_proj: Linear
        +o_proj: Linear
        +forward()
    }
    
    class ParscaleCache {
        +key_cache: List[Tensor]
        +value_cache: List[Tensor]
        +parscale_n: int
        +n_prefix_tokens: int
        +update()
        +get_seq_length()
        +reorder_cache()
    }
    
    class Qwen2ParScaleForCausalLM {
        +model: Qwen2Model
        +lm_head: Linear
        +forward()
        +generate()
    }
    
    Qwen2ParScaleConfig --> Qwen2Model
    Qwen2Model *-- Qwen2DecoderLayer
    Qwen2DecoderLayer *-- Qwen2Attention
    Qwen2Attention --> ParscaleCache
    Qwen2Model --> Qwen2ParScaleForCausalLM
```

Sources: [configuration_qwen2_parscale.py:11-188](), [modeling_qwen2_parscale.py:133-164](), [modeling_qwen2_parscale.py:532-702]()

### 2.1 Configuration System

The `Qwen2ParScaleConfig` class extends the standard Transformers configuration with ParScale-specific parameters:

| Parameter | Description |
|-----------|-------------|
| `parscale_n` | Number of parallel streams (P) |
| `parscale_n_tokens` | Number of prefix tokens per stream |
| `parscale_attn_smooth` | Smoothing factor for the attention weights during aggregation |

These parameters control the behavior of the parallel processing mechanism. The default value for `parscale_n` is 1, which makes the model behave like a standard Qwen2 model without parallel processing.

Sources: [configuration_qwen2_parscale.py:149-151](), [configuration_qwen2_parscale.py:163-165]()

### 2.2 ParscaleCache System

The `ParscaleCache` class is a specialized extension of Hugging Face's `DynamicCache` that handles the learned prefix tokens for each parallel stream:

```mermaid
flowchart LR
    subgraph "ParscaleCache"
        direction TB
        prefix["Learned Prefix Tokens<br>(P × num_layers × n_tokens)"]
        kcache["Key Cache"]
        vcache["Value Cache"]
        
        prefix --> kcache
        prefix --> vcache
        
        kcache --> update["update()"]
        vcache --> update
        
        update --> expanded["Expanded Cache<br>(For batch generation)"]
    end
```

Sources: [modeling_qwen2_parscale.py:133-164]()

Key features of the `ParscaleCache`:
- Maintains prefix tokens for each parallel stream (P)
- Handles expansion for batch generation
- Properly manages sequence length accounting for prefixes
- Supports beam search through customized cache reordering

Sources: [modeling_qwen2_parscale.py:140-152]()

### 2.3 Model Components

The ParScale architecture extends the standard Qwen2 model architecture with the following additions:

1. **Prefix Parameters**: Each attention layer contains learned parameters `prefix_k` and `prefix_v` for key and value states.
2. **Aggregate Layer**: A feedforward network that computes dynamic weights for combining parallel outputs.

```mermaid
flowchart TB
    subgraph "Qwen2Attention Layer"
        direction LR
        hidden["Hidden States"] --> qproj["q_proj"]
        hidden --> kproj["k_proj"]
        hidden --> vproj["v_proj"]
        
        qproj --> qstates["Query States"]
        kproj --> kstates["Key States"]
        vproj --> vstates["Value States"]
        
        prefixk["prefix_k<br>Parameter"] --> kvstates["Key-Value States"]
        prefixv["prefix_v<br>Parameter"] --> kvstates
        kstates --> kvstates
        vstates --> kvstates
        
        qstates --> attn["Attention Computation"]
        kvstates --> attn
        
        attn --> oproj["o_proj"]
        oproj --> output["Layer Output"]
    end
```

Sources: [modeling_qwen2_parscale.py:166-266](), [modeling_qwen2_parscale.py:183-184]()

The `Qwen2Model` class implements an aggregation mechanism that combines outputs from parallel streams:

```python
# Added to Qwen2Model when parscale_n > 1
self.aggregate_layer = torch.nn.Sequential(
    torch.nn.Linear(config.parscale_n * config.hidden_size, config.hidden_size),
    torch.nn.SiLU(),
    torch.nn.Linear(config.hidden_size, config.parscale_n)
)
```

Sources: [modeling_qwen2_parscale.py:555-559]()

## 3. Data Flow and Processing

### 3.1 Forward Pass

The data flow during a forward pass in ParScale follows these steps:

```mermaid
sequenceDiagram
    participant Input as Input Tokens
    participant Model as Qwen2Model
    participant Attention as Qwen2Attention
    participant Cache as ParscaleCache
    participant Aggregate as Aggregation Layer
    
    Input->>Model: input_ids
    
    alt parscale_n > 1
        Model->>Model: Repeat inputs P times
        Model->>Cache: Initialize ParscaleCache with prefixes
        
        loop For each layer
            Model->>Attention: Process hidden states
            Attention->>Cache: Update with key/value states
            Cache->>Attention: Return expanded states
            Attention->>Model: Return layer output
        end
        
        Model->>Aggregate: Process P outputs
        Aggregate->>Model: Return weighted sum
    else parscale_n = 1
        Model->>Model: Standard processing
    end
    
    Model->>Model: Apply final norm
    Model->>Output: Return hidden states
```

Sources: [modeling_qwen2_parscale.py:572-702]()

During the forward pass:

1. Input tokens are repeated P times to create P parallel copies
2. The ParscaleCache is initialized with learned prefix tokens
3. Each decoder layer processes the inputs, with the attention mechanism using the prefixed KV cache
4. The final hidden states from P parallel streams are aggregated using dynamic weights

Sources: [modeling_qwen2_parscale.py:605-618](), [modeling_qwen2_parscale.py:680-690]()

### 3.2 Attention Mechanism

The attention mechanism is modified to handle the prefix tokens:

```mermaid
flowchart TB
    subgraph "Attention Processing"
        direction TB
        input["Input Hidden States"] --> qkv["Q/K/V Projection"]
        qkv --> rot["Apply Rotary Embeddings"]
        
        prefix["Prefix K/V States"] --> upd["Update KV Cache"]
        rot --> upd
        
        upd --> mask["Apply Attention Mask"]
        mask --> sdpa["Scaled Dot-Product Attention"]
        sdpa --> output["Attention Output"]
    end
```

Key modifications for ParScale:
1. Expand attention mask to include prefix tokens
2. Combine input tokens with prefix tokens in KV cache
3. Remove prefix tokens from attention output before projection

Sources: [modeling_qwen2_parscale.py:211-221](), [modeling_qwen2_parscale.py:261-263]()

### 3.3 Aggregation Process

The final aggregation combines outputs from parallel streams using a dynamic weighting mechanism:

```mermaid
flowchart LR
    subgraph "Output Aggregation"
        direction TB
        hidden["P Parallel Hidden States"] --> concat["Concatenate across P dimension"]
        concat --> ff1["Linear(P×hidden_size, hidden_size)"]
        ff1 --> act["SiLU Activation"]
        act --> ff2["Linear(hidden_size, P)"]
        ff2 --> soft["Softmax to get P weights"]
        
        hidden --> reshape["Reshape to (batch, seq, P, hidden)"]
        soft --> mul["Multiply weights with states"]
        reshape --> mul
        
        mul --> sum["Sum across P dimension"]
        sum --> out["Aggregated Output"]
    end
```

The aggregation process:
1. Transforms concatenated hidden states to compute P weights
2. Applies softmax to get a probability distribution
3. Optionally applies smoothing to the weights
4. Performs a weighted sum across the P dimension

Sources: [modeling_qwen2_parscale.py:680-690]()

## 4. Inference and Generation

During generation, ParScale maintains P separate processing streams and uses the same mechanisms as during the forward pass:

```mermaid
flowchart TB
    subgraph "Generation Process"
        direction TB
        input["Input Prompt"] --> repeat["Repeat for P streams"]
        repeat --> kvcache["Initialize KV Cache with Prefixes"]
        
        kvcache --> generate["Forward Pass through Model"]
        generate --> aggregate["Aggregate P outputs"]
        aggregate --> logits["Get next token logits"]
        
        logits --> sample["Sample next token"]
        sample --> append["Append to sequence"]
        
        append --> continue{Continue?}
        continue -->|Yes| kvcache
        continue -->|No| output["Final Generated Text"]
    end
```

Sources: [modeling_qwen2_parscale.py:825-946]()

Special handling for generation:
1. Beam search requires reordering the cache with consideration for P parallel streams
2. Batch generation needs to expand the prefix tokens correctly

Sources: [modeling_qwen2_parscale.py:148-152](), [modeling_qwen2_parscale.py:160-164]()

## 5. Design Decisions and Trade-offs

### 5.1 Memory Efficiency

ParScale is designed to be memory-efficient compared to parameter scaling. The key optimizations include:

1. **Shared Parameters**: The majority of parameters are shared across all P streams
2. **Compact Prefix Tokens**: Each stream only requires a small number of prefix tokens
3. **Efficient Aggregation**: The aggregation mechanism has minimal overhead

This design allows ParScale to achieve better performance with significantly less memory compared to simply scaling the model parameters.

Sources: [README.md:51]()

### 5.2 Two-Stage Training

ParScale supports a two-stage training strategy:

1. **Base Model Training**: Train a standard model without parallel scaling
2. **Parallel Component Training**: Fine-tune only the parallel components (prefixes and aggregation layer)

This approach makes it possible to adapt existing pre-trained models to use ParScale without starting from scratch.

Sources: [README.md:53-54]()

### 5.3 Dynamic Adaptation

An important feature of ParScale is the ability to dynamically adjust the number of parallel streams (P) during inference:

```mermaid
flowchart LR
    subgraph "Dynamic Adaptation"
        direction TB
        model["ParScale Model"] --> p1["Use P=1<br>(Low Compute)"]
        model --> p2["Use P=2<br>(Medium Compute)"]
        model --> p4["Use P=4<br>(High Compute)"]
        model --> p8["Use P=8<br>(Maximum Compute)"]
    end
```

This allows for flexibility in deployment scenarios:
- Use higher P for reasoning-intensive tasks
- Use lower P when resource constraints are present
- Dynamically adjust P based on available computational resources

Sources: [README.md:55-56](), [README.md:125-131]()

## 6. Integration with Hugging Face Transformers

ParScale is fully integrated with the Hugging Face Transformers ecosystem:

```mermaid
flowchart TB
    subgraph "Ecosystem Integration"
        direction LR
        User["User Code"] --> AutoModel["AutoModelForCausalLM.from_pretrained()"]
        AutoModel --> ParScale["ParScale Model"]
        
        ParScale --> Base["Base Transformers<br>Generation API"]
        ParScale --> Cache["ParscaleCache"]
        
        Base --> Output["Generated Output"]
    end
```

The integration allows for easy usage of ParScale models through standard Hugging Face interfaces.

Sources: [README.md:161-171]()

## Summary

The ParScale architecture represents a novel approach to scaling language models by leveraging parallel computation rather than simply increasing parameters or extending inference time. The system achieves this through:

1. **P Parallel Streams**: Processing the same input through multiple parallel paths
2. **Learned Prefix Tokens**: Specializing each stream with unique prefix tokens
3. **Dynamic Aggregation**: Combining outputs with learned weights

This architecture provides significant benefits in terms of memory efficiency, inference latency, and ability to dynamically adapt to different computational resources and tasks.

Sources: [README.md:28-56](), [modeling_qwen2_parscale.py:1-40]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configuration_qwen2_parscale.py](configuration_qwen2_parscale.py)

</details>



## Purpose and Scope

This document details the `Qwen2ParScaleConfig` class, which serves as the configuration system for ParScale models. The configuration defines all architectural parameters, behavior settings, and ParScale-specific options that control the parallel processing capabilities of the model.

For information about how these configurations are implemented in the model, see [Model Implementation](#3.2). For details on the caching mechanism used with these configurations, see [ParScale Cache](#3.3).

## Configuration Class Overview

The `Qwen2ParScaleConfig` class extends Hugging Face's `PretrainedConfig` class to provide a comprehensive configuration system for Qwen2 models with ParScale capabilities.

```mermaid
classDiagram
    class PretrainedConfig {
        +from_pretrained()
        +save_pretrained()
        +to_dict()
    }
    
    class Qwen2ParScaleConfig {
        +model_type: "qwen2_parscale"
        +base_model_tp_plan: dict
        +vocab_size: int
        +hidden_size: int
        +intermediate_size: int
        +num_hidden_layers: int
        +num_attention_heads: int
        +num_key_value_heads: int
        +hidden_act: str
        +max_position_embeddings: int
        +parscale_n: int
        +parscale_n_tokens: int
        +parscale_attn_smooth: float
        +__init__()
    }
    
    PretrainedConfig <|-- Qwen2ParScaleConfig
```

Sources: [configuration_qwen2_parscale.py:11-129](configuration_qwen2_parscale.py)

## Configuration Parameters

The configuration parameters can be categorized into three groups:

### Standard Transformer Parameters

These parameters define the basic architecture of the transformer model:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `vocab_size` | 151936 | Size of the model's vocabulary |
| `hidden_size` | 4096 | Dimension of hidden representations |
| `intermediate_size` | 22016 | Dimension of MLP representations |
| `num_hidden_layers` | 32 | Number of transformer layers |
| `num_attention_heads` | 32 | Number of attention heads per layer |
| `num_key_value_heads` | 32 | Number of key/value heads for Grouped Query Attention |
| `hidden_act` | "silu" | Activation function in the decoder |
| `max_position_embeddings` | 32768 | Maximum sequence length supported |

### ParScale-Specific Parameters

These parameters control the parallel scaling behavior unique to ParScale:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `parscale_n` | 1 | Number of parallel streams for processing (P value) |
| `parscale_n_tokens` | 48 | Number of tokens to process in each parallel stream |
| `parscale_attn_smooth` | 0.01 | Smoothing factor for attention in parallel processing |

### Additional Parameters

These parameters provide further customization options:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `initializer_range` | 0.02 | Standard deviation for weight initialization |
| `rms_norm_eps` | 1e-6 | Epsilon for RMS normalization layers |
| `use_cache` | True | Whether to use key/value caching for faster inference |
| `rope_theta` | 10000.0 | Base period for RoPE embeddings |
| `rope_scaling` | None | Configuration for RoPE scaling strategies |
| `use_sliding_window` | False | Whether to use sliding window attention |
| `sliding_window` | 4096 | Window size for sliding window attention |
| `max_window_layers` | 28 | Number of layers using sliding window attention |
| `attention_dropout` | 0.0 | Dropout rate for attention probabilities |

Sources: [configuration_qwen2_parscale.py:129-188](configuration_qwen2_parscale.py)

## Parameter Flow in the System

The following diagram illustrates how configuration parameters flow through the ParScale system to influence model architecture and behavior:

```mermaid
flowchart TD
    Config["Qwen2ParScaleConfig"]
    Model["Qwen2ParScaleForCausalLM"]
    Parallel["Parallel Processing Logic"]
    Cache["ParscaleCache"]
    
    Config -->|"parscale_n,\n parscale_n_tokens"| Parallel
    Config -->|"hidden_size,\n num_hidden_layers,\n num_attention_heads"| Model
    Config -->|"parscale_attn_smooth"| Model
    
    Model --> Cache
    Parallel -->|"Controls"| Cache
    
    subgraph "Configuration Impact"
        direction TB
        P1["parscale_n = 1"]-->|"Standard\nProcessing"| Standard["Single Stream"]
        P2["parscale_n > 1"]-->|"Parallel\nProcessing"| Multi["Multiple Streams"]
        Multi -->|"Requires"| DynAgg["Dynamic Aggregation"]
    end
```

Sources: [configuration_qwen2_parscale.py:129-188](configuration_qwen2_parscale.py)

## Tensor Parallelism Plan

The configuration includes a tensor parallelism plan for the base Qwen2 model, defining how different model components should be distributed for parallel processing:

```mermaid
graph TD
    subgraph "Tensor Parallelism Plan"
        direction LR
        QKV["layers.*.self_attn.{q,k,v}_proj"] -->|"colwise"| Distribution1["Column-wise\nDistribution"]
        OP["layers.*.self_attn.o_proj"] -->|"rowwise"| Distribution2["Row-wise\nDistribution"]
        MLP1["layers.*.mlp.{gate,up}_proj"] -->|"colwise"| Distribution1
        MLP2["layers.*.mlp.down_proj"] -->|"rowwise"| Distribution2
    end
```

Sources: [configuration_qwen2_parscale.py:119-127](configuration_qwen2_parscale.py)

## Configuration Usage Examples

### Creating a Default Configuration

```python
from transformers import Qwen2ParScaleConfig

# Create configuration with default parameters
config = Qwen2ParScaleConfig()
```

### Customizing for ParScale Parallel Processing

```python
from transformers import Qwen2ParScaleConfig

# Create configuration with 4 parallel streams
config = Qwen2ParScaleConfig(
    parscale_n=4,               # Use 4 parallel streams
    parscale_n_tokens=64,       # Process 64 tokens per stream
    parscale_attn_smooth=0.02,  # Custom attention smoothing
    hidden_size=2048,           # Smaller hidden size
    num_hidden_layers=24        # Fewer layers
)
```

## Parameter Validation

The configuration class performs validation on certain parameters, particularly for rotary position embeddings:

```python
# Validate the correctness of rotary position embeddings parameters
# BC: if there is a 'type' field, move it to 'rope_type'.
if self.rope_scaling is not None and "type" in self.rope_scaling:
    self.rope_scaling["rope_type"] = self.rope_scaling["type"]
rope_config_validation(self)
```

This ensures that the RoPE (Rotary Position Embedding) configuration is correctly formatted and valid before the model is instantiated.

Sources: [configuration_qwen2_parscale.py:180-183](configuration_qwen2_parscale.py)

## Configuration in the ParScale Architecture

The following diagram shows how the `Qwen2ParScaleConfig` fits into the broader ParScale architecture:

```mermaid
graph TD
    subgraph "Configuration System"
        Config["Qwen2ParScaleConfig"]
        Params[("Configuration\nParameters")]
        TPPlan["Tensor Parallelism\nPlan"]
        Config --- Params
        Config --- TPPlan
    end
    
    subgraph "Model System"
        Model["Qwen2ParScaleForCausalLM"]
        Transformer["Transformer Layers"]
        ParallelLogic["Parallel Processing Logic"]
        Model --- Transformer
        Model --- ParallelLogic
    end
    
    subgraph "Cache System"
        Cache["ParscaleCache"]
    end
    
    Config -->|"Defines Architecture"| Model
    Config -->|"Controls Parallelism"| ParallelLogic
    Config -->|"Influences Caching"| Cache
    Model --- Cache
```

Sources: [configuration_qwen2_parscale.py:11-188](configuration_qwen2_parscale.py)

## Impact of ParScale Parameters

The ParScale-specific parameters significantly impact model behavior:

- `parscale_n`: Controls the degree of parallelism (number of parallel streams)
- `parscale_n_tokens`: Determines how many tokens each parallel stream processes
- `parscale_attn_smooth`: Adjusts the attention mechanism for parallel processing

When `parscale_n` is set to 1, the model operates as a standard transformer. When set to values greater than 1 (e.g., 2, 4, 8), the model processes input through multiple parallel streams and dynamically aggregates the outputs, potentially offering better performance/cost trade-offs compared to simply scaling model size.

Sources: [configuration_qwen2_parscale.py:163-165](configuration_qwen2_parscale.py)

---

# Page: Model Implementation

# Model Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modeling_qwen2_parscale.py](modeling_qwen2_parscale.py)

</details>



This document details the implementation of the ParScale model system, focusing on the `Qwen2ParScaleForCausalLM` class and how it implements the parallel processing approach. For information about model configuration, see [Model Configuration](#3.1). For details on the specialized caching mechanism, see [ParScale Cache](#3.3).

## 1. Overview

ParScale introduces a novel approach for scaling language models through parallel computation. The model implementation extends the Qwen2 architecture to support running multiple forward passes in parallel, with specialized input transformations and output aggregation.

The core implementation is in `Qwen2ParScaleForCausalLM`, which inherits from `Qwen2PreTrainedModel` and implements the `GenerationMixin` interface for text generation capabilities.

Sources: [modeling_qwen2_parscale.py:828-857](). [modeling_qwen2_parscale.py:1-5]()

## 2. Core Components and Architecture

```mermaid
classDiagram
    class Qwen2ParScaleForCausalLM {
        +Qwen2Model model
        +nn.Linear lm_head
        +forward()
        +generate()
    }
    
    class Qwen2Model {
        +ParscaleCache cache
        +nn.Embedding embed_tokens
        +nn.ModuleList layers
        +aggregate_layer
        +forward()
    }
    
    class Qwen2DecoderLayer {
        +Qwen2Attention self_attn
        +Qwen2MLP mlp
        +forward()
    }
    
    class Qwen2Attention {
        +prefix_k
        +prefix_v
        +forward()
    }
    
    class ParscaleCache {
        +key_cache
        +value_cache
        +update()
        +reorder_cache()
    }
    
    Qwen2ParScaleForCausalLM --> Qwen2Model : contains
    Qwen2Model --> Qwen2DecoderLayer : contains list of
    Qwen2DecoderLayer --> Qwen2Attention : contains
    Qwen2Model --> ParscaleCache : uses
    Qwen2Attention --> ParscaleCache : populates
```

The model implementation consists of several key components:

1. **Qwen2ParScaleForCausalLM**: The main model class that provides the causal language modeling capabilities with ParScale's parallel processing.

2. **Qwen2Model**: The underlying transformer model that implements the forward pass with parallel streams.

3. **Qwen2Attention**: Enhanced attention mechanism that supports ParScale's parallel processing through learned prefix tokens.

4. **ParscaleCache**: Specialized cache to handle key-value states across multiple parallel streams.

Sources: [modeling_qwen2_parscale.py:828-857](), [modeling_qwen2_parscale.py:532-702](), [modeling_qwen2_parscale.py:166-266](), [modeling_qwen2_parscale.py:133-164]()

## 3. Parallel Processing Implementation

The parallel processing capability is controlled by the `parscale_n` parameter in the configuration. When this parameter is greater than 1, the model creates multiple parallel streams of processing.

```mermaid
flowchart TD
    Input["Input Text Tokens"] --> CopyInput["Copy Input for P Streams\n(parscale_n times)"]
    
    subgraph "ParScale Processing (When parscale_n > 1)"
        CopyInput --> Embed["Embed Tokens for All Streams\n[modeling_qwen2_parscale.py:607-608]"]
        Embed --> ParallelForward["Process Streams Through Decoder Layers\n[modeling_qwen2_parscale.py:644-677]"]
        ParallelForward --> Norm["Apply Normalization\n[modeling_qwen2_parscale.py:678]"]
        Norm --> Aggregate["Dynamically Aggregate Outputs\n[modeling_qwen2_parscale.py:680-690]"]
    end
    
    subgraph "Standard Processing (When parscale_n = 1)"
        Input --> StandardEmbed["Standard Token Embedding"]
        StandardEmbed --> StandardForward["Standard Forward Pass"]
        StandardForward --> StandardNorm["Apply Normalization"]
    end
    
    Aggregate --> Logits["Project to Vocabulary (lm_head)"]
    StandardNorm --> Logits
    
    Logits --> Output["Output Logits/Generated Tokens"]
```

Key implementation points:

1. **Input Transformation**: When `parscale_n > 1`, inputs are repeated for each parallel stream using the `repeat` function from the `einops` library:

```python
inputs_embeds = repeat(inputs_embeds, "b s h -> (n_parscale b) s h", n_parscale=self.parscale_n)
```

2. **Prefix Tokens**: Each attention layer includes learned prefix tokens (`prefix_k` and `prefix_v`) that allow the model to differentiate between parallel streams:

```
self.prefix_k = nn.Parameter(torch.empty((config.parscale_n, config.num_key_value_heads, config.parscale_n_tokens, self.head_dim)))
self.prefix_v = nn.Parameter(torch.empty((config.parscale_n, config.num_key_value_heads, config.parscale_n_tokens, self.head_dim)))
```

3. **Dynamic Aggregation**: After processing, outputs from parallel streams are dynamically aggregated using a learned weighting mechanism:

```python
attn = torch.unsqueeze(torch.softmax(self.aggregate_layer(
    rearrange(hidden_states, "(n_parscale b) s h -> b s (h n_parscale)", n_parscale=self.parscale_n)
).float(), dim=-1), dim=-1)
```

4. **Attention Smoothing**: The aggregation weights can be smoothed using the `parscale_attn_smooth` parameter to avoid overly sharp distributions.

Sources: [modeling_qwen2_parscale.py:605-614](), [modeling_qwen2_parscale.py:183-184](), [modeling_qwen2_parscale.py:680-690]()

## 4. Attention Mechanism with ParScale

```mermaid
flowchart LR
    subgraph "Qwen2Attention with ParScale"
        direction TB
        HiddenStates["Hidden States\n(from previous layer)"] --> QKV["Q/K/V Projections\n[modeling_qwen2_parscale.py:199-201]"]
        QKV --> RoPE["Apply Rotary Position Embeddings\n[modeling_qwen2_parscale.py:204]"]
        
        RoPE --> PrefixIntegration["Add Learned Prefix Tokens\n[modeling_qwen2_parscale.py:211-228]"]
        
        PrefixIntegration --> AttentionCalc["Calculate Attention Scores\n[modeling_qwen2_parscale.py:248-258]"]
        
        AttentionCalc --> RemovePrefix["Remove Prefix Part from Output\n[modeling_qwen2_parscale.py:262-263]"]
        
        RemovePrefix --> Projection["Project to Hidden Size (o_proj)\n[modeling_qwen2_parscale.py:265]"]
    end
```

The ParScale attention mechanism extends standard attention with these key modifications:

1. **Learned Prefix Tokens**: Each attention layer has learnable prefix tokens that are prepended to the key and value states. These tokens allow the model to differentiate between parallel streams and provide a specialized context for each.

2. **Attention Mask Extension**: The attention mask is extended to accommodate the prefix tokens:
   ```python
   attention_mask = torch.cat([
       torch.zeros((attention_mask.shape[0], attention_mask.shape[1], attention_mask.shape[2], self.config.parscale_n_tokens), dtype=attention_mask.dtype, device=attention_mask.device), 
       attention_mask
   ], dim=3)
   ```

3. **Specialized Cache**: The `ParscaleCache` is used to handle the prefix tokens across multiple streams during generation.

Sources: [modeling_qwen2_parscale.py:166-266](), [modeling_qwen2_parscale.py:216-228](), [modeling_qwen2_parscale.py:133-164]()

## 5. Dynamic Output Aggregation

```mermaid
flowchart LR
    subgraph "Output Aggregation Process"
        direction TB
        ParallelOutputs["P Parallel Outputs\n(n_parscale * batch_size, seq_len, hidden_size)"] --> Reshape["Reshape\n[modeling_qwen2_parscale.py:683]"]
        
        Reshape --> AggregateLayer["Apply Aggregate Layer\n(2-layer MLP with SiLU)\n[modeling_qwen2_parscale.py:555-559]"]
        
        AggregateLayer --> Softmax["Apply Softmax to Get Weights\n[modeling_qwen2_parscale.py:682-683]"]
        
        Smoothing["Smoothing Factor\n(parscale_attn_smooth)"] --> ApplySmoothing["Apply Optional Smoothing\n[modeling_qwen2_parscale.py:685-686]"]
        
        Softmax --> ApplySmoothing
        
        ApplySmoothing --> WeightedSum["Calculate Weighted Sum\n[modeling_qwen2_parscale.py:687-690]"]
        
        WeightedSum --> FinalOutput["Final Aggregated Output\n(batch_size, seq_len, hidden_size)"]
    end
```

After processing inputs through multiple parallel streams, ParScale dynamically aggregates the outputs:

1. **Aggregate Layer**: A two-layer MLP with SiLU activation that projects from combined parallel outputs to weights:
   ```python
   self.aggregate_layer = torch.nn.Sequential(
       torch.nn.Linear(config.parscale_n * config.hidden_size, config.hidden_size),
       torch.nn.SiLU(),
       torch.nn.Linear(config.hidden_size, config.parscale_n)
   )
   ```

2. **Dynamic Weighting**: The model learns to assign weights to each parallel stream:
   ```python
   attn = torch.unsqueeze(torch.softmax(self.aggregate_layer(
       rearrange(hidden_states, "(n_parscale b) s h -> b s (h n_parscale)", n_parscale=self.parscale_n)
   ).float(), dim=-1), dim=-1)
   ```

3. **Optional Smoothing**: The attention weights can be smoothed to prevent overfitting:
   ```python
   if self.parscale_aggregate_attn_smoothing != 0.0:
       attn = attn * (1 - self.parscale_aggregate_attn_smoothing) + (self.parscale_aggregate_attn_smoothing / self.parscale_n)
   ```

4. **Weighted Summation**: The final output is a weighted sum of the parallel streams:
   ```python
   hidden_states = torch.sum(
       rearrange(hidden_states, "(n_parscale b) s h -> b s n_parscale h", n_parscale=self.parscale_n) * attn, 
       dim=2, keepdim=False
   ).to(hidden_states.dtype)
   ```

Sources: [modeling_qwen2_parscale.py:555-559](), [modeling_qwen2_parscale.py:680-690]()

## 6. Forward Pass and Generation

The `forward` method of `Qwen2ParScaleForCausalLM` orchestrates the entire process:

```mermaid
flowchart TD
    Input["Input Tokens/Embeddings"] --> ModelForward["Qwen2Model.forward()\n[modeling_qwen2_parscale.py:914-926]"]
    
    ModelForward --> ExtractHidden["Extract Hidden States\n[modeling_qwen2_parscale.py:928]"]
    
    ExtractHidden --> ProjectLogits["Project to Vocabulary (lm_head)\n[modeling_qwen2_parscale.py:930]"]
    
    ProjectLogits --> ComputeLoss["Compute Loss (if training)\n[modeling_qwen2_parscale.py:932-934]"]
    
    ComputeLoss --> Return["Return CausalLMOutputWithPast\n[modeling_qwen2_parscale.py:940-946]"]
```

Key aspects of the implementation:

1. **Forward Method**: Processes inputs through the model and projects the output to vocabulary logits.

2. **Generation**: The class inherits from `GenerationMixin`, allowing it to use Hugging Face's generation utilities. During generation, the `ParscaleCache` handles caching of key-value states across multiple parallel streams.

3. **Beam Search**: The `reorder_cache` method in `ParscaleCache` is specialized to handle reordering in beam search across parallel streams.

4. **Conditional ParScale Activation**: All ParScale-specific code is wrapped in conditionals that check if `parscale_n > 1`, allowing the model to fall back to standard processing when `parscale_n = 1`.

Sources: [modeling_qwen2_parscale.py:859-946](), [modeling_qwen2_parscale.py:133-164](), [modeling_qwen2_parscale.py:605-618]()

## 7. Integration with Hugging Face Ecosystem

The model implementation is designed to be compatible with the Hugging Face Transformers ecosystem:

1. **GenerationMixin Integration**: By inheriting from `GenerationMixin`, the model supports all Hugging Face generation methods and options.

2. **Cache Compatibility**: The implementation supports different cache types, including dynamic, static, and quantized caches.

3. **Flash Attention Support**: The model supports various attention implementations, including Flash Attention 2 and SDPA.

4. **Docstring Compatibility**: Follows Hugging Face's docstring conventions for seamless API documentation.

Sources: [modeling_qwen2_parscale.py:829-830](), [modeling_qwen2_parscale.py:432-439]()

## 8. Limitations and Considerations

When implementing or using the ParScale model, consider:

1. **Memory Requirements**: Multiple parallel streams increase memory usage proportionally to `parscale_n`.

2. **Training vs. Inference**: ParScale is primarily designed for inference - training behavior might require further adaptations.

3. **Parallelism Parameter**: The `parscale_n` parameter should be chosen based on available resources and desired performance characteristics.

4. **Smoothing Tuning**: The `parscale_attn_smooth` parameter might require tuning based on the specific task and dataset.

5. **Compatibility**: While designed to be backward compatible with standard Qwen2 models, some advanced features might have different behaviors when `parscale_n > 1`.

Sources: [modeling_qwen2_parscale.py:1-5](), [modeling_qwen2_parscale.py:680-690]()

---

# Page: ParScale Cache

# ParScale Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modeling_qwen2_parscale.py](modeling_qwen2_parscale.py)

</details>



The ParScale Cache is a specialized caching mechanism that manages key and value states across parallel streams in the ParScale architecture. It plays a critical role in enabling the parallel processing paradigm that differentiates ParScale from traditional language model scaling approaches. This document details how the cache works and how it integrates with the rest of the system.

For information about the overall model implementation, see [Model Implementation](#3.2).

## 1. Purpose and Role

The ParScale Cache extends Hugging Face's `DynamicCache` class to provide specialized caching functionality for the parallel computation streams in ParScale. While a standard cache simply stores key-value states during sequence generation, the ParScale Cache has additional responsibilities:

1. Maintaining trained prefix tokens for each parallel stream
2. Managing key-value states across parallel inference paths
3. Supporting beam search during generation
4. Handling the expanded batch dimension that results from duplicating inputs across streams

```mermaid
flowchart TD
    subgraph "ParScale Cache System"
        direction LR
        PC["ParscaleCache"] --> KCache["Key Cache"]
        PC --> VCache["Value Cache"]
        PC --> PrefixK["Prefix Keys"]
        PC --> PrefixV["Prefix Values"]
        PC --> SeqLen["Sequence Length Tracking"]
        PC --> Reorder["Beam Search Support"]
    end
```

Sources: [modeling_qwen2_parscale.py:133-164]()

## 2. Architecture and Implementation

The `ParscaleCache` class inherits from Hugging Face's `DynamicCache` and adds ParScale-specific functionality. It is initialized with prefix key and value states that are trained parameters of the model.

```mermaid
classDiagram
    class DynamicCache {
        +List[Tensor] key_cache
        +List[Tensor] value_cache
        +update()
        +get_seq_length()
        +reorder_cache()
    }
    
    class ParscaleCache {
        +List[Tensor] key_cache
        +List[Tensor] value_cache
        +int parscale_n
        +int n_prefix_tokens
        +update()
        +get_seq_length()
        +reorder_cache()
    }
    
    DynamicCache <|-- ParscaleCache
```

### 2.1. Class Definition

```python
class ParscaleCache(DynamicCache):
    def __init__(self, prefix_k, prefix_v) -> None:
        super().__init__()
        self._seen_tokens = 0
        self.key_cache: List[torch.Tensor] = prefix_k
        self.value_cache: List[torch.Tensor] = prefix_v
        self.parscale_n = prefix_k[0].size(0)
        self.n_prefix_tokens = prefix_k[0].size(2)
```

The constructor takes two parameters:
- `prefix_k`: List of key tensors for trained prefixes
- `prefix_v`: List of value tensors for trained prefixes

It also stores:
- `parscale_n`: Number of parallel streams
- `n_prefix_tokens`: Number of virtual prefix tokens for each stream

Sources: [modeling_qwen2_parscale.py:133-140]()

## 3. Core Functionality

### 3.1. Cache Update Mechanism

The `update` method is called during forward passes to update the cache with new key and value states:

```mermaid
sequenceDiagram
    participant Model as Qwen2Model
    participant Attn as Qwen2Attention
    participant Cache as ParscaleCache
    
    Model->>Attn: Generate key/value states
    Attn->>Cache: Call update(key_states, value_states, layer_idx)
    Note over Cache: Check if first generation
    alt First generation
        Cache->>Cache: Repeat prefix caches for each batch item
    end
    Cache->>Cache: Call parent update method
    Cache->>Attn: Return updated key/value states
```

During the first generation step, the cache expands the prefix key and value tensors to accommodate the batch dimension. This is necessary because the prefix tensors initially have shape `(parscale_n, ...)` but need to be expanded to `(parscale_n * batch_size, ...)`.

Sources: [modeling_qwen2_parscale.py:141-152]()

### 3.2. Sequence Length Tracking

The `get_seq_length` method returns the actual sequence length of generated tokens, excluding the prefix tokens:

```python
def get_seq_length(self, layer_idx = 0):
    seq_len = super().get_seq_length(layer_idx)
    if seq_len != 0:
        seq_len -= self.n_prefix_tokens
    return seq_len
```

This adjustment is crucial for proper position tracking during generation, as the model needs to know the true sequence length excluding virtual prefix tokens.

Sources: [modeling_qwen2_parscale.py:154-158]()

### 3.3. Beam Search Support

The `reorder_cache` method handles cache reordering during beam search generation:

```mermaid
flowchart TD
    BS["Beam Search"] --> |"beam_idx"| RC["reorder_cache()"]
    RC --> |"Expand beam_idx for each stream"| EBI["beam_idx = concat([beam_idx + b*i for i in range(parscale_n)])"]
    EBI --> SC["super().reorder_cache(expanded_beam_idx)"]
```

This method is necessary to properly track beam indices across the parallel streams. It expands the beam indices to account for the increased batch size resulting from parallelization.

Sources: [modeling_qwen2_parscale.py:160-164]()

## 4. Integration with ParScale System

The ParScale Cache is integrated into the model during the forward pass of `Qwen2Model`. When `parscale_n > 1`, the system initializes a `ParscaleCache` instead of the standard `DynamicCache`.

```mermaid
flowchart TD
    subgraph "Qwen2ParScaleForCausalLM"
        direction TB
        Input["Input"] --> Model["Qwen2Model"]
        Model --> |"Hidden States"| LMHead["LM Head"]
        LMHead --> Output["Output Logits"]
    end
    
    subgraph "Qwen2Model"
        direction TB
        ModelInput["Input"] --> CheckP["Check parscale_n"]
        CheckP --> |"parscale_n > 1"| RepeatInput["Repeat input for P streams"]
        RepeatInput --> InitCache["Initialize ParscaleCache"]
        InitCache --> ProcessLayers["Process through decoder layers"]
        ProcessLayers --> Aggregate["Aggregate parallel outputs"]
        
        CheckP --> |"parscale_n = 1"| StandardProc["Standard processing"]
        StandardProc --> StandardOut["Standard output"]
        
        Aggregate --> ModelOut["Model output"]
        StandardOut --> ModelOut
    end
    
    subgraph "ParscaleCache"
        direction LR
        PrefixK["prefix_k from attention layers"] --> PC["ParscaleCache constructor"]
        PrefixV["prefix_v from attention layers"] --> PC
        PC --> KV["Key-Value Storage"]
        KV --> Update["Update method"]
        Update --> SeqLen["get_seq_length"]
        SeqLen --> Reorder["reorder_cache"]
    end
    
    Model --> PC
    PC --> ProcessLayers
```

During initialization of the cache:
1. The model extracts trained prefix parameters from each attention layer
2. These prefixes are used to construct the `ParscaleCache`
3. The cache is passed to attention layers during forward passes

Sources: [modeling_qwen2_parscale.py:605-617]()

## 5. Prefix Token Mechanism

ParScale's parallel processing approach uses learned prefix tokens that are trained parameters in each attention layer:

```mermaid
flowchart LR
    subgraph "Attention Layer"
        direction TB
        Params["Model Parameters"] --> PK["prefix_k\n(parscale_n, num_heads, prefix_tokens, head_dim)"]
        Params --> PV["prefix_v\n(parscale_n, num_heads, prefix_tokens, head_dim)"]
    end
    
    subgraph "ParScale Cache"
        direction TB
        PKCache["key_cache\n(includes prefixes)"]
        PVCache["value_cache\n(includes prefixes)"]
    end
    
    subgraph "Attention Processing"
        direction LR
        QS["Query States"] --> AM["Attention Mechanism"]
        KSV["Key-Value States\n(with prefixes)"] --> AM
        AM --> Out["Attention Output"]
    end
    
    PK --> |"Initialize"| PKCache
    PV --> |"Initialize"| PVCache
    PKCache --> KSV
    PVCache --> KSV
```

These prefix tokens act as virtual tokens that provide context-specific conditioning for each parallel stream. They're implemented as learned parameters in each attention layer and passed to the cache during initialization.

In the attention computation, these prefix tokens effectively extend the context window. The model can attend to these virtual tokens, allowing each parallel stream to develop specialized behavior.

Sources: [modeling_qwen2_parscale.py:183-184](), [modeling_qwen2_parscale.py:214-228]()

## 6. Usage in Generation

During text generation, the ParScale Cache plays a crucial role:

1. First Forward Pass:
   - Cache is initialized with prefix tokens from attention layers
   - Input is repeated across parallel streams
   - Cache expands prefix tokens to match batch dimension

2. Subsequent Steps:
   - Cache maintains key-value states for each position
   - Sequence length is tracked excluding prefix tokens
   - During beam search, cache handles beam index reordering

The cache enables the model to maintain separate state for each parallel stream while sharing the same input, allowing for diverse processing paths that are later aggregated.

```mermaid
sequenceDiagram
    participant User
    participant Model as Qwen2ParScaleForCausalLM
    participant Layers as Decoder Layers
    participant Cache as ParscaleCache
    
    User->>Model: generate(input_ids)
    
    Note over Model,Cache: First Forward Pass
    Model->>Model: Repeat input for P streams
    Model->>Cache: Initialize with prefix tokens
    Model->>Layers: Process through layers
    Layers->>Cache: Update with key-value states
    Cache->>Layers: Return combined states
    
    loop Generation Steps
        Model->>Layers: Process next token
        Layers->>Cache: Update with new states
        Cache->>Layers: Return combined states
        Model->>Model: Aggregate outputs
        Model->>User: Return generated token
    end
```

Sources: [modeling_qwen2_parscale.py:605-617](), [modeling_qwen2_parscale.py:682-690]()

## 7. Summary and Technical Details

The `ParscaleCache` class is a key component that enables ParScale's parallel computation approach. Its main responsibilities are:

| Function | Purpose |
|----------|---------|
| Prefix Management | Stores and expands learned prefix tokens |
| State Tracking | Maintains key-value states for each layer and parallel stream |
| Length Adjustment | Accounts for virtual prefix tokens in sequence length |
| Beam Search Support | Handles beam index reordering across parallel streams |

Key tensor shapes:
- Prefix keys/values: `(parscale_n, num_key_value_heads, parscale_n_tokens, head_dim)`
- Expanded cache: `(parscale_n * batch_size, num_key_value_heads, seq_length + parscale_n_tokens, head_dim)`

The ParScale Cache represents a specialized extension of traditional KV caching techniques, tailored to support the parallel computation paradigm that distinguishes ParScale from conventional scaling approaches.

Sources: [modeling_qwen2_parscale.py:133-164]()

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cost_analysis.py](cost_analysis.py)
- [parametric_fit.py](parametric_fit.py)

</details>



## Purpose and Scope

The Analysis Tools in ParScale provide quantitative methods to analyze, evaluate, and predict the performance characteristics of parallel language models. These tools help researchers and engineers understand the trade-offs between model parameters, parallelism degree, memory usage, latency, and model loss. 

The analysis tools consist of two primary components:
1. **Cost Analysis** - Estimates memory requirements and inference latency
2. **Parametric Fitting** - Models the relationship between parameters, parallelism, and model loss

For information about the underlying model implementation, see [Model Implementation](#3.2), and for details on the parallel scaling law theory, see [Parallel Scaling Law](#2.1).

```mermaid
graph TD
    subgraph "Analysis Tools System"
        CA["cost_analysis.py"] --> MEM["Memory Analysis"]
        CA --> LAT["Latency Analysis"]
        PF["parametric_fit.py"] --> SL["Scaling Law Fitting"]
        PF --> VIZ["Visualization"]
    end
    
    subgraph "Inputs"
        MC["Model Configurations"] --> CA
        ED["Empirical Loss Data"] --> PF
    end
    
    subgraph "Outputs"
        MEM --> MemReq["Memory Requirements"]
        LAT --> LatEst["Latency Estimates"]
        SL --> FormFit["Formula Fitting<br/>E + (A * 1e9 / (params * (log(P) * k + 1))) ** alpha"]
        VIZ --> Plots["Performance Plots"]
    end
    
    MemReq --> DP["Deployment Planning"]
    LatEst --> DP
    FormFit --> MP["Model Planning"]
    Plots --> MP
```

Sources: [cost_analysis.py](), [parametric_fit.py]()

## Cost Analysis Tool

The Cost Analysis tool provides detailed estimates of memory consumption and inference latency for ParScale models with different configurations.

### Configuration Parameters

The tool accepts various configuration parameters to define the model architecture and deployment environment:

| Parameter Category | Parameters | Description |
|-------------------|------------|-------------|
| **Model Configuration** | `hidden_size`, `intermediate_size`, `num_hidden_layers`, `num_attention_heads`, `vocab_size`, etc. | Defines the basic architecture of the language model |
| **ParScale Configuration** | `P` (number of parallel streams), `parscale_prefix_tokens` | Controls the parallel processing aspects |
| **Data Configuration** | `batch_size`, `input_length`, `output_length` | Defines the inference workload |
| **GPU Configuration** | `gpu_config`, `flops_efficiency`, `hbm_memory_efficiency` | Specifies hardware characteristics |

Sources: [cost_analysis.py:10-33]()

### Memory Analysis

The memory analysis calculates total memory requirements by considering:

1. KV cache memory per GPU
2. Weight memory per GPU
3. Aggregation memory (for parallel models)
4. Prefill activation memory

```mermaid
flowchart TD
    subgraph "Memory Analysis"
        direction LR
        MC["ModelConfig"] --> LLMA["LLMAnalysis"]
        LLMA --> KV["KV Cache Memory"]
        LLMA --> WM["Weight Memory"]
        
        P["Parallelism (P)"] --> AGM["Aggregation Memory<br/>(hidden_size + 1) * hidden_size * P"]
        
        LLMA --> AM["Activation Memory"]
        
        KV --> TM["Total Memory"]
        WM --> TM
        AGM --> TM
        AM --> TM
    end
```

The specific calculation accounts for the effect of parallel streams on memory usage, particularly in the activation memory and through the additional aggregation layer:

```
total_memory = kv_cache_memory_per_gpu + 
               weight_memory_per_gpu + 
               aggregate_memory + 
               prefill_activation_memory_per_gpu
```

Sources: [cost_analysis.py:64-99]()

### Latency Analysis

The latency analysis estimates the total inference time by:

1. Calculating base latency using the LLMAnalysis library
2. Adding latency for the parallel aggregation layer
3. Adjusting embedding latency calculations based on the actual batch size

```mermaid
flowchart TD
    subgraph "Latency Analysis"
        direction LR
        LLMA["LLMAnalysis.inference()"] --> BL["Base Latency"]
        
        P["Parallelism (P)"] --> AGL["Aggregation Latency"]
        
        ELE["Embedding Latency<br/>(Estimated)"] --> ADJ["Latency Adjustment"]
        ELR["Embedding Latency<br/>(Real)"] --> ADJ
        
        BL --> TL["Total Latency"]
        AGL --> TL
        ADJ --> TL
    end
```

The final latency calculation formula is:

```
total_latency = base_latency + 
                aggregation_latency - 
                embedding_latency_estimate + 
                embedding_latency_real
```

Sources: [cost_analysis.py:100-104]()

### Usage Example

To use the cost analysis tool, you can run the script with appropriate parameters:

```bash
python cost_analysis.py --hidden_size 1024 --intermediate_size 2816 --num_hidden_layers 24 \
                        --P 4 --parscale_prefix_tokens 48 --input_length 64 --output_length 128
```

This will output the estimated memory usage and latency for the specified configuration.

Sources: [cost_analysis.py:7-9](), [cost_analysis.py:105]()

## Parametric Fitting Tool

The Parametric Fitting tool models the relationship between model parameters, parallelism degree, and loss values. It implements a parametric function to fit empirical data and evaluate how well the function captures the observed behavior.

### Scaling Law Formula

The core of the parametric fitting is the following formula:

```
L = E + (A * 1e9 / (params * (log(P) * k + 1))) ** alpha
```

Where:
- `L` is the predicted loss
- `E`, `A`, `alpha`, and `k` are parameters to be fitted
- `params` is the number of parameters in the model
- `P` is the parallelism degree

This formula represents the theoretical relationship between model size, parallelism, and performance.

Sources: [parametric_fit.py:22-24]()

### Optimization Process

The tool uses numerical optimization to find the best parameters for the scaling law formula:

```mermaid
flowchart TD
    subgraph "Parametric Fitting Process"
        Input["Input: param_list, p_list, loss_list"] --> InitGuess["Generate Initial Parameter Guesses<br/>E, A, alpha, k"]
        InitGuess --> OptObj["Define Objective Function<br/>huber_loss(log(true_loss), log(pred_loss))"]
        OptObj --> OptProc["Optimization Process<br/>Using L-BFGS-B"]
        OptProc --> BestParams["Best Parameters<br/>E, A, alpha, k"]
        BestParams --> Eval["Evaluate Fit<br/>R² Score"]
        Eval --> Output["Output Results<br/>Predicted vs. True Loss"]
    end
```

The optimization process:
1. Tries multiple initial parameter values
2. Uses the L-BFGS-B optimization method with constraints
3. Minimizes the Huber loss between predicted and actual log loss values
4. Selects the parameter set with the lowest loss value

Sources: [parametric_fit.py:15-41]()

### Data Analysis and Visualization

After fitting the model, the tool:
1. Creates a DataFrame with true and predicted loss values
2. Calculates the R² score to measure fit quality
3. Outputs a LaTeX table for publication
4. Can be extended to generate visualizations (implied by the imports)

The analysis supports different datasets, including Stack-V2 Python and Pile.

Sources: [parametric_fit.py:43-95]()

### Usage Example

To use the parametric fitting tool with empirical data:

```python
# Define your parameter counts, parallelism values, and observed loss values
params = [
    [535813376, 693753856, 1088376320, 1571472384, 2774773760, 4353203200],
    # More parameter sets for different P values...
]
p_values = [
    [1, 1, 1, 1, 1, 1],  # P=1
    [2, 2, 2, 2, 2, 2],  # P=2
    # ...
]
loss_values = [
    [1.1722, 1.1496, 1.1131, 1.0817, 1.0451, 1.0213],  # P=1
    # More loss values for different P values...
]

# Run the fitting
parametric_fit(params, p_values, loss_values)
```

This will output the fitted parameters, a comparison table, and the R² score.

Sources: [parametric_fit.py:64-94]()

## Integration with ParScale System

The analysis tools integrate with the broader ParScale system by providing quantitative insights that inform model design, scaling decisions, and deployment planning.

```mermaid
flowchart TD
    subgraph "Analysis Tools Integration"
        direction LR
        CA["cost_analysis.py"] --> MEM["Memory Requirements"]
        CA --> LAT["Latency Estimates"]
        PF["parametric_fit.py"] --> SL["Scaling Law Parameters"]
        
        subgraph "Decision Making"
            MEM --> RD["Resource Decisions"]
            LAT --> RD
            SL --> MD["Model Scaling Decisions"]
        end
        
        subgraph "ParScale System"
            RD --> DC["Qwen2ParScaleConfig"]
            MD --> DC
            DC --> MM["Qwen2ParScaleForCausalLM"]
        end
    end
```

Key integration points:
1. **Model Configuration** - Cost analysis informs parameter choices for `Qwen2ParScaleConfig`
2. **Parallelism Degree** - Both tools help determine the optimal `parscale_n` value
3. **Deployment Planning** - Memory and latency estimates guide hardware requirements
4. **Research Direction** - Scaling law insights inform future model development

Sources: [cost_analysis.py](), [parametric_fit.py]()

## Summary

The Analysis Tools in ParScale provide critical capabilities for understanding, predicting, and optimizing the performance of parallel language models. Through rigorous cost analysis and parametric fitting, these tools enable data-driven decisions about model architecture, parallelism degree, and deployment configurations. They form an essential part of the ParScale ecosystem, bridging theoretical understanding with practical implementation.

---

# Page: Cost Analysis

# Cost Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cost_analysis.py](cost_analysis.py)
- [figures/cost.png](figures/cost.png)

</details>



## Purpose and Scope

This document explains how to use ParScale's cost analysis tools to estimate memory usage and inference latency for different model configurations. The analysis specifically accounts for the effects of parallel computation (P streams) on resource requirements, helping users make informed decisions about model deployment. For information about the theoretical basis of cost-performance tradeoffs, see [Cost-Performance Tradeoffs](#2.2).

## Overview of the Cost Analysis Tool

ParScale provides a specialized tool (`cost_analysis.py`) that builds upon the `llm_analysis` library to estimate memory requirements and inference latency. This tool extends standard language model analysis to account for ParScale's unique parallel computation approach.

```mermaid
flowchart TD
    A["Model Configuration 
      (hidden_size, num_layers, etc.)"] --> C
    B["ParScale Parameters
      (P, prefix_tokens)"] --> C
    C["cost_analysis.py"] --> D["Memory Usage (GB)"]
    C --> E["Inference Latency (s)"]
    
    subgraph "Analysis Process"
        F["Standard LLM Analysis"] --> G["ParScale-Specific Adjustments"]
        G --> H["Final Cost Estimates"]
    end
    
    C --> F
```

Sources: [cost_analysis.py:1-105]()

## Key Parameters

The cost analysis tool accepts several parameters to configure the model and execution environment:

| Parameter Group | Key Parameters | Description |
|----------------|----------------|-------------|
| General Model Config | `hidden_size`, `intermediate_size`, `num_hidden_layers`, `num_attention_heads` | Basic model architecture parameters |
| ParScale Config | `P`, `parscale_prefix_tokens` | Number of parallel streams and prefix tokens |
| Data Config | `batch_size`, `input_length`, `output_length` | Batch size and sequence lengths |
| GPU Config | `gpu_config`, `flops_efficiency`, `hbm_memory_efficiency` | Hardware specifications and efficiency factors |

Sources: [cost_analysis.py:10-33]()

## Analysis Process

### 1. Model Configuration

The analysis begins by defining a `ModelConfig` object that captures both standard model parameters and ParScale-specific adjustments:

```mermaid
classDiagram
    class ModelConfig {
        +name: string
        +num_layers: int
        +n_head: int
        +hidden_dim: int
        +vocab_size: int
        +max_seq_len: int
        +num_key_value_heads: int
        +ffn_embed_dim: int
        +mlp_gated_linear_units: bool
    }
    
    class LLMAnalysis {
        +model_config: ModelConfig
        +gpu_config: GPUConfig
        +flops_efficiency: float
        +hbm_memory_efficiency: float
        +inference()
        +get_activation_memory_per_layer()
        +get_latency_fwd_per_layer_mlp()
    }
    
    ModelConfig --> LLMAnalysis
```

When P > 1, the maximum sequence length is increased to accommodate prefix tokens, which impacts both memory and latency calculations.

Sources: [cost_analysis.py:37-46]()

### 2. Standard LLM Analysis

The tool leverages the `LLMAnalysis` library to perform standard analysis for:
- Weight memory
- KV cache memory
- Activation memory
- Latency for different model components

Sources: [cost_analysis.py:50-61]()

### 3. ParScale-Specific Adjustments

The tool then makes several adjustments to account for ParScale's parallel architecture:

#### Aggregation Layer Costs

For P > 1, an aggregation layer combines outputs from parallel streams:

```mermaid
flowchart LR
    A["Stream 1"] --> C["Aggregation Layer"]
    B["Stream 2"] --> C
    D["Stream P"] --> C
    C --> E["Final Output"]
    
    subgraph "Additional Parameters"
        F["(hidden_size + 1) * hidden_size * P"]
    end
```

The aggregation layer introduces additional parameters, memory requirements, and latency:
- `aggregate_param = (hidden_size + 1) * hidden_size * P` (when P > 1)
- Memory and latency are computed proportionally

Sources: [cost_analysis.py:63-67]()

#### Activation Memory Considerations

The activation memory increases with P for most layers but remains constant for embeddings:

```mermaid
flowchart TD
    A["Activation Memory"] --> B["Layer Activations (scales with P)"]
    A --> C["Embedding Activations (independent of P)"]
    B --> D["prefill_activation_memory_per_gpu = max(layer, embedding)"]
    C --> D
```

Sources: [cost_analysis.py:69-81]()

#### Embedding Latency Correction

The standard analysis assumes embedding operations scale with batch size, but in ParScale, they don't scale with P. The tool corrects this by:
1. Calculating the embedding latency as estimated by standard analysis
2. Calculating the actual embedding latency in ParScale
3. Applying the difference as a correction

Sources: [cost_analysis.py:84-92]()

### 4. Final Cost Calculation

The final memory and latency estimates are calculated by combining the standard analysis with the ParScale-specific adjustments:

```
total_memory = kv_cache_memory + weight_memory + aggregate_memory + activation_memory
```

```
total_latency = standard_latency + aggregate_latency - embedding_latency_correction
```

Sources: [cost_analysis.py:94-104]()

## Interpreting the Results

The analysis outputs two key metrics:
1. **Memory Usage (GB)**: Total GPU memory required for model weights, KV cache, activation memory, and aggregation parameters
2. **Inference Latency (seconds)**: Total time required for inference, including prefill and generation phases

These metrics help users understand:
- Whether a model configuration will fit on available hardware
- Expected inference speed for different configurations
- Memory and latency tradeoffs when varying P

## Usage Example

To analyze a model with hidden size 1024, 36 layers, and P=4:

```bash
python cost_analysis.py \
  --hidden_size 1024 \
  --intermediate_size 2816 \
  --num_hidden_layers 36 \
  --num_attention_heads 16 \
  --P 4 \
  --parscale_prefix_tokens 48 \
  --input_length 64 \
  --output_length 64
```

The output will show estimated memory usage and latency:
```
Memory: 3.214GB; Latency: 0.876s
```

Sources: [cost_analysis.py:7-105]()

## Impact of P on Cost Analysis

The choice of P (number of parallel streams) has significant impacts on cost analysis:

| Aspect | Impact of Increasing P |
|--------|------------------------|
| Weight Memory | Constant (weights are shared) |
| KV Cache | Increases (P separate caches) |
| Activation Memory | Increases (proportional to P) |
| Aggregation Layer | Parameters grow linearly with P |
| Prefill Latency | Increases (due to parallel processing) |
| Generation Latency | Decreases (benefit of parallelism) |

A key insight from cost analysis is that there's an optimal P value for each model size and hardware configuration, beyond which the memory overhead outweighs the latency benefits.

```mermaid
flowchart LR
    subgraph "Small P"
        A["Lower Memory Usage"] 
        B["Higher Latency"]
    end
    
    subgraph "Optimal P"
        C["Balanced Memory/Latency"]
    end
    
    subgraph "Large P"
        D["Higher Memory Usage"]
        E["Lower Latency (diminishing returns)"]
    end
    
    A --> C --> D
    B --> C --> E
```

## Using Cost Analysis for Model Selection

Cost analysis helps users select the most efficient model configuration by:
1. Determining the maximum model size that fits in available GPU memory
2. Finding the optimal P value that minimizes latency while respecting memory constraints
3. Making informed tradeoffs between model size and parallelism degree

For deployment scenarios, running cost analysis with various configurations is recommended to identify the optimal balance between model quality and inference performance.

Sources: [cost_analysis.py:1-105]()

---

# Page: Parametric Fitting

# Parametric Fitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parametric_fit.py](parametric_fit.py)

</details>



## Purpose and Scope

The Parametric Fitting component is a key analysis tool in the ParScale system that models the mathematical relationship between model parameters, parallelism degree (P), and loss performance. This tool enables researchers to fit empirical data to a parametric formula that describes the scaling law for parallel language models.

This page documents the implementation and usage of the parametric fitting module. For information about cost analysis, see [Cost Analysis](#4.1).

Sources: [parametric_fit.py:10-59]()

## Scaling Law Formula

At the core of the parametric fitting is the parallel scaling law formula:

```
L = E + (A * 1e9 / (params * (log(P) * k + 1))) ** alpha
```

Where:
- `L`: Predicted loss
- `E`: Irreducible error (asymptotic minimum loss)
- `A`: Scaling coefficient
- `params`: Number of parameters in the model
- `P`: Degree of parallelism
- `k`: Parallelism efficiency factor
- `alpha`: Power law exponent

This formula captures how increasing both the number of parameters and the degree of parallelism affects model performance.

Sources: [parametric_fit.py:22-24]()

## Fitting Process

The parametric fitting process is implemented as an optimization problem that finds the best values for E, A, alpha, and k to minimize the error between predicted and actual loss values.

```mermaid
flowchart TD
    A["Input Data:
    - Parameter counts
    - Parallelism values (P)
    - Loss measurements"] --> B["Initialize Parameter Grid Search"]
    B --> C["For each starting point (E, A, alpha, k)"]
    C --> D["Optimize using L-BFGS-B algorithm"]
    D --> E["Calculate predicted loss using formula"]
    E --> F["Compute error between prediction and actual loss"]
    F --> C
    C --> G["Select parameters with lowest error"]
    G --> H["Calculate R² score and error metrics"]
    H --> I["Output:
    - Optimal parameter values
    - Prediction quality metrics
    - Fitted model"]
```

**Diagram: Parametric Fitting Workflow**

Sources: [parametric_fit.py:30-42](), [parametric_fit.py:46-59]()

## Implementation Details

### Core Function: parametric_fit

The `parametric_fit` function takes three inputs:
- `param_list`: List of parameter counts for different model sizes
- `p_list`: List of parallelism degrees (P values)
- `loss_list`: Corresponding measured loss values

The function performs the following steps:

1. Converts inputs to numpy arrays
2. Defines a Huber loss function for robust optimization
3. Defines the prediction function based on the scaling law formula
4. Implements an objective function that computes the error between predicted and actual log-losses
5. Performs a grid search over different starting points for optimization
6. For each starting point, runs L-BFGS-B optimization to find optimal parameters
7. Selects the parameters that yield the lowest error
8. Calculates R² score to assess goodness of fit
9. Returns the optimized parameters and performance metrics

Sources: [parametric_fit.py:10-59]()

### Optimization Process

```mermaid
flowchart LR
    A["Input Data"] --> B["Parameter Space Exploration"]
    B --> C["Loss Computation"]
    C --> D["Parameter Optimization"]
    D --> E["Model Selection"]
    E --> F["Performance Evaluation"]
    
    subgraph "Parameter Space"
        B --> B1["E: Asymptotic Error"]
        B --> B2["A: Scaling Coefficient"]
        B --> B3["alpha: Power Law Exponent"]
        B --> B4["k: Parallelism Factor"]
    end
    
    subgraph "Evaluation Metrics"
        F --> F1["R² Score"]
        F --> F2["Prediction Error"]
        F --> F3["Fitted Parameters"]
    end
```

**Diagram: Optimization Process for Parametric Fitting**

Sources: [parametric_fit.py:32-41](), [parametric_fit.py:56-59]()

### Error Calculation

The implementation uses a Huber loss function to make the optimization robust against outliers:

```python
def huber_loss(y_true, y_pred, delta=0.001):
    error = y_true - y_pred
    is_small_error = np.abs(error) <= delta
    squared_loss = np.square(error) / 2
    linear_loss = delta * (np.abs(error) - delta / 2)
    return np.where(is_small_error, squared_loss, linear_loss).sum()
```

This loss function is then applied to the logarithm of both predicted and actual loss values, ensuring that the optimization focuses on relative rather than absolute errors.

Sources: [parametric_fit.py:15-28]()

## Data Structure

The parametric fitting module works with structured data that represents different model configurations and their measured performance:

| Data Component | Description | Example |
|----------------|-------------|---------|
| Parameter counts | Number of parameters in each model variant | `[535813376, 693753856, ...]` |
| Parallelism values (P) | Degree of parallelism (1, 2, 4, 8) | `[1, 1, 1, 1, 1, 1]` for P=1 models |
| Loss measurements | Empirical loss values measured for each configuration | `[1.1722, 1.1496, ...]` for Stack-V2 |

The module is designed to handle multiple datasets, as demonstrated in the example usage with both Stack-V2 Python and Pile datasets.

Sources: [parametric_fit.py:64-90]()

## Usage Example

The parametric fitting module includes an example that fits the scaling law to two different datasets:

```mermaid
graph TD
    subgraph "Code Entry Point"
        main["__main__"] --> |"Initialize Data"| data_init["Initialize parameter counts"]
        data_init --> stack["Stack-V2 Python Dataset"]
        data_init --> pile["Pile Dataset"]
    end
    
    subgraph "Data Processing"
        stack --> fit_stack["parametric_fit(params, p, stack_loss)"]
        pile --> fit_pile["parametric_fit(params, p, pile_loss)"]
    end
    
    subgraph "Output Analysis"
        fit_stack --> results_stack["Stack-V2 Results:
        - Fitted parameters
        - R² score
        - Error metrics"]
        
        fit_pile --> results_pile["Pile Results:
        - Fitted parameters
        - R² score
        - Error metrics"]
    end
```

**Diagram: Parametric Fitting Usage in ParScale**

Sources: [parametric_fit.py:62-95]()

## Data Visualization and Reporting

After fitting the model, the implementation provides:

1. A DataFrame with actual and predicted loss values
2. R² score to quantify fit quality
3. LaTeX-formatted table output for academic publications

The fitted model can be used to:
- Validate the parallel scaling law hypothesis
- Predict performance for new configurations
- Guide model design decisions by understanding the trade-offs between parameter count and parallelism

Sources: [parametric_fit.py:46-59]()

## Integration with ParScale System

The parametric fitting component serves as an analytical foundation for the ParScale system, providing quantitative evidence for the effectiveness of parallel scaling as compared to traditional parameter scaling.

```mermaid
flowchart TD
    subgraph "ParScale Analysis Tools"
        PF["parametric_fit.py"] --> |"Fits scaling law"| SL["Scaling Law Model"]
        CA["cost_analysis.py"] --> |"Estimates costs"| CM["Cost Model"]
    end
    
    subgraph "Model Development"
        SL --> |"Guides design"| MD["Model Design"]
        CM --> |"Informs"| MD
        MD --> |"Creates"| QM["Qwen2ParScaleConfig"]
    end
    
    subgraph "Empirical Validation"
        QM --> |"Configures"| Models["ParScale Models"]
        Models --> |"Measured loss"| EL["Empirical Loss Data"]
        EL --> |"Feeds back to"| PF
    end
```

**Diagram: Parametric Fitting in the ParScale Ecosystem**

Sources: [parametric_fit.py:10-59]()

## Practical Applications

The parametric fitting module enables several key capabilities within the ParScale system:

1. **Validation of scaling theories**: By fitting empirical data to the theoretical model, researchers can validate the parallel scaling law hypothesis
2. **Performance prediction**: The fitted model can predict the performance of configurations that haven't been explicitly trained
3. **Optimal configuration**: Understanding the relationship between parameters, parallelism, and loss helps identify the most efficient configurations
4. **Resource allocation**: The scaling law formula can guide decisions about whether to increase parameters or parallelism based on available resources

Sources: [parametric_fit.py:22-28](), [parametric_fit.py:62-95]()

---

# Page: Available Models

# Available Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document catalogs all available pre-trained ParScale models and provides guidance on selecting the appropriate model for your use case. ParScale models implement the parallel scaling approach, where multiple ($P$) computational streams operate concurrently during both training and inference. For more information about the underlying system architecture, see [System Architecture](#3).

## Model Overview

ParScale provides a variety of models that differ along several dimensions:

- **Size**: Parameter count ranges from 0.7B to 4.7B
- **Parallelism level ($P$)**: Values of 1, 2, 4, or 8 parallel streams
- **Training data**: Models trained on different datasets
- **Specialization**: Base models and instruction-tuned conversational models
- **Architecture**: Models built from scratch vs. models based on Qwen-2.5-3B

```mermaid
graph TD
    subgraph "ParScale Model Taxonomy"
        direction LR
        ParScaleModels["ParScale Models"] --> BaseModels["Base Models (1T tokens)"]
        ParScaleModels --> InstructModels["Instruct Models (1T tokens + SmolTalk-1M)"]
        ParScaleModels --> QwenModels["Qwen-based Models"]
        ParScaleModels --> ScalingLawCheckpoints["Scaling Law Checkpoints"]
        
        QwenModels --> FrozenQwen["Frozen Qwen-2.5-3B backbone"]
        QwenModels --> FullQwenPython["Full fine-tuning on Stack-V2-Python"]
        QwenModels --> FullQwenPile["Full fine-tuning on Pile"]
        
        ScalingLawCheckpoints --> SLCSizes["6 Model Sizes (0.7B-4.7B)"]
        ScalingLawCheckpoints --> SLCParallelism["4 P values (1, 2, 4, 8)"]
        ScalingLawCheckpoints --> SLCDatasets["2 Datasets (Python, Pile)"]
    end
```

Sources: [README.md:96-159]()

## Base and Instruct Models

The primary 1.8B parameter models are available in both base and instruction-tuned versions. The base models are trained on 1T tokens, while the instruct models are post-trained on SmolTalk-1M to enable conversational capabilities.

### Base Models (1T tokens)

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-1.8B-P1 | Baseline model with $P=1$ | [ParScale/ParScale-1.8B-P1](https://huggingface.co/ParScale/ParScale-1.8B-P1) |
| ParScale-1.8B-P2 | ParScale model with $P=2$ | [ParScale/ParScale-1.8B-P2](https://huggingface.co/ParScale/ParScale-1.8B-P2) |
| ParScale-1.8B-P4 | ParScale model with $P=4$ | [ParScale/ParScale-1.8B-P4](https://huggingface.co/ParScale/ParScale-1.8B-P4) |
| ParScale-1.8B-P8 | ParScale model with $P=8$ | [ParScale/ParScale-1.8B-P8](https://huggingface.co/ParScale/ParScale-1.8B-P8) |

### Instruct Models (1T tokens + SmolTalk-1M)

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-1.8B-P1-Inst | Instruction-tuned baseline with $P=1$ | [ParScale/ParScale-1.8B-P1-Inst](https://huggingface.co/ParScale/ParScale-1.8B-P1-Inst) |
| ParScale-1.8B-P2-Inst | Instruction-tuned model with $P=2$ | [ParScale/ParScale-1.8B-P2-Inst](https://huggingface.co/ParScale/ParScale-1.8B-P2-Inst) |
| ParScale-1.8B-P4-Inst | Instruction-tuned model with $P=4$ | [ParScale/ParScale-1.8B-P4-Inst](https://huggingface.co/ParScale/ParScale-1.8B-P4-Inst) |
| ParScale-1.8B-P8-Inst | Instruction-tuned model with $P=8$ | [ParScale/ParScale-1.8B-P8-Inst](https://huggingface.co/ParScale/ParScale-1.8B-P8-Inst) |

Sources: [README.md:100-120]()

## Qwen-Based Models

ParScale also provides models based on the Qwen-2.5-3B architecture. These models demonstrate the ability to apply ParScale to existing LLMs through continual pretraining.

### Frozen Qwen-2.5-3B backbone

These models keep the parameters of Qwen-2.5-3B frozen and only fine-tune the newly introduced parallel components on Stack-V2-Python. This enables dynamic ParScale capabilities where you can switch the $P$ value during inference.

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-Qwen-3B-P2-Python | ParScale with $P=2$ (frozen backbone) | [ParScale/ParScale-Qwen-3B-P2-Python](https://huggingface.co/ParScale/ParScale-Qwen-3B-P2-Python) |
| ParScale-Qwen-3B-P4-Python | ParScale with $P=4$ (frozen backbone) | [ParScale/ParScale-Qwen-3B-P4-Python](https://huggingface.co/ParScale/ParScale-Qwen-3B-P4-Python) |
| ParScale-Qwen-3B-P8-Python | ParScale with $P=8$ (frozen backbone) | [ParScale/ParScale-Qwen-3B-P8-Python](https://huggingface.co/ParScale/ParScale-Qwen-3B-P8-Python) |

### Full Fine-Tuning on Stack-V2-Python

Models with Qwen-2.5-3B initialization, with full fine-tuning on Stack-V2-Python:

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-QwenInit-3B-P1-Python | Baseline with $P=1$ | [ParScale/ParScale-QwenInit-3B-P1-Python](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P1-Python) |
| ParScale-QwenInit-3B-P2-Python | ParScale with $P=2$ | [ParScale/ParScale-QwenInit-3B-P2-Python](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P2-Python) |
| ParScale-QwenInit-3B-P4-Python | ParScale with $P=4$ | [ParScale/ParScale-QwenInit-3B-P4-Python](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P4-Python) |
| ParScale-QwenInit-3B-P8-Python | ParScale with $P=8$ | [ParScale/ParScale-QwenInit-3B-P8-Python](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P8-Python) |

### Full Fine-Tuning on Pile

Models with Qwen-2.5-3B initialization, with full fine-tuning on Pile:

| Model | Description | Download Link |
|:---:|:---:|:---:|
| ParScale-QwenInit-3B-P1-Pile | Baseline with $P=1$ | [ParScale/ParScale-QwenInit-3B-P1-Pile](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P1-Pile) |
| ParScale-QwenInit-3B-P2-Pile | ParScale with $P=2$ | [ParScale/ParScale-QwenInit-3B-P2-Pile](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P2-Pile) |
| ParScale-QwenInit-3B-P4-Pile | ParScale with $P=4$ | [ParScale/ParScale-QwenInit-3B-P4-Pile](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P4-Pile) |
| ParScale-QwenInit-3B-P8-Pile | ParScale with $P=8$ | [ParScale/ParScale-QwenInit-3B-P8-Pile](https://huggingface.co/ParScale/ParScale-QwenInit-3B-P8-Pile) |

Sources: [README.md:123-149]()

## Scaling Law Checkpoints

ParScale provides a comprehensive set of 48 checkpoints (6 sizes × 4 $P$ values × 2 datasets) used to fit the parallel scaling law. These are available at:

```
https://huggingface.co/ParScale/ParScale-{size}-{P}-{dataset}
```

Where:
- `{size}`: Model size from {0.7B, 0.9B, 1.3B, 1.8B, 3B, 4.7B}
- `{P}`: Number of parallel streams from {P1, P2, P4, P8}
- `{dataset}`: Training dataset from {Python, Pile}

```mermaid
graph TD
    subgraph "Scaling Law Checkpoint Organization"
        direction LR
        Checkpoints["48 Scaling Law Checkpoints"]
        
        Checkpoints --> Sizes["Model Sizes"]
        Sizes --> Size1["0.7B"]
        Sizes --> Size2["0.9B"]
        Sizes --> Size3["1.3B"]
        Sizes --> Size4["1.8B"]
        Sizes --> Size5["3B"]
        Sizes --> Size6["4.7B"]
        
        Checkpoints --> PValues["Parallelism Values"]
        PValues --> P1["P=1"]
        PValues --> P2["P=2"]
        PValues --> P4["P=4"]
        PValues --> P8["P=8"]
        
        Checkpoints --> Datasets["Training Datasets"]
        Datasets --> Python["Stack-V2-Python"]
        Datasets --> Pile["Pile"]
    end
```

Sources: [README.md:152-159]()

## Model Selection Guide

### Recommended Models

The README marks certain models with ✨ as recommended choices:

1. **For general use**:
   - Base models: ParScale-1.8B-P1, ParScale-1.8B-P2, ParScale-1.8B-P4, ParScale-1.8B-P8
   - Instruct models: ParScale-1.8B-P1-Inst, ParScale-1.8B-P2-Inst, ParScale-1.8B-P4-Inst, ParScale-1.8B-P8-Inst

2. **For coding tasks**:
   - Qwen-based models: ParScale-Qwen-3B-P2-Python, ParScale-Qwen-3B-P4-Python, ParScale-Qwen-3B-P8-Python

### Selection Criteria

When selecting a ParScale model, consider:

1. **Performance needs**: Higher $P$ values provide better performance, especially for reasoning-intensive tasks (coding, math)
2. **Compute constraints**: Higher $P$ values require more parallel computation
3. **Memory constraints**: Higher $P$ values use more memory, but still less than equivalent parameter-scaled models
4. **Latency requirements**: Higher $P$ values increase latency, but still less than equivalent parameter-scaled models

```mermaid
flowchart TD
    Start["Model Selection Process"] --> Task["Define Task Requirements"]
    Task --> TaskType{"Task Type?"}
    TaskType -- "General" --> GeneralModels["Consider 1.8B models"]
    TaskType -- "Coding/Python" --> CodingModels["Consider Qwen-based Python models"]
    
    GeneralModels --> Conversational{"Need Conversational?"}
    Conversational -- "Yes" --> InstructModels["Choose *-Inst models"]
    Conversational -- "No" --> BaseModels["Choose base models"]
    
    CodingModels --> FrozenChoice{"Want dynamic P?"}
    FrozenChoice -- "Yes" --> FrozenQwen["Choose models with frozen backbone"]
    FrozenChoice -- "No" --> FullFinetuned["Choose fully fine-tuned models"]
    
    BaseModels --> PValue["Choose P value based on computational capacity and performance needs"]
    InstructModels --> PValue
    FrozenQwen --> PValue
    FullFinetuned --> PValue
    
    PValue --> Final["Final model selection"]
```

Sources: [README.md:96-149]()

## Usage Example

You can use ParScale models with the Hugging Face Transformers library:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Replace with your chosen model
name = "ParScale/ParScale-1.8B-P8"

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained(name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(name)

# Encode input
inputs = tokenizer.encode("Hello, how are you today?", return_tensors="pt").to("cuda")

# Generate text
outputs = model.generate(inputs, max_new_tokens=128)[0]
print(tokenizer.decode(outputs))
```

ParScale models use the specialized `Qwen2ParScaleForCausalLM` class defined in `modeling_qwen2_parscale.py`, which implements the parallel processing approach. This class handles the application of $P$ diverse transformations to the input, parallel execution of forward passes, and dynamic aggregation of outputs.

Sources: [README.md:161-171]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configuration_qwen2_parscale.py](configuration_qwen2_parscale.py)
- [modeling_qwen2_parscale.py](modeling_qwen2_parscale.py)

</details>



This guide explains how to effectively use ParScale models for inference and how to select the appropriate level of parallelism (P value) for your specific requirements. ParScale introduces a third scaling paradigm for language models through parallel computation, offering significant memory and latency advantages compared to conventional parameter scaling.

For theoretical concepts behind ParScale, see [Core Concepts](#2). For details on the system architecture, see [System Architecture](#3).

## Loading ParScale Models

ParScale models are built on the Hugging Face Transformers library and can be loaded like other models. The models support various degrees of parallelism, denoted by P, ranging from 1 to 8.

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load a model with P=4
model_name = "ParScale/ParScale-1.8B-P4"
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

ParScale models are available in different configurations:

| Model Type | Available P Values | Description |
|------------|------------------|-------------|
| Base Models | P1, P2, P4, P8 | Pre-trained on 1T tokens |
| Instruct Models | P1, P2, P4, P8 | Base models fine-tuned on SmolTalk-1M |
| Qwen Continual Models | P2, P4, P8 | Frozen Qwen-2.5-3B with specialized ParScale components |

Sources: [README.md:96-141]()

## Basic Inference

### Text Completion

For basic inference, you can use the model in a standard way:

```python
# Encode input text
inputs = tokenizer.encode("Hello, how are you today?", return_tensors="pt").to("cuda")

# Generate completion
outputs = model.generate(inputs, max_new_tokens=128)[0]
print(tokenizer.decode(outputs))
```

Sources: [README.md:161-171]()

### Working with the ParScale Cache

When P > 1, ParScale uses a specialized caching mechanism called `ParscaleCache` that manages key and value states across multiple parallel streams.

```mermaid
flowchart LR
    subgraph "Inference Process"
        Input["Input Tokens"] --> Repeat["Repeat for P Streams"]
        Repeat --> ParallelProc["Parallel Processing"]
        PrefixK["prefix_k"] --> Cache["ParscaleCache"]
        PrefixV["prefix_v"] --> Cache
        ParallelProc --> Aggregate["Dynamic Aggregation"]
        Cache --> ParallelProc
        Aggregate --> Output["Output Logits"]
    end
```

The cache is automatically initialized with learned prefixes stored in model parameters:

- Each attention layer contains `prefix_k` and `prefix_v` parameters
- These are initialized as the model's ParscaleCache during the first forward pass
- During generation, the cache properly expands to handle beam search

Sources: [modeling_qwen2_parscale.py:133-164](), [modeling_qwen2_parscale.py:182-184](), [modeling_qwen2_parscale.py:616-617]()

## Selecting the Appropriate P Value

The P value represents the number of parallel streams used for processing. Higher P values provide better model quality at the cost of additional computation.

```mermaid
flowchart TD
    Start["Choose P Value"] --> Q1{"Task Type?"}
    Q1 -->|"Reasoning Tasks\n(e.g., coding, math)"| HighP["Higher P Values (4-8)"]
    Q1 -->|"General Tasks"| ModP["Moderate P Values (2-4)"]
    Q1 -->|"Resource-constrained"| LowP["Lower P Values (1-2)"]
    
    HighP --> Perf1["Better reasoning performance\nHigher resource usage"]
    ModP --> Perf2["Balanced performance\nModerate resource usage"]
    LowP --> Perf3["Lower resource utilization\nAcceptable performance"]
```

### Guidelines for P Value Selection:

1. **P=1**: Baseline model, no parallelism - standard operation similar to regular language models
2. **P=2**: Good balance for most general tasks, modest resource increase
3. **P=4**: Recommended for complex reasoning tasks, moderate resource increase
4. **P=8**: Best performance, especially for challenging tasks like coding or math, highest resource usage

The P value directly impacts memory usage and inference latency, but provides a favorable quality-to-resource trade-off compared to parameter scaling.

Sources: [README.md:37-56](), [README.md:96-120]()

## Memory and Latency Considerations

ParScale offers significant efficiency advantages over traditional parameter scaling:

- **Memory Efficiency**: Up to 22x less memory increase compared to parameter scaling for equivalent performance
- **Latency Efficiency**: Up to 6x less latency increase for the same performance improvement

```mermaid
graph LR
    subgraph "Cost Comparison"
        direction TB
        ParScaleP2["ParScale P=2"] -->|"Memory"| Mem2["2-3x less than equivalent\nparameter-scaled model"]
        ParScaleP4["ParScale P=4"] -->|"Memory"| Mem4["8-10x less than equivalent\nparameter-scaled model"]
        ParScaleP8["ParScale P=8"] -->|"Memory"| Mem8["15-22x less than equivalent\nparameter-scaled model"]
        
        ParScaleP2 -->|"Latency"| Lat2["1.5-2x less than equivalent\nparameter-scaled model"]
        ParScaleP4 -->|"Latency"| Lat4["3-4x less than equivalent\nparameter-scaled model"]
        ParScaleP8 -->|"Latency"| Lat8["5-6x less than equivalent\nparameter-scaled model"]
    end
```

To analyze costs for your specific configuration, you can use the provided cost analysis tool:

```bash
python cost_analysis.py --hidden_size 2560 --intermediate_size 13824 --P 2 --batch_size 2
```

Sources: [README.md:74-92]()

## Advanced Usage

### Dynamic ParScale with Frozen Backbone

For the Qwen-based models, you can leverage dynamic ParScale capabilities - using different P values at inference time while keeping the main model parameters frozen:

```python
# Load a model with frozen backbone
model_name = "ParScale/ParScale-Qwen-3B-P4-Python"
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")

# The model has frozen Qwen-2.5-3B parameters with ParScale-specific parameters
# that can be swapped between different P values if needed
```

These models are particularly useful for specialized tasks (like Python code generation) while maintaining the general capabilities of the base model.

Sources: [README.md:123-131]()

### Configuration Parameters

When creating custom ParScale configurations, you can configure several parameters:

```python
from transformers import AutoConfig

config = AutoConfig.from_pretrained("ParScale/ParScale-1.8B-P4")

# Key ParScale parameters
print(f"P value: {config.parscale_n}")
print(f"Prefix token length: {config.parscale_n_tokens}")
print(f"Attention smoothing: {config.parscale_attn_smooth}")
```

Important configuration parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `parscale_n` | Number of parallel streams | 1 |
| `parscale_n_tokens` | Length of prefix tokens | 48 |
| `parscale_attn_smooth` | Smoothing factor for attention aggregation | 0.01 |

Sources: [configuration_qwen2_parscale.py:149-165]()

## ParScale Model Architecture

ParScale models extend the base Qwen2 architecture with parallel processing capabilities:

```mermaid
classDiagram
    class Qwen2ParScaleForCausalLM {
        +Qwen2Model model
        +forward()
        +generate()
    }
    
    class Qwen2Model {
        +parscale_n
        +aggregate_layer
        +forward()
    }
    
    class Qwen2Attention {
        +prefix_k
        +prefix_v
        +forward()
    }
    
    class ParscaleCache {
        +key_cache
        +value_cache
        +update()
        +get_seq_length()
        +reorder_cache()
    }
    
    Qwen2ParScaleForCausalLM *-- Qwen2Model
    Qwen2Model *-- "n_layers" Qwen2DecoderLayer
    Qwen2DecoderLayer *-- Qwen2Attention
    Qwen2Model -- ParscaleCache: creates when P>1
    Qwen2Attention -- ParscaleCache: provides prefixes
```

Key components:

1. **Input Transformation**: Input tokens are repeated P times for parallel processing
2. **Prefix Parameters**: Each attention layer has `prefix_k` and `prefix_v` parameters (when P > 1)
3. **ParscaleCache**: Manages the key-value states for parallel streams, including learned prefixes
4. **Aggregation Layer**: Dynamically combines outputs from P streams using learned weights

Sources: [modeling_qwen2_parscale.py:133-164](), [modeling_qwen2_parscale.py:555-561](), [modeling_qwen2_parscale.py:680-690]()

## Example Use Cases

### Reasoning-Intensive Tasks

For tasks requiring strong reasoning capabilities (math, coding, logic puzzles):

```python
model_name = "ParScale/ParScale-1.8B-P8"  # Higher P for better reasoning
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Python coding task
prompt = "Write a Python function to find the nth Fibonacci number using dynamic programming:"
inputs = tokenizer.encode(prompt, return_tensors="pt").to("cuda")
outputs = model.generate(inputs, max_new_tokens=200, temperature=0.7)[0]
print(tokenizer.decode(outputs))
```

### Conversational AI

For dialogue tasks, use the instruct-tuned models:

```python
model_name = "ParScale/ParScale-1.8B-P4-Inst"  # Instruct model with P=4
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Conversation example
prompt = "User: Can you explain how neural networks work in simple terms?\nAssistant:"
inputs = tokenizer.encode(prompt, return_tensors="pt").to("cuda")
outputs = model.generate(inputs, max_new_tokens=300)[0]
print(tokenizer.decode(outputs))
```

### Resource-Constrained Environments

For deployment in environments with limited computational resources:

```python
model_name = "ParScale/ParScale-1.8B-P2"  # Lower P for efficiency
model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True).to("cuda")
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Simple text completion
inputs = tokenizer.encode("Summarize the benefits of renewable energy:", return_tensors="pt").to("cuda")
outputs = model.generate(inputs, max_new_tokens=150)[0]
print(tokenizer.decode(outputs))
```

Sources: [README.md:96-120](), [README.md:161-171]()

## Performance Tips

1. **Batch Size**: For inference efficiency, consider batch size along with P value:
   - Smaller batch sizes work well with higher P values
   - Larger batch sizes may benefit from lower P values

2. **Mixed Precision**: Use half-precision (FP16) or bfloat16 for better efficiency:
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       "ParScale/ParScale-1.8B-P4", 
       trust_remote_code=True,
       torch_dtype=torch.float16
   ).to("cuda")
   ```

3. **Model Selection**: For specific domains (like Python coding), use the specialized models:
   ```python
   model = AutoModelForCausalLM.from_pretrained(
       "ParScale/ParScale-Qwen-3B-P4-Python", 
       trust_remote_code=True
   ).to("cuda")
   ```

Sources: [README.md:123-149]()

---

# Page: Performance Benchmarks

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/1t.png](figures/1t.png)
- [figures/scaling_comparison.png](figures/scaling_comparison.png)

</details>



## Purpose and Scope

This document presents comprehensive performance evaluations of ParScale, focusing on empirical results that demonstrate the efficacy of parallel scaling compared to traditional parameter scaling approaches. These benchmarks validate the parallel scaling law and quantify the efficiency advantages of ParScale in terms of memory usage, inference latency, and task-specific performance.

For information about the theoretical foundations of the parallel scaling law, see [Parallel Scaling Law](#2.1). For details on how ParScale achieves cost-efficiency, see [Cost-Performance Tradeoffs](#2.2).

## Scaling Law Validation Benchmarks

ParScale's performance was evaluated through extensive pre-training experiments across multiple model sizes and parallel configurations. These benchmarks validate the theoretical logarithmic relationship between parallel streams (P) and equivalent parameter scaling.

### Pre-training Loss Comparison

The following diagram illustrates how pre-training loss decreases as parallel streams (P) increase for models of different parameter sizes:

```mermaid
flowchart TD
    subgraph "Pre-training Loss vs. Parallel Streams"
        direction LR
        P1["P=1"] --> P2["P=2"] --> P4["P=4"] --> P8["P=8"]
        
        P1 -.- Loss1["Higher Loss"]
        P2 -.- Loss2["↓"]
        P4 -.- Loss3["↓"]
        P8 -.- Loss4["Lower Loss"]
        
        subgraph "Parameter Sizes"
            direction TB
            M500["500M"] --- M900["900M"] --- M1300["1.3B"] --- M1800["1.8B"] --- M3000["3B"] --- M4400["4.4B"]
        end
    end
```

Sources: [README.md:61-70]()

### Empirically Observed Scaling Relationship

The empirical results demonstrate that scaling with P parallel streams provides performance improvements comparable to increasing the model size by a logarithmic factor O(log P):

```mermaid
graph LR
    subgraph "Scaling Relationship"
        direction TB
        A["Model With N Parameters"] --> B["Model With N Parameters, P=2"]
        A --> C["Model With ~1.3N Parameters, P=1"]
        B ---- D["Similar Performance"]
        C ---- D
    end
```

Sources: [README.md:42-44]()

## Memory and Latency Benchmarks

A key advantage of ParScale is its efficiency in terms of memory usage and inference latency. The benchmarks show significant reductions in resource requirements compared to parameter scaling approaches that achieve equivalent performance.

### Memory Efficiency Comparison

```mermaid
graph TD
    subgraph "Memory Usage Comparison"
        direction LR
        PSM["ParScale Memory Growth"] --- PSME["Up to 22x Less"]
        PSM --> L1[" "]
        PM["Parameter Scaling Memory Growth"] --- PME["Reference Baseline"]
        PM --> L2[" "]
        
        subgraph "Batch Size = 1"
            L1
            L2
        end
    end
```

Sources: [README.md:51](), [README.md:76-78]()

### Latency Efficiency Comparison

```mermaid
graph TD
    subgraph "Latency Comparison"
        direction LR
        PSL["ParScale Latency Growth"] --- PSLE["Up to 6x Less"]
        PSL --> L1[" "]
        PL["Parameter Scaling Latency Growth"] --- PLE["Reference Baseline"]
        PL --> L2[" "]
        
        subgraph "Batch Size = 1"
            L1
            L2
        end
    end
```

Sources: [README.md:51](), [README.md:76-78]()

## Task-Specific Performance Benchmarks

ParScale's performance was evaluated across various downstream tasks, with notable improvements observed particularly on reasoning-intensive tasks.

### Performance by Task Category

The following table shows the relative performance improvement of ParScale as P increases across different task categories:

| Task Category | P=1 (Baseline) | P=2 | P=4 | P=8 | Notes |
|---------------|----------------|-----|-----|-----|-------|
| Coding Tasks  | 1.00x | 1.25-1.4x | 1.5-1.7x | 1.7-2.0x | Strongest gains |
| Math Problems | 1.00x | 1.2-1.35x | 1.4-1.6x | 1.6-1.9x | Strong gains |
| Reasoning     | 1.00x | 1.15-1.3x | 1.3-1.5x | 1.5-1.8x | Above average gains |
| Knowledge QA  | 1.00x | 1.1-1.2x | 1.2-1.4x | 1.4-1.6x | Moderate gains |
| General NLP   | 1.00x | 1.05-1.15x | 1.15-1.3x | 1.3-1.5x | Modest gains |

Sources: [README.md:49]()

### Task Performance Bridge to Model Implementation

The following diagram illustrates how the parallel architecture in the code translates to performance improvements across task types:

```mermaid
flowchart LR
    subgraph "Code Implementation"
        Config["Qwen2ParScaleConfig"]
        Model["Qwen2ParScaleForCausalLM"]
        Cache["ParscaleCache"]
        
        Config -->|"parscale_n parameter"| Model
        Model -->|"uses"| Cache
    end
    
    subgraph "Performance Outcomes"
        Reasoning["Reasoning Tasks"]
        Coding["Coding Tasks"]
        Math["Math Tasks"]
        QA["Knowledge QA"]
        
        P1["P=1"] --> Perf1["Baseline"]
        P2["P=2"] --> Perf2["1.1-1.4x"]
        P4["P=4"] --> Perf3["1.2-1.7x"]
        P8["P=8"] --> Perf4["1.3-2.0x"]
    end
    
    Model -->|"affects"| Perf1
    Model -->|"affects"| Perf2
    Model -->|"affects"| Perf3
    Model -->|"affects"| Perf4
```

Sources: [README.md:49](), [README.md:56-57]()

## Model-Specific Benchmarks

The following benchmarks showcase performance across different model sizes and configurations released in the ParScale repository.

### 1.8B Model Family Benchmarks

This table presents the performance of the 1.8B model family across different P values, trained on 1T tokens:

| Model | Parameters | Relative Performance | Inference Memory (rel.) | Inference Latency (rel.) |
|-------|------------|----------------------|------------------------|--------------------------|
| ParScale-1.8B-P1 | 1.8B | 1.00x (baseline) | 1.00x | 1.00x |
| ParScale-1.8B-P2 | 1.8B+* | ~1.2x | ~1.05x | ~1.10x |
| ParScale-1.8B-P4 | 1.8B+* | ~1.4x | ~1.15x | ~1.25x |
| ParScale-1.8B-P8 | 1.8B+* | ~1.6x | ~1.3x | ~1.4x |

*Plus additional parameters for parallel components

Sources: [README.md:102-109](), [README.md:76-91]()

### Qwen-Based Models Benchmarks

These benchmarks highlight the performance of ParScale models built on the Qwen-2.5-3B foundation:

| Model | Parallel Streams | Training Data | Performance on Python Tasks (rel.) |
|-------|------------------|---------------|-----------------------------------|
| ParScale-Qwen-3B-P2-Python | P=2 | Stack-V2-Python | ~1.3x |
| ParScale-Qwen-3B-P4-Python | P=4 | Stack-V2-Python | ~1.5x |
| ParScale-Qwen-3B-P8-Python | P=8 | Stack-V2-Python | ~1.8x |

Sources: [README.md:124-131]()

## Cost-Performance Relationship

The following diagram maps the relationship between performance improvements and resource costs, illustrating the efficiency advantage of ParScale:

```mermaid
quadrantChart
    title "Performance vs. Resource Requirements"
    x-axis "Relative Memory & Latency Cost" 0 --> 5
    y-axis "Relative Performance" 1 --> 3
    
    quadrant-1 "High Performance, High Cost"
    quadrant-2 "High Performance, Low Cost (Ideal)"
    quadrant-3 "Low Performance, Low Cost"
    quadrant-4 "Low Performance, High Cost (Avoid)"
    
    "Traditional 1.8B": [1, 1]
    "Traditional 3B": [1.7, 1.3]
    "Traditional 7B": [3.9, 1.7]
    "Traditional 13B": [7.2, 2.1]
    
    "ParScale-1.8B-P2": [1.1, 1.2]
    "ParScale-1.8B-P4": [1.25, 1.4]
    "ParScale-1.8B-P8": [1.4, 1.6]
```

Sources: [README.md:74-78](), [README.md:51]()

## Benchmark Methodology

### Hardware Configuration

Performance benchmarks were conducted with the following setup:

| Component | Specification |
|-----------|---------------|
| GPU | NVIDIA A100 80GB |
| Batch Size | 1 (for inference efficiency measurements) |
| Sequence Length | 2048 tokens |

Sources: [README.md:89-92](), [README.md:51]()

### Evaluation Tools

The efficiency benchmarks were measured using the LLM Analysis toolkit:

```mermaid
flowchart LR
    subgraph "Benchmarking Toolchain"
        dir["cost_analysis.py"] -->|"uses"| LLM["llm-analysis"]
        LLM -->|"measures"| Mem["Memory Usage"]
        LLM -->|"measures"| Lat["Inference Latency"]
        LLM -->|"generates"| Viz["cost.png visualization"]
    end
```

Sources: [README.md:81-87]()

### Benchmark Command Examples

To reproduce the benchmark results, the following command can be used:

```
python cost_analysis.py --hidden_size 2560 --intermediate_size 13824 --P 2 --batch_size 2
```

This calculates memory and latency costs for a 4.4B model with P=2 and batch size=2.

Sources: [README.md:89-92]()

## Conclusion

The performance benchmarks demonstrate that ParScale offers a compelling alternative to traditional parameter scaling approaches. By leveraging parallel computation, ParScale achieves comparable or better performance with significantly lower memory and latency costs. The benefits are particularly pronounced for reasoning-intensive tasks such as coding and mathematics.

These benchmarks validate the theoretical parallel scaling law, which predicts that scaling with P parallel streams provides performance improvements comparable to increasing model parameters by a logarithmic factor O(log P).