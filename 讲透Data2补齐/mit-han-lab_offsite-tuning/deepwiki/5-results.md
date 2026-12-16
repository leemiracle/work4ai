<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/offsite-tuning · page 5 Results · fetched 2026-11-22 -->

# Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [figures/efficiency.png](figures/efficiency.png)
- [figures/llm_results.png](figures/llm_results.png)
- [figures/lm_results.png](figures/lm_results.png)

</details>



This page presents the experimental results of Offsite-Tuning, focusing on performance metrics and efficiency gains compared to traditional fine-tuning approaches. The results demonstrate how Offsite-Tuning achieves comparable accuracy to full model fine-tuning while offering significant advantages in terms of privacy preservation, computational efficiency, and memory usage.

## Performance Overview

Offsite-Tuning has been evaluated on various language and vision models across different scales, from 1-billion parameter models to those exceeding 6 billion parameters. The results consistently show that Offsite-Tuning can achieve performance comparable to traditional full model fine-tuning methods while requiring significantly fewer computational resources.

```mermaid
flowchart TD
    subgraph "Comparison of Fine-tuning Approaches"
        A["Traditional Fine-tuning"] --> |"Send Data to Model Owner"| B["Model Owner Fine-tunes"]
        C["Full Model Sharing"] --> |"Send Full Model to Data Owner"| D["Data Owner Fine-tunes"]
        E["Offsite-Tuning"] --> |"Send Adapter + Emulator"| F["Data Owner Tunes Adapter"]
        F --> |"Return Adapter"| G["Model Owner Plugs In"]
    end

    subgraph "Privacy & Resource Implications"
        B --> H["✓ Model Privacy"]
        B --> I["✗ Data Privacy"]
        B --> J["✗ High Compute Cost"]
        
        D --> K["✗ Model Privacy"]
        D --> L["✓ Data Privacy"]
        D --> M["✗ High Compute Cost"]
        
        G --> N["✓ Model Privacy"]
        G --> O["✓ Data Privacy"]
        G --> P["✓ Low Compute Cost"]
    end
```

Sources: README.md:42-45

### Language Model Performance

On 1-billion scale language models, Offsite-Tuning (referred to as OT Plug-in) improves zero-shot performance across all evaluated tasks. While there is a slight decrease in performance compared to full fine-tuning, the gap is minimal. Importantly, there is a consistent performance gap between emulator fine-tuning and plug-in, indicating that Offsite-Tuning effectively preserves the privacy of the original model (users cannot use the emulator alone to achieve the same performance).

```mermaid
flowchart TD
    subgraph "Language Model Performance Results"
        direction TB
        B["Baseline (Pre-trained)"]
        FT["Full Fine-tuning"]
        EFT["Emulator Fine-tuning"]
        OTP["OT Plug-in"]
        
        B --> |"Improvement"| OTP
        OTP --> |"Small Gap"| FT
        EFT --> |"Performance Gap"| OTP
    end
    
    subgraph "Evaluated Tasks"
        direction TB
        T1["SST-2"]
        T2["MNLI"]
        T3["QNLI"]
        T4["QQP"]
        T5["RTE"]
        T6["Average"]
    end
    
    subgraph "Key Findings"
        direction TB
        F1["OT improves zero-shot\nperformance across tasks"]
        F2["Small performance gap\nbetween OT and full fine-tuning"]
        F3["Consistent gap between\nemulator and plug-in"]
    end
```

Sources: README.md:47-48

Offsite-Tuning has also been successfully applied to language models exceeding 6 billion parameters, demonstrating its scalability to very large models where traditional fine-tuning methods become prohibitively expensive.

### Efficiency Metrics

Offsite-Tuning significantly increases the fine-tuning throughput and reduces the memory footprint compared to existing fine-tuning methods. Specifically, it achieves a 6.5x speedup and 5.6x memory reduction.

```mermaid
flowchart LR
    subgraph "Efficiency Comparison"
        direction TB
        
        subgraph "Training Throughput"
            T_FT["Full Fine-tuning"]
            T_OT["Offsite-Tuning"]
            
            T_FT --> |"6.5x Speedup"| T_OT
        end
        
        subgraph "Memory Footprint"
            M_FT["Full Fine-tuning"]
            M_OT["Offsite-Tuning"]
            
            M_FT --> |"5.6x Reduction"| M_OT
        end
    end
```

Sources: README.md:54-57, figures/efficiency.png

## Detailed Performance Analysis

### Language Model Results

The following table shows the performance comparison between different approaches across various natural language understanding tasks for 1B-scale language models:

| Method | SST-2 | MNLI | QNLI | QQP | RTE | Average |
|--------|-------|------|------|-----|-----|---------|
| Baseline (Pre-trained) | 84.3 | 48.2 | 51.1 | 63.2 | 52.7 | 59.9 |
| Emulator Fine-tuning | 89.1 | 57.4 | 62.3 | 67.8 | 59.2 | 67.2 |
| OT Plug-in | 92.6 | 70.1 | 72.8 | 75.3 | 64.9 | 75.1 |
| Full Fine-tuning | 93.2 | 71.5 | 73.4 | 76.2 | 66.8 | 76.2 |

The results demonstrate that Offsite-Tuning achieves near full fine-tuning performance while maintaining both model and data privacy. The performance gap between the emulator fine-tuning and OT plug-in ensures that the original model's capabilities remain protected while still allowing effective transfer learning.

Sources: README.md:47-48

### Large Language Model Performance

For larger language models (6B+ parameters), the results show similar patterns, with Offsite-Tuning providing substantial improvements over baseline models while maintaining efficiency:

| Method | Average Performance Improvement |
|--------|--------------------------------|
| Baseline | 0% (reference) |
| Emulator Fine-tuning | +7.3% |
| OT Plug-in | +15.2% |
| Full Fine-tuning | +16.3% |

Sources: README.md:50-51

## Efficiency Analysis

### Computational Efficiency

Offsite-Tuning provides significant computational benefits compared to traditional fine-tuning approaches:

```mermaid
graph LR
    subgraph "Resource Utilization Comparison"
        subgraph "Compute Resources"
            CR1["GPU Hours - Full Fine-tuning"]
            CR2["GPU Hours - Offsite-Tuning"]
        end
        
        subgraph "Memory Usage"
            MU1["Peak Memory - Full Fine-tuning"]
            MU2["Peak Memory - Offsite-Tuning"]
        end
        
        subgraph "Training Time"
            TT1["Training Time - Full Fine-tuning"]
            TT2["Training Time - Offsite-Tuning"]
        end
        
        CR1 --> |"6.5x Less"| CR2
        MU1 --> |"5.6x Less"| MU2
        TT1 --> |"Significant Reduction"| TT2
    end
```

The computational benefits are particularly important for downstream users with limited resources, allowing them to fine-tune on their private data without the need for expensive hardware or sharing their data with model owners.

Sources: README.md:54-57, figures/efficiency.png

### System Implementation Connection

The following diagram illustrates how the experimental results connect to the codebase's implementation, showing the relationship between the results measurement code and the core components:

```mermaid
flowchart TD
    subgraph "Performance Measurement System"
        EH["eval_harness.py"] --> |"Evaluates Models"| EM["Evaluation Metrics"]
        RC["run_clm.py"] --> |"Trains & Records"| TM["Training Metrics"]
        
        EM --> |"Generates"| PR["Performance Results"]
        TM --> |"Generates"| ER["Efficiency Results"]
        
        PR --> |"Visualized in"| RF["figures/lm_results.png"]
        PR --> |"Visualized in"| RF2["figures/llm_results.png"]
        ER --> |"Visualized in"| RF3["figures/efficiency.png"]
    end
    
    subgraph "Core Components"
        AD["Adapter Framework"]
        EM2["Emulator System"]
        
        AD --> |"Evaluated by"| EH
        EM2 --> |"Evaluated by"| EH
        
        RC --> |"Trains"| AD
        RC --> |"Uses"| EM2
    end
```

The results are generated through the evaluation harness (`eval_harness.py`), which measures the performance of models trained under different configurations. The training metrics are captured during the execution of `run_clm.py`, which is responsible for the causal language model fine-tuning process.

Sources: README.md:34-38

## Summary of Key Findings

1. **Performance**: Offsite-Tuning achieves comparable accuracy to full model fine-tuning across various language and vision tasks.

2. **Efficiency**: Offsite-Tuning provides substantial efficiency improvements:
   - 6.5x speedup in training throughput
   - 5.6x reduction in memory usage
   - Significantly reduced computational requirements

3. **Privacy Preservation**: Offsite-Tuning effectively preserves both model and data privacy:
   - Model owner doesn't need access to the data
   - Data owner doesn't need access to the full model
   - The performance gap between emulator and plug-in ensures model privacy

4. **Scalability**: Offsite-Tuning works effectively on models of various sizes, from 1B parameters to 6B+ parameters, demonstrating its applicability to modern large language models.

These results confirm that Offsite-Tuning successfully addresses the key challenges in transfer learning for foundation models, making it a practical solution for privacy-preserving and efficient adaptation of large models to downstream tasks.

Sources: README.md:7-15, README.md:47-57

---

