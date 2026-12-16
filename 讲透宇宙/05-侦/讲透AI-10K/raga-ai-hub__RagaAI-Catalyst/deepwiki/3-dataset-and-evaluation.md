<!-- source: DeepWiki mcp.deepwiki.com · repo raga-ai-hub/RagaAI-Catalyst · page 3 Dataset and Evaluation · fetched 2026-11-19 -->

# Dataset and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ragaai_catalyst/dataset.py](ragaai_catalyst/dataset.py)
- [ragaai_catalyst/evaluation.py](ragaai_catalyst/evaluation.py)
- [ragaai_catalyst/experiment.py](ragaai_catalyst/experiment.py)
- [ragaai_catalyst/internal_api_completion.py](ragaai_catalyst/internal_api_completion.py)
- [ragaai_catalyst/prompt_manager.py](ragaai_catalyst/prompt_manager.py)
- [ragaai_catalyst/synthetic_data_generation.py](ragaai_catalyst/synthetic_data_generation.py)
- [test_report_20250407_183101.txt](test_report_20250407_183101.txt)
- [tests/run_pytest_and_print_and_save_results.py](tests/run_pytest_and_print_and_save_results.py)
- [tests/test_catalyst/test_dataset.py](tests/test_catalyst/test_dataset.py)
- [tests/test_catalyst/test_evaluation.py](tests/test_catalyst/test_evaluation.py)
- [tests/test_catalyst/test_prompt_manager.py](tests/test_catalyst/test_prompt_manager.py)
- [tests/test_catalyst/test_synthetic_data_generation.py](tests/test_catalyst/test_synthetic_data_generation.py)

</details>



This page provides a technical overview of the dataset management and evaluation capabilities in RagaAI Catalyst. These components enable users to create, manage, and evaluate datasets for LLM applications, as well as generate synthetic data for testing purposes. For information about synthetic data generation specifically, see [Synthetic Data Generation](#3.1), and for detailed evaluation techniques, see [LLM Evaluation](#3.2).

## Dataset Management System

The `Dataset` class provides functionality for creating and managing datasets within RagaAI Catalyst projects. It supports multiple data sources and provides methods for dataset modification.

```mermaid
graph TD
    Dataset["Dataset Class"] --> list_datasets["list_datasets()"]
    Dataset --> get_schema_mapping["get_schema_mapping()"]
    Dataset --> create_from_csv["create_from_csv()"]
    Dataset --> create_from_jsonl["create_from_jsonl()"]
    Dataset --> create_from_df["create_from_df()"]
    Dataset --> add_rows["add_rows()"]
    Dataset --> add_rows_from_jsonl["add_rows_from_jsonl()"]
    Dataset --> add_rows_from_df["add_rows_from_df()"]
    Dataset --> add_columns["add_columns()"]
    Dataset --> get_status["get_status()"]
    Dataset --> get_dataset_columns["get_dataset_columns()"]
```

Sources: [ragaai_catalyst/dataset.py:19-103](), [ragaai_catalyst/dataset.py:104-171]()

### Dataset Creation

The `Dataset` class enables dataset creation from various sources including CSV files, JSONL files, and pandas DataFrames. Each method requires a schema mapping to connect your data columns to RagaAI's schema elements.

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `create_from_csv()` | Create dataset from CSV file | `csv_path`, `dataset_name`, `schema_mapping` |
| `create_from_jsonl()` | Create dataset from JSONL file | `jsonl_path`, `dataset_name`, `schema_mapping` |
| `create_from_df()` | Create dataset from pandas DataFrame | `df`, `dataset_name`, `schema_mapping` |

Example usage:

```python
from ragaai_catalyst import Dataset, RagaAICatalyst

# Initialize RagaAICatalyst
catalyst = RagaAICatalyst(
    access_key="your_access_key",
    secret_key="your_secret_key"
)

# Initialize Dataset
dataset = Dataset(project_name="my_project")

# Define schema mapping
schema_mapping = {
    'Query': 'prompt',
    'Response': 'response',
    'Context': 'context'
}

# Create dataset from CSV
dataset.create_from_csv(
    csv_path="data.csv", 
    dataset_name="my_dataset", 
    schema_mapping=schema_mapping
)
```

Sources: [ragaai_catalyst/dataset.py:172-282](), [ragaai_catalyst/dataset.py:676-719]()

### Dataset Modification

After creating a dataset, you can add rows or columns to it:

```python
# Add rows from CSV file
dataset.add_rows(csv_path="more_data.csv", dataset_name="my_dataset")

# Add rows from DataFrame
import pandas as pd
df = pd.DataFrame({"prompt": ["..."], "response": ["..."], "context": ["..."]})
dataset.add_rows_from_df(df=df, dataset_name="my_dataset")

# Add a column using LLM generation
text_fields = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Rate the quality of this response on a scale of 1-10: {{Response}}"}
]
dataset.add_columns(
    text_fields=text_fields,
    dataset_name="my_dataset",
    column_name="quality_score",
    provider="openai",
    model="gpt-4"
)
```

Sources: [ragaai_catalyst/dataset.py:283-366](), [ragaai_catalyst/dataset.py:454-612](), [ragaai_catalyst/dataset.py:720-734]()

### Job Status Monitoring

Dataset operations are asynchronous, and you can monitor their status:

```python
status = dataset.get_status()
print(status)  # "success", "in_progress", or "failed"
```

Sources: [ragaai_catalyst/dataset.py:613-658]()

## Evaluation System

The `Evaluation` class provides functionality for evaluating LLM outputs using various metrics. It works in conjunction with datasets to enable comprehensive evaluation capabilities.

```mermaid
graph TD
    Evaluation["Evaluation Class"] --> list_metrics["list_metrics()"]
    Evaluation --> add_metrics["add_metrics()"]
    Evaluation --> append_metrics["append_metrics()"]
    Evaluation --> get_status["get_status()"]
    Evaluation --> get_results["get_results()"]
    
    add_metrics --> _get_mapping["_get_mapping()"]
    add_metrics --> _update_base_json["_update_base_json()"]
    
    get_status --> JOB_STATUS_COMPLETED["JOB_STATUS_COMPLETED"]
    get_status --> JOB_STATUS_IN_PROGRESS["JOB_STATUS_IN_PROGRESS"]
    get_status --> JOB_STATUS_FAILED["JOB_STATUS_FAILED"]
```

Sources: [ragaai_catalyst/evaluation.py:16-77](), [ragaai_catalyst/evaluation.py:80-103]()

### Available Metrics

The evaluation system offers multiple metrics to assess LLM performance:

```python
from ragaai_catalyst import Evaluation

# Initialize Evaluation
evaluation = Evaluation(
    project_name="my_project", 
    dataset_name="my_dataset"
)

# List available metrics
metrics = evaluation.list_metrics()
print(metrics)  # ['Hallucination', 'Faithfulness', 'Response Correctness', ...]
```

Some of the core metrics include:
- Hallucination: Detects when an LLM generates content not supported by the context
- Faithfulness: Measures how well the response aligns with the provided context
- Response Correctness: Evaluates the accuracy of responses against expected answers
- Context Relevancy: Assesses whether the context is relevant to the query

Sources: [ragaai_catalyst/evaluation.py:80-103](), [tests/test_catalyst/test_evaluation.py:19-29]()

### Adding Evaluation Metrics

You can add metrics to datasets for evaluation:

```python
# Define evaluation metrics
metrics = [
    {
        "name": "Hallucination",
        "column_name": "hallucination_score",
        "config": {
            "provider": "openai",
            "model": "gpt-4",
            "temperature": 0.7
        },
        "schema_mapping": {
            "Query": "prompt",
            "Response": "response",
            "Context": "context"
        }
    }
]

# Add metrics
evaluation.add_metrics(metrics)
```

Each metric requires a schema mapping to connect the required fields for the metric to the corresponding columns in your dataset.

Sources: [ragaai_catalyst/evaluation.py:311-359](), [ragaai_catalyst/evaluation.py:167-183]()

### Retrieving Evaluation Results

You can check the status of evaluation jobs and retrieve results:

```python
# Check job status
status = evaluation.get_status()

# If completed, get results
if status == "success":
    results = evaluation.get_results()
    print(results)  # DataFrame with original data and evaluation scores
```

Sources: [ragaai_catalyst/evaluation.py:407-450](), [ragaai_catalyst/evaluation.py:452-520]()

## Synthetic Data Generation

The `SyntheticDataGeneration` class enables the creation of synthetic data for LLM testing and evaluation. It integrates with the Dataset and Evaluation classes to provide a complete workflow.

```mermaid
graph TD
    SyntheticDataGeneration["SyntheticDataGeneration Class"] --> generate_qna["generate_qna()"]
    SyntheticDataGeneration --> process_document["process_document()"]
    SyntheticDataGeneration --> get_supported_qna["get_supported_qna()"]
    SyntheticDataGeneration --> get_supported_providers["get_supported_providers()"]
    SyntheticDataGeneration --> generate_examples["generate_examples()"]
    
    process_document --> _read_pdf["_read_pdf()"]
    process_document --> _read_text["_read_text()"]
    process_document --> _read_markdown["_read_markdown()"]
    process_document --> _read_csv["_read_csv()"]
    
    generate_qna --> _generate_batch_response["_generate_batch_response()"]
    generate_qna --> _generate_internal_response["_generate_internal_response()"]
    generate_qna --> _get_system_message["_get_system_message()"]
```

Sources: [ragaai_catalyst/synthetic_data_generation.py:26-34](), [ragaai_catalyst/synthetic_data_generation.py:36-153]()

### Document Processing

The `SyntheticDataGeneration` class can extract text from various document formats:

```python
from ragaai_catalyst import SyntheticDataGeneration

# Initialize SyntheticDataGeneration
sdg = SyntheticDataGeneration()

# Process different document types
text_from_pdf = sdg.process_document(input_data="document.pdf")
text_from_txt = sdg.process_document(input_data="document.txt")
text_from_md = sdg.process_document(input_data="document.md")
text_from_csv = sdg.process_document(input_data="document.csv")
```

Sources: [ragaai_catalyst/synthetic_data_generation.py:428-463](), [ragaai_catalyst/synthetic_data_generation.py:464-524]()

### Generating Question-Answer Pairs

You can generate question-answer pairs from text using the `generate_qna()` method:

```python
# Generate QA pairs
qna_pairs = sdg.generate_qna(
    text=text_from_pdf,
    question_type="simple",  # "simple", "mcq", or "complex"
    n=5,  # Number of pairs to generate
    model_config={
        "provider": "openai",  # "openai", "gemini", "azure"
        "model": "gpt-4",
        "temperature": 0.7
    }
)

# Print the generated pairs
print(qna_pairs)  # DataFrame with Question and Answer columns
```

The question types are:
- `simple`: Questions answerable in a single phrase
- `mcq`: Multiple-choice questions with 4 options
- `complex`: Questions requiring detailed explanations

Sources: [ragaai_catalyst/synthetic_data_generation.py:36-153](), [ragaai_catalyst/synthetic_data_generation.py:228-270]()

## Integration Workflow

The following sequence diagram illustrates how these components work together for a complete dataset creation, generation, and evaluation workflow:

```mermaid
sequenceDiagram
    participant User
    participant SDG as "SyntheticDataGeneration"
    participant DS as "Dataset"
    participant EV as "Evaluation"
    
    User->>SDG: process_document("document.pdf")
    SDG-->>User: text
    
    User->>SDG: generate_qna(text, "simple", 5, model_config)
    SDG-->>User: qna_pairs
    
    User->>DS: create_from_df(qna_pairs, "my_dataset", schema_mapping)
    DS-->>User: jobId
    
    User->>DS: get_status()
    DS-->>User: "success"
    
    User->>EV: list_metrics()
    EV-->>User: available_metrics
    
    User->>EV: add_metrics(metrics)
    EV-->>User: jobId
    
    User->>EV: get_status()
    EV-->>User: "success"
    
    User->>EV: get_results()
    EV-->>User: evaluation_results
```

Sources: [ragaai_catalyst/dataset.py](), [ragaai_catalyst/evaluation.py](), [ragaai_catalyst/synthetic_data_generation.py]()

### Example: RAG System Evaluation

```python
# Initialize components
dataset = Dataset(project_name="rag_project")

# Step 1: Create dataset from RAG responses
schema_mapping = {
    'Query': 'user_query',
    'Response': 'llm_response',
    'Context': 'retrieved_context'
}
dataset.create_from_csv(
    csv_path="rag_outputs.csv", 
    dataset_name="rag_evaluation", 
    schema_mapping=schema_mapping
)

# Step 2: Add evaluation metrics
evaluation = Evaluation(
    project_name="rag_project", 
    dataset_name="rag_evaluation"
)
metrics = [
    {
        "name": "Hallucination",
        "column_name": "hallucination_score",
        "config": {
            "provider": "openai",
            "model": "gpt-4"
        },
        "schema_mapping": {
            "Query": "user_query",
            "Response": "llm_response",
            "Context": "retrieved_context"
        }
    },
    {
        "name": "Context Relevancy",
        "column_name": "relevancy_score",
        "config": {
            "provider": "openai",
            "model": "gpt-4"
        },
        "schema_mapping": {
            "Query": "user_query",
            "Context": "retrieved_context"
        }
    }
]
evaluation.add_metrics(metrics)

# Step 3: Retrieve and analyze results
status = evaluation.get_status()
if status == "success":
    results = evaluation.get_results()
    
    # Calculate average scores
    avg_hallucination = results["hallucination_score"].mean()
    avg_relevancy = results["relevancy_score"].mean()
    
    print(f"Average Hallucination Score: {avg_hallucination}")
    print(f"Average Context Relevancy: {avg_relevancy}")
```

## Data and Job Flow

The following diagram illustrates how data flows through the Dataset and Evaluation system:

```mermaid
graph TD
    InputData["Input Data\n(CSV/JSONL/DataFrame)"] --> DatasetCreation["Dataset Creation"]
    DatasetCreation --> SchemaMapping["Schema Mapping"]
    SchemaMapping --> JobSubmission["Job Submission"]
    JobSubmission --> JobMonitoring["Job Monitoring"]
    JobMonitoring --> Dataset["Dataset in RagaAI"]
    
    Dataset --> MetricDefinition["Metric Definition"]
    MetricDefinition --> EvaluationJobSubmission["Evaluation Job Submission"]
    EvaluationJobSubmission --> EvaluationJobMonitoring["Evaluation Job Monitoring"]
    EvaluationJobMonitoring --> EvaluationResults["Evaluation Results"]
    
    SyntheticData["Synthetic Data Generation"] --> InputData
    SyntheticData --> Dataset
```

Sources: [ragaai_catalyst/dataset.py](), [ragaai_catalyst/evaluation.py]()

## Key Concepts

| Concept | Description |
|---------|-------------|
| Dataset | A collection of data with a defined schema, used for LLM evaluation |
| Schema Mapping | Maps columns in input data to schema elements in RagaAI Catalyst |
| Evaluation Metric | A measure of LLM performance, such as hallucination or faithfulness |
| Job Status | The current state of an asynchronous operation (in_progress, success, failed) |
| Synthetic Data | Artificially generated data used for testing and evaluation |

## Summary

The Dataset and Evaluation components of RagaAI Catalyst provide powerful capabilities for:

1. Creating and managing datasets from various data sources
2. Evaluating LLM performance using a comprehensive set of metrics
3. Generating synthetic data for testing and evaluation purposes
4. Analyzing evaluation results to improve LLM applications

These components can be combined to create end-to-end workflows for developing, testing, and improving LLM-based systems.

For more information on related topics, see:
- [Core Tracing System](#2) for details on tracing LLM calls and agent behavior
- [Synthetic Data Generation](#3.1) for deeper coverage of synthetic data capabilities
- [LLM Evaluation](#3.2) for advanced evaluation techniques and metrics

---

