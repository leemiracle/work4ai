<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-crfm/helm · page 3 User Guide · fetched 2026-11-13 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontend.yml](.github/workflows/build-frontend.yml)
- [.github/workflows/manage-python-cache.yml](.github/workflows/manage-python-cache.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_scenarios.yml](.github/workflows/test_scenarios.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [pre-commit.sh](pre-commit.sh)
- [requirements.txt](requirements.txt)
- [src/helm/config/__init__.py](src/helm/config/__init__.py)
- [src/helm/py.typed](src/helm/py.typed)

</details>



This document provides a practical guide for users to install, configure, and use the HELM framework for benchmarking language models. It covers the complete workflow from initial setup through viewing results in the web interface.

For detailed architectural information about HELM's internal systems, see [System Architecture](#2). For guidance on extending HELM with new models or scenarios, see [Developer Guide](#5). For advanced deployment patterns like offline evaluation and proxy services, see [Advanced Topics](#6).

## Overview

HELM provides a three-stage evaluation pipeline that takes you from model configuration to interactive results visualization:

```mermaid
graph LR
    subgraph "User Workflow"
        INSTALL["Install HELM<br/>pip install crfm-helm"]
        CONFIG["Configure Models<br/>API keys, endpoints"]
        RUN["Execute Benchmarks<br/>helm-run"]
        SUMMARIZE["Generate Summaries<br/>helm-summarize"] 
        VIEW["View Results<br/>helm-server"]
    end
    
    subgraph "Configuration Files"
        MODEL_DEPLOY["model_deployments.yaml"]
        MODEL_META["model_metadata.yaml"]
        TOKENIZER["tokenizer_configs.yaml"]
    end
    
    subgraph "Output Artifacts"
        RAW_RESULTS["Raw Results<br/>SQLite/JSON"]
        SUMMARY_JSON["Summary JSON<br/>Aggregated stats"]
        WEB_UI["Web Interface<br/>Leaderboards"]
    end
    
    INSTALL --> CONFIG
    CONFIG --> RUN
    RUN --> SUMMARIZE
    SUMMARIZE --> VIEW
    
    CONFIG -.-> MODEL_DEPLOY
    CONFIG -.-> MODEL_META
    CONFIG -.-> TOKENIZER
    
    RUN --> RAW_RESULTS
    SUMMARIZE --> SUMMARY_JSON
    VIEW --> WEB_UI
    
    MODEL_DEPLOY -.-> RUN
    MODEL_META -.-> RUN
    TOKENIZER -.-> RUN
```

**User Workflow Diagram: HELM Evaluation Pipeline**

Sources: [README.md:40-62](), [requirements.txt:1-421]()

## Core Command Line Tools

HELM's functionality is accessed through three primary command line tools that form a sequential pipeline:

```mermaid
graph TB
    subgraph "helm-run Command"
        HR_CMD["helm-run"]
        HR_ARGS["--run-entries<br/>--suite<br/>--max-eval-instances<br/>--models-to-run"]
        HR_FUNC["Execute benchmarks<br/>Generate raw results"]
    end
    
    subgraph "helm-summarize Command"
        HS_CMD["helm-summarize"]
        HS_ARGS["--suite<br/>--schema"]
        HS_FUNC["Aggregate results<br/>Compute metrics<br/>Generate JSON"]
    end
    
    subgraph "helm-server Command"
        HSV_CMD["helm-server"]
        HSV_ARGS["--suite<br/>--port"]
        HSV_FUNC["Start web server<br/>Serve leaderboards<br/>Browse results"]
    end
    
    subgraph "Configuration Dependencies"
        RUN_SPECS["Run Spec Functions<br/>*_run_specs.py"]
        SCENARIOS["Scenario Classes"]
        MODELS["Model Configurations"]
        METRICS["Metric Definitions"]
    end
    
    subgraph "Data Flow"
        RAW_DATA["Raw Evaluation Data<br/>SQLite databases"]
        SUMMARY_DATA["Summary Statistics<br/>JSON files"]
        WEB_DATA["Web Interface Data<br/>Static files"]
    end
    
    HR_CMD --> HR_ARGS
    HR_ARGS --> HR_FUNC
    
    HS_CMD --> HS_ARGS  
    HS_ARGS --> HS_FUNC
    
    HSV_CMD --> HSV_ARGS
    HSV_ARGS --> HSV_FUNC
    
    RUN_SPECS --> HR_FUNC
    SCENARIOS --> HR_FUNC
    MODELS --> HR_FUNC
    METRICS --> HR_FUNC
    
    HR_FUNC --> RAW_DATA
    HS_FUNC --> SUMMARY_DATA
    HSV_FUNC --> WEB_DATA
    
    RAW_DATA --> HS_FUNC
    SUMMARY_DATA --> HSV_FUNC
```

**Command Line Tool Architecture**

Each tool has specific responsibilities and dependencies:

| Tool | Purpose | Key Arguments | Input Dependencies | Output Artifacts |
|------|---------|---------------|-------------------|------------------|
| `helm-run` | Execute benchmark evaluations | `--run-entries`, `--suite`, `--max-eval-instances` | Run specs, model configs, scenarios | Raw results in SQLite |
| `helm-summarize` | Aggregate and compute metrics | `--suite`, `--schema` | Raw results, schema definitions | Summary JSON files |
| `helm-server` | Serve interactive web interface | `--suite`, `--port` | Summary data, static assets | Web server at specified port |

Sources: [README.md:50-59](), [.github/workflows/test.yml:30-32](), [.github/workflows/test.yml:61]()

## Installation and Configuration

HELM installation involves setting up the Python package and configuring access to model providers:

```mermaid
graph TD
    subgraph "Installation Process"
        PYPI["PyPI Package<br/>pip install crfm-helm"]
        DEPS["Dependencies<br/>requirements.txt"]
        VERIFY["Verification<br/>helm-run --help"]
    end
    
    subgraph "Model Provider Configuration"
        API_KEYS["API Keys<br/>Environment variables"]
        OPENAI["OPENAI_API_KEY"]
        ANTHROPIC["ANTHROPIC_API_KEY"] 
        TOGETHER["TOGETHER_API_KEY"]
        COHERE["COHERE_API_KEY"]
        MISTRAL["MISTRAL_API_KEY"]
    end
    
    subgraph "Configuration Files"
        MODEL_DEPLOY["model_deployments.yaml<br/>Endpoint definitions"]
        MODEL_META["model_metadata.yaml<br/>Model properties"]
        TOKENIZER_CONFIG["tokenizer_configs.yaml<br/>Tokenization settings"]
    end
    
    subgraph "Validation Steps"
        TEST_RUN["Test Run<br/>helm-run --run-entries simple1:model=simple/model1"]
        TEST_SUMMARIZE["Test Summarize<br/>helm-summarize --suite test"]
        TEST_SERVER["Test Server<br/>helm-server --suite test"]
    end
    
    PYPI --> DEPS
    DEPS --> VERIFY
    
    API_KEYS --> OPENAI
    API_KEYS --> ANTHROPIC
    API_KEYS --> TOGETHER
    API_KEYS --> COHERE
    API_KEYS --> MISTRAL
    
    VERIFY --> MODEL_DEPLOY
    VERIFY --> MODEL_META
    VERIFY --> TOKENIZER_CONFIG
    
    MODEL_DEPLOY --> TEST_RUN
    MODEL_META --> TEST_RUN
    TOKENIZER_CONFIG --> TEST_RUN
    
    TEST_RUN --> TEST_SUMMARIZE
    TEST_SUMMARIZE --> TEST_SERVER
```

**Installation and Configuration Workflow**

### Key Dependencies

HELM requires specific versions of major ML libraries as defined in [requirements.txt:1-421]():

- **Core ML**: `torch==2.5.1`, `transformers==4.52.4`, `datasets==3.6.0`
- **Model Providers**: `openai==1.97.0`, `anthropic==0.58.2`, `together==1.3.14`, `mistralai==1.5.2`
- **Evaluation**: `accelerate==0.34.2`, `nltk==3.9.1`, `rouge-score==0.1.2`
- **Web Interface**: `gunicorn==23.0.0` for serving results

Sources: [requirements.txt:1-421](), [README.md:42-46](), [.github/workflows/test.yml:27-32]()

## Basic Usage Patterns

The most common HELM usage follows this pattern:

### 1. Simple Benchmark Execution

```bash
# Run a single benchmark with minimal instances for testing
helm-run --run-entries mmlu:subject=philosophy,model=openai/gpt2 --suite my-suite --max-eval-instances 10

# Run multiple benchmarks
helm-run --run-entries mmlu:subject=philosophy,model=openai/gpt2 mmlu:subject=physics,model=openai/gpt2 --suite my-suite

# Run with specific model filtering
helm-run --suite comprehensive-eval --models-to-run openai/gpt-4 anthropic/claude-3 --max-eval-instances 100
```

### 2. Results Processing

```bash
# Generate summary statistics
helm-summarize --suite my-suite

# Use custom schema for specific metrics
helm-summarize --suite my-suite --schema custom_schema.yaml

# Generate summaries for multiple suites
helm-summarize --suite suite1 --suite suite2
```

### 3. Results Visualization

```bash
# Start web server on default port (8000)
helm-server --suite my-suite

# Use custom port
helm-server --suite my-suite --port 8080

# Serve multiple suites
helm-server --suite suite1 --suite suite2
```

Sources: [README.md:50-59](), [.github/workflows/test.yml:30-32]()

## Configuration Management

HELM uses YAML configuration files to manage model deployments, metadata, and tokenization settings:

```mermaid
graph LR
    subgraph "Configuration Layer"
        MODEL_DEPLOY["model_deployments.yaml<br/>API endpoints<br/>Authentication"]
        MODEL_META["model_metadata.yaml<br/>Model properties<br/>Capabilities"]
        TOKENIZER_CONFIG["tokenizer_configs.yaml<br/>Tokenization rules<br/>Context limits"]
    end
    
    subgraph "Runtime Registries"
        MDR["ModelDeploymentRegistry<br/>Load deployment configs"]
        MMR["ModelMetadataRegistry<br/>Load model metadata"]  
        TCR["TokenizerConfigRegistry<br/>Load tokenizer configs"]
    end
    
    subgraph "Client Creation"
        AUTO_CLIENT["AutoClient<br/>Dynamic client instantiation"]
        CLIENT_FACTORY["Client factory methods"]
        API_CLIENTS["OpenAIClient<br/>AnthropicClient<br/>TogetherClient<br/>etc."]
    end
    
    MODEL_DEPLOY --> MDR
    MODEL_META --> MMR
    TOKENIZER_CONFIG --> TCR
    
    MDR --> AUTO_CLIENT
    MMR --> AUTO_CLIENT
    TCR --> AUTO_CLIENT
    
    AUTO_CLIENT --> CLIENT_FACTORY
    CLIENT_FACTORY --> API_CLIENTS
```

**Configuration File Management System**

### Configuration File Structure

The configuration files follow specific schemas:

- **`model_deployments.yaml`**: Defines how to connect to model APIs, including endpoints, authentication methods, and provider-specific settings
- **`model_metadata.yaml`**: Specifies model properties like context window size, training data, capabilities, and other metadata used for evaluation
- **`tokenizer_configs.yaml`**: Configures tokenization behavior, including which tokenizer to use for different models and tokenization parameters

Sources: [MANIFEST.in:4](), [MANIFEST.in:7]()

## Results and Output Structure

HELM generates structured output at each stage of the pipeline:

```mermaid
graph TB
    subgraph "Execution Output"
        RAW_RESULTS["Raw Results<br/>SQLite databases<br/>Per-scenario data"]
        REQUEST_LOGS["Request Logs<br/>Model queries<br/>Response data"]
        METRICS_DATA["Metrics Data<br/>Per-instance scores"]
    end
    
    subgraph "Summary Output"
        SUMMARY_JSON["Summary JSON<br/>Aggregated statistics"]
        METRIC_TABLES["Metric Tables<br/>Cross-model comparisons"]
        SCHEMA_VALIDATION["Schema Validation<br/>Consistent formatting"]
    end
    
    subgraph "Web Interface"
        STATIC_BUILD["static_build/<br/>React frontend"]
        LEADERBOARDS["Leaderboard Views<br/>Interactive tables"]
        DETAIL_VIEWS["Detail Views<br/>Individual responses"]
    end
    
    subgraph "File Organization"
        SUITE_DIR["benchmark_output/<br/>suite_name/"]
        RUNS_DIR["runs/<br/>Individual run data"]
        STATS_DIR["stats/<br/>Computed statistics"]
    end
    
    RAW_RESULTS --> SUMMARY_JSON
    REQUEST_LOGS --> SUMMARY_JSON
    METRICS_DATA --> SUMMARY_JSON
    
    SUMMARY_JSON --> METRIC_TABLES
    SUMMARY_JSON --> SCHEMA_VALIDATION
    
    METRIC_TABLES --> STATIC_BUILD
    SCHEMA_VALIDATION --> STATIC_BUILD
    
    STATIC_BUILD --> LEADERBOARDS
    STATIC_BUILD --> DETAIL_VIEWS
    
    RAW_RESULTS --> SUITE_DIR
    SUMMARY_JSON --> SUITE_DIR
    STATIC_BUILD --> SUITE_DIR
    
    SUITE_DIR --> RUNS_DIR
    SUITE_DIR --> STATS_DIR
```

**HELM Output Structure and Data Flow**

The output directory structure follows this pattern:
- `benchmark_output/suite_name/` - Top-level suite directory
- `runs/` - Individual benchmark run results in SQLite format
- `stats/` - Summary statistics and aggregated metrics in JSON
- `static_build/` - Pre-built React frontend for web visualization

Sources: [MANIFEST.in:5-6](), [.github/workflows/build-frontend.yml:31](), [.github/workflows/build-frontend.yml:33]()

## Workflow Integration

For complete workflows including installation details, see [Installation and Setup](#3.1). For comprehensive command line options and examples, see [Command Line Interface](#3.2). For guidance on navigating the web interface and understanding results, see [Exploring Results](#3.3). For reproducing published benchmark results, see [Reproducing Leaderboards](#3.4).

Sources: [README.md:1-107](), [requirements.txt:1-421](), [.github/workflows/test.yml:1-62]()

---

