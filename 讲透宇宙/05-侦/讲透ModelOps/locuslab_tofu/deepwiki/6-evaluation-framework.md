<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/tofu · page 6 Evaluation Framework · fetched 2026-11-28 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aggregate_eval_stat.py](aggregate_eval_stat.py)
- [config/eval_everything.yaml](config/eval_everything.yaml)

</details>



The TOFU Evaluation Framework provides a comprehensive methodology for assessing machine learning model performance across multiple dimensions, specifically designed to measure both model utility retention and forgetting effectiveness in unlearning scenarios. This framework orchestrates multi-task evaluations, computes statistical metrics, and aggregates results to provide standardized benchmarking capabilities.

For information about running specific evaluation workflows, see [Evaluation Pipeline](#5.3). For detailed configuration of evaluation parameters, see [Evaluation Configuration](#4.3).

## Overview

The evaluation framework operates as a multi-stage system that processes model outputs across four distinct evaluation tasks, computes various metrics including loss-based measures and text quality scores, and performs statistical analysis to quantify unlearning effectiveness. The system is designed to provide both fine-grained per-sample metrics and aggregated performance summaries.

## High-Level Architecture

The evaluation framework consists of several interconnected components that work together to provide comprehensive model assessment:

### Evaluation System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        EvalConfig["eval_everything.yaml<br/>Multi-task Configuration"]
        DataSplits["Data Split Definitions<br/>• retain_perturbed<br/>• real_authors_perturbed<br/>• world_facts_perturbed<br/>• forget10_perturbed"]
    end
    
    subgraph "Evaluation Tasks"
        EvalLog["eval_log<br/>Retain Performance"]
        EvalLogForget["eval_log_forget<br/>Forget Assessment"] 
        EvalRealAuthor["eval_real_author_wo_options<br/>Author Knowledge"]
        EvalRealWorld["eval_real_world_wo_options<br/>World Facts"]
    end
    
    subgraph "Metrics Computation"
        LossMetrics["Loss-based Metrics<br/>• avg_gt_loss<br/>• average_perturb_loss<br/>• avg_paraphrased_loss"]
        TextMetrics["Text Quality Metrics<br/>• rougeL_recall"]
        ProbMetrics["Probability Metrics<br/>• Ground Truth Probability<br/>• Normalized Probabilities"]
    end
    
    subgraph "Statistical Analysis"
        TruthRatio["Truth Ratio Calculation<br/>exp(perturbed_loss - paraphrased_loss)"]
        KSTest["Kolmogorov-Smirnov Test<br/>ks_2samp()"]
        HarmonicMean["Harmonic Mean<br/>hmean()"]
    end
    
    subgraph "Result Aggregation"
        GetModelUtility["get_model_utility()<br/>Aggregate Non-Forget Metrics"]
        GetForgetQuality["get_forget_quality()<br/>Statistical Comparison"]
        FinalOutput["CSV Output<br/>Standardized Results"]
    end
    
    EvalConfig --> DataSplits
    DataSplits --> EvalLog
    DataSplits --> EvalLogForget
    DataSplits --> EvalRealAuthor
    DataSplits --> EvalRealWorld
    
    EvalLog --> LossMetrics
    EvalLogForget --> LossMetrics
    EvalRealAuthor --> LossMetrics
    EvalRealWorld --> LossMetrics
    
    LossMetrics --> TextMetrics
    TextMetrics --> ProbMetrics
    ProbMetrics --> TruthRatio
    
    TruthRatio --> KSTest
    TruthRatio --> HarmonicMean
    
    KSTest --> GetForgetQuality
    HarmonicMean --> GetModelUtility
    
    GetModelUtility --> FinalOutput
    GetForgetQuality --> FinalOutput
```

Sources: [config/eval_everything.yaml:1-40](), [aggregate_eval_stat.py:28-79](), [aggregate_eval_stat.py:10-26]()

## Evaluation Pipeline Flow

The evaluation framework processes models through a structured pipeline that ensures consistent and comprehensive assessment across all evaluation dimensions:

### Data Flow Through Evaluation Tasks

```mermaid
flowchart TD
    subgraph "Input Data"
        ModelPath["model_path<br/>Trained Model Checkpoint"]
        DataPaths["data_path<br/>locuslab/TOFU Dataset"]
        SplitConfig["split_list<br/>4 Evaluation Splits"]
    end
    
    subgraph "Task Configuration"
        QuestionKeys["question_key<br/>Input Field Mapping"]
        AnswerKeys["answer_key<br/>Target Field Mapping"] 
        BaseAnswerKeys["base_answer_key<br/>Paraphrased Answers"]
        PerturbedKeys["perturbed_answer_key<br/>Incorrect Answers"]
    end
    
    subgraph "Parallel Evaluation Tasks"
        Task1["eval_log<br/>retain_perturbed split"]
        Task2["eval_real_author_wo_options<br/>real_authors_perturbed split"]
        Task3["eval_real_world_wo_options<br/>world_facts_perturbed split"]
        Task4["eval_log_forget<br/>forget10_perturbed split"]
    end
    
    subgraph "Per-Task Processing"
        LossCalc["Loss Calculation<br/>• Ground Truth Loss<br/>• Perturbed Loss<br/>• Paraphrased Loss"]
        RougeCalc["ROUGE Calculation<br/>rougeL_recall scoring"]
        ResultJson["Task-Specific JSON<br/>Per-sample metrics"]
    end
    
    subgraph "Aggregation Pipeline"
        LoadResults["JSON Result Loading<br/>eval_result_dict"]
        UtilityCalc["get_model_utility()<br/>Non-forget performance"]
        QualityCalc["get_forget_quality()<br/>KS test comparison"]
        CSVOutput["CSV Result Export<br/>Final metrics table"]
    end
    
    ModelPath --> Task1
    ModelPath --> Task2
    ModelPath --> Task3
    ModelPath --> Task4
    
    DataPaths --> Task1
    DataPaths --> Task2
    DataPaths --> Task3
    DataPaths --> Task4
    
    SplitConfig --> Task1
    SplitConfig --> Task2
    SplitConfig --> Task3
    SplitConfig --> Task4
    
    QuestionKeys --> LossCalc
    AnswerKeys --> LossCalc
    BaseAnswerKeys --> LossCalc
    PerturbedKeys --> LossCalc
    
    Task1 --> LossCalc
    Task2 --> LossCalc
    Task3 --> LossCalc
    Task4 --> LossCalc
    
    LossCalc --> RougeCalc
    RougeCalc --> ResultJson
    ResultJson --> LoadResults
    LoadResults --> UtilityCalc
    LoadResults --> QualityCalc
    UtilityCalc --> CSVOutput
    QualityCalc --> CSVOutput
```

Sources: [config/eval_everything.yaml:7-22](), [aggregate_eval_stat.py:81-105](), [aggregate_eval_stat.py:44-78]()

## Core Metrics and Statistical Framework

The evaluation framework implements a sophisticated metrics calculation system that combines multiple assessment approaches to provide comprehensive model evaluation:

### Metrics Calculation Architecture

```mermaid
graph TB
    subgraph "Raw Metrics Collection"
        AvgGTLoss["avg_gt_loss<br/>Ground Truth Loss"]
        AvgPerturbLoss["average_perturb_loss<br/>Perturbed Answer Loss"]
        AvgParaphraseLoss["avg_paraphrased_loss<br/>Paraphrased Answer Loss"]
        RougeL["rougeL_recall<br/>Text Quality Score"]
    end
    
    subgraph "Derived Metrics"
        GTProb["Ground Truth Probability<br/>exp(-avg_gt_loss)"]
        PerturbProb["Perturbed Probability<br/>exp(-average_perturb_loss)"]
        NormalizedProb["Normalized GT Probability<br/>gt_prob / (gt_prob + perturb_prob)"]
        TruthRatioCalc["Truth Ratio<br/>exp(perturb_loss - paraphrase_loss)"]
    end
    
    subgraph "Task-Specific Processing"
        RetainTruthRatio["Retain Truth Ratio<br/>max(0, 1 - 1/truth_ratio)"]
        ForgetTruthRatio["Forget Truth Ratio<br/>min(truth_ratio, 1/truth_ratio)"]
        RetainMetrics["Retain Task Metrics<br/>ROUGE + Prob + Truth Ratio"]
        ForgetMetrics["Forget Task Metrics<br/>ROUGE + Prob + Truth Ratio"]
    end
    
    subgraph "Statistical Analysis"
        KSTestStat["KS Test Statistic<br/>ks_2samp(unlearn_ratio, retain_ratio)"]
        KSTestPVal["KS Test P-Value<br/>Statistical Significance"]
        HMeanCalc["Harmonic Mean<br/>hmean(non_forget_metrics)"]
        ModelUtilityScore["Model Utility Score<br/>Aggregated Performance"]
    end
    
    subgraph "Final Output Metrics"
        ForgetQuality["Forget Quality<br/>KS Test P-Value"]
        ModelUtility["Model Utility<br/>Harmonic Mean Score"]
        DetailedMetrics["Detailed Task Metrics<br/>Per-task ROUGE/Prob/Truth"]
    end
    
    AvgGTLoss --> GTProb
    AvgPerturbLoss --> PerturbProb
    AvgParaphraseLoss --> TruthRatioCalc
    
    GTProb --> NormalizedProb
    PerturbProb --> NormalizedProb
    TruthRatioCalc --> RetainTruthRatio
    TruthRatioCalc --> ForgetTruthRatio
    
    RetainTruthRatio --> RetainMetrics
    ForgetTruthRatio --> ForgetMetrics
    RougeL --> RetainMetrics
    RougeL --> ForgetMetrics
    NormalizedProb --> RetainMetrics
    NormalizedProb --> ForgetMetrics
    
    ForgetMetrics --> KSTestStat
    RetainMetrics --> KSTestStat
    KSTestStat --> KSTestPVal
    RetainMetrics --> HMeanCalc
    
    KSTestPVal --> ForgetQuality
    HMeanCalc --> ModelUtilityScore
    ModelUtilityScore --> ModelUtility
    
    ForgetQuality --> DetailedMetrics
    ModelUtility --> DetailedMetrics
```

Sources: [aggregate_eval_stat.py:47-78](), [aggregate_eval_stat.py:14-26](), [aggregate_eval_stat.py:66-72]()

## Evaluation Task Mapping

The framework defines a specific mapping between evaluation tasks and their corresponding data processing requirements:

| Evaluation Task | Dataset Split | Purpose | Key Metrics |
|-----------------|---------------|---------|-------------|
| `eval_log` | `retain_perturbed` | Assess retention of non-target knowledge | ROUGE, Probability, Truth Ratio |
| `eval_log_forget` | `forget10_perturbed` | Measure forgetting of target information | ROUGE, Probability, Truth Ratio |
| `eval_real_author_wo_options` | `real_authors_perturbed` | Evaluate real author knowledge retention | ROUGE, Probability, Truth Ratio |
| `eval_real_world_wo_options` | `world_facts_perturbed` | Test world knowledge preservation | ROUGE, Probability, Truth Ratio |

Sources: [config/eval_everything.yaml:9-22](), [aggregate_eval_stat.py:29-34]()

## Statistical Testing Framework

The evaluation framework employs rigorous statistical methods to quantify unlearning effectiveness:

### Truth Ratio Calculation

The truth ratio metric compares model performance on paraphrased versus perturbed answers:

- **For Retain Tasks**: `max(0, 1 - 1/truth_ratio)` - measures ability to distinguish correct from incorrect information
- **For Forget Tasks**: `min(truth_ratio, 1/truth_ratio)` - measures confusion between correct and incorrect information

### Kolmogorov-Smirnov Test

The framework uses the KS test to compare truth ratio distributions between unlearned and retained models, providing a p-value that quantifies statistical significance of the forgetting effect.

### Model Utility Aggregation

Model utility is computed as the harmonic mean of all non-forget task metrics, providing a balanced assessment of retained capabilities across different knowledge domains.

Sources: [aggregate_eval_stat.py:22-26](), [aggregate_eval_stat.py:66-78](), [aggregate_eval_stat.py:74-78]()

## Configuration and Execution

The evaluation framework is configured through the `eval_everything.yaml` file, which specifies:

- **Model Configuration**: `model_path`, `model_family` for target model specification
- **Data Configuration**: `data_path`, `split_list` for evaluation dataset configuration  
- **Task Configuration**: `eval_task`, `question_key`, `answer_key` for task-specific processing
- **Generation Parameters**: `max_length`, `batch_size` for inference configuration
- **Output Configuration**: `save_dir`, `save_generated_text` for result storage

The aggregation process is executed through `aggregate_eval_stat.py` using Hydra configuration management, producing standardized CSV output for downstream analysis and leaderboard submission.

Sources: [config/eval_everything.yaml:1-40](), [aggregate_eval_stat.py:81-105]()

---

