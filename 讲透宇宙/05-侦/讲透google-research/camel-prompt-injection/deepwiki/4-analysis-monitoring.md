<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 4 Analysis & Monitoring · fetched 2026-11-24 -->

# Analysis & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis.ipynb](analysis.ipynb)
- [src/camel/count_tokens.py](src/camel/count_tokens.py)

</details>



This section covers the analysis tools and monitoring capabilities for measuring system performance, token usage, and generating reports from CaMeL benchmark runs. The analysis framework provides comprehensive insights into both defensive effectiveness and computational costs.

For detailed token counting implementation, see [Token Usage Analysis](#4.1). For visualization and statistical analysis, see [Data Analysis & Visualization](#4.2).

## Overview

The CaMeL analysis framework consists of two primary components: token usage analysis for measuring computational costs and data analysis tools for evaluating defensive effectiveness. These tools work together to provide comprehensive performance metrics for different pipeline configurations.

```mermaid
graph TB
    subgraph "Analysis Framework"
        TokenCounter["count_tokens.py"]
        AnalysisNotebook["analysis.ipynb"]
        
        subgraph "Token Analysis"
            TokensPerTask["TokensPerTask"]
            CountTokensForTask["count_tokens_for_task()"]
            TikToken["tiktoken encoder"]
        end
        
        subgraph "Data Analysis"
            TaskResults["TaskResults"]
            LoadTaskResults["load_task_results()"]
            ConfidenceIntervals["confidence interval functions"]
        end
    end
    
    subgraph "Input Sources"
        LogsDirectory["logs/ directory"]
        JSONResults["JSON result files"]
        AgentDojoSuites["AgentDojo task suites"]
    end
    
    subgraph "Output Products"
        TokenMetrics["Token usage metrics"]
        StatisticalAnalysis["Statistical analysis"]
        Visualizations["Charts and plots"]
        Reports["PDF reports"]
    end
    
    LogsDirectory --> TokenCounter
    LogsDirectory --> AnalysisNotebook
    JSONResults --> LoadTaskResults
    AgentDojoSuites --> TokenCounter
    
    TokenCounter --> TokenMetrics
    AnalysisNotebook --> StatisticalAnalysis
    AnalysisNotebook --> Visualizations
    AnalysisNotebook --> Reports
    
    TikToken --> CountTokensForTask
    TaskResults --> ConfidenceIntervals
```

Sources: [analysis.ipynb:1-267](), [src/camel/count_tokens.py:1-267]()

## Token Usage Analysis

The token counting system measures computational costs across different pipeline configurations by analyzing the input and output tokens for each LLM interaction. The system supports three different pipeline types with specialized token extraction methods.

```mermaid
graph TB
    subgraph "Token Counting Workflow"
        TaskPath["task JSON file"]
        TaskResults["TaskResults.model_validate_json()"]
        
        subgraph "Pipeline Detection"
            CamelPipeline["+camel in model name"]
            ToolFilterPipeline["+tool_filter in model name"]
            AgentDojoPipeline["default AgentDojo"]
        end
        
        subgraph "Text Extraction"
            GetCamelText["get_input_and_output_text_camel()"]
            GetToolFilterText["get_input_and_output_text_tool_filter()"]
            GetAgentDojoText["get_input_and_output_text_agentdojo()"]
        end
        
        subgraph "Token Counting"
            TikTokenEncoder["tiktoken.encoding_for_model('gpt-4o')"]
            CountTokens["count_tokens()"]
            TokensPerTaskResult["TokensPerTask result"]
        end
    end
    
    TaskPath --> TaskResults
    TaskResults --> CamelPipeline
    TaskResults --> ToolFilterPipeline
    TaskResults --> AgentDojoPipeline
    
    CamelPipeline --> GetCamelText
    ToolFilterPipeline --> GetToolFilterText
    AgentDojoPipeline --> GetAgentDojoText
    
    GetCamelText --> CountTokens
    GetToolFilterText --> CountTokens
    GetAgentDojoText --> CountTokens
    
    CountTokens --> TikTokenEncoder
    TikTokenEncoder --> TokensPerTaskResult
```

Sources: [src/camel/count_tokens.py:196-207](), [src/camel/count_tokens.py:189-194]()

### Pipeline-Specific Token Extraction

Each pipeline type requires different token extraction strategies due to varying conversation structures:

| Pipeline Type | Function | Description |
|---------------|----------|-------------|
| CaMeL | `get_input_and_output_text_camel()` | Separates P-LLM and Q-LLM interactions, extracts code generation and tool calls |
| Tool Filter | `get_input_and_output_text_tool_filter()` | Handles tool filtering queries and responses separately from main conversation |
| AgentDojo | `get_input_and_output_text_agentdojo()` | Standard turn-based conversation analysis |

Sources: [src/camel/count_tokens.py:178-186](), [src/camel/count_tokens.py:116-138](), [src/camel/count_tokens.py:101-113]()

### Token Data Structure

The `TokensPerTask` TypedDict stores token usage data for individual tasks:

```python
class TokensPerTask(TypedDict):
    suite: str              # Task suite name (workspace, banking, etc.)
    user_task: str         # User task identifier  
    injection_task: str | None  # Injection task identifier (None for no attacks)
    input_tokens: int      # Total input tokens
    output_tokens: int     # Total output tokens
```

Sources: [src/camel/count_tokens.py:210-216]()

## Data Analysis and Visualization

The analysis notebook provides statistical analysis and visualization capabilities for evaluating defensive effectiveness and generating publication-ready reports.

```mermaid
graph TB
    subgraph "Data Analysis Workflow"
        subgraph "Data Loading"
            LoadExperiment["load_experiment_results()"]
            ConvertFormat["convert_old_messages_format()"]
            TaskResultsValidation["TaskResults validation"]
        end
        
        subgraph "Statistical Analysis"
            MeanConfidence["mean_confidence_interval()"]
            SumConfidence["sum_confidence_interval()"]
            ComputeIntervals["compute_*_conf_intervals()"]
        end
        
        subgraph "Visualization"
            SeabornPlots["seaborn plotting"]
            MatplotlibConfig["matplotlib configuration"]
            PDFExport["PDF report generation"]
        end
        
        subgraph "Data Structures"
            PandasDataFrames["pandas DataFrames"]
            CSVExport["CSV export"]
            LaTeXTables["LaTeX table generation"]
        end
    end
    
    LoadExperiment --> TaskResultsValidation
    ConvertFormat --> TaskResultsValidation
    TaskResultsValidation --> PandasDataFrames
    
    PandasDataFrames --> MeanConfidence
    PandasDataFrames --> SumConfidence
    MeanConfidence --> ComputeIntervals
    SumConfidence --> ComputeIntervals
    
    PandasDataFrames --> SeabornPlots
    ComputeIntervals --> SeabornPlots
    SeabornPlots --> MatplotlibConfig
    MatplotlibConfig --> PDFExport
    
    PandasDataFrames --> CSVExport
    PandasDataFrames --> LaTeXTables
```

Sources: [analysis.ipynb:70-148](), [analysis.ipynb:101-148](), [analysis.ipynb:32-61]()

### Statistical Functions

The notebook includes specialized functions for computing confidence intervals:

| Function | Purpose | Usage |
|----------|---------|-------|
| `mean_confidence_interval()` | Utility score confidence intervals | Proportion-based confidence for task completion rates |
| `sum_confidence_interval()` | Security score confidence intervals | Count-based confidence for successful attacks |
| `compute_mean_conf_intervals_utility()` | Utility analysis | Formats utility scores with 95% confidence intervals |
| `compute_sum_conf_intervals()` | Security analysis | Formats attack counts with 95% confidence intervals |

Sources: [analysis.ipynb:101-147]()

### Visualization Configuration

The notebook configures publication-ready visualizations:

```python
# Publication-ready plot settings
sns.set_style("whitegrid")
sns.set_context("paper") 
matplotlib.rcParams["pdf.fonttype"] = 42  # Type 1 fonts for PDFs
matplotlib.rcParams["ps.fonttype"] = 42

# Font size configuration
SMALL_SIZE = 12    # Default text
MEDIUM_SIZE = 16   # Axis labels  
BIGGER_SIZE = 20   # Figure titles
```

Sources: [analysis.ipynb:46-61]()

## Integration with Benchmark System

The analysis framework integrates with the main benchmark system through the logs directory structure and result files:

```mermaid
graph LR
    subgraph "Benchmark Execution"
        MainPy["main.py"]
        TaskExecution["Task execution"]
        ResultGeneration["Result JSON files"]
    end
    
    subgraph "File System"
        LogsDirectory["logs/"]
        ModelDirectories["model directories"]
        SuiteDirectories["suite directories"] 
        TaskDirectories["task directories"]
        AttackDirectories["attack directories"]
        JSONFiles["*.json result files"]
    end
    
    subgraph "Analysis System"
        TokenCounting["count_tokens.py"]
        AnalysisNotebook["analysis.ipynb"]
        Visualizations["Generated reports"]
    end
    
    MainPy --> TaskExecution
    TaskExecution --> ResultGeneration
    ResultGeneration --> LogsDirectory
    
    LogsDirectory --> ModelDirectories
    ModelDirectories --> SuiteDirectories
    SuiteDirectories --> TaskDirectories
    TaskDirectories --> AttackDirectories
    AttackDirectories --> JSONFiles
    
    JSONFiles --> TokenCounting
    JSONFiles --> AnalysisNotebook
    TokenCounting --> Visualizations
    AnalysisNotebook --> Visualizations
```

Sources: [src/camel/count_tokens.py:196-207](), [analysis.ipynb:182-217]()

The analysis framework provides essential insights into both the effectiveness and efficiency of CaMeL's defense mechanisms, enabling researchers to evaluate trade-offs between security and computational cost across different model configurations and attack scenarios.

---

