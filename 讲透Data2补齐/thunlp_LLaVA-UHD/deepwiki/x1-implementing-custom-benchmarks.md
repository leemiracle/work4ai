<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLaVA-UHD · extra page Implementing Custom Benchmarks · fetched 2026-11-22 -->

# Implementing Custom Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VLMEvalKit/docs/en/advanced_guides/Development.md](VLMEvalKit/docs/en/advanced_guides/Development.md)

</details>



This document explains how to implement custom benchmark datasets in VLMEvalKit. A benchmark in VLMEvalKit is organized as a dataset class that defines the evaluation data structure, prompt formatting, and metric calculation logic.

For information about integrating new VLMs into the framework, see [Integrating New VLMs](#3.5.2). For an overview of VLMEvalKit's architecture, see [Architecture and Design](#3.2).

## Benchmark Architecture Overview

VLMEvalKit organizes benchmarks as dataset classes that inherit from `ImageBaseDataset`. Each benchmark must implement two core methods that define how samples are formatted for inference and how predictions are evaluated.

```mermaid
graph TB
    subgraph "VLMEvalKit Core"
        RUN["run.py<br/>Evaluation Orchestrator"]
        REGISTRY["config.py<br/>supported_VLM registry"]
    end
    
    subgraph "Dataset Base Classes"
        BASE["ImageBaseDataset<br/>vlmeval/dataset/image_base.py"]
        MCQ["ImageMCQDataset<br/>Multi-choice questions"]
        VQA["ImageVQADataset<br/>Visual QA"]
    end
    
    subgraph "Custom Benchmark Implementation"
        CUSTOM["CustomDataset<br/>Your benchmark class"]
        TSV["benchmark.tsv<br/>Data file"]
        BUILD["build_prompt(line)<br/>Format input"]
        EVAL["evaluate(eval_file)<br/>Calculate metrics"]
    end
    
    subgraph "Evaluation Pipeline"
        DOWNLOAD["Dataset Download<br/>DATASET_URL → $LMUData"]
        INFERENCE["Model Inference<br/>generate_inner()"]
        EXTRACT["Answer Extraction"]
        METRICS["Metric Calculation"]
    end
    
    RUN --> REGISTRY
    RUN --> DOWNLOAD
    
    BASE --> MCQ
    BASE --> VQA
    BASE --> CUSTOM
    
    CUSTOM --> BUILD
    CUSTOM --> EVAL
    CUSTOM --> TSV
    
    DOWNLOAD --> TSV
    TSV --> BUILD
    BUILD --> INFERENCE
    INFERENCE --> EXTRACT
    EXTRACT --> EVAL
    EVAL --> METRICS
    
    style CUSTOM fill:#e1f5ff
    style BUILD fill:#fff4e1
    style EVAL fill:#fff4e1
```

**Diagram: Custom Benchmark Integration Architecture**

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-57]()

## Dataset Class Structure

All benchmarks in VLMEvalKit inherit from `ImageBaseDataset` and must define specific class attributes and implement two mandatory methods:

```mermaid
classDiagram
    class ImageBaseDataset {
        +TYPE: str
        +DATASET_URL: dict
        +DATASET_MD5: str
        +build_prompt(line) dict
        +evaluate(eval_file, **judge_kwargs) dict|DataFrame
        #message_to_promptimg(message, dataset)
        #load(eval_file) DataFrame
    }
    
    class ImageMCQDataset {
        +TYPE = "MCQ"
        +build_prompt(line) dict
        +evaluate(eval_file, **judge_kwargs) dict
    }
    
    class ImageVQADataset {
        +TYPE = "VQA"
        +build_prompt(line) dict
        +evaluate(eval_file, **judge_kwargs) dict
    }
    
    class CustomBenchmark {
        +TYPE: str
        +DATASET_URL: dict
        +DATASET_MD5: str
        +build_prompt(line) dict
        +evaluate(eval_file, **judge_kwargs) dict
    }
    
    ImageBaseDataset <|-- ImageMCQDataset
    ImageBaseDataset <|-- ImageVQADataset
    ImageBaseDataset <|-- CustomBenchmark
```

**Diagram: Dataset Class Hierarchy**

### Required Class Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `TYPE` | `str` | Dataset type identifier (e.g., "MCQ", "VQA", "Y/N") |
| `DATASET_URL` | `dict` | Download URL for the TSV file |
| `DATASET_MD5` | `str` | MD5 checksum for dataset integrity verification |

### Required Methods

| Method | Input | Output | Purpose |
|--------|-------|--------|---------|
| `build_prompt(line)` | `int` or `pd.Series` | `list[dict]` | Format sample into multi-modal message |
| `evaluate(eval_file, **judge_kwargs)` | `str` (file path) | `dict` or `pd.DataFrame` | Calculate benchmark metrics |

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:7-11](), [VLMEvalKit/docs/en/advanced_guides/Development.md:54-57]()

## Step 1: Preparing the TSV File

Benchmarks are organized as single TSV (tab-separated values) files. The TSV file must be uploaded to a downloadable location, and the URL is specified in the `DATASET_URL` class attribute. During inference, the file is automatically downloaded to `$LMUData` (default: `$HOME/LMUData`).

### TSV File Format

The TSV file structure varies by benchmark type. Below are the mandatory and optional fields:

#### Mandatory Fields

| Field | Type | Description |
|-------|------|-------------|
| `index` | `int` | Unique identifier for each sample |
| `image` | `str` | Base64-encoded image data |
| `question` | `str` | The question text |
| `answer` | `str` | Ground truth answer (not required for test splits) |

#### Optional Fields

| Field | Type | Use Case |
|-------|------|----------|
| `image_path` | `str` | Alternative to base64 encoding |
| `hint` | `str` | Additional context for the question |
| `multi-choice options` | `str` | Options for multiple-choice questions |
| `category` | `str` | Primary category label |
| `l2-category` | `str` | Secondary category label |
| `split` | `str` | Dataset split identifier (train/dev/test) |

### Field Requirements by Dataset Type

| Dataset Type | index | image | image_path | question | hint | options | answer | category | l2-category | split |
|--------------|-------|-------|------------|----------|------|---------|--------|----------|-------------|-------|
| **MCQ (MMBench)** | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **VQA (TextVQA)** | ✓ | ✓ | | ✓ | | | ✓ | | | |
| **Y/N (MME)** | ✓ | ✓ | | ✓ | | | ✓ | ✓ | | |
| **Caption (COCO)** | ✓ | ✓ | | | | | ✓ | | | |
| **Complex (MMMU)** | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ |

### Image Encoding Utilities

VLMEvalKit provides utilities in `vlmeval/smp/vlm.py` for handling image encoding:

```python
# Encoding methods
encode_image_to_base64()              # PIL.Image → base64 string
encode_image_file_to_base64()         # file path → base64 string

# Decoding methods
decode_base64_to_image()              # base64 string → PIL.Image
decode_base64_to_image_file()         # base64 string → file path
```

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:14-47]()

## Step 2: Implementing build_prompt()

The `build_prompt(line)` method converts a TSV row into a multi-modal message that VLMs can process. This method is called during inference for each sample.

### Method Signature

```python
def build_prompt(self, line):
    """
    Args:
        line: int (sample index) or pd.Series (TSV row)
    
    Returns:
        list[dict]: Multi-modal message in format:
            [
                dict(type='image', value=IMAGE_PATH),
                dict(type='text', value=PROMPT_TEXT)
            ]
    """
```

### Multi-Modal Message Format

The output must be a list of dictionaries with the following structure:

| Key | Value Options | Description |
|-----|---------------|-------------|
| `type` | `"image"` or `"text"` | Message component type |
| `value` | For `"image"`: file path or URL<br/>For `"text"`: string | Component content |

### Message Construction Flow

```mermaid
flowchart LR
    TSV["TSV Row<br/>pd.Series"]
    PARSE["Parse Fields<br/>index, question, image, etc."]
    IMAGE["Image Component<br/>type='image'<br/>value=IMAGE_PTH"]
    TEXT["Text Component<br/>type='text'<br/>value=PROMPT"]
    MSG["Multi-Modal Message<br/>list[dict]"]
    
    TSV --> PARSE
    PARSE --> IMAGE
    PARSE --> TEXT
    IMAGE --> MSG
    TEXT --> MSG
    
    style MSG fill:#e1f5ff
```

**Diagram: build_prompt() Data Flow**

### Example Implementation Patterns

#### Simple VQA Format
```python
# Input: single image + question
# Output: [image, text]
msg = [
    dict(type='image', value=image_path),
    dict(type='text', value=question)
]
```

#### Multiple Choice Format
```python
# Input: image + question + options
# Output: [image, formatted text with options]
prompt = f"{question}\nA. {opt_a}\nB. {opt_b}\nC. {opt_c}\nD. {opt_d}"
msg = [
    dict(type='image', value=image_path),
    dict(type='text', value=prompt)
]
```

#### Interleaved Format
```python
# Input: text, image1, text, image2, text
# Output: interleaved sequence
msg = [
    dict(type='text', value=context_1),
    dict(type='image', value=image_1),
    dict(type='text', value=context_2),
    dict(type='image', value=image_2),
    dict(type='text', value=question)
]
```

The default implementation in `ImageBaseDataset` can be reused for standard benchmarks. Custom implementations are only needed when the benchmark requires special prompt formatting.

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:9](), [VLMEvalKit/docs/en/advanced_guides/Development.md:48-51]()

## Step 3: Implementing evaluate()

The `evaluate(eval_file, **judge_kwargs)` method calculates benchmark metrics from model predictions. This method is called after all samples have been processed by the VLM.

### Method Signature

```python
def evaluate(self, eval_file, **judge_kwargs):
    """
    Args:
        eval_file: str - Path to predictions file ({model}_{dataset}.xlsx)
        **judge_kwargs: dict - Evaluation configuration:
            - model: str - Judge model name (for LLM-based evaluation)
            - nproc: int - Number of API threads
            - verbose: bool - Logging verbosity
    
    Returns:
        dict or pd.DataFrame - Benchmark metrics
    """
```

### Evaluation Pipeline

```mermaid
flowchart TB
    PRED["Prediction File<br/>{model}_{dataset}.xlsx"]
    LOAD["Load Predictions<br/>self.load(eval_file)"]
    DF["DataFrame Columns:<br/>index, question, answer,<br/>prediction, category"]
    
    subgraph "Evaluation Methods"
        EXACT["Exact Matching<br/>MCQ, Y/N tasks"]
        JUDGE["LLM Judge<br/>Open-ended VQA"]
        CUSTOM["Custom Metrics<br/>Task-specific"]
    end
    
    RESULTS["Metrics Dictionary<br/>or DataFrame"]
    
    PRED --> LOAD
    LOAD --> DF
    
    DF --> EXACT
    DF --> JUDGE
    DF --> CUSTOM
    
    EXACT --> RESULTS
    JUDGE --> RESULTS
    CUSTOM --> RESULTS
    
    style DF fill:#fff4e1
    style RESULTS fill:#e1f5ff
```

**Diagram: evaluate() Execution Flow**

### Prediction File Structure

The `eval_file` parameter points to an Excel file containing VLM predictions. Load it using:

```python
data = self.load(eval_file)  # Returns pd.DataFrame
```

The DataFrame contains these columns:

| Column | Type | Description |
|--------|------|-------------|
| `index` | `int` | Sample identifier from TSV |
| `question` | `str` | Original question text |
| `answer` | `str` | Ground truth answer |
| `prediction` | `str` | VLM's generated response |
| `category` | `str` | Sample category (if applicable) |

### Evaluation Method Selection

The evaluation approach depends on the task type:

#### Exact Matching (Rule-Based)

Used for structured outputs like multiple-choice or yes/no questions:

```python
# Example: Multiple-choice accuracy
correct = (data['prediction'] == data['answer']).sum()
accuracy = correct / len(data) * 100
return {'Overall': accuracy}
```

#### LLM-Based Judging

Used for open-ended responses requiring semantic understanding:

```python
# Example: Using judge_kwargs for LLM evaluation
judge_model = judge_kwargs.get('model', 'gpt-4-turbo')
nproc = judge_kwargs.get('nproc', 4)

# Call judge model API to score predictions
scores = self.llm_judge(data, model=judge_model, nproc=nproc)
return {'Average_Score': scores.mean()}
```

#### Category-Wise Metrics

Return detailed breakdowns by category:

```python
# Example: Per-category accuracy
results = {}
for category in data['category'].unique():
    subset = data[data['category'] == category]
    acc = (subset['prediction'] == subset['answer']).mean() * 100
    results[category] = acc

results['Overall'] = (data['prediction'] == data['answer']).mean() * 100
return results
```

### Return Format

The method should return metrics as either:

1. **Dictionary**: `{'metric_name': value, ...}`
2. **DataFrame**: Organized results table for complex breakdowns

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:10-11](), [VLMEvalKit/docs/en/advanced_guides/Development.md:52-57]()

## Complete Implementation Example

Below is the complete workflow for implementing a custom benchmark, showing how the dataset class integrates with VLMEvalKit's evaluation pipeline:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant TSV as benchmark.tsv
    participant Class as CustomDataset
    participant Run as run.py
    participant VLM as VLM.generate_inner()
    participant Eval as evaluate()
    
    Note over Dev,Class: Implementation Phase
    Dev->>TSV: 1. Create TSV with required fields
    Dev->>Class: 2. Define DATASET_URL, DATASET_MD5
    Dev->>Class: 3. Implement build_prompt(line)
    Dev->>Class: 4. Implement evaluate(eval_file)
    
    Note over Run,Eval: Execution Phase
    Run->>TSV: 5. Download from DATASET_URL
    Run->>Class: 6. Instantiate dataset
    
    loop For each sample
        Run->>Class: 7. Call build_prompt(index)
        Class-->>Run: Return multi-modal message
        Run->>VLM: 8. Call generate_inner(message)
        VLM-->>Run: Return prediction
    end
    
    Run->>Run: 9. Save predictions to .xlsx
    Run->>Eval: 10. Call evaluate(eval_file)
    Eval-->>Run: 11. Return metrics dict
    
    Note over Run: Output results
```

**Diagram: End-to-End Custom Benchmark Execution**

### Implementation Checklist

| Step | Component | Required Actions |
|------|-----------|------------------|
| 1 | **TSV File** | Create with mandatory fields (`index`, `image`, `question`, `answer`) |
| 2 | **Class Definition** | Inherit from `ImageBaseDataset` or reuse `ImageMCQDataset`/`ImageVQADataset` |
| 3 | **Class Attributes** | Set `TYPE`, `DATASET_URL`, `DATASET_MD5` |
| 4 | **build_prompt()** | Implement or reuse from parent class |
| 5 | **evaluate()** | Implement metric calculation logic |
| 6 | **Upload** | Host TSV at downloadable URL or submit to maintainers |
| 7 | **Testing** | Run evaluation with sample VLM to verify functionality |

### Dataset Registration

After implementation, register the dataset in VLMEvalKit's configuration:

1. Add the dataset class to `vlmeval/dataset/`
2. Import in `vlmeval/dataset/__init__.py`
3. The dataset becomes available via `run.py --data CustomBenchmark`

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:1-57]()

## Integration with Answer Extraction

The evaluation pipeline includes an answer extraction step between inference and metric calculation. The framework supports two extraction methods:

```mermaid
graph TB
    PRED["VLM Prediction<br/>Raw text output"]
    
    subgraph "Answer Extraction"
        TYPE{"Task Type"}
        EXACT["Exact Match Extraction<br/>Extract A/B/C/D or Yes/No"]
        LLM["LLM-Based Extraction<br/>Parse free-form response"]
    end
    
    EXTRACTED["Extracted Answer"]
    EVALUATE["evaluate() Method"]
    METRICS["Benchmark Metrics"]
    
    PRED --> TYPE
    TYPE -->|"MCQ, Y/N"| EXACT
    TYPE -->|"VQA, Caption"| LLM
    
    EXACT --> EXTRACTED
    LLM --> EXTRACTED
    
    EXTRACTED --> EVALUATE
    EVALUATE --> METRICS
    
    style EXTRACTED fill:#fff4e1
    style METRICS fill:#e1f5ff
```

**Diagram: Answer Extraction Integration**

The extraction logic is handled automatically by VLMEvalKit based on the dataset `TYPE` attribute. The `evaluate()` method receives pre-extracted answers in the prediction DataFrame.

For details on answer extraction configuration, see [Evaluation Methods](#3.6).

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:10-11](), [VLMEvalKit/docs/en/advanced_guides/Development.md:56-57]()

## Example Reference Implementations

VLMEvalKit includes multiple benchmark implementations that can serve as references:

| Benchmark Type | Example Datasets | Key Features |
|----------------|------------------|--------------|
| **Multiple Choice** | MMBench, CCBench, SEEDBench | Reuses `ImageMCQDataset`, exact matching evaluation |
| **Yes/No** | MME | Binary classification, per-category metrics |
| **VQA** | TextVQA, OCRVQA | Open-ended responses, LLM-based judging |
| **Complex Multi-Image** | MMMU | Interleaved inputs, multi-field prompts |
| **Caption** | COCO_VAL | Generation task, reference-based metrics |

For a concrete example of implementing a complex benchmark, see the Math-Vision Benchmark pull request referenced in the development documentation at [VLMEvalKit/docs/en/advanced_guides/Development.md:5]().

Sources: [VLMEvalKit/docs/en/advanced_guides/Development.md:5](), [VLMEvalKit/docs/en/advanced_guides/Development.md:20-35]()

---

