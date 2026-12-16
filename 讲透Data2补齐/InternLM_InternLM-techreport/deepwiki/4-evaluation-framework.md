<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-techreport · page 4 Evaluation Framework · fetched 2026-11-22 -->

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

