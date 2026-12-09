<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 5 Data and Datasets · fetched 2026-11-28 -->

# Data and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aequitas/flow/datasets/baf.py](src/aequitas/flow/datasets/baf.py)
- [src/aequitas/flow/datasets/folktables.py](src/aequitas/flow/datasets/folktables.py)
- [src/aequitas_cli/configs_csv_example.yaml](src/aequitas_cli/configs_csv_example.yaml)
- [src/aequitas_cli/configs_database_example.yaml](src/aequitas_cli/configs_database_example.yaml)
- [src/aequitas_cli/utils/io.py](src/aequitas_cli/utils/io.py)
- [tests/flow/datasets/test_baf.py](tests/flow/datasets/test_baf.py)
- [tests/flow/datasets/test_folktables.py](tests/flow/datasets/test_folktables.py)
- [tests/flow/datasets/test_generic.py](tests/flow/datasets/test_generic.py)

</details>



This document covers the data infrastructure in aequitas, including data requirements, supported formats, built-in datasets, and the data loading pipeline. It explains how aequitas ingests data from various sources (CSV files, databases, built-in datasets) and transforms it into the standardized format required for bias analysis.

For detailed documentation of specific built-in datasets like COMPAS and FolkTables, see [Built-in Datasets](#5.1). For information about custom data requirements and formats, see [Data Requirements and Custom Datasets](#5.2).

## Data Requirements Overview

Aequitas requires datasets to contain three essential column types for bias analysis:

| Column Type | Purpose | Examples |
|-------------|---------|----------|
| **Score Column** | Model predictions or risk scores | `score`, `predicted_probability`, `risk_score` |
| **Label Column** | Ground truth labels | `label_value`, `actual_outcome`, `fraud_bool` |
| **Attribute Columns** | Protected attributes for bias analysis | `race`, `gender`, `age_group`, `customer_age_bin` |

The system performs bias analysis by comparing model performance across different groups defined by the attribute columns.

**Sources:** [src/aequitas_cli/configs_csv_example.yaml:29-30](), [src/aequitas_cli/configs_database_example.yaml:29-30]()

## Data Sources and Formats

### Data Source Architecture

```mermaid
graph TD
    subgraph "Data Sources"
        CSV["CSV Files<br/>(.csv)"]
        DB["Database<br/>(PostgreSQL)"]
        Parquet["Parquet Files<br/>(.parquet)"]
        BuiltIn["Built-in Datasets<br/>(FolkTables, BAF)"]
    end
    
    subgraph "Loading Functions"
        CSVLoader["get_csv_data()<br/>pandas.read_csv()"]
        DBLoader["get_db_data()<br/>pandas.DataFrame.pg_copy_from()"]
        ParquetLoader["pandas.read_parquet()"]
        DatasetLoader["Dataset.load_data()<br/>FolkTables/BAF classes"]
    end
    
    subgraph "Preprocessing"
        Validation["Data Validation<br/>• Required columns<br/>• Data types<br/>• Missing values"]
        Transform["Data Transform<br/>• Categorical encoding<br/>• Boolean conversion<br/>• Age binning"]
    end
    
    subgraph "Standardized Format"
        DataFrame["pandas.DataFrame<br/>• score column<br/>• label_value column<br/>• attribute columns"]
    end
    
    CSV --> CSVLoader
    DB --> DBLoader
    Parquet --> ParquetLoader
    BuiltIn --> DatasetLoader
    
    CSVLoader --> Validation
    DBLoader --> Validation
    ParquetLoader --> Validation
    DatasetLoader --> Transform
    
    Validation --> DataFrame
    Transform --> DataFrame
```

**Sources:** [src/aequitas_cli/utils/io.py:17-30](), [src/aequitas_cli/utils/io.py:33-45](), [src/aequitas/flow/datasets/folktables.py:222-236](), [src/aequitas/flow/datasets/baf.py:164-167]()

### Supported Data Formats

| Format | Loading Function | Use Case | Configuration |
|--------|------------------|----------|---------------|
| **CSV** | `get_csv_data()` | Simple file-based analysis | File path in CLI or config |
| **Database** | `get_db_data()` | Production data pipelines | Database credentials + SQL query |
| **Parquet** | `pd.read_parquet()` | Large datasets, built-in datasets | File path, better performance |

**Database Configuration Example:**
```yaml
db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    input_query: "select id, score, label_value, attribute_1 from results.predictions..."
```

**Sources:** [src/aequitas_cli/configs_database_example.yaml:20-30](), [src/aequitas_cli/utils/io.py:104-125]()

## Dataset Class Architecture

### Built-in Dataset Class Hierarchy

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +load_data()
        +create_splits()
        +data: DataFrame
        +train: DataFrame
        +validation: DataFrame
        +test: DataFrame
    }
    
    class FolkTables {
        +variant: str
        +label_column: str
        +sensitive_column: str
        +VARIANTS: ["ACSIncome", "ACSEmployment", ...]
        +LABEL_COLUMNS: dict
        +CATEGORICAL_COLUMNS: dict
        +BOOL_COLUMNS: dict
        +load_data()
        +create_splits()
        +_download_data()
    }
    
    class BankAccountFraud {
        +variant: str
        +label_column: str = "fraud_bool"
        +sensitive_column: str = "customer_age_bin"
        +VARIANTS: ["Base", "TypeI", "TypeII", ...]
        +CATEGORICAL_COLUMNS: list
        +load_data()
        +create_splits()
        +_download_data()
    }
    
    class GenericDataset {
        +label_column: str
        +sensitive_column: str
        +dataset_path: Path
        +df: DataFrame
        +split_type: str
        +load_data()
        +create_splits()
    }
    
    Dataset <|-- FolkTables
    Dataset <|-- BankAccountFraud
    Dataset <|-- GenericDataset
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:94-132](), [src/aequitas/flow/datasets/baf.py:42-84](), [tests/flow/datasets/test_generic.py:24-31]()

### Dataset Configuration Parameters

Each dataset class supports flexible configuration for different use cases:

| Parameter | Purpose | FolkTables Example | BAF Example |
|-----------|---------|-------------------|-------------|
| `variant` | Dataset variant selection | `"ACSIncome"`, `"ACSEmployment"` | `"Base"`, `"TypeI"`, `"Sample"` |
| `split_type` | Data splitting method | `"predefined"`, `"random"` | `"month"`, `"random"` |
| `label_column` | Target variable | `"PINCP"` (income) | `"fraud_bool"` |
| `sensitive_column` | Bias analysis attribute | `"RAC1P"` (race), `"AGEP_bin"` (age) | `"customer_age_bin"`, `"housing_status"` |
| `path` | Data location | Local or URL path | Local or URL path |

**Sources:** [src/aequitas/flow/datasets/folktables.py:95-106](), [src/aequitas/flow/datasets/baf.py:71-83]()

## Data Loading and Preprocessing Pipeline

### Data Processing Flow

```mermaid
flowchart LR
    subgraph "Input Sources"
        Raw["Raw Data<br/>• CSV files<br/>• Database queries<br/>• Built-in datasets"]
    end
    
    subgraph "Loading Stage"
        LoadFunc["Loading Functions<br/>• get_csv_data()<br/>• get_db_data()<br/>• Dataset.load_data()"]
    end
    
    subgraph "Preprocessing Stage"
        TypeConv["Type Conversion<br/>• Categorical: astype('category')<br/>• Boolean: replace(2,0)<br/>• Age binning: >= age_cutoff"]
        
        Validation["Column Validation<br/>• Required columns present<br/>• Data type consistency<br/>• Missing value handling"]
    end
    
    subgraph "Split Creation"
        SplitLogic["Split Logic<br/>• Random: sample(frac=...)<br/>• Predefined: use indexes<br/>• Month-based: month.isin(...)"]
    end
    
    subgraph "Output Format"
        StandardDF["Standardized DataFrame<br/>• score column<br/>• label_value column<br/>• categorical attributes<br/>• train/validation/test splits"]
    end
    
    Raw --> LoadFunc
    LoadFunc --> TypeConv
    TypeConv --> Validation
    Validation --> SplitLogic
    SplitLogic --> StandardDF
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:238-250](), [src/aequitas/flow/datasets/baf.py:168-175](), [src/aequitas/flow/datasets/folktables.py:255-271]()

### Data Type Processing Examples

The system automatically handles common data preprocessing tasks:

**Categorical Column Processing:**
```python
# FolkTables categorical columns
for col in CATEGORICAL_COLUMNS[self.variant]:
    self.data[col] = self.data[col].astype("category")
```

**Boolean Column Processing:**
```python
# Convert 2 -> 0 for boolean columns, keep as category for sensitive attributes
for col in BOOL_COLUMNS[self.variant]:
    self.data[col] = (
        self.data[col]
        .replace(2, 0)
        .astype("category" if col == self.sensitive_column else bool)
    )
```

**Age Binning:**
```python
# Create binary age groups for bias analysis
if self.sensitive_column == "AGEP_bin":
    self.data["AGEP_bin"] = self.data["AGEP"] >= self.age_cutoff
    self.data["AGEP_bin"] = self.data["AGEP_bin"].astype("category")
```

**Sources:** [src/aequitas/flow/datasets/folktables.py:238-250](), [src/aequitas/flow/datasets/baf.py:171-175]()

## Configuration for Different Data Sources

### CSV-based Configuration

CSV files are the simplest data source, requiring only file path specification:

```yaml
# Basic CSV configuration - no database section needed
score_thresholds:
    rank_abs: [150, 300]
    rank_pct: [0.01, 0.02, 0.05, 0.10]
ref_groups_method: "predefined"
fairness_threshold: 0.8
```

### Database-based Configuration

Database sources require connection credentials and SQL queries:

```yaml
db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    input_query: "select id, score, label_value, attribute_1, attribute_2 from results.predictions..."
    output_schema: test_results
    output_table: aequitas_group
```

The `input_query` must return a table with the required columns: score, label_value, and attribute columns for bias analysis.

**Sources:** [src/aequitas_cli/configs_csv_example.yaml:1-17](), [src/aequitas_cli/configs_database_example.yaml:19-34]()

---

