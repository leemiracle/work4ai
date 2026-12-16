<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/ParScale · page 4 Analysis Tools · fetched 2026-11-18 -->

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

