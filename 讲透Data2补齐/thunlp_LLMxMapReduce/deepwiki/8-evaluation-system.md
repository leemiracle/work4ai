<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 8 Evaluation System · fetched 2026-11-22 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [README.md](README.md)

</details>



This page documents the evaluation methodology, metrics, and experimental results used to assess the performance of the LLMxMapReduce system. This page focuses specifically on the evaluation framework for LLMxMapReduce V2. For information about the general architecture, refer to [Architecture](#2).

## Overview of the Evaluation Framework

The LLMxMapReduce evaluation system uses the SurveyEval dataset to measure the quality of generated long-form articles across multiple dimensions, comparing performance against baseline methods.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        DataPrepare["Dataset Preparation"] --> RunEval["Run Evaluation Script"]
        RunEval --> MetricsCalc["Metrics Calculation"]
        MetricsCalc --> ResultAnalysis["Results Analysis"]
    end
    
    subgraph "Data Sources"
        SurveyEval["SurveyEval Dataset"] --> DataPrepare
        GeneratedOut["Generated Output (.jsonl)"] --> RunEval
    end
    
    subgraph "Evaluation Metrics"
        Struct["Structure Score"] --> MetricsCalc
        Faith["Faithfulness Score"] --> MetricsCalc
        Relev["Relevance Score"] --> MetricsCalc
        Lang["Language Score"] --> MetricsCalc
        Crit["Critical Score"] --> MetricsCalc
        Num["Number Score"] --> MetricsCalc
        Dens["Density Score"] --> MetricsCalc
        Prec["Precision Score"] --> MetricsCalc
        Recall["Recall Score"] --> MetricsCalc
    end
    
    ResultAnalysis --> FinalResults["Evaluation Results Table"]
```

Sources: [README.md:100-113]()

## Dataset: SurveyEval

The evaluation system utilizes the SurveyEval dataset, which was specifically designed to evaluate long-to-long text generation systems.

### Dataset Structure

The SurveyEval dataset contains entries with the following structure:

```json
{
  "title": "Survey article title",
  "papers": [
    {
      "title": "Reference material title",
      "abstract": "Abstract of the reference material",
      "txt": "Full text content of the reference material"
    }
  ]
}
```

This dataset structure mirrors the input format required by the LLMxMapReduce system, allowing for direct evaluation of system outputs against reference materials.

Sources: [README.md:84-96]()

## Evaluation Process

The evaluation process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant EvalScript as "eval_all.sh"
    participant LLMEvaluator as "LLM-based Metric Calculator"
    participant OutputAnalyzer as "Output Result Analyzer"
    
    User->>EvalScript: Run with output_data_file_path.jsonl
    Note over EvalScript: Processes output from LLMxMapReduce
    EvalScript->>LLMEvaluator: Submit generated content for evaluation
    Note over LLMEvaluator: Uses LLM API to assess quality dimensions
    LLMEvaluator->>OutputAnalyzer: Send assessment results
    OutputAnalyzer->>OutputAnalyzer: Calculate final metrics
    OutputAnalyzer->>User: Return comprehensive evaluation results
```

To run the evaluation:

1. Download the test split of the SurveyEval dataset from Hugging Face
2. Store the dataset in a `.jsonl` file format
3. Execute the evaluation script:
   ```bash
   cd LLMxMapReduce_V2
   bash scripts/eval_all.sh output_data_file_path.jsonl
   ```

Note: The evaluation process is computationally intensive and consumes a significant number of API tokens, as it leverages LLM capabilities to assess qualitative aspects of the generated content.

Sources: [README.md:104-113]()

## Evaluation Metrics

The LLMxMapReduce evaluation framework uses nine distinct metrics to comprehensively assess generated content:

| Metric | Description | What It Measures |
|--------|-------------|------------------|
| Structure (Struct.) | Document organization quality | How well the content is structured and organized |
| Faithfulness (Fait.) | Factual accuracy | Alignment with source materials without hallucinations |
| Relevance (Rele.) | Topic alignment | How well the content stays on topic |
| Language (Lang.) | Writing quality | Grammar, clarity, and stylistic consistency |
| Critical (Crit.) | Analysis depth | Level of critical analysis and insight |
| Number (Num.) | Information quantity | Amount of information presented |
| Density (Dens.) | Information concentration | Information-to-token ratio |
| Precision (Prec.) | Information accuracy | Percentage of included information that is correct |
| Recall | Information coverage | Percentage of key source information that is included |

These metrics collectively provide a multidimensional assessment of the generated content's quality, balancing both qualitative and quantitative aspects.

Sources: [README.md:118-123]()

## Experimental Results

Recent experiments demonstrate the performance improvements achieved by LLMxMapReduce-V2 compared to baseline approaches:

| **Methods** | **Struct.** | **Fait.** | **Rele.** | **Lang.** | **Crit.** | **Num.** | **Dens.** | **Prec.** | **Recall** |
|-------------|-------------|-----------|-----------|-----------|-----------|----------|-----------|-----------|------------|
| Vanilla | 94.44 | 96.43 | **100.00** | **96.50** | 37.11 | 78.75 | **74.64** | 25.48 | 26.46 |
| + Skeleton | **98.95** | **97.03** | **100.00** | 95.95 | **41.01** | **135.15** | 72.96 | **62.60** | **65.11** |
| AutoSurvey | 86.00 | 93.10 | **100.00** | 92.90 | 68.39 | 423.35 | 31.97 | 50.12 | 51.73 |
| LLMxMapReduce_V2 | **95.00** | **97.22** | **100.00** | **94.34** | **71.99** | **474.90** | **52.23** | **95.50** | **95.80** |

Key findings from these results:

1. LLMxMapReduce-V2 achieves the highest scores in critical analysis (71.99%), information quantity (474.90), precision (95.50%), and recall (95.80%)
2. The system maintains strong performance in structural quality (95.00%) and faithfulness (97.22%)
3. The dramatic improvements in precision and recall demonstrate LLMxMapReduce-V2's effectiveness at accurately processing and representing information from extremely long inputs
4. While the vanilla approach has higher density, LLMxMapReduce-V2 presents substantially more information overall

Sources: [README.md:115-123]()

## Integration with the Pipeline

The evaluation system connects with the main LLMxMapReduce pipeline as follows:

```mermaid
flowchart LR
    subgraph "LLMxMapReduce Pipeline"
        InputProc["Input Processing"] --> PipelineExec["Pipeline Execution"]
        PipelineExec --> OutputGen["Output Generation (.jsonl)"]
    end
    
    subgraph "Evaluation System"
        SurveyEvalData["SurveyEval Dataset"] --> EvalScript["eval_all.sh"]
        OutputGen --> EvalScript
        EvalScript --> MetricsCalc["Metrics Calculation"]
        MetricsCalc --> ResultsDisplay["Results Table"]
    end
    
    ResultsDisplay --> PerfInsights["Performance Insights"]
    PerfInsights -.-> PipelineConfig["Pipeline Configuration Refinement"]
    PipelineConfig -.-> PipelineExec
```

The evaluation results provide valuable insights that can inform refinements to the LLMxMapReduce system configuration and prompt engineering, establishing a feedback loop for continuous improvement.

Sources: [README.md:100-123]()

## Conclusion

The evaluation framework for LLMxMapReduce provides a comprehensive assessment methodology that measures multiple dimensions of content quality. The experimental results demonstrate that LLMxMapReduce-V2 substantially outperforms baseline approaches, particularly in precision and recall metrics that are critical for long-to-long generation tasks.

The evaluation system serves as both a benchmark for comparing different approaches and a tool for guiding further refinements to the LLMxMapReduce framework.

Sources: [README.md:100-123]()

---

