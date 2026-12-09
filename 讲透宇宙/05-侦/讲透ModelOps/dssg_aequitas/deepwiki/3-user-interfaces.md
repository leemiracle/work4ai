<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 3 User Interfaces · fetched 2026-11-28 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_images/aequitas_logo.svg](docs/_images/aequitas_logo.svg)
- [docs/_images/diagram.svg](docs/_images/diagram.svg)
- [docs/_images/disparity_chart.svg](docs/_images/disparity_chart.svg)
- [docs/_images/pareto_example.png](docs/_images/pareto_example.png)
- [docs/_images/summary_chart.svg](docs/_images/summary_chart.svg)
- [docs/source/30_seconds_aequitas.ipynb](docs/source/30_seconds_aequitas.ipynb)
- [src/aequitas_cli/aequitas_audit.py](src/aequitas_cli/aequitas_audit.py)
- [src/aequitas_cli/utils/configs_loader.py](src/aequitas_cli/utils/configs_loader.py)
- [src/aequitas_cli/utils/report.py](src/aequitas_cli/utils/report.py)
- [src/aequitas_webapp/views.py](src/aequitas_webapp/views.py)

</details>



Aequitas provides three distinct user interfaces for conducting bias audits and fairness evaluations: a Python API for programmatic access, a web application for interactive use, and a command-line interface for batch processing. This document covers the architecture, implementation, and usage patterns of these interfaces.

For information about the core bias detection algorithms that these interfaces access, see [Core Bias Detection System](#2). For details about configuration options shared across interfaces, see [Configuration and Advanced Usage](#7).

## Interface Architecture Overview

The three user interfaces provide different access patterns to the same underlying bias detection engine, each optimized for specific use cases and user workflows.

### Interface Convergence Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        WebApp["Flask Web Application<br/>src/aequitas_webapp/views.py"]
        CLI["Command Line Interface<br/>aequitas-report"]
        PythonAPI["Python API<br/>from aequitas import Audit"]
    end
    
    subgraph "Core Processing Pipeline"
        Preprocessing["preprocess_input_df()<br/>src/aequitas/preprocessing.py"]
        Group["Group.get_crosstabs()<br/>src/aequitas/group.py"]
        Bias["Bias.get_disparity_*()<br/>src/aequitas/bias.py"]
        Fairness["Fairness.get_*_fairness()<br/>src/aequitas/fairness.py"]
    end
    
    subgraph "Configuration Layer"
        Configs["Configs Class<br/>src/aequitas_cli/utils/configs_loader.py"]
        YAMLConfig["YAML Configuration Files"]
    end
    
    subgraph "Output Generation"
        Reports["audit_report_markdown()<br/>src/aequitas_cli/utils/report.py"]
        Plotting["Plot Classes<br/>src/aequitas/plotting.py"]
    end
    
    WebApp --> Preprocessing
    CLI --> Preprocessing
    PythonAPI --> Group
    
    Preprocessing --> Group
    Group --> Bias
    Bias --> Fairness
    
    Fairness --> Reports
    Fairness --> Plotting
    
    CLI --> Configs
    WebApp --> Configs
    Configs --> YAMLConfig
```

**Sources:** [src/aequitas_webapp/views.py:46-182](), [src/aequitas_cli/aequitas_audit.py:93-175](), [README.md:69-71]()

### Interface Feature Comparison

| Feature | Python API | Web Application | Command Line |
|---------|-----------|-----------------|-------------|
| **Data Input** | DataFrame objects | CSV file upload | CSV files, database queries |
| **Configuration** | Direct parameters | Interactive forms | YAML configuration files |
| **Output** | Python objects | Interactive HTML reports | PDF/HTML reports, CSV files |
| **Batch Processing** | Programmatic loops | Single file processing | Multiple files, database tables |
| **Visualization** | Programmatic plotting | Embedded interactive charts | Static chart generation |
| **Deployment** | Local/notebook environments | Web server deployment | Server automation/cron jobs |

**Sources:** [src/aequitas_webapp/views.py:95-182](), [src/aequitas_cli/aequitas_audit.py:60-90](), [README.md:69-141]()

## Python API Interface

The Python API provides direct programmatic access to aequitas functionality through importable classes and functions. This interface is designed for integration into existing ML pipelines, Jupyter notebooks, and custom applications.

### Primary API Classes

```mermaid
graph TB
    subgraph "High-Level API"
        AuditClass["Audit Class<br/>from aequitas import Audit"]
    end
    
    subgraph "Component APIs"
        GroupClass["Group<br/>from aequitas.group import Group"]
        BiasClass["Bias<br/>from aequitas.bias import Bias"] 
        FairnessClass["Fairness<br/>from aequitas.fairness import Fairness"]
        PlotClass["Plot<br/>from aequitas.plotting import Plot"]
    end
    
    subgraph "Preprocessing"
        PreprocFunc["preprocess_input_df()<br/>from aequitas.preprocessing import preprocess_input_df"]
    end
    
    AuditClass --> GroupClass
    AuditClass --> BiasClass
    AuditClass --> FairnessClass
    AuditClass --> PlotClass
    
    GroupClass --> PreprocFunc
    BiasClass --> GroupClass
    FairnessClass --> BiasClass
    PlotClass --> FairnessClass
```

**Sources:** [README.md:69-77](), [src/aequitas/preprocessing.py](), [src/aequitas/group.py](), [src/aequitas/bias.py](), [src/aequitas/fairness.py]()

### Audit Class Workflow

The `Audit` class provides a simplified interface that orchestrates the complete bias analysis pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Audit
    participant Group
    participant Bias  
    participant Fairness
    participant Plot
    
    User->>Audit: Audit(df)
    Audit->>Group: get_crosstabs(df)
    Group-->>Audit: groups_df
    Audit->>Bias: get_disparity_*()
    Bias-->>Audit: bias_df
    Audit->>Fairness: get_*_fairness()
    Fairness-->>Audit: fairness_results
    User->>Audit: summary_plot()
    Audit->>Plot: plot methods
    Plot-->>User: visualization
```

**Sources:** [README.md:69-77](), [src/aequitas_cli/aequitas_audit.py:105-175]()

### Component-Level API Usage

For advanced users requiring fine-grained control, individual components can be imported and used directly:

```python
# Direct component usage pattern
from aequitas.group import Group
from aequitas.bias import Bias  
from aequitas.fairness import Fairness

g = Group()
groups_df = g.get_crosstabs(df, attr_cols=['race', 'sex'])

b = Bias()  
bias_df = b.get_disparity_major_group(groups_df, df)

f = Fairness(tau=0.8)
fairness_df = f.get_group_value_fairness(bias_df)
```

**Sources:** [src/aequitas_cli/aequitas_audit.py:105-158]()

## Web Application Interface

The Flask-based web application provides an interactive interface for users to upload data, configure audits, and view results through a browser. The application implements a guided workflow from data upload to report generation.

### Web Application Route Architecture

```mermaid
graph TB
    subgraph "Flask Routes"
        HomeRoute["GET /<br/>home()"]
        UploadRoute["GET /upload.html<br/>upload()"]
        AuditFileRoute["POST /audit/<br/>upload_file()"]
        AuditSampleRoute["GET /audit/<name>/<br/>audit_sample()"]
        AuditConfigRoute["GET|POST /audit/<dirname>/<name>/<br/>audit_file()"]
        ReportRoute["GET /audit/<dirname>/<name>/report-<id>.html<br/>report()"]
    end
    
    subgraph "Core Processing"
        PreprocessCall["preprocess_input_df()"]
        AuditCall["audit()"]
        ReportGen["audit_report_markdown()"]
    end
    
    subgraph "Sample Data"
        SampleData["SAMPLE_DATA dict<br/>compas_for_aequitas.csv<br/>adult_rf_binary.csv"]
    end
    
    HomeRoute --> UploadRoute
    UploadRoute --> AuditFileRoute
    AuditFileRoute --> AuditConfigRoute
    AuditSampleRoute --> AuditConfigRoute
    AuditConfigRoute --> PreprocessCall
    PreprocessCall --> AuditCall
    AuditCall --> ReportGen
    ReportGen --> ReportRoute
    
    AuditSampleRoute --> SampleData
```

**Sources:** [src/aequitas_webapp/views.py:31-203]()

### Web Application Data Flow

```mermaid
sequenceDiagram
    participant User
    participant WebApp
    participant TempStorage
    participant AuditEngine
    participant ReportGen
    
    User->>WebApp: Upload CSV file
    WebApp->>TempStorage: Save to tempfile.mkdtemp()
    WebApp->>WebApp: preprocess_input_df()
    WebApp-->>User: Configuration form
    User->>WebApp: Submit audit parameters
    WebApp->>AuditEngine: audit(df, configs)
    AuditEngine-->>WebApp: (group_value_df, report)
    WebApp->>TempStorage: Save report to temp file
    WebApp->>ReportGen: render_template('report.html')
    ReportGen-->>User: HTML report display
```

**Sources:** [src/aequitas_webapp/views.py:46-198]()

### Sample Data and Configuration

The web application includes built-in sample datasets and implements fairness measure mapping:

```python
# Sample datasets available in web interface
SAMPLE_DATA = {
    'sample1': 'compas_for_aequitas.csv',
    'sample2': 'adult_rf_binary.csv', 
}

# Fairness measure mapping for UI
FAIR_MAP = {
    'Equal Parity': {'Statistical Parity'},
    'Proportional Parity': {'Impact Parity'},
    'False Positive Rate Parity': {'FPR Parity'},
    'False Negative Rate Parity': {'FNR Parity'},
    'False Discovery Rate Parity': {'FDR Parity'},
    'False Omission Rate Parity': {'FOR Parity'}
}
```

**Sources:** [src/aequitas_webapp/views.py:25-28](), [src/aequitas_webapp/views.py:85-94]()

## Command Line Interface

The `aequitas-report` command provides a batch processing interface designed for automated workflows, server deployments, and integration with existing data pipelines.

### CLI Command Structure

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MainFunc["main()<br/>src/aequitas_cli/aequitas_audit.py:209"]
        ParseArgs["parse_args()<br/>src/aequitas_cli/aequitas_audit.py:60"]
    end
    
    subgraph "Configuration Loading"
        ConfigLoader["Configs.load_configs()<br/>src/aequitas_cli/utils/configs_loader.py:43"]
        YAMLFile["YAML Configuration File"]
    end
    
    subgraph "Data Input Sources"
        CSVInput["CSV File Input<br/>--input argument"]
        DBInput["Database Input<br/>config.db.input_query"]
    end
    
    subgraph "Processing Pipeline"
        RunFunc["run()<br/>src/aequitas_cli/aequitas_audit.py:178"]
        AuditFunc["audit()<br/>src/aequitas_cli/aequitas_audit.py:93"]
    end
    
    subgraph "Output Generation"
        CSVOutput["push_tocsv()"]
        DBOutput["push_todb()"]
        PDFOutput["push_topdf()"]
    end
    
    MainFunc --> ParseArgs
    MainFunc --> ConfigLoader
    ConfigLoader --> YAMLFile
    ParseArgs --> CSVInput
    ConfigLoader --> DBInput
    CSVInput --> RunFunc
    DBInput --> RunFunc
    RunFunc --> AuditFunc
    AuditFunc --> CSVOutput
    AuditFunc --> DBOutput  
    AuditFunc --> PDFOutput
```

**Sources:** [src/aequitas_cli/aequitas_audit.py:209-244]()

### CLI Arguments and Configuration

The CLI accepts the following primary arguments:

| Argument | Purpose | Default |
|----------|---------|---------|
| `--input` | Path to input CSV file | None (uses database) |
| `--config` | Path to YAML configuration file | `configs/configs.yaml` |
| `--output-folder` | Output directory for results | Current directory |
| `--create-tables` | Drop and recreate database tables | `False` |

**Sources:** [src/aequitas_cli/aequitas_audit.py:65-90]()

### Configuration File Structure

The CLI uses YAML configuration files managed by the `Configs` class:

```mermaid
graph TB
    subgraph "Configs Class Properties"
        RefGroupsMethod["ref_groups_method<br/>majority|predefined|min_metric"]
        FairnessThreshold["fairness_threshold<br/>float (default: 0.8)"]
        FairnessMeasures["fairness_measures<br/>list of measure names"]
        AttrCols["attr_cols<br/>list of attribute columns"]
        DBConfig["db<br/>database connection config"]
        RefGroups["ref_groups<br/>predefined reference groups"]
    end
    
    subgraph "Database Configuration"
        DBSchema["output_schema"]
        DBTable["output_table"] 
        InputQuery["input_query"]
        DBCreds["connection credentials"]
    end
    
    RefGroupsMethod --> RefGroups
    DBConfig --> DBSchema
    DBConfig --> DBTable
    DBConfig --> InputQuery
    DBConfig --> DBCreds
```

**Sources:** [src/aequitas_cli/utils/configs_loader.py:11-59]()

### CLI Processing Workflow

```mermaid
sequenceDiagram
    participant CLI
    participant ConfigLoader
    participant DataSource
    participant AuditEngine
    participant OutputWriter
    
    CLI->>ConfigLoader: load_configs(config_file)
    ConfigLoader-->>CLI: Configs object
    
    alt CSV Input
        CLI->>DataSource: get_csv_data(input_file)
    else Database Input  
        CLI->>DataSource: get_db_data(engine, query)
    end
    
    DataSource-->>CLI: DataFrame
    CLI->>AuditEngine: run(df, configs)
    AuditEngine-->>CLI: (group_value_df, report)
    
    alt CSV Output
        CLI->>OutputWriter: push_tocsv()
        CLI->>OutputWriter: push_topdf()
    else Database Output
        CLI->>OutputWriter: push_todb()
    end
```

**Sources:** [src/aequitas_cli/aequitas_audit.py:209-244]()

---

