<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 5 Presidio Structured · fetched 2026-11-28 -->

# Presidio Structured

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/python/csv_sample_data/test_structured.csv](docs/samples/python/csv_sample_data/test_structured.csv)
- [docs/samples/python/sample_data/test_structured.json](docs/samples/python/sample_data/test_structured.json)
- [docs/samples/python/sample_data/test_structured_complex.json](docs/samples/python/sample_data/test_structured_complex.json)
- [docs/structured/index.md](docs/structured/index.md)
- [presidio-image-redactor/README.md](presidio-image-redactor/README.md)
- [presidio-structured/README.md](presidio-structured/README.md)
- [presidio-structured/presidio_structured/analysis_builder.py](presidio-structured/presidio_structured/analysis_builder.py)
- [presidio-structured/presidio_structured/data/data_processors.py](presidio-structured/presidio_structured/data/data_processors.py)
- [presidio-structured/presidio_structured/data/data_reader.py](presidio-structured/presidio_structured/data/data_reader.py)
- [presidio-structured/presidio_structured/structured_engine.py](presidio-structured/presidio_structured/structured_engine.py)
- [presidio-structured/tests/conftest.py](presidio-structured/tests/conftest.py)
- [presidio-structured/tests/data/test_data_transformers.py](presidio-structured/tests/data/test_data_transformers.py)
- [presidio-structured/tests/test_analysis_builder.py](presidio-structured/tests/test_analysis_builder.py)
- [presidio-structured/tests/test_data_reader.py](presidio-structured/tests/test_data_reader.py)

</details>



The `presidio-structured` package is a framework designed to identify and protect sensitive data in structured formats, such as Pandas DataFrames and JSON dictionaries [docs/structured/index.md:5-7](). It extends the core capabilities of Presidio by leveraging `presidio-analyzer` to detect PII in columns or keys and `presidio-anonymizer` to apply de-identification techniques to the identified fields [docs/structured/index.md:8-11]().

### Core Architecture

The system operates by mapping structural identifiers (column names in tables or keys in JSON) to PII entity types. This mapping is encapsulated in a `StructuredAnalysis` configuration [presidio-structured/presidio_structured/config.py:1-12](). The `StructuredEngine` orchestrates the flow by using a `DataProcessor` to apply anonymization operators across the dataset based on this mapping [presidio-structured/presidio_structured/structured_engine.py:32-49]().

#### Structured System Flow
The following diagram illustrates how structured data moves from detection to anonymization, bridging the gap between data structures and code entities.

```mermaid
graph TD
    subgraph "Natural Language & Data Space"
        InputData["Pandas DataFrame / JSON"]
        AnalysisResults["PII Entity Types (e.g., 'PERSON', 'EMAIL')"]
    end

    subgraph "Code Entity Space"
        AB["AnalysisBuilder (Abstract)"]
        PAB["PandasAnalysisBuilder"]
        JAB["JsonAnalysisBuilder"]
        SE["StructuredEngine"]
        DP["DataProcessorBase (Abstract)"]
        PDP["PandasDataProcessor"]
        JDP["JsonDataProcessor"]
        SA["StructuredAnalysis (Config)"]
    end

    InputData --> PAB
    InputData --> JAB
    PAB -- "generate_analysis()" --> SA
    JAB -- "generate_analysis()" --> SA
    SA -- "entity_mapping" --> SE
    SE -- "operate()" --> DP
    DP --> PDP
    DP --> JDP
    PDP -- "anonymize" --> OutputData["Anonymized Data"]
    JDP -- "anonymize" --> OutputData
```
Sources: [presidio-structured/presidio_structured/analysis_builder.py:22-165](), [presidio-structured/presidio_structured/structured_engine.py:16-49](), [presidio-structured/presidio_structured/data/data_processors.py:12-132]()

### Key Components

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **Engine** | `StructuredEngine` | Main entry point for anonymizing structured data. [presidio-structured/presidio_structured/structured_engine.py:16-17]() |
| **Analysis Builder** | `AnalysisBuilder` | Automatically detects PII in data samples to create field-to-entity mappings. [presidio-structured/presidio_structured/analysis_builder.py:22-23]() |
| **Data Processor** | `DataProcessorBase` | Handles the iteration logic for different data formats (Pandas, JSON). [presidio-structured/presidio_structured/data/data_processors.py:12-13]() |
| **Data Readers** | `CsvReader`, `JsonReader` | Helper wrappers for loading files into DataFrames or dictionaries. [presidio-structured/presidio_structured/data/data_reader.py:11-109]() |
| **Configuration** | `StructuredAnalysis` | Stores the mapping of keys/columns to PII entity types. [presidio-structured/presidio_structured/config.py:5-6]() |

Sources: [presidio-structured/presidio_structured/structured_engine.py:16-17](), [presidio-structured/presidio_structured/analysis_builder.py:22-23](), [presidio-structured/presidio_structured/data/data_processors.py:12-13](), [presidio-structured/presidio_structured/data/data_reader.py:11-109](), [presidio-structured/presidio_structured/config.py:5-6]()

### Data Readers and Processing Flow

To ingest raw data files prior to analysis and anonymization, `presidio-structured` provides reader classes (`CsvReader` and `JsonReader`) that standardize file loading [presidio-structured/presidio_structured/data/data_reader.py:11-109](). 

The following diagram bridges raw file ingestion and data sample spaces to the analysis and processing code entities:

```mermaid
graph TD
    subgraph "Natural Language & Data Space"
        RawFiles["Raw CSV / JSON Files"]
        SampleRows["Sample Rows / Dictionaries"]
    end

    subgraph "Code Entity Space"
        CR["CsvReader"]
        JR["JsonReader"]
        PAB["PandasAnalysisBuilder"]
        JAB["JsonAnalysisBuilder"]
        SE["StructuredEngine"]
        PDP["PandasDataProcessor"]
        JDP["JsonDataProcessor"]
    end

    RawFiles --> CR
    RawFiles --> JR
    CR --> SampleRows
    JR --> SampleRows
    SampleRows --> PAB
    SampleRows --> JAB
    PAB --> SE
    JAB --> SE
    SE --> PDP
    SE --> JDP
```
Sources: [presidio-structured/presidio_structured/data/data_reader.py:11-109](), [presidio-structured/presidio_structured/analysis_builder.py:22-165](), [presidio-structured/presidio_structured/structured_engine.py:16-49]()

### Data Processors and Anonymization

The `StructuredEngine` relies on specialized `DataProcessor` implementations to handle format-specific logic. By default, it uses the `PandasDataProcessor` [presidio-structured/presidio_structured/structured_engine.py:25-26]().

*   **PandasDataProcessor**: Iterates through DataFrame rows and applies operators to specific columns [presidio-structured/presidio_structured/data/data_processors.py:104-129]().
*   **JsonDataProcessor**: Supports arbitrary nesting of dictionaries and lists, using dot-notation (e.g., `user.address.city`) to target keys [presidio-structured/presidio_structured/data/data_processors.py:132-192]().

For details on operator application and processor internals, see [StructuredEngine and Data Processors](#5.1).

### Schema Generation

Generating a `StructuredAnalysis` manually can be tedious for large schemas. The `AnalysisBuilder` classes automate this by analyzing a sample of the data using `BatchAnalyzerEngine` [presidio-structured/presidio_structured/analysis_builder.py:47-49]().

The `PandasAnalysisBuilder` provides multiple strategies for deciding which PII entity type represents a column, such as `most_common` (default), `highest_confidence`, or a `mixed` strategy [presidio-structured/presidio_structured/analysis_builder.py:165-188]().

For details on batch processing and strategy configurations, see [AnalysisBuilder and Schema Generation](#5.2).

### Component Interaction Detail
This diagram shows how `StructuredEngine` utilizes the `OperatorsFactory` from the `presidio-anonymizer` package to transform values.

```mermaid
sequenceDiagram
    participant User
    participant SE as StructuredEngine
    participant DP as DataProcessor
    participant OF as OperatorsFactory (Anonymizer)

    User->>SE: anonymize(data, structured_analysis, operators)
    SE->>DP: operate(data, structured_analysis, operators)
    loop For each Key in StructuredAnalysis
        DP->>OF: create_operator_class(operator_name, OperatorType.Anonymize)
        OF-->>DP: Operator Instance
        DP->>DP: _create_operator_callable()
    end
    DP->>DP: _process(data, mapping)
    DP-->>SE: Anonymized Data
    SE-->>User: Return Result
```
Sources: [presidio-structured/presidio_structured/structured_engine.py:32-49](), [presidio-structured/presidio_structured/data/data_processors.py:60-87]()

---
## Child Pages
- [StructuredEngine and Data Processors](#5.1) — Explains `StructuredEngine.anonymize()`, `PandasDataProcessor`, `JsonDataProcessor`, `StructuredAnalysis` configuration, and how field-level operator configs are applied to tabular data.
- [AnalysisBuilder and Schema Generation](#5.2) — Covers the `AnalysisBuilder` abstract class and its concrete implementations for automatically generating `StructuredAnalysis` configurations from sample data, including batch processing patterns.

---

