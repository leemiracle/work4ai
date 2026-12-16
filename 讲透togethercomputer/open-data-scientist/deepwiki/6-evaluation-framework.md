<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open-data-scientist · page 6 Evaluation Framework · fetched 2026-12-02 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/results/dabstep_submission.jsonl](eval/results/dabstep_submission.jsonl)
- [eval/results/kaggle_jigsaw_submission.csv](eval/results/kaggle_jigsaw_submission.csv)
- [eval/results/kaggle_spooky_submission.csv](eval/results/kaggle_spooky_submission.csv)

</details>



This document covers the comprehensive evaluation system used to assess the ReAct Data Science Agent's performance across different domains and task types. The evaluation framework consists of two specialized evaluation tracks: DABstep for financial data analysis and Kaggle for machine learning competitions.

For information about the core agent architecture that powers these evaluations, see [Core Architecture](#3). For details about the execution environments used during evaluation, see [Execution Environments](#3.2).

## Overview

The evaluation framework provides two distinct testing environments designed to validate different aspects of the agent's capabilities. Each evaluation track uses specialized prompting strategies and domain-specific datasets to ensure comprehensive assessment of the agent's reasoning and code execution abilities.

```mermaid
graph TB
    subgraph "Evaluation Framework"
        EvalController["eval/"]
        DABstepEval["dabstep.py"]
        KaggleEval["kaggle.py"]
        ResultsDir["results/"]
    end
    
    subgraph "DABstep Track"
        DABstepData["/app/downloaded_data/"]
        PaymentsCSV["payments.csv"]
        ManualMD["manual.md"]
        DABstepSubmission["dabstep_submission.jsonl"]
    end
    
    subgraph "Kaggle Track"
        KaggleData["/app/kaggle_data/"]
        JigsawData["jigsaw/"]
        SpookyData["spooky/"]
        KaggleSubmissions["*.csv submissions"]
    end
    
    subgraph "Agent Integration"
        ReActAgent["ReActDataScienceAgent"]
        ExecutorFactory["executors.py"]
        InternalExecutor["Internal Docker"]
    end
    
    EvalController --> DABstepEval
    EvalController --> KaggleEval
    
    DABstepEval --> DABstepData
    DABstepEval --> ReActAgent
    DABstepData --> PaymentsCSV
    DABstepData --> ManualMD
    DABstepEval --> DABstepSubmission
    
    KaggleEval --> KaggleData
    KaggleEval --> ReActAgent
    KaggleData --> JigsawData
    KaggleData --> SpookyData
    KaggleEval --> KaggleSubmissions
    
    ReActAgent --> ExecutorFactory
    ExecutorFactory --> InternalExecutor
    
    DABstepSubmission --> ResultsDir
    KaggleSubmissions --> ResultsDir
```

**Sources:** [eval/README.md:1-114](), [eval/results/dabstep_submission.jsonl:1-10](), [eval/results/kaggle_spooky_submission.csv:1-10]()

## DABstep Evaluation

DABstep provides domain-specific evaluation focusing on financial data analysis with complex multi-step reasoning requirements. The evaluation emphasizes precise numerical and categorical answer generation within a specialized financial domain context.

### Architecture and Data Flow

```mermaid
graph LR
    subgraph "DABstep Execution Flow"
        PythonScript["dabstep.py"]
        TestCases["DABstep Test Cases"]
        DomainPrompts["Domain-Specific Prompts"]
        
        subgraph "Data Sources"
            PaymentsData["/app/downloaded_data/data/context/payments.csv"]
            DomainManual["/app/downloaded_data/manual.md"]
            FeesJSON["fees.json"]
        end
        
        subgraph "Agent Processing"
            AgentInstance["ReActDataScienceAgent"]
            PromptTemplate["Financial Domain Instructions"]
            CodeExecution["Docker Execution Environment"]
        end
        
        subgraph "Output Generation"
            TaskResults["Individual Task Results"]
            SubmissionFile["dabstep_submission.jsonl"]
            ResultFormat["{task_id, agent_answer, reasoning_trace}"]
        end
    end
    
    PythonScript --> TestCases
    TestCases --> DomainPrompts
    DomainPrompts --> AgentInstance
    
    PaymentsData --> AgentInstance
    DomainManual --> AgentInstance
    FeesJSON --> AgentInstance
    
    AgentInstance --> PromptTemplate
    PromptTemplate --> CodeExecution
    CodeExecution --> TaskResults
    TaskResults --> SubmissionFile
    SubmissionFile --> ResultFormat
```

**Sources:** [eval/README.md:6-40](), [eval/results/dabstep_submission.jsonl:1-50]()

### Implementation Details

The DABstep evaluation uses automatic data provisioning through Docker build processes, eliminating manual setup requirements. The evaluation script [eval/dabstep.py]() implements specialized prompting that emphasizes domain manual consultation and precise financial terminology understanding.

Key features include:
- **Automatic data setup**: Data files are pre-downloaded during `interpreter/Dockerfile` build
- **Domain expertise**: Specialized prompts reference financial transaction analysis concepts
- **Precise file paths**: Uses absolute paths like `/app/downloaded_data/data/context/payments.csv`
- **Ground truth validation**: Compares agent answers against expected responses

The submission format uses JSONL with fields: `task_id`, `agent_answer`, and `reasoning_trace`, as demonstrated in [eval/results/dabstep_submission.jsonl:1-10]().

**Sources:** [eval/README.md:18-40](), [eval/results/dabstep_submission.jsonl:1-50]()

## Kaggle Competition Evaluation

The Kaggle evaluation framework tests end-to-end machine learning capabilities across multiple competition types. This evaluation emphasizes the agent's ability to perform complete ML pipelines from data exploration to submission generation.

### Competition Support Matrix

| Competition | Task Type | Submission Format | Data Directory |
|-------------|-----------|-------------------|----------------|
| `jigsaw` | Multi-label Classification | `id,toxic,severe_toxic,obscene,threat,insult,identity_hate` | `/app/jigsaw/` |
| `spooky` | Multi-class Classification | `id,EAP,HPL,MWS` | `/app/spooky/` |

**Sources:** [eval/README.md:84-87](), [eval/results/kaggle_jigsaw_submission.csv:1-5](), [eval/results/kaggle_spooky_submission.csv:1-5]()

### Evaluation Workflow

```mermaid
graph TD
    subgraph "Kaggle Evaluation Process"
        KaggleScript["kaggle.py"]
        CompetitionConfig["COMPETITIONS mapping"]
        APICredentials["~/.kaggle/kaggle.json"]
        
        subgraph "Data Acquisition"
            DownloadScripts["download_*_data.sh"]
            CompetitionData["/app/kaggle_data/{competition}/"]
            TrainData["train.csv"]
            TestData["test.csv"]
        end
        
        subgraph "Agent Execution"
            MLPrompts["General ML Competition Prompts"]
            DataExploration["Exploratory Data Analysis"]
            ModelTraining["Model Development"]
            PredictionGeneration["Test Set Predictions"]
        end
        
        subgraph "Submission Generation"
            SubmissionCSV["submission.csv"]
            CompetitionFormat["Competition-specific columns"]
            ResultsStorage["eval/results/"]
        end
    end
    
    KaggleScript --> CompetitionConfig
    CompetitionConfig --> APICredentials
    APICredentials --> DownloadScripts
    DownloadScripts --> CompetitionData
    CompetitionData --> TrainData
    CompetitionData --> TestData
    
    TrainData --> MLPrompts
    TestData --> MLPrompts
    MLPrompts --> DataExploration
    DataExploration --> ModelTraining
    ModelTraining --> PredictionGeneration
    PredictionGeneration --> SubmissionCSV
    SubmissionCSV --> CompetitionFormat
    CompetitionFormat --> ResultsStorage
```

**Sources:** [eval/README.md:55-94](), [eval/README.md:84-87]()

### Implementation Architecture

The Kaggle evaluation requires manual setup including API credentials and data download scripts. The [eval/kaggle.py]() script implements flexible prompting strategies that adapt to different competition types while maintaining consistent submission formatting requirements.

Key implementation components:
- **Manual data acquisition**: Users execute competition-specific download scripts
- **Dynamic path handling**: Uses competition-specific directories like `/app/jigsaw` and `/app/spooky`
- **Flexible prompting**: General ML instructions that work across different problem types
- **Submission validation**: Ensures proper CSV formatting with competition-required columns

The evaluation supports extensibility through the `COMPETITIONS` mapping, allowing addition of new competitions by extending the configuration structure.

**Sources:** [eval/README.md:55-83](), [eval/README.md:84-94]()

## Results and Submission Formats

The evaluation framework generates structured output files for analysis and validation. Each evaluation track produces distinct submission formats optimized for their respective validation processes.

### DABstep Results Structure

DABstep submissions use JSONL format in [eval/results/dabstep_submission.jsonl]() with structure:
```json
{"task_id": "1480", "agent_answer": "156, 159, 298, 424, 522, 528, 703, 742", "reasoning_trace": "Not available"}
```

### Kaggle Results Structure

Kaggle submissions generate competition-specific CSV files:
- **Jigsaw**: [eval/results/kaggle_jigsaw_submission.csv]() with columns for multi-label toxicity classification
- **Spooky**: [eval/results/kaggle_spooky_submission.csv]() with probability distributions across author classes

The results demonstrate the agent's capability to handle both precise factual answers (DABstep) and probabilistic predictions (Kaggle) across different domains.

**Sources:** [eval/results/dabstep_submission.jsonl:1-50](), [eval/results/kaggle_jigsaw_submission.csv:1-10](), [eval/results/kaggle_spooky_submission.csv:1-10]()

## Framework Comparison

| Aspect | DABstep | Kaggle |
|--------|---------|---------|
| **Setup Process** | Automatic via Docker build | Manual API + download scripts |
| **Domain Focus** | Financial data analysis | General ML competitions |
| **Task Type** | Factoid Q&A with precise answers | End-to-end ML model building |
| **File Paths** | Fixed absolute paths (`/app/downloaded_data/`) | Dynamic competition-specific (`/app/{competition}/`) |
| **Submission Format** | JSONL with `task_id`, `agent_answer` | CSV with competition-specific columns |
| **Validation Method** | Ground truth comparison | Competition leaderboard submission |

This dual-track evaluation approach validates the ReAct Data Science Agent's versatility across structured analytical tasks and open-ended machine learning challenges, demonstrating the framework's adaptability to different prompting strategies and domain requirements.

**Sources:** [eval/README.md:95-106](), [eval/README.md:107-114]()

---

