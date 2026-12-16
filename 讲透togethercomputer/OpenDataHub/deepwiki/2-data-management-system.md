<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenDataHub · page 2 Data Management System · fetched 2026-12-02 -->

# Data Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/unified_basic.yaml](data/unified_basic.yaml)
- [data/unified_cuad.yaml](data/unified_cuad.yaml)
- [data/unified_flan.yaml](data/unified_flan.yaml)
- [data/unified_joke_explanations.yaml](data/unified_joke_explanations.yaml)
- [data/unified_ni.yaml](data/unified_ni.yaml)
- [data/unified_p3.yaml](data/unified_p3.yaml)

</details>



## Purpose and Scope

The Data Management System in OpenDataHub is responsible for organizing, structuring, and processing datasets used for training language models. This system provides a consistent framework for defining, categorizing, and maintaining training data, which is essential for building effective chat bots. This page explains how datasets are organized, the standard structure of dataset definitions, supported formats, and how datasets are utilized in the training process.

For information about how these datasets are mixed and used in model training, see [Training System](#3) and [Dataset Mixing](#3.3).

## Data Model Overview

```mermaid
graph TD
    subgraph "Data Management System"
        A["Training Set"] -->|"composed of"| B["Data Slices"]
        B -->|"defined by"| C["YAML Files"]
        B -->|"contains"| D["Input/Output Pairs"]
        C -->|"specifies"| E["Metadata"]
        C -->|"specifies"| F["Data Source"]
        C -->|"specifies"| G["Task Type"]
        
        H["training.yaml"] -->|"defines weights for"| B
    end
    
    subgraph "External Systems"
        I["Training System"] -->|"uses"| A
        B -->|"stored in"| J["data/ Directory"]
    end
```

*Diagram: Data Management System Overview*

Sources: [README.md:11-26]()

In OpenDataHub, the data model follows a hierarchical structure:

1. **Training Set**: The complete collection of data used to train a model
2. **Data Slices**: Individual datasets that make up the training set
3. **Input/Output Pairs**: The actual training examples within each slice

Each data slice corresponds to one file in the `data/` directory and is defined by a YAML file that contains metadata about the dataset, including its source, format, and task type. The `training.yaml` file defines how these slices are weighted and combined during training.

Sources: [README.md:11-26](), [data/unified_ni.yaml](), [data/unified_p3.yaml]()

## Dataset YAML Structure

Each dataset in the OpenDataHub system is defined by a YAML file with a consistent structure. Below is a table showing the common fields found in dataset definition files:

| Field | Description | Example |
|-------|-------------|---------|
| `pretty_name` | Human-readable name of the dataset | "NI in dialogue" |
| `license` | License under which the dataset is available | "apache-2.0" |
| `language` | Language(s) of the dataset content | "en" |
| `multilinguality` | Whether the dataset contains multiple languages | "monolingual" |
| `download_link` | URL to download the dataset | Google Drive link |
| `source` | Original source of the dataset | HuggingFace dataset link |
| `processed_by` | Person who processed the dataset | "Jue" |
| `task_types` | Category/type of the dataset | "dialogue" |
| `description` | Format description or other notes | "\<human\>: xxxx\n\<bot\>: yyyy" |

```mermaid
classDiagram
    class DatasetYAML {
        pretty_name: String
        license: String[]
        language: String[]
        multilinguality: String[]
        download_link: String[]
        source: String[]
        processed_by: String[]
        task_types: String[]
        description: String[]
    }
```

*Diagram: Dataset YAML Structure*

Sources: [data/unified_ni.yaml](), [data/unified_p3.yaml](), [data/unified_flan.yaml](), [data/unified_basic.yaml](), [data/unified_cuad.yaml](), [data/unified_joke_explanations.yaml]()

## Supported Data Formats

The Data Management System supports several formats for providing training data:

```mermaid
graph TD
    A["Data Formats"] --> B["IOPairs"]
    A --> C["Text"]
    A --> D["HuggingFace"]
    A --> E["OpenAIJsonl"]
    
    B -->|"Format"| B1["Collection of input/output pairs"]
    C -->|"Format"| C1["Collection of pure text strings"]
    D -->|"Format"| D1["Link to HuggingFace dataset"]
    E -->|"Format"| E1["Link to OpenAI jsonl format file"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

*Diagram: Supported Data Formats*

Sources: [README.md:27-59]()

### IOPairs Format

The IOPairs format provides explicit input-output pairs:

```yaml
IOPairs:
- input: INPUT TEXT STRING
  output: OUTPUT TEXT STRING
- input: INPUT TEXT STRING
  output: OUTPUT TEXT STRING
...
```

### Text Format

The Text format provides pure text content:

```yaml
Text:
- text: TEXT STRING
- text: TEXT STRING
...
```

### HuggingFace Format

The HuggingFace format specifies a link to a dataset hosted on HuggingFace:

```yaml
HuggingFace:
- link: LINK TO YOUR DATASET
```

### OpenAIJsonl Format

The OpenAIJsonl format specifies a link to a dataset in OpenAI's jsonl format:

```yaml
OpenAIJsonl:
- link: LINK TO YOUR DATASET
```

Sources: [README.md:27-59]()

## Dataset Categories

```mermaid
graph TD
    A["Dataset Categories"] --> B["Dialogue Datasets"]
    A --> C["Instruction-tuning Datasets"]
    A --> D["Language-modeling Datasets"]
    
    B --> B1["Human-Bot Conversations"]
    B --> B2["<human>: xxxx\n<bot>: yyyy Format"]
    
    C --> C1["Task-specific Instructions"]
    C --> C2["General Instructions"]
    
    D --> D1["Pre-training Data"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

*Diagram: Dataset Categories*

Sources: [data/unified_ni.yaml](), [data/unified_p3.yaml](), [data/unified_flan.yaml](), [data/unified_basic.yaml](), [data/unified_cuad.yaml](), [data/unified_joke_explanations.yaml]()

The OpenDataHub organizes datasets into several categories based on their intended use:

1. **Dialogue Datasets**: Conversational data formatted as exchanges between a human and a bot. These typically follow the format `<human>: xxxx\n<bot>: yyyy`. Examples include:
   - Basic Instructions (`unified_basic.yaml`)
   - Joke Explanations (`unified_joke_explanations.yaml`)
   - Contract Understanding (`unified_cuad.yaml`)

2. **Instruction-tuning Datasets**: Data designed to teach the model to follow instructions. Examples include:
   - Natural Instructions (NI) (`unified_ni.yaml`)
   - Flan (`unified_flan.yaml`)
   - P3 (`unified_p3.yaml`)

3. **Language-modeling Datasets**: Data used for general language modeling capabilities.

For more detailed information about specific dataset categories and their purposes, see [Dataset Categories](#2.2).

Sources: [data/unified_ni.yaml](), [data/unified_p3.yaml](), [data/unified_flan.yaml](), [data/unified_basic.yaml](), [data/unified_cuad.yaml](), [data/unified_joke_explanations.yaml]()

## Data Integration with Training

```mermaid
flowchart LR
    subgraph "Data Management System"
        A["Dataset YAML Files"]
        B["Data Slices"]
    end
    
    subgraph "Training System"
        C["training.yaml"]
        D["Mixture Configuration"]
        E["Training Process"]
    end
    
    A -->|"defines"| B
    B -->|"used in"| D
    C -->|"specifies"| D
    D -->|"controls"| E
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

*Diagram: Data Integration with Training*

Sources: [README.md:60-75]()

The Data Management System integrates with the Training System through the `training.yaml` file, which specifies:

1. **Training hyperparameters**: Learning rate, momentum, etc.
2. **Mixture configuration**: How different datasets (slices) are weighted in the training mix

Example `training.yaml` configuration:

```yaml
Training:
  - lr: 0.0001
  - momentum: 0.99
Mixture:
  - pile: 0.5
  - soda: 0.5
```

In this example, the `pile` and `soda` datasets are each weighted at 50% in the training mix. The Data Management System provides these datasets as defined in their respective YAML files, and the Training System consumes them according to the specified weights.

For more detailed information about how datasets are mixed during training, see [Dataset Mixing](#3.3).

Sources: [README.md:60-75]()

## Dataset Contribution Flow

```mermaid
flowchart TD
    A["User/Contributor"] -->|"identifies data need"| B["Create Dataset YAML"]
    B -->|"specifies"| C["Dataset Metadata"]
    B -->|"provides"| D["Data Format"]
    B -->|"defines"| E["Task Type"]
    B -->|"adds to"| F["data/ Directory"]
    F -->|"creates"| G["Pull Request"]
    G -->|"triggers"| H["Model Training"]
    H -->|"produces"| I["Improved Model"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

*Diagram: Dataset Contribution Flow*

Sources: [README.md:77-99]()

OpenDataHub encourages community contributions to improve the model through the addition of new datasets. The contribution process is as follows:

1. A contributor identifies a need for additional data (e.g., to fix a "bug" in the model's behavior)
2. The contributor creates a dataset YAML file specifying metadata, format, and task type
3. The dataset is added to the `data/` directory
4. The contributor creates a pull request
5. Upon review and approval, the pull request triggers model training
6. The resulting improved model is made available through the API

For more detailed information about the contribution workflow, see [Contribution Workflow](#5).

Sources: [README.md:77-99]()

## File Structure Map

```mermaid
graph TD
    subgraph "Repository Structure"
        A["OpenDataHub Repository"] --> B["data/ Directory"]
        A --> C["training.yaml"]
        A --> D["training_log/"]
        A --> E["model.yaml"]
        
        B --> F["unified_ni.yaml"]
        B --> G["unified_p3.yaml"]
        B --> H["unified_flan.yaml"]
        B --> I["unified_basic.yaml"]
        B --> J["unified_cuad.yaml"]
        B --> K["unified_joke_explanations.yaml"]
        B --> L["...other dataset files"]
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

*Diagram: Repository File Structure*

Sources: [README.md:3-5]()

The dataset files are organized in the `data/` directory, with each file representing a data slice. The `training.yaml` file specifies how these slices are combined during training. After training, the `training_log/` directory contains logs of the training process, and the `model.yaml` file points to the trained model.

Sources: [README.md:3-5]()

## Summary

The Data Management System in OpenDataHub provides a structured approach to organizing, defining, and utilizing datasets for training language models. Key aspects of this system include:

1. **Dataset Definition**: YAML files that define metadata, source, format, and task type
2. **Data Formats**: Support for various formats including IOPairs, Text, HuggingFace, and OpenAIJsonl
3. **Dataset Categories**: Organization into dialogue, instruction-tuning, and language-modeling categories
4. **Integration with Training**: Dataset weighting and mixing through the `training.yaml` configuration
5. **Contribution Flow**: Process for community contributions to improve the model through new datasets

This system provides the foundation for the data-centric approach of OpenDataHub, enabling continuous improvement of models through structured data management.

---

