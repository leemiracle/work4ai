<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 11 Demo Applications · fetched 2026-11-28 -->

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [demos/data_mixture/app.py](demos/data_mixture/app.py)
- [demos/data_process_loop/app.py](demos/data_process_loop/app.py)
- [demos/data_visualization_diversity/app.py](demos/data_visualization_diversity/app.py)
- [demos/data_visualization_op_effect/app.py](demos/data_visualization_op_effect/app.py)
- [demos/data_visualization_statistics/app.py](demos/data_visualization_statistics/app.py)
- [demos/overview_scan/app.py](demos/overview_scan/app.py)
- [demos/process_cft_zh_data/app.py](demos/process_cft_zh_data/app.py)
- [demos/process_code_data/app.py](demos/process_code_data/app.py)
- [demos/process_sci_data/app.py](demos/process_sci_data/app.py)
- [demos/tool_dataset_splitting_by_language/app.py](demos/tool_dataset_splitting_by_language/app.py)
- [demos/tool_quality_classifier/app.py](demos/tool_quality_classifier/app.py)

</details>



This document describes Data-Juicer's collection of interactive demonstration applications built with Streamlit and Gradio. These applications provide web-based user interfaces for visualizing data statistics, testing operators, processing datasets, and exploring Data-Juicer's capabilities without writing code.

For information about the core processing pipeline and executors that these demos utilize, see [Data Pipeline](#5). For details on individual operators that demos showcase, see [Operator System](#4).

## Overview and Purpose

Data-Juicer provides over 15 demonstration applications organized into categories: **Visualization Demos** for analyzing dataset statistics and operator effects, **Data Processing Demos** for end-to-end pipeline execution, **Tool Demos** for specialized utilities, and **Specialized Pipeline Demos** for advanced workflows. All demos are deployed on both ModelScope and HuggingFace Spaces, with links documented in [demos/overview_scan/app.py:103-119]().

The demos serve multiple purposes:
- Allow non-programmers to experiment with Data-Juicer's capabilities [demos/overview_scan/app.py:32-34]().
- Provide interactive visualization of operator effects and dataset statistics [demos/data_visualization_op_effect/app.py:174-184]().
- Demonstrate best practices for configuring processing pipelines [demos/overview_scan/app.py:26-30]().
- Enable quick testing of individual operators before integration [demos/overview_scan/app.py:22-24]().
- Showcase Data-Juicer's refined datasets and recipes [demos/process_sci_data/app.py:16-30]().

Sources: [demos/overview_scan/app.py:16-119](), [app.py:1-700]()

## Demo Application Architecture

### Technology Stack and Framework Selection

Data-Juicer demos primarily use **Streamlit** for tabular data display and statistical visualizations. **Gradio** is used specifically for interactive operator testing with media inputs (Operator Insight demo).

**Streamlit Selection Rationale**: Provides built-in widgets like `st.dataframe`, `st.file_uploader`, and `st.button`, with automatic reruns on interaction. It is used when the workflow is primarily data analysis and visualization [demos/data_visualization_statistics/app.py:13-180]().

### Common Architecture Pattern

```mermaid
graph TB
    User["User Browser"]
    
    subgraph "Streamlit Server"
        UI["UI Components<br/>st.button, st.dataframe, st.file_uploader"]
        Cache["@st.cache_data Decorators<br/>convert_to_csv, convert_to_jsonl"]
        Session["st.session_state<br/>Stores: cfg, dataset, original_imgs"]
        Visualize["Visualize Class<br/>setup, analyze_process, visualize"]
    end
    
    subgraph "Data-Juicer Core"
        InitConfig["init_configs<br/>Parse YAML + CLI args"]
        Analyzer["Analyzer<br/>compute stats + histograms"]
        Executor["DefaultExecutor<br/>run operators sequentially"]
        Formatter["Formatter.load_dataset<br/>JSONL/CSV/Parquet"]
    end
    
    subgraph "Output"
        CSV["CSV Download"]
        JSONL["JSONL Download"]
        Images["PNG Histograms"]
        DataFrame["DataFrame Display"]
    end
    
    User -->|Upload config/data| UI
    UI --> Cache
    UI --> Session
    UI --> Visualize
    
    Visualize -->|parse_cfg| InitConfig
    Visualize -->|analyze_and_show_res| Analyzer
    Visualize -->|process_and_show_res| Executor
    
    Analyzer --> Formatter
    Executor --> Formatter
    
    Analyzer --> Images
    Analyzer --> DataFrame
    Executor --> DataFrame
    
    Cache --> CSV
    Cache --> JSONL
    
    Session -.stores results.-> Visualize
```

**Architecture Flow:**
1. User interacts with UI components (buttons, file uploaders, text inputs) [demos/data_process_loop/app.py:186-210]().
2. `Visualize` class methods orchestrate the workflow [demos/data_visualization_statistics/app.py:113-173]().
3. Configuration parsed via `init_configs()` from YAML files or command strings [app.py:78-120]().
4. Core components like `Analyzer` and `DefaultExecutor` process data [app.py:122-147](), [app.py:149-186]().
5. Results stored in `st.session_state` for persistence across reruns [demos/data_visualization_op_effect/app.py:123-126]().

Sources: [app.py:78-186](), [demos/data_visualization_statistics/app.py:113-173](), [demos/data_process_loop/app.py:186-210]()

## Configuration Management in Demos

Demos support two configuration input methods: command strings and YAML file uploads.

```mermaid
graph LR
    subgraph "Configuration Sources"
        CMD["Command String<br/>--config path.yaml<br/>--dataset_path data.jsonl"]
        File["YAML File Upload<br/>process.yaml"]
    end
    
    subgraph "UI Input"
        TextArea["st.text_area<br/>input_cfg_cmd"]
        FileUpload["st.file_uploader<br/>input_cfg_file"]
    end
    
    subgraph "Processing"
        Parse["parse_cfg function"]
        InitConfigs["init_configs(args)"]
        SessionState["st.session_state.cfg"]
    end
    
    CMD --> TextArea
    File --> FileUpload
    
    TextArea --> Parse
    FileUpload --> Parse
    
    Parse --> InitConfigs
    InitConfigs --> SessionState
```

**Implementation Details:**
The parsing logic handles both input types with command-line override [app.py:78-120](). Command-line arguments in `input_cfg_cmd` override YAML file settings, enabling users to test parameter variations without editing files [demos/data_process_loop/app.py:46-84]().

Sources: [app.py:78-120](), [demos/data_process_loop/app.py:46-84]()

## Visualization Demos

Visualization demos focus on analyzing datasets and visualizing the effects of operators. For details, see [Visualization Demos](#11.1).

- **Basic Statistics**: Analyzes datasets and displays overall statistics with histograms for all filter operators [demos/data_visualization_statistics/app.py:1-180]().
- **Operator Effect**: Interactive visualization of how filter operators affect datasets, showing retained vs. discarded samples with adjustable parameters [demos/data_visualization_op_effect/app.py:1-160]().
- **Lexical Diversity**: Analyzes lexical diversity using verb-noun pattern extraction, visualized with sunburst charts [demos/data_visualization_diversity/app.py:1-212]().

Sources: [demos/data_visualization_statistics/app.py:1-180](), [demos/data_visualization_op_effect/app.py:1-160](), [demos/data_visualization_diversity/app.py:1-212]()

## Data Processing Demos

Data Processing demos execute full data processing pipelines using pre-configured recipes. For details, see [Data Processing Demos](#11.2).

- **Scientific Literature**: Processes scientific papers (e.g., arXiv) using refined recipes [demos/process_sci_data/app.py:1-50]().
- **Programming Code**: Processes code datasets (e.g., StackExchange) with specialized deduplication handling [demos/process_code_data/app.py:1-50]().
- **Chinese Instruction Data**: Processes Chinese conversational fine-tuning (CFT) data [demos/process_cft_zh_data/app.py:1-50]().
- **Data Process Loop**: An interactive pipeline for iterative data refinement with analyze-process-analyze cycles [demos/data_process_loop/app.py:1-160]().

Sources: [demos/process_sci_data/app.py:1-50](), [demos/process_code_data/app.py:1-50](), [demos/process_cft_zh_data/app.py:1-50](), [demos/data_process_loop/app.py:1-160]()

## Tool Demos

Tool demos provide specialized utilities for dataset manipulation and quality assessment. For details, see [Tool Demos](#11.3).

- **Quality Classifier**: Applies quality classifiers (Chinese, Code, GPT-3) to score dataset samples using Apache Spark [demos/tool_quality_classifier/app.py:1-176]().
- **Dataset Splitting**: Splits multilingual datasets into separate files per language using language detection [demos/tool_dataset_splitting_by_language/app.py:1-129]().
- **Data Mixture**: Combines multiple datasets with weighted sampling using the `DatasetBuilder` [demos/data_mixture/app.py:1-126]().

Sources: [demos/tool_quality_classifier/app.py:1-176](), [demos/data_mixture/app.py:1-126](), [demos/tool_dataset_splitting_by_language/app.py:1-129]()

## Specialized Pipeline Demos

Specialized Pipeline demos cover advanced workflows and new system features. For details, see [Specialized Pipeline Demos](#11.4).

- **Partition and Checkpoint**: Demonstrates distributed processing with resource-aware partitioning, checkpoints, and event logging for job management.
- **Ego Hand Action VLA**: A specialized pipeline for egocentric video annotation and export to LeRobot formats.
- **Role-playing Prompt Generator**: A utility for generating system prompts for role-playing scenarios.

Sources: []()

---

