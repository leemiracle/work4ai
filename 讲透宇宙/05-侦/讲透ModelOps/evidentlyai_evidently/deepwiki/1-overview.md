<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/evidently/_version.py](src/evidently/_version.py)

</details>



This document provides a comprehensive introduction to Evidently, an open-source Python framework for evaluating, testing, and monitoring machine learning (ML) and large language model (LLM) systems. This overview covers the framework's core purpose, architectural design, and primary usage patterns. 

For detailed installation instructions, see [Installation and Setup](#2). For in-depth coverage of specific evaluation capabilities, see [Core Capabilities](#1.1) and [LLM Evaluation](#4). For a deep dive into the system structure, see [Architectural Overview](#1.2).

## Purpose and Scope

Evidently is designed to address the complete evaluation lifecycle for ML and LLM systems, from experimental validation to production monitoring. The framework provides a unified interface for assessing data quality, model performance, and system behavior across tabular and text data domains [README.md:1-36]().

The framework supports three primary evaluation modes:
- **Offline evaluation**: One-time analysis and reporting for experiments and debugging [README.md:40-45]().
- **Continuous testing**: Automated validation with pass/fail conditions for CI/CD pipelines [README.md:47-51]().
- **Live monitoring**: Real-time tracking of system performance and data drift via a web-based UI [README.md:56-68]().

Evidently processes various data types including structured datasets, model predictions, and LLM outputs, producing results in multiple formats including interactive reports, JSON exports, and monitoring dashboards [README.md:177-182]().

Sources: [README.md:1-68](), [README.md:177-182]()

## Core System Architecture

The following diagram illustrates Evidently's modular architecture and how its major components, such as `Report` and `TestSuite`, interact with data structures like `Dataset` and `DataDefinition`.

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Data Input Layer"
        PandasDF["pandas.DataFrame"]
        MLPredictions["Model Predictions"] 
        LLMOutputs["LLM Outputs"]
    end
    
    subgraph "Data Processing Core"
        Dataset["evidently.Dataset"]
        DataDefinition["evidently.DataDefinition"]
        ColumnMapping["evidently.ColumnMapping"] 
        Descriptors["evidently.descriptors.*"]
    end
    
    subgraph "Evaluation Engine"
        Report["evidently.report.Report"]
        TestSuite["evidently.test_suite.TestSuite"]
        Metrics["evidently.metrics.*"]
        Presets["evidently.presets.*"]
    end
    
    subgraph "Execution Layer"
        PythonEngine["evidently.base_metric.PythonEngine"]
        MetricRegistry["Metric Registry"]
    end
    
    subgraph "Output Generation" 
        Snapshot["evidently.suite.base_suite.Snapshot"]
        HTMLReport["HTML Report"]
        JSONExport["JSON Export"]
    end
    
    subgraph "User Interfaces"
        PythonAPI["Python API"]
        CLI["evidently ui"]
        MonitoringUI["evidently-ui-lib (React)"]
    end
    
    subgraph "Storage Backends"
        Workspace["evidently.ui.workspace.Workspace"]
        CloudWorkspace["evidently.ui.workspace.CloudWorkspace"] 
    end
    
    PandasDF --> Dataset
    MLPredictions --> Dataset
    LLMOutputs --> Dataset
    
    Dataset --> DataDefinition
    DataDefinition --> ColumnMapping
    ColumnMapping --> Descriptors
    
    Descriptors --> Report
    Descriptors --> TestSuite
    Report --> Metrics
    Report --> Presets
    
    Metrics --> PythonEngine
    Presets --> PythonEngine
    PythonEngine --> MetricRegistry
    
    MetricRegistry --> Snapshot
    Snapshot --> HTMLReport
    Snapshot --> JSONExport  
    
    PythonAPI --> Report
    PythonAPI --> TestSuite
    CLI --> MonitoringUI
    MonitoringUI --> Workspace
    
    Snapshot --> Workspace
    Workspace --> CloudWorkspace
```

This architecture demonstrates Evidently's separation of concerns: data processing transforms raw inputs into structured `Dataset` objects [README.md:114-121](), the evaluation engine computes metrics and tests, and the `Workspace` handles the persistence of results as `Snapshots`. For more details, see [Architectural Overview](#1.2).

Sources: [README.md:27-36](), [README.md:91-139](), [README.md:201-206]()

## Primary Usage Patterns

Evidently supports two main entry points for evaluation, each optimized for different stages of the ML lifecycle:

**Report-Based Evaluation Workflow**
Reports compute and summarize data, ML, and LLM quality evaluations. They are best for experiments and exploratory analysis [README.md:40-45]().

```mermaid
graph LR
    subgraph "Input Preparation"
        CurrentData["current: pd.DataFrame"]
        RefData["reference: pd.DataFrame"] 
    end
    
    subgraph "Report Configuration"
        ReportClass["Report([Metrics/Presets])"]
        DataDriftPreset["DataDriftPreset"]
        TextEvals["TextEvals"]
    end
    
    subgraph "Execution"
        RunReport["report.run(current, reference)"]
    end
    
    subgraph "Output Options"
        InteractiveView["Jupyter Display"]
        HTMLExport["save_html()"]
        JSONExport["json()"]
    end
    
    CurrentData --> ReportClass
    RefData --> ReportClass
    DataDriftPreset --> ReportClass
    TextEvals --> ReportClass
    
    ReportClass --> RunReport
    RunReport --> InteractiveView
    RunReport --> HTMLExport
    RunReport --> JSONExport
```

**Test Suite Validation Workflow**
A `TestSuite` adds pass/fail conditions to metrics, making it ideal for regression testing and CI/CD checks [README.md:47-51]().

```mermaid
graph LR
    subgraph "Test Configuration"
        TestSuiteClass["TestSuite([Tests])"]
        TestConditions["gt, lt, eq"]
    end
    
    subgraph "Validation Execution"  
        RunTests["test_suite.run()"]
    end
    
    subgraph "Results Processing"
        TestStatus["SUCCESS / FAIL / ERROR"]
    end
    
    TestSuiteClass --> RunTests
    TestConditions --> TestSuiteClass
    RunTests --> TestStatus
```

For details on these components, see [Core Capabilities](#1.1).

Sources: [README.md:38-51](), [README.md:83-181]()

## Key Framework Components

| Component | Purpose | Key Classes / Namespaces |
|-----------|---------|-------------|
| **Data Processing** | Transform raw inputs into structured datasets | `Dataset`, `DataDefinition`, `ColumnMapping` |
| **Reports** | Summarize evaluation metrics | `evidently.report.Report` |
| **Test Suites** | Validate data with pass/fail conditions | `evidently.test_suite.TestSuite` |
| **Metrics** | Individual evaluation computations | `evidently.metrics.*` |
| **Presets** | Pre-configured evaluation bundles | `DataDriftPreset`, `TextEvals` |
| **Descriptors** | Row-level evaluators for text | `Sentiment`, `TextLength`, `Contains` |
| **Monitoring UI** | Web dashboard for tracking metrics | `evidently ui` command |
| **Storage** | Persist evaluation results | `Workspace`, `Project` |

Sources: [README.md:91-99](), [README.md:114-121](), [README.md:132-136](), [README.md:154-167](), [README.md:201-206]()

## Evaluation Capabilities Overview

Evidently provides over 100 built-in evaluations [README.md:33](). These are categorized into several domains to support diverse ML tasks.

**Built-in Evaluation Domains**

```mermaid
graph TD
    subgraph "LLM & Text"
        TextDescriptors["Text Descriptors (Sentiment, Length)"]
        LLMJudges["LLM-as-a-Judge"]
    end
    
    subgraph "Data Quality & Drift"
        DataDrift["Data Drift (PSI, KS-test)"]
        Quality["Data Quality (Missing values, Duplicates)"]
    end
    
    subgraph "ML Performance"
        Classification["Classification (Accuracy, F1)"]
        Regression["Regression (MAE, RMSE)"]
        RecSys["Ranking & Recommendations"]
    end
    
    TextDescriptors --> LLMJudges
    DataDrift --> Quality
    Classification --> RecSys
    Regression --> RecSys
```

For a full list of metrics and presets, see [Core Capabilities](#1.1). For specific LLM evaluation techniques, see [LLM Evaluation](#4).

Sources: [README.md:27-36](), [README.md:97-98](), [README.md:154-164](), [README.md:208-210]()

---

