<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-techreport · page 6 Technical Resources · fetched 2026-11-22 -->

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