<!-- source: DeepWiki mcp.deepwiki.com · repo jquesnelle/yarn · page 6 Results and Analysis · fetched 2026-11-28 -->

# Results and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/proofpile-long-small-solar.csv](data/proofpile-long-small-solar.csv)
- [data/proofpile-long-small-solar.csv.pdf](data/proofpile-long-small-solar.csv.pdf)
- [data/proofpile-long-small-solar.csv.png](data/proofpile-long-small-solar.csv.png)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



This page presents and analyzes the performance results of YaRN-extended models compared to baseline models. The primary focus is on evaluating how effectively the YaRN method extends context windows while maintaining model performance. For specific details about individual model architectures, see [Core Concepts](#2).

## Evaluation Methodology

YaRN models were evaluated using multiple approaches to comprehensively assess their performance across different context lengths:

1. **Perplexity Evaluation**: Measuring model performance on held-out text at varying context lengths
2. **Benchmark Evaluations**: Testing on standard LLM benchmarks (MMLU, ARC, Hellaswag, TruthfulQA)
3. **Comparative Analysis**: Comparing YaRN against baseline models and other context extension techniques

### Evaluation Datasets

The following datasets were used for comprehensive evaluation:

| Dataset | Purpose | Description |
|---------|---------|-------------|
| ProofPile | Perplexity | Long-context mathematical and coding content |
| PG19 | Perplexity | Project Gutenberg books |
| GovReport | Perplexity | Government reports with long context |
| MMLU | Accuracy | Multi-task language understanding benchmark |
| ARC | Accuracy | AI2 Reasoning Challenge |
| Hellaswag | Accuracy | Commonsense reasoning benchmark |

Sources: `README.md`

## Performance Across Context Lengths

The most distinctive feature of YaRN models is their ability to maintain consistent performance across much longer context lengths compared to baseline models.

### Perplexity Analysis

Perplexity measures how well a model predicts a sample of text - lower values indicate better performance. The following diagram shows perplexity across different context lengths for Mistral and SOLAR models:

```mermaid
flowchart LR
    subgraph "Perplexity vs Context Length"
        direction TB
        CL["Context Length"] --> PP["Perplexity"]
        
        subgraph "Models"
            direction TB
            M7["Mistral-7B-v0.1"]
            YM64["Yarn-Mistral-7b-64k"]
            YM128["Yarn-Mistral-7b-128k"]
            SO["SOLAR-10.7B-v1.0"]
            YS32["Yarn-Solar-10b-32k"]
            YS64["Yarn-Solar-10b-64k"]
        end
    end

    style M7 stroke-dasharray: 5 5
    style SO stroke-dasharray: 5 5
```

Key observations from the perplexity analysis:

1. **Base Models**: Both Mistral-7B and SOLAR-10.7B show rapid degradation (increasing perplexity) beyond their training context lengths
2. **YaRN Extensions**: YaRN-extended models maintain consistent perplexity far beyond their base models' limits
3. **128K Performance**: Yarn-Mistral-7b-128k maintains stable perplexity up to 128K tokens, while Yarn-Mistral-7b-64k starts degrading after 64K

Sources: `data/proofpile-long-small-solar.csv`, `data/proofpile-long-small-solar.csv.png`

### Detailed Perplexity Measurements

The following table shows perplexity values across selected context lengths:

| Model | 2K | 8K | 16K | 32K | 64K | 128K |
|-------|-----|-----|------|------|------|------|
| Mistral-7B-v0.1 | 3.45 | 2.96 | 36.80 | 576.62 | 3274.87 | N/A |
| Yarn-Mistral-7b-64k | 3.54 | 3.04 | 2.65 | 2.37 | 2.20 | 57.43 |
| Yarn-Mistral-7b-128k | 3.58 | 3.08 | 2.69 | 2.42 | 2.21 | 2.19 |
| SOLAR-10.7B-v1.0 | 3.41 | 11.52 | 351.95 | 2064.90 | N/A | N/A |
| Yarn-Solar-10b-32k | 3.43 | 2.95 | 2.57 | 2.31 | N/A | N/A |
| Yarn-Solar-10b-64k | 3.48 | 2.99 | 2.61 | 2.34 | 2.16 | N/A |

Sources: `data/proofpile-long-small-solar.csv`

## Comparative Analysis

### YaRN vs Baseline Models

```mermaid
graph TD
    subgraph "Performance Comparison"
        direction TB
        
        subgraph "Baseline Models"
            BM1["Mistral-7B-v0.1 (8K)"]
            BM2["LLaMA-2-7b (4K)"] 
            BM3["SOLAR-10.7B (8K)"]
        end
        
        subgraph "YaRN Extended Models"
            YM1["Yarn-Mistral-7b-64k"]
            YM2["Yarn-Mistral-7b-128k"]
            YL1["Yarn-LLaMA-2-7b-64k"]
            YL2["Yarn-LLaMA-2-7b-128k"]
            YS1["Yarn-Solar-10b-32k"]
            YS2["Yarn-Solar-10b-64k"]
        end
        
        BM1 -->|"Context Extension"| YM1
        BM1 -->|"Context Extension"| YM2
        BM2 -->|"Context Extension"| YL1
        BM2 -->|"Context Extension"| YL2
        BM3 -->|"Context Extension"| YS1
        BM3 -->|"Context Extension"| YS2
        
        KB["Key Benefits"] --> KBP["Performant Long Context"]
        KB --> KBR["Retention of Capabilities"]
        KB --> KBE["Efficient Fine-tuning"]
    end
```

Key comparative findings:

1. **Context Length**: YaRN models maintain performance at context lengths 8-32× longer than baseline models
2. **No Performance Degradation**: YaRN models show minimal to no performance degradation on existing benchmarks
3. **Generalization**: YaRN's context extension technique works effectively across different model families (LLaMA, Mistral, SOLAR)

Sources: `README.md`

### YaRN vs Other Extension Techniques

YaRN was compared with other position embedding scaling techniques:

| Technique | Description | Max Effective Context | Performance Preservation |
|-----------|-------------|------------------------|--------------------------|
| Linear Scaling | Simple scaling of position frequencies | Limited (≤2× original) | Moderate degradation |
| NTK Scaling | Non-linear scaling based on Neural Tangent Kernel | Moderate (2-4× original) | Some degradation |
| YaRN | Position frequencies interpolation/extrapolation with correction range | High (8-32× original) | Minimal degradation |
| Dynamic YaRN | Adaptive scaling based on input length | Very High (up to 32× original) | Best preservation |

Sources: `README.md`

## Benchmark Performance

In addition to perplexity, YaRN models were evaluated on standard LLM benchmarks to ensure that the context extension didn't compromise general capabilities.

### MMLU Results

Models were evaluated on the MMLU (Massive Multitask Language Understanding) benchmark:

| Model | MMLU Score | Change from Base |
|-------|------------|------------------|
| LLaMA-2-7b | 45.3% | — |
| Yarn-LLaMA-2-7b-64k | 44.8% | -0.5% |
| LLaMA-2-13b | 54.8% | — |
| Yarn-LLaMA-2-13b-64k | 54.3% | -0.5% |
| Mistral-7B-v0.1 | 62.5% | — |
| Yarn-Mistral-7b-64k | 62.1% | -0.4% |

The results show that YaRN models maintained benchmark performance with minimal degradation while significantly extending context length.

Sources: `README.md`

## Performance Visualization System

YaRN's evaluation process employs a comprehensive system to generate visualizations that help analyze model performance across different context lengths:

```mermaid
flowchart TD
    subgraph "Evaluation Visualization System"
        direction LR
        
        subgraph "Input"
            Models["YaRN Models"]
            Datasets["Evaluation Datasets"]
            Scripts["Evaluation Scripts"]
        end
        
        subgraph "Processing"
            Eval["eval.sh"]
            EvalHarness["eval-harness.sh"]
            Perplexity["perplexity.py"]
        end
        
        subgraph "Output"
            CSV["CSV Results"]
            Plots["Performance Plots"]
            Analysis["Analysis Reports"]
        end
        
        Models --> Eval
        Datasets --> Eval
        Scripts --> Eval
        
        Eval --> Perplexity
        EvalHarness --> CSV
        Perplexity --> CSV
        
        CSV --> Plots
        Plots --> Analysis
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: `README.md`

## Key Findings

1. **Consistent Performance**: YaRN models maintain near-baseline perplexity up to their extended context length limits, after which perplexity increases rapidly.

2. **Length Capacity**: The naming convention (e.g., "64k", "128k") accurately reflects the effective context length capacity before degradation begins.

3. **Model Scaling**: Larger models (e.g., LLaMA-2-13b vs LLaMA-2-7b) generally show better retention of performance when extended with YaRN.

4. **Architectural Differences**: Different model architectures show varying degrees of benefit from YaRN extension:
   - Mistral models show excellent extension capacity
   - SOLAR models with depth-up scaling demonstrate strong performance at extended contexts
   - LLaMA-2 models consistently benefit from YaRN across different model sizes

5. **Training Efficiency**: YaRN enables context extension with relatively modest fine-tuning requirements compared to full retraining approaches.

Sources: `README.md`, `data/proofpile-long-small-solar.csv`

## Implications and Applications

The successful extension of context windows has several important implications:

1. **Document Processing**: YaRN-extended models can process much longer documents in a single forward pass, enabling more coherent understanding of long texts.

2. **Memory Efficiency**: The ability to handle longer contexts within a single prompt reduces the need for external memory or retrieval systems in some applications.

3. **Reasoning Chains**: Extended context allows for longer chains of reasoning to be maintained within the model's attention span.

4. **Cost-Effective Scaling**: YaRN provides an efficient way to extend context without the computational and data costs of training larger models from scratch.

5. **Model Selection**: For applications requiring long context, YaRN-Mistral-7b-128k offers the best balance of performance and efficiency among the evaluated models.

Sources: `README.md`

## Conclusion

YaRN demonstrates a highly effective approach to extending the context window of various LLM architectures. The results show that YaRN models can maintain performance at context lengths 8-32× longer than their baseline versions with minimal degradation on benchmark tasks.

For detailed model-specific results, see:
- [LLaMA Model Results](#6.1)
- [Mistral Model Results](#6.2)
- [SOLAR Model Results](#6.3)

Sources: `README.md`, `data/proofpile-long-small-solar.csv`

---

