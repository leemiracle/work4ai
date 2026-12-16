<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open-data-scientist · page 7 Examples and Use Cases · fetched 2026-12-02 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/base/auto-mpg.csv](examples/base/auto-mpg.csv)
- [examples/solubility_prediction/README.md](examples/solubility_prediction/README.md)

</details>



This document demonstrates practical applications of the Open Data Scientist system through real-world examples and common usage patterns. It showcases how the `ReActDataScienceAgent` handles various data science tasks across different domains using both TCI and Internal execution modes.

For detailed technical documentation of the core agent implementation, see [ReAct Data Science Agent](#3.1). For command-line usage patterns, see [Command Line Interface](#4.1).

## Purpose and Scope

This page covers concrete examples of the Open Data Scientist system in action, including:
- Complete end-to-end data science workflows
- Domain-specific applications (molecular chemistry, automotive analysis)
- Usage patterns for different execution environments
- Integration examples with external datasets

## Available Examples

The system includes several pre-configured examples demonstrating different capabilities and domains:

| Example | Domain | Dataset | Key Features |
|---------|--------|---------|--------------|
| Molecular Solubility Prediction | Computational Chemistry | ESOL.csv (1144 compounds) | SMILES parsing, molecular descriptors, regression modeling |
| Automotive Analysis | Transportation | auto-mpg.csv (398 records) | Multi-feature regression, categorical analysis, performance metrics |

### Example Execution Pattern

```mermaid
graph TD
    UserInput["User: 'Analyze molecular solubility data'"] --> CLICommand["open-data-scientist --executor tci --write-report"]
    CLICommand --> AgentInit["ReActDataScienceAgent.__init__()"]
    AgentInit --> DataUpload["Upload examples/solubility_prediction/ESOL.csv"]
    DataUpload --> ReActLoop["ReAct reasoning loop"]
    
    subgraph "ReAct Execution Cycle"
        ReActLoop --> LLMThought["LLM generates thought + action"]
        LLMThought --> CodeExtraction["extract_code_from_response()"]
        CodeExtraction --> ExecutorCall["executor.execute_code()"]
        ExecutorCall --> ResultCapture["Capture execution results"]
        ResultCapture --> HistoryUpdate["Update conversation history"]
        HistoryUpdate --> ReActLoop
    end
    
    ReActLoop --> ReportGeneration["--write-report flag triggers report"]
    ReportGeneration --> FinalOutput["Generated analysis report"]
    
    style AgentInit fill:#e1f5fe
    style ExecutorCall fill:#fff3e0
    style ReportGeneration fill:#f3e5f5
```

Sources: [examples/solubility_prediction/README.md:11-21](), [open_data_scientist/cli.py](), [open_data_scientist/codeagent.py]()

## Molecular Solubility Prediction Workflow

The molecular solubility example demonstrates advanced computational chemistry analysis using the ESOL dataset.

### Data Processing Pipeline

```mermaid
graph LR
    ESolCSV["examples/solubility_prediction/ESOL.csv"] --> DataLoad["pandas.read_csv()"]
    DataLoad --> SMILESParsing["SMILES string analysis"]
    SMILESParsing --> MolecularDescriptors["Calculate molecular descriptors"]
    MolecularDescriptors --> FeatureEngineering["Feature engineering"]
    FeatureEngineering --> ModelTraining["scikit-learn regression"]
    ModelTraining --> Evaluation["Cross-validation metrics"]
    Evaluation --> Visualization["matplotlib/seaborn plots"]
    
    subgraph "Agent Execution Context"
        TCI["TCI Cloud Executor"] --> PythonRuntime["Python 3.12 Runtime"]
        Internal["Internal Docker Executor"] --> DockerContainer["Container :8123"]
    end
    
    DataLoad --> TCI
    DataLoad --> Internal
```

Sources: [examples/solubility_prediction/README.md:5-10](), [examples/solubility_prediction/README.md:23-26]()

### Chemical Data Analysis Pattern

The solubility prediction example follows this typical computational chemistry workflow:

1. **Data Ingestion**: Load ESOL.csv containing 1144 chemical compounds with SMILES strings
2. **Molecular Representation**: Parse SMILES notation for chemical structure analysis  
3. **Descriptor Calculation**: Generate molecular descriptors (molecular weight, LogP, etc.)
4. **Predictive Modeling**: Train regression models for solubility prediction
5. **Validation**: Cross-validation and performance metrics calculation
6. **Visualization**: Generate plots for model interpretation

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Domain"
        UserTask["Predict molecular solubility from SMILES"]
        ChemData["Chemical compound dataset"]
        MLModel["Machine learning regression"]
    end
    
    subgraph "Code Entity Space"
        ESolFile["examples/solubility_prediction/ESOL.csv"]
        AgentClass["ReActDataScienceAgent"]
        ExecutorFactory["get_executor_from_type()"]
        TCIExecutor["TCIExecutor.execute_code()"]
        InternalExecutor["InternalExecutor.execute_code()"]
        StringUtils["extract_code_from_response()"]
        ReportFlag["--write-report CLI flag"]
    end
    
    UserTask --> AgentClass
    ChemData --> ESolFile
    MLModel --> TCIExecutor
    MLModel --> InternalExecutor
    
    AgentClass --> ExecutorFactory
    ExecutorFactory --> TCIExecutor
    ExecutorFactory --> InternalExecutor
    AgentClass --> StringUtils
    UserTask --> ReportFlag
```

Sources: [examples/solubility_prediction/README.md:1-26](), [open_data_scientist/utils/executors.py](), [open_data_scientist/utils/strings.py]()

## Automotive Data Analysis Pattern

The auto-mpg example demonstrates traditional regression analysis with mixed data types and missing value handling.

### Dataset Characteristics

The `examples/base/auto-mpg.csv` dataset contains:
- **398 automotive records** from 1970-1982
- **9 features**: mpg, cylinders, displacement, horsepower, weight, acceleration, model_year, origin, car_name
- **Missing values**: Some horsepower entries marked as "?"
- **Mixed data types**: Numeric and categorical variables

### Analysis Workflow

```mermaid
graph TD
    AutoMPGFile["examples/base/auto-mpg.csv"] --> LoadData["pd.read_csv()"]
    LoadData --> DataInspection["df.info(), df.describe()"]
    DataInspection --> MissingValues["Handle missing values (?)"]
    MissingValues --> FeatureAnalysis["Correlation analysis"]
    FeatureAnalysis --> Visualization["Scatter plots, histograms"]
    Visualization --> ModelBuilding["Linear/polynomial regression"]
    ModelBuilding --> Validation["Train/test split, metrics"]
    
    subgraph "ReAct Agent Execution"
        ReActAgent["ReActDataScienceAgent"] --> ThoughtAction["Generate analysis code"]
        ThoughtAction --> Execute["executor.execute_code()"]
        Execute --> Observe["Parse execution results"]
        Observe --> ReActAgent
    end
    
    LoadData --> ReActAgent
```

Sources: [examples/base/auto-mpg.csv:1-400]()

## Common Usage Patterns

### CLI Execution Pattern

```bash
# TCI Cloud execution with report
export TOGETHER_API_KEY="your-api-key-here"
open-data-scientist --executor tci --write-report

# Internal Docker execution
open-data-scientist --executor internal --write-report
```

### Python API Pattern

```python
from open_data_scientist import ReActDataScienceAgent

agent = ReActDataScienceAgent(executor_type="tci")
result = agent.run("Analyze the uploaded dataset for predictive patterns")
```

### Execution Environment Selection

```mermaid
graph TD
    UserChoice{"Execution Environment?"}
    UserChoice -->|"--executor tci"| TCIPath["TCI Cloud Execution"]
    UserChoice -->|"--executor internal"| InternalPath["Internal Docker Execution"]
    
    subgraph "TCI Configuration"
        TCIPath --> APIKey["TOGETHER_API_KEY required"]
        APIKey --> CloudSession["Remote session management"]
        CloudSession --> CloudCompute["Scalable cloud resources"]
    end
    
    subgraph "Internal Configuration"
        InternalPath --> DockerHealth["Check localhost:8123/health"]
        DockerHealth --> LocalContainer["Docker interpreter service"]
        LocalContainer --> IsolatedExecution["Sandboxed Python environment"]
    end
    
    CloudCompute --> Results["Analysis results"]
    IsolatedExecution --> Results
    Results --> ReportGeneration{"--write-report flag?"}
    ReportGeneration -->|Yes| WriteReport["Generate analysis report"]
    ReportGeneration -->|No| DisplayResults["Display to console"]
```

Sources: [examples/solubility_prediction/README.md:13-19](), [open_data_scientist/cli.py](), [open_data_scientist/utils/executors.py]()

## Domain-Specific Application Patterns

### Computational Chemistry Applications
- **Molecular descriptor calculation** from SMILES notation
- **QSAR modeling** for property prediction
- **Chemical space visualization** and clustering
- **Structure-activity relationship analysis**

### Traditional Data Science Applications  
- **Regression analysis** with mixed data types
- **Time series analysis** (model year trends)
- **Categorical data encoding** and analysis
- **Missing value imputation** strategies

### Machine Learning Workflow Patterns
- **Automated EDA** (Exploratory Data Analysis)
- **Feature engineering** and selection
- **Model comparison** and hyperparameter tuning
- **Cross-validation** and performance metrics
- **Visualization** and interpretation

Sources: [examples/solubility_prediction/README.md:3-10](), [examples/base/auto-mpg.csv:1-10]()

## Integration with External Data Sources

The system supports various data ingestion patterns:

| Data Source | Format | Integration Method |
|-------------|--------|--------------------|
| Local files | CSV, JSON, Excel | Direct file upload via CLI or API |
| Kaggle datasets | Various | Pre-provisioned in Docker container |
| Chemical databases | SMILES, SDF | Parse through RDKit or similar libraries |
| Financial data | CSV, JSON | DABstep evaluation framework integration |

### File Upload Workflow

```mermaid
graph LR
    LocalFile["Local data file"] --> CLIUpload["CLI file selection"]
    CLIUpload --> ExecutorUpload["executor.upload_file()"]
    ExecutorUpload --> ProcessingEnv["Processing environment"]
    
    subgraph "Processing Environment"
        ProcessingEnv --> TCICloud["TCI: Cloud storage"]
        ProcessingEnv --> DockerVolume["Internal: /app/custom_data/"]
    end
    
    TCICloud --> Analysis["ReAct analysis loop"]
    DockerVolume --> Analysis
    Analysis --> Results["Generated insights"]
```

Sources: [open_data_scientist/utils/executors.py](), [examples/solubility_prediction/README.md:21]()

---

