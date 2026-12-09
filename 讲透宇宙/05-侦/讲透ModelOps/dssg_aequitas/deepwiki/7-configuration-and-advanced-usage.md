<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 7 Configuration and Advanced Usage · fetched 2026-11-28 -->

# Configuration and Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_sources/config.ipynb.txt](docs/_sources/config.ipynb.txt)
- [docs/config.html](docs/config.html)
- [docs/searchindex.js](docs/searchindex.js)
- [docs/source/config.ipynb](docs/source/config.ipynb)
- [src/aequitas_cli/configs_csv_example.yaml](src/aequitas_cli/configs_csv_example.yaml)
- [src/aequitas_cli/configs_database_example.yaml](src/aequitas_cli/configs_database_example.yaml)
- [src/aequitas_cli/utils/io.py](src/aequitas_cli/utils/io.py)

</details>



This document covers the comprehensive configuration system in aequitas, including YAML configuration files, database connectivity, advanced I/O options, and customization parameters. For basic usage patterns, see [Quick Start Guide](#1.2). For information about the core bias detection algorithms that these configurations control, see [Core Bias Detection System](#2).

## Configuration System Overview

Aequitas uses YAML configuration files to control all aspects of bias analysis, from data input/output to fairness evaluation parameters. The configuration system supports both CSV file-based workflows and direct database connectivity.

### Configuration File Structure

```mermaid
graph TB
    YAMLConfig["YAML Configuration File"]
    
    subgraph "Core Analysis Parameters"
        ScoreThresholds["score_thresholds<br/>rank_abs, rank_pct"]
        RefGroups["ref_groups_method<br/>majority, min_metric, predefined"]
        FairnessConfig["fairness_threshold<br/>fairness_measures"]
        AttrCols["attr_cols<br/>attribute columns"]
    end
    
    subgraph "Data Sources"
        CSVInput["CSV File Input<br/>via --input flag"]
        DBConfig["db.db_credentials<br/>host, database, user, password"]
        DBQuery["db.input_query<br/>SQL query"]
    end
    
    subgraph "Output Configuration"
        OutputSchema["db.output_schema"]
        OutputTable["db.output_table"]
        ProjectDesc["project_description<br/>title, goal"]
    end
    
    subgraph "Code Integration"
        GetEngine["get_engine()"]
        GetDbData["get_db_data()"]
        GetCsvData["get_csv_data()"]
        PushToDb["push_todb()"]
    end
    
    YAMLConfig --> ScoreThresholds
    YAMLConfig --> RefGroups
    YAMLConfig --> FairnessConfig
    YAMLConfig --> AttrCols
    YAMLConfig --> CSVInput
    YAMLConfig --> DBConfig
    YAMLConfig --> DBQuery
    YAMLConfig --> OutputSchema
    YAMLConfig --> OutputTable
    YAMLConfig --> ProjectDesc
    
    DBConfig --> GetEngine
    DBQuery --> GetDbData
    CSVInput --> GetCsvData
    OutputSchema --> PushToDb
    OutputTable --> PushToDb
```

Sources: [src/aequitas_cli/configs_database_example.yaml:1-35](), [src/aequitas_cli/configs_csv_example.yaml:1-18](), [src/aequitas_cli/utils/io.py:104-125]()

## Reference Group Configuration

Reference groups define the baseline for fairness comparisons. The `ref_groups_method` parameter controls how reference groups are selected.

| Method | Description | Configuration |
|--------|-------------|---------------|
| `majority` | Uses the largest group as reference | `ref_groups_method: "majority"` |
| `min_metric` | Uses group with minimum metric value as reference | `ref_groups_method: "min_metric"` |
| `predefined` | Uses manually specified groups as reference | `ref_groups_method: "predefined"` + `ref_groups` section |

### Predefined Reference Groups

When using `predefined` method, specify reference groups in the `ref_groups` section:

```yaml
ref_groups_method: "predefined"
ref_groups:
  "attribute_1": "<0.30"
  "gender": "male"
  "age_cat": "35-50"
```

Sources: [src/aequitas_cli/configs_database_example.yaml:6-12](), [src/aequitas_cli/configs_csv_example.yaml:6-12]()

## Score Threshold Configuration

Score thresholds determine how continuous scores are converted to binary classifications for fairness analysis.

### Threshold Types

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `rank_abs` | List of integers | Top N individuals classified as positive | `[150, 300]` |
| `rank_pct` | List of floats | Top N% classified as positive | `[0.01, 0.02, 0.05, 0.10]` |

```yaml
score_thresholds:
    rank_abs: [200]
    rank_pct: [0.01, 0.02, 0.05, 0.10]
```

**Note**: `rank_pct` values must be floats between 0 and 1.

Sources: [src/aequitas_cli/configs_database_example.yaml:1-5](), [src/aequitas_cli/configs_csv_example.yaml:1-5]()

## Fairness Measures and Thresholds

### Supported Fairness Measures

Aequitas supports six fairness measures that can be specified in the `fairness_measures` list:

- `"Statistical Parity"`
- `"Impact Parity"`
- `"FPR Parity"` (False Positive Rate)
- `"FDR Parity"` (False Discovery Rate)
- `"FNR Parity"` (False Negative Rate)
- `"FOR Parity"` (False Omission Rate)

### Fairness Threshold

The `fairness_threshold` parameter sets the minimum ratio for determining fairness. Values below this threshold are deemed unfair.

```yaml
fairness_threshold: 0.7
fairness_measures: ["Statistical Parity", "FOR Parity"]
```

Sources: [src/aequitas_cli/configs_database_example.yaml:13-17](), [src/aequitas_cli/configs_csv_example.yaml:13-17]()

## Database Connectivity

Aequitas supports direct database connections as an alternative to CSV file input, enabling integration with data pipelines and large-scale analysis workflows.

### Database Connection Flow

```mermaid
flowchart LR
    subgraph "Configuration"
        DBCreds["db_credentials<br/>host, database, user<br/>password, port"]
        InputQuery["input_query<br/>SQL SELECT statement"]
        OutputConfig["output_schema<br/>output_table"]
    end
    
    subgraph "Connection Process"
        GetEngine["get_engine(configs)"]
        CreateEngine["create_engine()<br/>PostgreSQL connection"]
        GetDbData["get_db_data(engine, query)"]
        PgCopyFrom["pd.DataFrame.pg_copy_from()"]
    end
    
    subgraph "Output Process"
        PushToDb["push_todb()"]
        PgCopyTo["pg_copy_to()<br/>schema.table"]
        SetIndex["set_index(['model_id', 'attribute_name'])"]
    end
    
    DBCreds --> GetEngine
    GetEngine --> CreateEngine
    InputQuery --> GetDbData
    CreateEngine --> GetDbData
    GetDbData --> PgCopyFrom
    
    OutputConfig --> PushToDb
    PushToDb --> SetIndex
    SetIndex --> PgCopyTo
```

Sources: [src/aequitas_cli/utils/io.py:17-30](), [src/aequitas_cli/utils/io.py:48-64](), [src/aequitas_cli/utils/io.py:104-125]()

### Database Configuration

```yaml
db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    
    input_query: "select id, score, label_value, attribute_1, attribute_2 from results.predictions left join ..."
    
    output_schema: test_results
    output_table: aequitas_group
```

### Database Requirements

The `input_query` must return a table with required columns:
- `score`: Model prediction scores
- `label_value`: Ground truth labels  
- Attribute columns for bias analysis (e.g., `attribute_1`, `attribute_2`)

**Important**: Database functionality is not compatible with CSV input mode.

Sources: [src/aequitas_cli/configs_database_example.yaml:19-35]()

## Advanced I/O Configuration

### Output Generation Methods

Aequitas provides multiple output formats through specialized functions in the I/O utilities:

| Function | Purpose | Output Format |
|----------|---------|---------------|
| `push_tocsv()` | Save results to CSV | `{input_name}_aequitas_{timestamp}.csv` |
| `push_todb()` | Save to database table | PostgreSQL table with schema |
| `push_topdf()` | Generate PDF report | `{input_name}_aequitas_{timestamp}.pdf` |

### CSV Output Configuration

```mermaid
graph LR
    InputFile["input_file"]
    OutputDf["output_df"]
    
    subgraph "CSV Output Process"
        DateStr["datetime.now().strftime('%Y%m%d-%H%M%S')"]
        PathSplit["path.split(input_file)"]
        OutPath["ipath + input_name + '_aequitas_' + datestr + '.csv'"]
        ToCsv["to_csv(outpath, encoding='utf-8')"]
    end
    
    InputFile --> PathSplit
    PathSplit --> OutPath
    DateStr --> OutPath
    OutputDf --> ToCsv
    OutPath --> ToCsv
```

Sources: [src/aequitas_cli/utils/io.py:66-85]()

### PDF Report Generation

The `push_topdf()` function generates PDF bias reports using the `xhtml2pdf` library:

```mermaid
graph LR
    InputFile["input_file"]
    Report["report (HTML)"]
    
    subgraph "PDF Generation"
        DateStr["datetime timestamp"]
        OutPath["PDF file path"]
        OpenFile["open(outpath, 'w+b')"]
        PisaCreate["pisa.CreatePDF(report, dest)"]
    end
    
    InputFile --> OutPath
    DateStr --> OutPath
    Report --> PisaCreate
    OutPath --> OpenFile
    OpenFile --> PisaCreate
```

Sources: [src/aequitas_cli/utils/io.py:87-101]()

## Attribute Column Configuration

### Manual Attribute Selection

Override automatic attribute detection by specifying columns explicitly:

```yaml
attr_cols: ["zipcode_pct_black", "zipcode_median_income"]
```

This configuration works with the `get_attr_cols()` function in the preprocessing module to determine which columns to analyze for bias.

### Project Metadata

Include project information in generated reports:

```yaml
project_description:
    title: "Insert project title"
    goal: "Insert project goal."
```

Sources: [src/aequitas_cli/configs_database_example.yaml:19-35]()

## Configuration File Examples

### CSV-Based Analysis Configuration

```yaml
score_thresholds:
    rank_abs: [150, 300]
    rank_pct: [0.01, 0.02, 0.05, 0.10]

ref_groups_method: "predefined"
ref_groups:
  "attribute_1": "<0.30"

fairness_threshold: 0.8
fairness_measures: ["FPR Parity", "FNR Parity"]
```

### Database-Based Analysis Configuration

```yaml
score_thresholds:
    rank_abs: [200]
    rank_pct: [0.01, 0.02, 0.05, 0.10]

ref_groups_method: "majority"
fairness_threshold: 0.7
fairness_measures: ["Statistical Parity", "FOR Parity"]

db:
    db_credentials:
        host: your_host
        database: your_db
        user: your_user
        password: your_pass
        port: 5432
    
    input_query: "select id, score, label_value, attribute_1, attribute_2 from results.predictions left join ..."
    output_schema: test_results
    output_table: aequitas_group
```

Sources: [src/aequitas_cli/configs_csv_example.yaml:1-18](), [src/aequitas_cli/configs_database_example.yaml:1-35]()

---

