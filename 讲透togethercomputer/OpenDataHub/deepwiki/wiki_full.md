# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

OpenDataHub is a repository framework designed for training, improving, and deploying open-source chat bots. This document provides a high-level overview of the repository structure, components, and workflows. The system enables community-driven improvement of dialogue models through structured data management, configurable training pipelines, and well-defined contribution processes.

For detailed information about specific components, please refer to:
- [Data Management System](#2)
- [Training System](#3) 
- [Model Deployment and Versioning](#4)
- [Contribution Workflow](#5)

Sources: [README.md:1-3]()

## System Architecture

OpenDataHub is organized around four core integrated systems that work together to create and improve dialogue models:

```mermaid
graph TD
    subgraph "OpenDataHub System Architecture"
        DM["Data Management System"] --> TS["Training System"]
        TS --> MDV["Model Deployment and Versioning"]
        CW["Contribution Workflow"] --> DM
        CW -.-> TS
        CW -.-> MDV
    end
```

**Data Management System** handles dataset organization, formatting, and preparation for training.

**Training System** configures and executes model training using the prepared datasets.

**Model Deployment and Versioning** tracks trained models and makes them available through APIs.

**Contribution Workflow** enables community members to improve models by reporting issues and contributing data.

Sources: [README.md:3-9]()

## Repository Structure

The repository is structured around several key files and directories that correspond to the main components:

| Component | Location | Purpose |
|-----------|----------|---------|
| Datasets | `data/*.yaml` | YAML files defining training data slices |
| Training Configuration | `training.yaml` | Defines hyperparameters and dataset mixture weights |
| Training Log | `training_log` | Contains records of training runs |
| Model Reference | `model.yaml` | Points to the trained model and API endpoints |
| Specialized Versions | Different branches | Contains task-specific adaptations of the bot |

Sources: [README.md:3-7](), [README.md:96-97]()

## Data Management

OpenDataHub uses a slice-based approach to data management. Each "slice" corresponds to a YAML file in the `data` directory and represents a dataset used for training.

```mermaid
graph TD
    subgraph "Data Management Architecture"
        DF["data/"] --> DS1["pile.yaml"]
        DF --> DS2["soda.yaml"]
        DF --> DSN["...other datasets"]
        
        DS1 & DS2 & DSN --> TY["training.yaml"]
        
        subgraph "Dataset Format Options"
            F1["IOPairs Format"]
            F2["Text Format"]
            F3["HuggingFace Dataset"]
            F4["OpenAI JSONL Format"]
        end
    end
```

Multiple data formats are supported:
1. **IOPairs** - Direct input/output text pairs
2. **Text** - Pure text sequences
3. **HuggingFace** - External datasets from HuggingFace
4. **OpenAI JSONL** - Datasets in OpenAI's fine-tuning format

See [Dataset Structure and Formats](#2.1) for comprehensive details on supported formats.

Sources: [README.md:11-59]()

## Training System

The training system takes the datasets specified in the `data` directory and trains models according to the configuration in `training.yaml`.

```mermaid
graph LR
    subgraph "Training Workflow"
        D["data/*.yaml"] --> T["training.yaml"]
        T --> TP["Training Process"]
        TP --> TL["training_log"]
        TP --> M["model.yaml"]
    end
```

The `training.yaml` file defines key parameters:
- Learning rate and optimization settings
- Dataset mixture weights (how much each dataset contributes)
- Model architecture and training configuration

After training, results are recorded in `training_log`, and the resulting model is referenced in `model.yaml`.

For more detailed information about training configurations and parallelization strategies, see [Training System](#3).

Sources: [README.md:61-75]()

## Contribution Mechanisms

OpenDataHub is designed as a community-driven project with three main methods of contribution:

```mermaid
flowchart TD
    subgraph "Contribution Workflow"
        U["User"] --> C{"Contribution Type"}
        
        C -->|"Finding Bugs"| FB["Open Issue"]
        FB --> FBD["Describe input/output/expected"]
        
        C -->|"Fixing Bugs"| FF["Add data to fix issue"]
        FF --> PR["Create Pull Request"]
        
        C -->|"Specialization"| S["Create Branch"]
        S --> TS["Task-Specific Bot Development"]
        
        PR --> T["Training Triggered"]
        T --> M["Model Updated"]
    end
```

1. **Finding Bugs**: Users identify issues with the model's behavior and report them through GitHub issues
2. **Fixing Bugs**: Contributors add training data to address specific issues
3. **Specialization**: Contributors can create specialized versions of the bot for specific tasks

Each contribution that modifies training data triggers a new training run, potentially improving model performance.

See [Contribution Workflow](#5) for a detailed explanation of contribution methods.

Sources: [README.md:77-99]()

## Integration with Together API

OpenDataHub models can be deployed and accessed through the Together API, making them available for practical applications.

```mermaid
graph TD
    subgraph "Deployment Architecture"
        MY["model.yaml"] --> TM["Trained Model"]
        TM --> APE["Together API Endpoint"]
        APE --> UA["User Applications"]
    end
```

The `model.yaml` file contains information about where to find the trained model and details about any API endpoints for accessing it.

For more information about how models are versioned and deployed, see [Model Deployment and Versioning](#4).

Sources: [README.md:73-75]()

## Summary

OpenDataHub provides a comprehensive framework for creating, improving, and deploying open-source chat bots through community collaboration. The system handles the full lifecycle from data management to model deployment, with structured workflows for community contributions.

The repository structure (datasets in `data/`, configurations in `training.yaml`, results in `training_log` and `model.yaml`) provides a clear, reproducible approach to building dialogue models, while the contribution mechanisms enable continuous, community-driven improvement.

Sources: [README.md:1-99]()

---

# Page: Data Management System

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

# Page: Dataset Structure and Formats

# Dataset Structure and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/unified_basic.yaml](data/unified_basic.yaml)
- [data/unified_cuad.yaml](data/unified_cuad.yaml)
- [data/unified_flan.yaml](data/unified_flan.yaml)
- [data/unified_joke_explanations.yaml](data/unified_joke_explanations.yaml)
- [data/unified_merged_code_xp3.yaml](data/unified_merged_code_xp3.yaml)
- [data/unified_ni.yaml](data/unified_ni.yaml)
- [data/unified_p3.yaml](data/unified_p3.yaml)

</details>



This document details the technical structure of dataset definition files and data formats in the OpenDataHub system. It covers how datasets are defined, formatted, and organized for model training. For information about dataset categories, see [Dataset Categories](#2.2). For details on task-specific datasets, see [Task-Specific Datasets](#2.3).

## Dataset Definition Files

In OpenDataHub, datasets are defined using YAML files in the `data/` directory. These files contain metadata about each dataset and specify how to access the actual dataset content.

### YAML Schema

Each dataset definition follows a consistent YAML schema with these fields:

| Field | Type | Description |
|-------|------|-------------|
| `pretty_name` | string | Human-readable name for the dataset |
| `license` | array[string] | License(s) under which the dataset is available |
| `language` | array[string] | Language code(s) of the dataset content (e.g., "en") |
| `multilinguality` | array[string] | Indicates if the dataset is "monolingual" or "multilingual" |
| `download_link` | array[string] | URL(s) to download the dataset file(s) |
| `source` | array[string] | URL(s) or reference to the original dataset source |
| `processed_by` | array[string] | Name(s) of person(s) who processed the dataset |
| `task_types` | array[string] | Category/categories of tasks (e.g., "dialogue") |
| `description` | array[string] | Format specification or example of the dataset content |

```mermaid
graph TD
    subgraph "DatasetDefinitionYAML"
        def["unified_dataset.yaml"] --> pn["pretty_name: Dataset identifier"]
        def --> lic["license: Legal permissions"]
        def --> lang["language: Content language codes"]
        def --> multi["multilinguality: Language scope"]
        def --> dl["download_link: Data access URLs"]
        def --> src["source: Original data references"]
        def --> proc["processed_by: Attribution"]
        def --> task["task_types: Usage categorization"]
        def --> desc["description: Format specification"]
    end
```

Sources: [data/unified_ni.yaml](), [data/unified_p3.yaml](), [data/unified_flan.yaml](), [data/unified_basic.yaml](), [data/unified_cuad.yaml](), [data/unified_joke_explanations.yaml](), [data/unified_merged_code_xp3.yaml]()

### Example Dataset Definition

Here's an example of a dataset definition from the repository:

```yaml
pretty_name: NI in dialogue
license:
  - apache-2.0
language:
  - en
multilinguality:
  - monolingual
download_link:
  - https://drive.google.com/file/d/15n9BUIAQiQA4YoDY_-NbOmOuCPylb6OC/view?usp=share_link
source:
  - https://huggingface.co/datasets/Muennighoff/natural-instructions
processed_by:
  - Jue
task_types:
  - dialogue
description:
  - "<human>: xxxx\n<bot>: yyyy"
```

Sources: [data/unified_ni.yaml:1-17]()

## Dataset File Naming Convention

Dataset definition files follow the pattern:

```
unified_[identifier].yaml
```

Where `[identifier]` indicates the source or nature of the dataset:

```mermaid
graph TD
    subgraph "UnifiedDatasetFiles"
        dataDir["data/"] --> ni["unified_ni.yaml<br>(Natural Instructions)"]
        dataDir --> p3["unified_p3.yaml<br>(P3 Dataset)"]
        dataDir --> flan["unified_flan.yaml<br>(Flan Dataset)"]
        dataDir --> basic["unified_basic.yaml<br>(Basic Instructions)"]
        dataDir --> cuad["unified_cuad.yaml<br>(Contract Understanding)"]
        dataDir --> code["unified_merged_code_xp3.yaml<br>(Code Dataset)"]
        dataDir --> joke["unified_joke_explanations.yaml<br>(Joke Explanations)"]
    end
```

Sources: [data/unified_ni.yaml](), [data/unified_p3.yaml](), [data/unified_flan.yaml](), [data/unified_basic.yaml](), [data/unified_cuad.yaml](), [data/unified_joke_explanations.yaml](), [data/unified_merged_code_xp3.yaml]()

## Data Formats

### Human-Bot Dialogue Format

The primary format used in OpenDataHub is the human-bot dialogue format, which structures conversations as alternating turns:

```
<human>: [human message]
<bot>: [bot response]
```

This format is specified in the `description` field of all examined dataset definitions:

```yaml
description:
  - "<human>: xxxx\n<bot>: yyyy"
```

```mermaid
graph LR
    subgraph "DialogueFormatStructure"
        entry["Dialogue Entry"] --> human["Human Turn<br><human>: xxxx"]
        human --> bot["Bot Turn<br><bot>: yyyy"]
    end
```

Sources: [data/unified_ni.yaml:16-17](), [data/unified_p3.yaml:16-17](), [data/unified_flan.yaml:16-17](), [data/unified_basic.yaml:16-17](), [data/unified_cuad.yaml:16-17](), [data/unified_joke_explanations.yaml:16-17](), [data/unified_merged_code_xp3.yaml:16-17]()

### Dataset Content Access

Dataset content is referenced through the `download_link` field, which typically points to Google Drive locations where the processed files are stored.

```mermaid
graph TD
    subgraph "DatasetReferenceArchitecture"
        yaml["Dataset Definition<br>unified_*.yaml"] --> dlField["download_link Field"]
        dlField --> gdrive["Google Drive URL"]
        gdrive --> content["Dataset Content"]
    end
```

Sources: [data/unified_ni.yaml:8-9](), [data/unified_p3.yaml:8-9](), [data/unified_flan.yaml:8-9](), [data/unified_basic.yaml:8-9](), [data/unified_cuad.yaml:8-9](), [data/unified_joke_explanations.yaml:8-9](), [data/unified_merged_code_xp3.yaml:8-9]()

## Dataset Provenance

OpenDataHub tracks dataset origins through two key fields:

1. `source`: References the original dataset location
2. `processed_by`: Indicates who processed the dataset

```mermaid
graph LR
    subgraph "DatasetProvenanceTracking"
        original["Original Source<br>(source field)"] --> processing["Processing Step<br>(processed_by field)"]
        processing --> formatted["Formatted Dataset<br>(download_link field)"]
    end
```

Common dataset sources include:
- Hugging Face datasets (e.g., Natural Instructions, P3, Flan)
- Custom-created datasets

Sources: [data/unified_ni.yaml:10-13](), [data/unified_p3.yaml:10-13](), [data/unified_flan.yaml:10-13]()

## Integration with Training System

Based on the system architecture diagrams, dataset definitions integrate with the OpenDataHub training pipeline as follows:

```mermaid
graph TD
    subgraph "DatasetTrainingPipeline"
        yamlDefs["Dataset Definitions<br>(data/*.yaml)"] --> dlLinks["Download Links"]
        dlLinks --> datasetContent["Dataset Content"]
        yamlDefs --> metadata["Dataset Metadata"]
        datasetContent --> trainConfig["Training Configuration"]
        metadata --> trainConfig
        trainConfig --> trainProcess["Training Process"]
        trainProcess --> trainedModel["Trained Model"]
    end
```

Sources: Based on system overview diagrams provided in the introduction material

---

# Page: Dataset Categories

# Dataset Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/mmlu-cot.yaml](data/mmlu-cot.yaml)
- [data/ni.yaml](data/ni.yaml)
- [data/p3.yaml](data/p3.yaml)
- [data/pile.yaml](data/pile.yaml)
- [data/unified_flan.yaml](data/unified_flan.yaml)
- [data/unified_ni.yaml](data/unified_ni.yaml)
- [data/unified_p3.yaml](data/unified_p3.yaml)

</details>



This document explains the different categories of datasets used in OpenDataHub, their specific purposes, and how they're organized within the system. Dataset categories determine how data is used during model training and help organize the diverse collection of training data. For information about the overall dataset structure and formats, see [Dataset Structure and Formats](#2.1).

## Overview of Dataset Categories

In OpenDataHub, datasets are categorized based on their intended use in training language models. Each dataset is assigned to one or more categories through the `task_types` field in its YAML metadata file.

### Dataset Category Classification

```mermaid
graph TD
    subgraph yaml_config[" YAML Configuration"]
        task_field["task_types field in dataset YAML files"]
    end
    
    subgraph categories[" Dataset Categories"]
        dialogue["Dialogue Datasets"]
        instruction["Instruction-tuning Datasets"]
        language["Language-modeling Datasets"]
        cot["Chain-of-thought Datasets"]
    end
    
    task_field -->|"defines"| dialogue
    task_field -->|"defines"| instruction
    task_field -->|"defines"| language
    task_field -->|"defines"| cot
    
    dialogue -->|"example"| unified_ni["unified_ni.yaml"]
    dialogue -->|"example"| unified_p3["unified_p3.yaml"]
    dialogue -->|"example"| unified_flan["unified_flan.yaml"]
    
    instruction -->|"example"| ni["ni.yaml"]
    instruction -->|"example"| p3["p3.yaml"]
    
    language -->|"example"| pile["pile.yaml"]
    
    cot -->|"example"| mmlu["mmlu-cot.yaml"]
```

Sources: [data/unified_ni.yaml:14-15](), [data/unified_p3.yaml:14-15](), [data/unified_flan.yaml:14-15](), [data/ni.yaml:12-13](), [data/p3.yaml:12-13](), [data/pile.yaml:12-13](), [data/mmlu-cot.yaml:12-13]()

## Dialogue Datasets

Dialogue datasets contain conversational exchanges, typically in a human-bot format. These datasets are used to train models to generate appropriate responses in conversation scenarios.

### Dialogue Dataset Structure

```mermaid
graph LR
    subgraph file_system[" File System"]
        unified_ni["data/unified_ni.yaml"]
        unified_p3["data/unified_p3.yaml"]
        unified_flan["data/unified_flan.yaml"]
    end
    
    subgraph metadata[" Metadata Structure"]
        task_field["task_types: dialogue"]
        format_field["description: <human>: xxxx\n<bot>: yyyy"]
    end
    
    unified_ni -->|"contains"| task_field
    unified_p3 -->|"contains"| task_field
    unified_flan -->|"contains"| task_field
    
    unified_ni -->|"defines"| format_field
    unified_p3 -->|"defines"| format_field
    unified_flan -->|"defines"| format_field
```

Sources: [data/unified_ni.yaml:14-17](), [data/unified_p3.yaml:14-17](), [data/unified_flan.yaml:14-17]()

Dialogue datasets in OpenDataHub typically follow a consistent format with clearly marked speaker turns, using the pattern `<human>: xxxx\n<bot>: yyyy`. This standardized format allows the model to learn appropriate conversational patterns and response styles.

### Examples of Dialogue Datasets

| Dataset Name | Source | Format | YAML File |
|--------------|--------|--------|-----------|
| NI in dialogue | Muennighoff/natural-instructions | `<human>: xxxx\n<bot>: yyyy` | unified_ni.yaml |
| P3 in dialogue | Muennighoff/P3 | `<human>: xxxx\n<bot>: yyyy` | unified_p3.yaml |
| Flan in dialogue | Muennighoff/flan | `<human>: xxxx\n<bot>: yyyy` | unified_flan.yaml |

Sources: [data/unified_ni.yaml](), [data/unified_p3.yaml](), [data/unified_flan.yaml]()

## Instruction-tuning Datasets

Instruction-tuning datasets contain explicit instructions paired with desired outputs. These datasets help models learn to follow specific instructions and complete tasks as directed.

### Instruction-tuning Dataset Structure

```mermaid
graph LR
    subgraph file_system[" File System"]
        ni["data/ni.yaml"]
        p3["data/p3.yaml"]
    end
    
    subgraph metadata[" Metadata Structure"]
        task_field["task_types: instruction-tuning"]
    end
    
    ni -->|"contains"| task_field
    p3 -->|"contains"| task_field
    
    ni -->|"source"| ni_source["github.com/allenai/natural-instructions"]
    p3 -->|"source"| p3_source["huggingface.co/datasets/Muennighoff/P3"]
```

Sources: [data/ni.yaml:12-14](), [data/p3.yaml:12-14]()

Instruction-tuning datasets are critical for developing models that can understand and follow user instructions. These datasets typically present a task or instruction followed by the expected completion or response.

### Examples of Instruction-tuning Datasets

| Dataset Name | Source | YAML File |
|--------------|--------|-----------|
| Natural Instructions | allenai/natural-instructions | ni.yaml |
| P3 | Muennighoff/P3 | p3.yaml |

Sources: [data/ni.yaml](), [data/p3.yaml]()

## Language-modeling Datasets

Language-modeling datasets contain broad, diverse text data used to train models on general language patterns. These datasets help establish core language capabilities.

### Language-modeling Dataset Structure

```mermaid
graph LR
    subgraph file_system[" File System"]
        pile["data/pile.yaml"]
    end
    
    subgraph metadata[" Metadata Structure"]
        task_field["task_types: language-modeling"]
    end
    
    pile -->|"contains"| task_field
    pile -->|"source"| pile_source["huggingface.co/datasets/the_pile"]
```

Sources: [data/pile.yaml:12-14]()

Language-modeling datasets provide the foundation for a model's general language capabilities. These datasets typically include diverse text from various sources, covering a wide range of topics and styles. In OpenDataHub, The Pile is the primary language-modeling dataset used.

### Examples of Language-modeling Datasets

| Dataset Name | Source | YAML File |
|--------------|--------|-----------|
| The Pile | huggingface.co/datasets/the_pile | pile.yaml |

Sources: [data/pile.yaml]()

## Other Categories

Beyond the three main categories, OpenDataHub also includes specialized dataset categories for specific training objectives.

### Chain-of-thought Datasets

Chain-of-thought datasets focus on developing reasoning capabilities in models by showing step-by-step thought processes.

```mermaid
graph LR
    subgraph file_system[" File System"]
        mmlu["data/mmlu-cot.yaml"]
    end
    
    subgraph metadata[" Metadata Structure"]
        task_field["task_types: chain-of-thought"]
    end
    
    mmlu -->|"contains"| task_field
    mmlu -->|"source"| mmlu_source["github.com/jasonwei20/flan-2/blob/main/mmlu-cot.json"]
```

Sources: [data/mmlu-cot.yaml:12-14]()

Chain-of-thought datasets are specialized resources that train models to perform explicit reasoning steps before arriving at a final answer. This capability is particularly important for complex tasks requiring multi-step reasoning.

### Examples of Specialized Category Datasets

| Dataset Name | Category | Source | YAML File |
|--------------|----------|--------|-----------|
| MMLU-COT | Chain-of-thought | github.com/jasonwei20/flan-2 | mmlu-cot.yaml |

Sources: [data/mmlu-cot.yaml]()

## Integration with Training System

The categorization of datasets plays a crucial role in how models are trained in OpenDataHub. During the training process, datasets from different categories are mixed with specific weights to achieve balanced training.

### Dataset Category Integration with Training

```mermaid
graph TD
    subgraph yaml_files[" Dataset YAML Files"]
        unified_ni["data/unified_ni.yaml"]
        unified_p3["data/unified_p3.yaml"]
        ni["data/ni.yaml"]
        p3["data/p3.yaml"]
        pile["data/pile.yaml"]
        mmlu["data/mmlu-cot.yaml"]
    end
    
    subgraph categories[" Dataset Categories"]
        dialogue["Dialogue (task_types: dialogue)"]
        instruction["Instruction-tuning (task_types: instruction-tuning)"]
        language["Language-modeling (task_types: language-modeling)"]
        cot["Chain-of-thought (task_types: chain-of-thought)"]
    end
    
    subgraph training[" Training System"]
        mix["Dataset Mixture Configuration"]
        weights["Dataset Weights"]
        training_process["Training Process"]
    end
    
    unified_ni & unified_p3 -->|"categorized as"| dialogue
    ni & p3 -->|"categorized as"| instruction
    pile -->|"categorized as"| language
    mmlu -->|"categorized as"| cot
    
    dialogue & instruction & language & cot -->|"combined in"| mix
    mix -->|"balanced by"| weights
    weights -->|"controls"| training_process
```

Sources: [data/unified_ni.yaml](), [data/unified_p3.yaml](), [data/unified_flan.yaml](), [data/ni.yaml](), [data/p3.yaml](), [data/pile.yaml](), [data/mmlu-cot.yaml]()

The dataset categorization system in OpenDataHub enables fine-grained control over the training process. By assigning datasets to specific categories, the training system can create balanced mixtures that develop different capabilities in the resulting models. For example, dialogue datasets focus on conversational abilities, while instruction-tuning datasets develop the model's capacity to follow specific directions.

For more information about how datasets are mixed and weighted in the training process, see [Dataset Mixing](#3.3).

---

# Page: Task-Specific Datasets

# Task-Specific Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/sec-10k-10q-2015-2021.yaml](data/sec-10k-10q-2015-2021.yaml)
- [data/unified_chip2.yaml](data/unified_chip2.yaml)
- [data/unified_cot_instructions.yaml](data/unified_cot_instructions.yaml)
- [data/unified_merged_code_xp3.yaml](data/unified_merged_code_xp3.yaml)

</details>



## Purpose and Scope

This document details specialized datasets within OpenDataHub designed for specific tasks such as code generation, mathematical reasoning, and financial document analysis. Unlike general conversational datasets, these collections target particular domains to enhance model performance in specialized areas. For general dataset organization information, see [Dataset Structure and Formats](#2.1), and for broader categorization, see [Dataset Categories](#2.2).

## Overview of Task-Specific Datasets

Task-specific datasets enable models to develop expertise in particular domains by providing focused training examples. The OpenDataHub repository includes several specialized datasets covering distinct domains and capabilities:

```mermaid
graph TD
    A["Task-Specific Datasets"] --> B["Code Generation<br>(unified_merged_code_xp3)"]
    A --> C["Chain of Thought Reasoning<br>(unified_cot_instructions)"]
    A --> D["Financial Document Analysis<br>(sec-10k-10q-2015-2021)"]
    A --> E["Other Specialized Tasks<br>(unified_chip2)"]
    
    B --> B1["Programming Problems"]
    B --> B2["Code Completion"]
    
    C --> C1["Mathematical Reasoning"]
    C --> C2["Logical Problem Solving"]
    
    D --> D1["SEC Filings Analysis"]
    
    E --> E1["Domain-Specific Dialogues"]
```

Sources: [data/unified_merged_code_xp3.yaml](), [data/unified_cot_instructions.yaml](), [data/sec-10k-10q-2015-2021.yaml](), [data/unified_chip2.yaml]()

## Dataset Structure and Format

Task-specific datasets follow the same structural patterns as other datasets in OpenDataHub, with content focused on specialized domains:

```mermaid
graph LR
    subgraph "Dataset Types"
        A1["Code Generation Dataset"]
        A2["Chain of Thought Dataset"]
        A3["Financial Document Dataset"]
    end
    
    subgraph "File Structure"
        B1["YAML Metadata File"]
        B2["Content File (JSONL)"]
    end
    
    subgraph "Format Types"
        C1["Dialogue Format<br>&lt;human&gt;: xxxx<br>&lt;bot&gt;: yyyy"]
        C2["Language Modeling Format<br>(Raw Text)"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    
    B1 --> B2
    
    B1 --> B1a["task_types Field"]
    B1 --> B1b["description Field"]
    B1 --> B1c["download_link Field"]
    
    A1 --> C1
    A2 --> C1
    A3 --> C2
```

Sources: [data/unified_merged_code_xp3.yaml](), [data/unified_cot_instructions.yaml](), [data/sec-10k-10q-2015-2021.yaml]()

## Detailed Description of Task-Specific Datasets

### Code Generation Datasets

The `unified_merged_code_xp3` dataset contains programming problems and solutions in a dialogue format, enabling models to assist with software development tasks.

**Example format:**
```
<human>: Write a function to find the Fibonacci sequence.
<bot>: Here's a solution:

def fibonacci(n):
    a, b = 0, 1
    for i in range(n):
        yield a
        a, b = b, a + b
```

**Key characteristics:**
- Dialogue format with human queries and bot responses
- Contains code snippets with explanations
- Covers multiple programming languages and concepts

Source: [data/unified_merged_code_xp3.yaml]()

### Chain of Thought Datasets

The `unified_cot_instructions` dataset demonstrates step-by-step reasoning, particularly useful for mathematical and logical problem-solving.

**Example format:**
```
<human>: Calculate 15% of $80 and add it to the original amount.
<bot>: I'll solve this step by step:
1) First, calculate 15% of $80:
   15% of $80 = 0.15 × $80 = $12
2) Now add this to the original amount:
   $80 + $12 = $92
Therefore, the answer is $92.
```

**Key characteristics:**
- Contains explicit reasoning steps
- Focuses on problems requiring multi-step solutions
- Trains models to show their work rather than just final answers

Source: [data/unified_cot_instructions.yaml]()

### Financial Document Datasets

The `sec-10k-10q-2015-2021` dataset includes SEC filings to help models understand specialized financial terminology and concepts.

**Key characteristics:**
- Raw text format (language modeling)
- Contains complex financial terminology and reporting structures
- Includes SEC 10-K and 10-Q forms from 2015-2021
- Enhances model capabilities for financial analysis and understanding

Source: [data/sec-10k-10q-2015-2021.yaml]()

### Other Specialized Datasets

The `unified_chip2` dataset represents additional domain-specific dialogue data processed by Laion.

**Key characteristics:**
- Follows the dialogue format (`<human>: xxxx\n<bot>: yyyy`)
- Focuses on specialized conversational scenarios
- Enhances model capabilities in specific domains

Source: [data/unified_chip2.yaml]()

## Task-Specific Dataset Properties

The following table summarizes the key properties of task-specific datasets in OpenDataHub:

| Dataset Name | Format | Task Type | Processed By | Primary Purpose |
|--------------|--------|-----------|--------------|-----------------|
| unified_merged_code_xp3 | Dialogue | dialogue | Huu Nguyen | Code generation and programming assistance |
| unified_cot_instructions | Dialogue | dialogue | Huu Nguyen | Step-by-step reasoning and problem-solving |
| sec-10k-10q-2015-2021 | Raw Text | language-modeling | (Not specified) | Financial document understanding |
| unified_chip2 | Dialogue | dialogue | Laion | Specialized dialogue interactions |

Sources: [data/unified_merged_code_xp3.yaml](), [data/unified_cot_instructions.yaml](), [data/sec-10k-10q-2015-2021.yaml](), [data/unified_chip2.yaml]()

## Integration with Training Pipeline

Task-specific datasets contribute to model capabilities through the dataset mixing process in the training pipeline:

```mermaid
graph TD
    subgraph "Task-Specific Datasets"
        A1["unified_merged_code_xp3"]
        A2["unified_cot_instructions"]
        A3["sec-10k-10q-2015-2021"]
        A4["unified_chip2"]
    end
    
    subgraph "Training Process"
        B1["Dataset Mixing Configuration"]
        B2["Training Configuration"]
        B3["Training Run"]
    end
    
    subgraph "Resulting Model Capabilities"
        C1["Code Generation Skills"]
        C2["Step-by-Step Reasoning"]
        C3["Financial Knowledge"]
        C4["Domain-Specific Expertise"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    
    B1 --> B2
    B2 --> B3
    
    B3 --> C1
    B3 --> C2
    B3 --> C3
    B3 --> C4
```

For more information on how datasets are mixed during training, see [Dataset Mixing](#3.3).

## Task-Specific Dataset Flow

The following diagram illustrates how task-specific datasets flow through the OpenDataHub system:

```mermaid
graph LR
    subgraph "Data Sources"
        A1["Code Repositories"]
        A2["Math Problem Collections"]
        A3["SEC Database"]
        A4["Specialized Content"]
    end
    
    subgraph "Data Processing"
        B1["Format Conversion"]
        B2["Quality Filtering"]
        B3["Metadata Addition"]
    end
    
    subgraph "OpenDataHub Storage"
        C1["YAML Metadata Files"]
        C2["Dataset Content Files"]
    end
    
    subgraph "Training System"
        D1["Dataset Mixing"]
        D2["Model Training"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    
    B1 --> B2
    B2 --> B3
    
    B3 --> C1
    B3 --> C2
    
    C1 --> D1
    C2 --> D1
    
    D1 --> D2
```

This diagram shows the complete lifecycle of task-specific datasets from their original sources through processing and into the training pipeline.

Sources: [data/unified_merged_code_xp3.yaml](), [data/unified_cot_instructions.yaml](), [data/sec-10k-10q-2015-2021.yaml](), [data/unified_chip2.yaml]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/training_22_2_27.yaml](configs/training_22_2_27.yaml)
- [configs/training_22_2_28.yaml](configs/training_22_2_28.yaml)

</details>



## Purpose and Scope

The Training System in OpenDataHub is responsible for configuring, executing, and monitoring the training of large language models. This document provides a technical overview of the training system architecture, including configuration parameters, parallel training strategies, and dataset mixing techniques. For specific information about dataset structures used in training, see [Data Management System](#2).

## Training Configuration Overview

The Training System is governed by YAML configuration files found in the `configs/` directory. These configuration files define all aspects of the training process, from optimizer settings to dataset mixtures.

```mermaid
graph TD
    subgraph "Training Configuration"
        A["training_yaml_file"] --> B["optimizer"]
        A --> C["lr_scheduler"]
        A --> D["parallel_training"]
        A --> E["batch_size"]
        A --> F["sequence_length"]
        A --> G["precision"]
        A --> H["training_data"]
        
        B --> B1["optimizer_type"]
        B --> B2["learning_rate"]
        
        C --> C1["lr_scheduler_type"]
        C --> C2["peak_learning_rate"]
        C --> C3["warmup_steps"]
        
        D --> D1["world_size"]
        D --> D2["pipeline_parallel"]
        D --> D3["data_parallel"]
        
        D2 --> D21["pipeline_group_size"]
        D2 --> D22["pipeline_type"]
        
        D3 --> D31["data_group_size"]
        D3 --> D32["data_parallel_type"]
        
        E --> E1["per_data_worker_batch_size"]
        E --> E2["global_batch_size"]
        
        H --> H1["dataset_weights"]
    end
```

Sources: [configs/training_22_2_27.yaml:1-49](), [configs/training_22_2_28.yaml:1-51]()

### Configuration Parameters

Each training configuration contains the following key parameters:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| optimizer | Type and parameters for optimization algorithm | 8bit-adam, learning_rate: 1e-6 |
| lr_scheduler | Learning rate scheduling strategy | linear, peak_learning_rate: 1e-6, warmup_steps: 10 |
| parallel_training | Configuration for distributed training | world_size: 16, pipeline and data parallel settings |
| batch_size | Batch sizes for training | per_data_worker_batch_size: 128, global_batch_size: 256 |
| sequence_length | Maximum sequence length for training | 2048 |
| precision | Numerical precision for training | mixed precision fp16 |
| training_data | Dataset mixture with weights | unified_ni:0.2, unified_p3:0.5, etc. |

Sources: [configs/training_22_2_27.yaml:1-49](), [configs/training_22_2_28.yaml:1-51]()

## Parallel Training Architecture

The OpenDataHub training system employs a sophisticated parallel training architecture to efficiently scale across multiple devices. The system combines both pipeline parallelism and data parallelism strategies.

```mermaid
graph TD
    subgraph "Parallel Training Architecture"
        A["training_yaml_config"] --> B["world_size: 16"]
        
        A --> C["pipeline_parallel"]
        C --> C1["pipeline_group_size: 8"]
        C --> C2["pipeline_type: gpipe"]
        
        A --> D["data_parallel"]
        D --> D1["data_group_size: 2"]
        D --> D2["data_parallel_type: cocktail_sgd"]
        
        B --> E["16 Total GPUs/Workers"]
        C1 --> F["Model Split Across 8 GPUs"]
        D1 --> G["Data Split Across 2 Groups"]
        
        E & F & G --> H["Effective Training"]
    end
```

Sources: [configs/training_22_2_27.yaml:8-15](), [configs/training_22_2_28.yaml:8-15]()

### Pipeline Parallelism

Pipeline parallelism (GPipe) divides the model layers across multiple GPUs, allowing for training of larger models than would fit on a single GPU. Each GPU handles a subset of the model's layers and passes activations forward and gradients backward to adjacent GPUs.

Key parameters:
- **pipeline_group_size**: Determines how many GPUs share a single model (8 in the configurations)
- **pipeline_type**: The specific pipeline implementation (GPipe)

### Data Parallelism

Data parallelism distributes data processing across multiple worker groups, with each group processing different batches of data but maintaining a complete copy of the model.

Key parameters:
- **data_group_size**: Number of workers in each data-parallel group (2 in the configurations)
- **data_parallel_type**: The specific data parallelism algorithm (Cocktail SGD)

### Distributed Training Flow

```mermaid
sequenceDiagram
    participant Config as "Training Configuration"
    participant Scheduler as "Training Scheduler"
    participant PipelineGroups as "Pipeline Groups (x2)"
    participant DataWorkers as "Data Workers (x8)"
    participant Model as "Model Checkpoints"
    participant Log as "Training Log"
    
    Config->>Scheduler: Initialize training parameters
    Scheduler->>PipelineGroups: Distribute model across GPUs
    Scheduler->>DataWorkers: Assign dataset chunks
    
    loop Training Iterations
        DataWorkers->>DataWorkers: Load & preprocess data batch
        DataWorkers->>PipelineGroups: Feed data batches
        PipelineGroups->>PipelineGroups: Forward pass (pipeline stages)
        PipelineGroups->>PipelineGroups: Backward pass (gradient calculation)
        PipelineGroups->>PipelineGroups: Gradient synchronization (Cocktail SGD)
        PipelineGroups->>PipelineGroups: Apply optimizer updates
        PipelineGroups->>Scheduler: Report metrics
        Scheduler->>Log: Record training progress
    end
    
    Scheduler->>Model: Save checkpoint
    Scheduler->>Log: Finalize training log
```

Sources: [configs/training_22_2_27.yaml:8-15](), [README.md:62-75]()

## Dataset Mixing and Weighting

A key feature of the OpenDataHub training system is its ability to mix multiple datasets with specific weights. This approach allows for balanced training across diverse data sources and tasks.

```mermaid
graph TD
    subgraph "Dataset Mixing System"
        A["training_data"] --> B["Instruction Datasets"]
        A --> C["Dialog Datasets"]
        A --> D["Specialized Datasets"]
        
        B --> B1["unified_ni: 0.2"]
        B --> B2["unified_p3: 0.5"]
        B --> B3["unified_flan: 0.2"]
        
        C --> C1["unified_soda_dialog: 0.1"]
        C --> C2["unified_oscar_en_sample_dialog: 0.1"]
        
        D --> D1["unified_merged_code_xp3: 0.1"]
        D --> D2["unified_grade_school_math_instructions: 0.01"]
        D --> D3["unified_cot_instructions: 0.01"]
        
        B1 & B2 & B3 & C1 & C2 & D1 & D2 & D3 --> E["Dataset Sampler"]
        E --> F["Training Batches"]
    end
```

Sources: [configs/training_22_2_27.yaml:23-49](), [configs/training_22_2_28.yaml:23-51](), [README.md:13-25]()

### Dataset Weighting Strategy

The weights assigned to each dataset determine the probability of sampling examples from that dataset during training. Higher weights result in more examples from that dataset being used for training.

Key observations from the configuration files:
- Core instruction datasets (unified_ni, unified_p3, unified_flan) receive the highest weights (0.2-0.5)
- Dialog datasets receive medium weights (0.1)
- Specialized task datasets typically receive lower weights (0.01-0.05)

The dataset mixture can be adjusted between training runs to emphasize different capabilities. For example, `training_22_2_28.yaml` increases the weight for summarization datasets compared to `training_22_2_27.yaml`.

Sources: [configs/training_22_2_27.yaml:23-49](), [configs/training_22_2_28.yaml:23-51]()

## Training Workflow

The complete training workflow integrates configuration, dataset mixing, parallel training, and model output into a cohesive process.

```mermaid
graph LR
    subgraph "Training Workflow"
        A["Data Repository"] --> B["Dataset Definitions"]
        B --> C["Dataset Mixture"]
        
        D["Training Config YAML"] --> E["Optimizer & LR Settings"]
        D --> F["Parallel Training Config"]
        D --> C
        
        C & E & F --> G["Training Process"]
        G --> H["Training Log"]
        G --> I["Model Checkpoint"]
        
        H & I --> J["model.yaml"]
        J --> K["Model Deployment"]
    end
```

Sources: [README.md:62-75]()

### From Configuration to Deployment

1. **Configuration**: Training parameters are defined in a YAML file (e.g., `training_22_2_27.yaml`)
2. **Dataset Preparation**: Datasets are loaded and mixed according to specified weights
3. **Distributed Training**: Model is trained using combined pipeline and data parallelism
4. **Logging**: Training metrics and progress are recorded in a training log
5. **Model Output**: Trained model is saved as a checkpoint
6. **Model Reference**: A `model.yaml` file is created with information about where to find the model
7. **Deployment**: The model can be deployed to an API endpoint for inference

Sources: [README.md:62-75]()

## Training System Integration

The Training System integrates with other components of the OpenDataHub framework as follows:

```mermaid
graph TD
    subgraph "OpenDataHub System Integration"
        A["Data Management System"] --> B["Dataset Definitions"]
        B --> C["Training System"]
        C --> D["Trained Models"]
        D --> E["Model Deployment"]
        
        F["Contribution Workflow"] --> G["New Data Sources"]
        G --> B
        
        F --> H["Bug Reports"]
        H --> I["Training Improvements"]
        I --> C
    end
```

Sources: [README.md:77-99]()

The training system serves as the central component that transforms data from the Data Management System into trained models for deployment, with the Contribution Workflow providing continuous improvements through new data sources and bug reports.

---

# Page: Training Configurations

# Training Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/training_22_2_27.yaml](configs/training_22_2_27.yaml)
- [configs/training_22_2_28.yaml](configs/training_22_2_28.yaml)
- [configs/training_22_3_1.yaml](configs/training_22_3_1.yaml)

</details>



This page documents the training configuration system used in OpenDataHub, which defines all parameters for model training processes. Training configurations specify optimizer settings, learning rate schedules, parallelization strategies, precision settings, batch sizes, and dataset mixing ratios.

## Purpose and Scope

Training configurations in OpenDataHub are defined through YAML files that comprehensively control how models are trained. These configurations serve as a central control point for the entire training process, determining everything from computational resource allocation to which datasets are used and in what proportions. For information about the parallel training implementation, see [Parallel Training Architecture](#3.2), and for details about how datasets are mixed during training, see [Dataset Mixing](#3.3).

Training configuration files enable:
- Consistent reproduction of training runs
- Systematic experimentation with different training parameters
- Documentation of the exact conditions under which models were trained
- Progressive improvement of models through iterative configuration changes

## Configuration File Structure

Training configuration files follow a standardized YAML format with several key sections, each controlling a specific aspect of the training process.

```mermaid
graph TD
    subgraph "Training Configuration File Structure"
        A["optimizer"] --- B["lr_scheduler"]
        B --- C["parallel_training"]
        C --- D["batch_size"]
        D --- E["sequence_length"]
        E --- F["precision"]
        F --- G["training_data"]
    end
    
    A --> A1["optimizer_type<br>learning_rate"]
    B --> B1["lr_scheduler_type<br>peak_learning_rate<br>warmup_steps"]
    C --> C1["world_size"]
    C --> C2["pipeline_parallel"]
    C --> C3["data_parallel"]
    C2 --> C21["pipeline_group_size<br>pipeline_type"]
    C3 --> C31["data_group_size<br>data_parallel_type"]
    D --> D1["per_data_worker_batch_size<br>global_batch_size"]
    E --> E1["sequence_length value"]
    F --> F1["precision_type"]
    G --> G1["dataset1:weight1<br>dataset2:weight2<br>..."]
```

Sources: [configs/training_22_2_27.yaml:1-49](), [configs/training_22_2_28.yaml:1-51](), [configs/training_22_3_1.yaml:1-51]()

## Configuration Sections

### Optimizer Settings

The `optimizer` section defines which optimization algorithm will be used during training and its base learning rate.

```yaml
optimizer:
    - optimizer_type: 8bit-adam
    - learning_rate: 1e-6
```

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| optimizer_type | The type of optimizer to use | `8bit-adam` |
| learning_rate | Base learning rate | `1e-6` |

In the provided configuration files, OpenDataHub uses the 8-bit Adam optimizer, which is a memory-efficient version of the Adam optimizer that uses 8-bit precision for optimizer states.

Sources: [configs/training_22_2_27.yaml:1-3](), [configs/training_22_2_28.yaml:1-3](), [configs/training_22_3_1.yaml:1-3]()

### Learning Rate Scheduler

The `lr_scheduler` section configures how the learning rate changes during training.

```yaml
lr_scheduler:
    - lr_scheduler_type: linear
    - peak_learning_rate: 1e-6
    - warmup_steps: 10
```

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| lr_scheduler_type | Type of learning rate schedule | `linear` |
| peak_learning_rate | Maximum learning rate | `1e-6` |
| warmup_steps | Number of steps to linearly increase from 0 to peak_learning_rate | `10` |

A linear learning rate scheduler is used in the example configurations, which increases the learning rate linearly for `warmup_steps` steps until it reaches `peak_learning_rate`, and then linearly decreases it for the remainder of training.

Sources: [configs/training_22_2_27.yaml:4-7](), [configs/training_22_2_28.yaml:4-7](), [configs/training_22_3_1.yaml:4-7]()

### Parallel Training Settings

The `parallel_training` section defines how the training workload is distributed across multiple GPUs or nodes.

```yaml
parallel_training:
    - world_size: 16
    - pipline_parallel:
        - pipeline_group_size: 8
        - pipeline_type: gpipe
    - data_parallel:
        - data_group_size: 2
        - data_parallel_type: cocktail_sgd
```

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| world_size | Total number of GPU workers | `16` |

This section contains two subsections:

1. **Pipeline Parallel**
   
   | Parameter | Description | Example Value |
   |-----------|-------------|---------------|
   | pipeline_group_size | Number of GPUs in each pipeline group | `8` |
   | pipeline_type | Pipeline parallelism algorithm | `gpipe` |

2. **Data Parallel**
   
   | Parameter | Description | Example Value |
   |-----------|-------------|---------------|
   | data_group_size | Number of GPUs in each data parallel group | `2` |
   | data_parallel_type | Data parallelism algorithm | `cocktail_sgd` |

The parallel training configuration shows a hybrid approach using both pipeline parallelism (splitting model layers across GPUs) and data parallelism (processing different batches on different GPUs).

Sources: [configs/training_22_2_27.yaml:8-15](), [configs/training_22_2_28.yaml:8-15](), [configs/training_22_3_1.yaml:8-15]()

### Batch Size Configuration

The `batch_size` section defines the number of samples processed in each training step.

```yaml
batch_size:
    - per_data_worker_batch_size: 128
    - global_batch_size: 256
```

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| per_data_worker_batch_size | Batch size per data worker | `128` |
| global_batch_size | Total batch size across all workers | `256` |

The global batch size is the effective batch size used for gradient updates, while the per-data-worker batch size is what each data worker processes before aggregation.

Sources: [configs/training_22_2_27.yaml:16-18](), [configs/training_22_2_28.yaml:16-18](), [configs/training_22_3_1.yaml:16-18]()

### Sequence Length

The `sequence_length` section defines the maximum length of input sequences during training.

```yaml
sequence_length:
    - 2048
```

This value determines the maximum token count per sequence and affects the context window size of the resulting model.

Sources: [configs/training_22_2_27.yaml:19-20](), [configs/training_22_2_28.yaml:19-20](), [configs/training_22_3_1.yaml:19-20]()

### Precision Settings

The `precision` section defines the numerical precision used during training.

```yaml
precision:
    - mixed precision fp16
```

Mixed precision training uses a combination of FP16 (16-bit floating point) and FP32 (32-bit floating point) to accelerate training while maintaining numerical stability.

Sources: [configs/training_22_2_27.yaml:21-22](), [configs/training_22_2_28.yaml:21-22](), [configs/training_22_3_1.yaml:21-22]()

### Training Data Mixture

The `training_data` section defines which datasets are used for training and their relative weights in the mixture.

```yaml
training_data:
    - unified_ni:0.2
    - unified_p3:0.5
    - unified_flan:0.2
    # Many more datasets with varying weights
```

Each entry follows the format `dataset_name:weight`, where the weight determines the probability of sampling from that dataset during training. Datasets with higher weights contribute more samples to the training process, allowing fine-grained control over what types of data the model learns from.

The OpenDataHub typically uses a mixture of:
- Core instruction datasets (p3, ni, flan) with higher weights (0.2-0.5)
- Dialogue datasets with medium weights (0.1)
- Specialized datasets (code, math, summarization, etc.) with lower weights (0.01-0.05)

Sources: [configs/training_22_2_27.yaml:23-49](), [configs/training_22_2_28.yaml:23-51](), [configs/training_22_3_1.yaml:23-51]()

## Configuration Flow in the Training System

The following diagram illustrates how training configuration parameters flow through the training system and affect different components of the training process:

```mermaid
graph TD
    subgraph "Training Configuration Parameters"
        TC1["optimizer"]
        TC2["lr_scheduler"]
        TC3["parallel_training"]
        TC4["batch_size"]
        TC5["sequence_length"]
        TC6["precision"]
        TC7["training_data"]
    end
    
    subgraph "Training Process Components"
        TP1["OptimizerComponent"]
        TP2["LRScheduleComponent"]
        TP3["ParallelizationManager"]
        TP4["DataLoader"]
        TP5["ModelDefinition"]
        TP6["PrecisionController"]
        TP7["DatasetMixer"]
    end
    
    TC1 --> TP1
    TC2 --> TP2
    TC3 --> TP3
    TC4 --> TP4
    TC5 --> TP5
    TC6 --> TP6
    TC7 --> TP7
    
    TP1 & TP2 & TP3 & TP4 & TP5 & TP6 & TP7 --> TR["TrainingRun"]
    TR --> TM["TrainedModel"]
```

Sources: [configs/training_22_2_27.yaml:1-49](), [configs/training_22_2_28.yaml:1-51](), [configs/training_22_3_1.yaml:1-51]()

## Evolution of Training Configurations

The training configurations in OpenDataHub evolve over time as new datasets are added or dataset weights are adjusted. Comparing the three example configurations:

1. **training_22_2_27.yaml** - The base configuration with core datasets
2. **training_22_2_28.yaml** - Adds two new datasets:
   - `unified_abstact_infill` (0.1 weight)
   - `unified_image_prompts_instructions` (0.01 weight)
   - Increases weights for summarization datasets from 0.01 to 0.05
3. **training_22_3_1.yaml** - Maintains the same configuration as training_22_2_28.yaml

The file naming convention follows a date format (`YY_M_D`), indicating when each configuration was created.

The following table summarizes key differences between configurations:

| Feature | training_22_2_27.yaml | training_22_2_28.yaml | training_22_3_1.yaml |
|---------|----------------------|----------------------|---------------------|
| Base Parameters | 8bit-adam, linear LR | Same | Same |
| Summarization Dataset Weights | 0.01 | 0.05 | 0.05 |
| Abstract Infill Dataset | Not present | Added (0.1) | Present (0.1) |
| Image Prompts Instructions | Not present | Added (0.01) | Present (0.01) |
| Total Datasets | 25 | 27 | 27 |

These changes reflect iterative improvements to the model's capabilities by adjusting the mix of training data while keeping other training parameters constant.

Sources: [configs/training_22_2_27.yaml:23-49](), [configs/training_22_2_28.yaml:23-51](), [configs/training_22_3_1.yaml:23-51]()

## Common Configuration Patterns

Based on the example configuration files, some common patterns emerge in how OpenDataHub training is configured:

1. **Consistent Optimizer Settings**: All configurations use the 8-bit Adam optimizer with a learning rate of 1e-6.
2. **Linear Learning Rate Schedule**: All configurations use a linear learning rate schedule with a brief warmup period (10 steps).
3. **Hybrid Parallelism**: All configurations use a combination of pipeline parallelism (GPipe) and data parallelism (Cocktail SGD).
4. **Large Sequence Length**: All configurations use a sequence length of 2048 tokens, enabling processing of lengthy contexts.
5. **Mixed Precision**: All configurations use mixed precision FP16 to balance computational efficiency and numerical stability.
6. **Core Dataset Weights**: Certain datasets consistently receive higher weights:
   - unified_p3: 0.5
   - unified_ni and unified_flan: 0.2 each
   
   These appear to be the backbone datasets for training.

7. **Specialized Dataset Integration**: Smaller weights (often 0.01 or 0.1) are assigned to specialized datasets that target specific capabilities like mathematics, code generation, summarization, etc.

These patterns provide guidance for creating new training configurations when extending the capabilities of models trained with OpenDataHub.

Sources: [configs/training_22_2_27.yaml:1-49](), [configs/training_22_2_28.yaml:1-51](), [configs/training_22_3_1.yaml:1-51]()

---

# Page: Parallel Training Architecture

# Parallel Training Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/training_22_2_27.yaml](configs/training_22_2_27.yaml)
- [configs/training_22_3_1.yaml](configs/training_22_3_1.yaml)

</details>



## Purpose and Scope

This document details the parallel training architecture implemented in OpenDataHub for efficient model training across multiple compute devices. It covers the parallelization strategies used, their configuration parameters, and how they work together to optimize training performance. For information about training configurations and the specific parameters used for model training, see [Training Configurations](#3.1). For details on how datasets are mixed for training, see [Dataset Mixing](#3.3).

## Overview of Parallel Training Architecture

OpenDataHub implements a hybrid parallel training architecture that combines two key parallelization strategies: pipeline parallelism and data parallelism. This approach enables efficient training of large language models across multiple GPU devices.

```mermaid
graph TD
    subgraph "Parallel Training Architecture"
        PT["ParallelTraining"] --> PP["PipelineParallelism (GPipe)"]
        PT --> DP["DataParallelism (Cocktail SGD)"]
        
        subgraph "Configuration Parameters"
            CP["parallel_training"] --> WS["world_size: 16"]
            CP --> PP_C["pipline_parallel"]
            CP --> DP_C["data_parallel"]
            
            PP_C --> PGS["pipeline_group_size: 8"]
            PP_C --> PT["pipeline_type: gpipe"]
            
            DP_C --> DGS["data_group_size: 2"]
            DP_C --> DPT["data_parallel_type: cocktail_sgd"]
        end
    end
```

Sources: [configs/training_22_2_27.yaml:8-15](), [configs/training_22_3_1.yaml:8-15]()

## Parallelization Strategies

### Pipeline Parallelism (GPipe)

Pipeline parallelism divides the model's layers across multiple devices. Each device processes a portion of the neural network, with activations being passed between devices during the forward and backward passes.

GPipe, the specific pipeline parallelism implementation used in OpenDataHub, optimizes this process through micro-batching. It divides input batches into smaller micro-batches that are processed in a pipelined fashion, reducing device idle time.

```mermaid
graph LR
    subgraph "GPipe Pipeline Parallelism"
        D1["Device 1<br>Layers 1-N/8"] --> D2["Device 2<br>Layers N/8-2N/8"]
        D2 --> D3["Device 3<br>Layers 2N/8-3N/8"]
        D3 --> D4["..."]
        D4 --> D8["Device 8<br>Layers 7N/8-N"]
    end
    
    subgraph "Micro-batch Processing"
        MB1["Micro-batch 1"] --> MB2["Micro-batch 2"] --> MB3["..."] --> MBn["Micro-batch n"]
    end
```

Sources: [configs/training_22_2_27.yaml:10-12](), [configs/training_22_3_1.yaml:10-12]()

### Data Parallelism (Cocktail SGD)

Data parallelism involves replicating the model across multiple devices, with each device processing a different subset of the training data. After each forward and backward pass, gradients from all devices are aggregated (typically averaged) before updating the model weights.

Cocktail SGD, the specific data parallelism strategy used in OpenDataHub, is an advanced variant of standard data parallel SGD that may incorporate techniques to improve convergence or reduce communication overhead.

```mermaid
graph TD
    subgraph "Cocktail SGD Data Parallelism"
        MS["Model Shards (Replicated)"]
        MS --> DP1["Device Group 1<br>Data Batch 1"]
        MS --> DP2["Device Group 2<br>Data Batch 2"]
        
        DP1 --> GA["Gradient Aggregation"]
        DP2 --> GA
        
        GA --> WU["Weight Update"]
        WU --> MS
    end
```

Sources: [configs/training_22_2_27.yaml:13-15](), [configs/training_22_3_1.yaml:13-15]()

## Hybrid Parallelism Implementation

OpenDataHub combines pipeline and data parallelism into a hybrid architecture. With a total of 16 devices (`world_size: 16`), the system organizes them into:

- Pipeline parallelism: 8 devices per pipeline group (`pipeline_group_size: 8`)
- Data parallelism: 2 data parallel groups (`data_group_size: 2`)

This hybrid approach creates 2 pipeline groups, each with 8 devices. The same model is replicated across the 2 pipeline groups (data parallelism), while within each pipeline group, the model is split across 8 devices (pipeline parallelism).

```mermaid
graph TD
    subgraph "Hybrid Parallelism (16 Total Devices)"
        subgraph "Pipeline Group 1 (Devices 1-8)"
            P1D1["Device 1<br>Layers 1-N/8"] --> P1D2["Device 2<br>Layers N/8-2N/8"]
            P1D2 --> P1D3["..."]
            P1D3 --> P1D8["Device 8<br>Layers 7N/8-N"]
        end
        
        subgraph "Pipeline Group 2 (Devices 9-16)"
            P2D1["Device 9<br>Layers 1-N/8"] --> P2D2["Device 10<br>Layers N/8-2N/8"]
            P2D2 --> P2D3["..."] 
            P2D3 --> P2D8["Device 16<br>Layers 7N/8-N"]
        end
        
        PG1["Pipeline Group 1"] <--> GS["Gradient Synchronization"]
        PG2["Pipeline Group 2"] <--> GS
    end
```

Sources: [configs/training_22_2_27.yaml:8-15](), [configs/training_22_3_1.yaml:8-15]()

## Configuration Parameters

The parallel training architecture is controlled by several key configuration parameters defined in the training YAML files:

| Parameter | Value | Description |
|-----------|-------|-------------|
| world_size | 16 | Total number of devices used for training |
| pipeline_group_size | 8 | Number of devices in each pipeline group |
| pipeline_type | gpipe | The pipeline parallelism algorithm used |
| data_group_size | 2 | Number of data parallel groups |
| data_parallel_type | cocktail_sgd | The data parallelism algorithm used |

These parameters determine how the model and data are distributed across available hardware resources.

Sources: [configs/training_22_2_27.yaml:8-15](), [configs/training_22_3_1.yaml:8-15]()

## Batch Size Configuration

The parallel training architecture has a direct relationship with batch size configuration:

```mermaid
graph TD
    subgraph "Batch Size Architecture"
        BS["batch_size"] --> PDWBS["per_data_worker_batch_size: 128"]
        BS --> GBS["global_batch_size: 256"]
        
        PDWBS --> BPC["Batch Processing per Device"]
        DGS["data_group_size: 2"] --> EQ["="]
        GBS --> EQ
        PDWBS --> ML["multiplied by"]
        DGS --> ML
        ML --> GBS
    end
```

In this configuration:
- Each data worker processes a batch size of 128 samples
- With 2 data parallel groups, the global batch size becomes 256 samples
- The global batch size equals the per-worker batch size multiplied by the number of data parallel groups

Sources: [configs/training_22_2_27.yaml:16-18](), [configs/training_22_3_1.yaml:16-18]()

## Integration with Training System

The parallel training architecture integrates with other components of the training system, including the optimizer settings, learning rate scheduler, and precision settings.

```mermaid
graph TD
    subgraph "Training System Integration"
        TC["Training Configuration"]
        
        TC --> OPT["optimizer:<br>- optimizer_type: 8bit-adam<br>- learning_rate: 1e-6"]
        TC --> LRS["lr_scheduler:<br>- lr_scheduler_type: linear<br>- peak_learning_rate: 1e-6<br>- warmup_steps: 10"]
        TC --> PT["parallel_training:<br>- world_size: 16<br>- pipeline_parallel<br>- data_parallel"]
        TC --> BS["batch_size:<br>- per_data_worker_batch_size: 128<br>- global_batch_size: 256"]
        TC --> SL["sequence_length:<br>- 2048"]
        TC --> PREC["precision:<br>- mixed precision fp16"]
        TC --> TD["training_data:<br>(dataset configuration)"]
        
        OPT & LRS & PT & BS & SL & PREC & TD --> TP["Training Process"]
        TP --> TM["Trained Model"]
    end
```

Sources: [configs/training_22_2_27.yaml:1-22](), [configs/training_22_3_1.yaml:1-22]()

## Performance Considerations

The hybrid parallelism approach addresses several challenges in large-scale model training:

1. **Memory Efficiency**: Pipeline parallelism allows training models larger than would fit on a single device by distributing layers across multiple devices.

2. **Computation Efficiency**: Data parallelism increases throughput by processing multiple batches simultaneously.

3. **Communication Overhead**: The hybrid approach balances intra-pipeline communication (activation passing) with inter-pipeline communication (gradient synchronization).

4. **Resource Utilization**: By combining both strategies, the system can efficiently utilize a cluster of GPUs, minimizing idle time.

The specific configuration (8 devices per pipeline, 2 data parallel groups) suggests a balance optimized for:
- Models that benefit from being split across 8 GPUs
- Training processes that benefit from 2x throughput via data parallelism

This architecture is particularly suitable for large language models where both model size and training data volume present challenges.

Sources: [configs/training_22_2_27.yaml:8-15](), [configs/training_22_3_1.yaml:8-15]()

---

# Page: Dataset Mixing

# Dataset Mixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/training_22_2_27.yaml](configs/training_22_2_27.yaml)
- [data/p3.yaml](data/p3.yaml)
- [data/pile.yaml](data/pile.yaml)

</details>



## Purpose and Scope

This document details the dataset mixing system in OpenDataHub, focusing on how different datasets are combined with specific weights to create balanced training mixtures for model training. Dataset mixing is a critical component that determines what data the model learns from and in what proportions, directly influencing model capabilities and behavior.

For information about training configurations in general, see [Training Configurations](#3.1). For parallel training architecture that processes these mixed datasets, see [Parallel Training Architecture](#3.2).

## Overview of Dataset Mixing

Dataset mixing in OpenDataHub involves combining multiple datasets with carefully assigned weights to create a balanced training mixture. This approach allows models to learn from diverse data sources while maintaining focus on high-priority tasks through proportional representation.

```mermaid
flowchart TD
    subgraph "Dataset Mixing System"
        A["Dataset YAML Files<br>(data/*.yaml)"] --> B["Dataset Metadata"]
        B --> C["Dataset Sources"]
        B --> D["Task Types"]
        
        E["Training Configuration<br>(training_*.yaml)"] --> F["Dataset Weights Specification"]
        
        A & F --> G["Weighted Dataset Mixture"]
        G --> H["Training Process"]
    end
```

Sources: [README.md:11-26](), [configs/training_22_2_27.yaml:23-49]()

## Dataset Weight Configuration

Dataset weights are explicitly defined in the training configuration YAML files. Each dataset is assigned a weight value that determines its relative importance in the training mix. These weights control how frequently samples from each dataset appear during training.

### Weight Specification Format

In the training configuration files, weights are specified in the `training_data` section as follows:

```
training_data:
    - dataset_name:weight
    - another_dataset:another_weight
    ...
```

The weights are decimal values, typically ranging from 0.01 to 1.0, where higher values give more prominence to a dataset in the training mix.

```mermaid
graph LR
    subgraph "Dataset Weight Configuration"
        A["Training YAML File"] --> B["training_data Section"]
        B --> C["Dataset Names with Weights"]
        C --> D["Sampling Probability<br>During Training"]
    end
```

Sources: [configs/training_22_2_27.yaml:23-49](), [README.md:64-72]()

## Example Weight Distribution

Below is a visualization of the dataset weight distribution from one of the training configurations:

```mermaid
pie
    title "Dataset Weight Distribution Example"
    "unified_p3" : 0.5
    "unified_ni" : 0.2
    "unified_flan" : 0.2
    "unified_rosey_safety" : 0.1
    "unified_soda_dialog" : 0.1
    "Other datasets" : 0.4
```

This pie chart represents an approximation of the relative emphasis placed on different datasets during training. Note that the sum of weights may exceed 1.0 as they represent relative importance rather than strict probabilities.

Sources: [configs/training_22_2_27.yaml:23-49]()

## Dataset Categories and Mixing Strategy

OpenDataHub organizes datasets into different categories based on their task types. The mixing strategy takes into account these categories to ensure the model develops balanced capabilities.

| Dataset Category | Example Datasets | Typical Weight Range | Purpose |
|------------------|------------------|---------------------|---------|
| Instruction Tuning | unified_ni, unified_p3, unified_flan | 0.2-0.5 | Teaching models to follow instructions |
| Dialog | unified_soda_dialog, unified_oscar_en_sample_dialog | 0.1-0.2 | Improving conversational capabilities |
| Specialized Tasks | unified_grade_school_math, unified_sqlv2 | 0.01-0.05 | Adding domain-specific knowledge |
| Safety & Ethics | unified_rosey_and_prosocial_plus_safety | 0.1-0.2 | Ensuring responsible AI behavior |

The mixing strategy typically assigns:
- Higher weights to core instruction-following datasets
- Medium weights to general dialogue datasets
- Lower weights to specialized/niche task datasets

Sources: [configs/training_22_2_27.yaml:23-49](), [data/p3.yaml:12-13](), [data/pile.yaml:12-13]()

## Technical Implementation of Dataset Mixing

```mermaid
flowchart TD
    subgraph "Dataset Mixing Implementation"
        A["Training Configuration File<br>training_*.yaml"] --> B["Parse Dataset Weights"]
        B --> C["Create Weighted Sampler"]
        
        D["Dataset Files<br>data/*.yaml"] --> E["Load Dataset Metadata"]
        E --> F["Prepare Dataset Loaders"]
        
        C & F --> G["Weighted Dataset Mixture"]
        G --> H["Batch Construction"]
        H --> I["Training Process"]
    end
```

During training initialization:
1. The system parses the training configuration file to extract dataset names and weights
2. Each dataset is loaded according to its specified format (IOPairs, Text, HuggingFace, OpenAIJsonl)
3. A weighted sampling mechanism is created based on the configured weights
4. During batch construction, datasets are sampled according to their weights
5. These batches are fed into the training process

Sources: [README.md:28-59](), [configs/training_22_2_27.yaml:16-22]()

## Dataset Mixture Evolution

```mermaid
graph TD
    subgraph "Dataset Mixture Evolution Process"
        A["Initial Mixture<br>Configuration"] --> B["Model Training"]
        B --> C["Performance Evaluation"]
        C --> D["Identify Weaknesses"]
        D --> E["Adjust Dataset Weights<br>or Add New Datasets"]
        E --> B
    end
```

The dataset mixture in OpenDataHub is not static but evolves through:
1. Adding new datasets to address identified model weaknesses
2. Adjusting weights to emphasize certain capabilities
3. Introducing specialized datasets for specific tasks

Each iteration of the model can have a different dataset mix, tailored to improve upon previous versions.

Sources: [README.md:76-92]()

## Best Practices for Dataset Mixing

When configuring dataset mixtures:

1. **Balance General and Specialized Data**: Assign higher weights to general-purpose datasets (instruction following, dialogue) and lower weights to specialized datasets.

2. **Consider Dataset Quality**: Higher-quality datasets should typically receive higher weights.

3. **Address Model Weaknesses**: Include datasets that target specific model weaknesses with appropriate weights.

4. **Monitor Training Dynamics**: Be prepared to adjust weights if the model shows signs of overfitting to particular datasets.

5. **Safety Considerations**: Include safety-oriented datasets with sufficient weights to ensure responsible model behavior.

```mermaid
flowchart LR
    subgraph "Dataset Mixing Decision Process"
        A["Identify Training<br>Objectives"] --> B["Select Relevant<br>Datasets"]
        B --> C["Assign Initial<br>Weights"]
        C --> D["Evaluate Model<br>Performance"]
        D --> E["Adjust Weights<br>As Needed"]
    end
```

Sources: [README.md:78-97](), [configs/training_22_2_27.yaml:23-49]()

## Contribution to Dataset Mixing

OpenDataHub encourages contributions that improve dataset mixing:

1. **Adding New Datasets**: Contributors can add new datasets by creating YAML files in the `data` directory with appropriate metadata.

2. **Proposing Weight Adjustments**: Contributors can suggest modifications to dataset weights based on observed model behavior.

3. **Specialized Mixtures**: Contributors can create specialized branches with custom dataset mixtures for specific use cases.

```mermaid
flowchart TD
    subgraph "Dataset Contribution Process"
        A["Identify Dataset<br>Need"] --> B["Prepare Dataset<br>in Supported Format"]
        B --> C["Create YAML File<br>with Metadata"]
        C --> D["Submit Pull Request"]
        D --> E["Review and<br>Integration"]
        E --> F["Update Training<br>Configuration"]
        F --> G["Train Model with<br>New Dataset Mix"]
    end
```

Sources: [README.md:77-99]()

## Conclusion

Dataset mixing is a critical aspect of the OpenDataHub training system that directly influences model performance and capabilities. By carefully balancing different data sources with appropriate weights, the system can create models that excel at a wide range of tasks while maintaining core competencies in instruction-following and dialogue.

The flexibility of the dataset mixing system allows for continuous improvement and specialization of models based on evolving requirements and user feedback.

---

# Page: Model Deployment and Versioning

# Model Deployment and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/oig_v0.11.yaml](models/oig_v0.11.yaml)
- [models/oig_v0.13.yaml](models/oig_v0.13.yaml)

</details>



## Purpose and Scope

This document describes how trained models in the OpenDataHub system are versioned, tracked, and deployed for use. It covers the model versioning system, YAML file structures, and deployment processes that make models accessible through API endpoints. This represents the final stage of the OpenDataHub pipeline, after models have been trained using the [Training System](#3) and before they're accessed by users.

For information on contributing improvements to models, see the [Contribution Workflow](#5).

## Model YAML Structure

OpenDataHub uses YAML files to document and manage models. There are two primary types of model YAML files:

1. **Version-specific model files** in the `models/` directory (e.g., `oig_v0.11.yaml`, `oig_v0.13.yaml`) that record:
   - `model_name`: Name of the model (e.g., OIG)
   - `version`: Version number (e.g., 0.11, 0.13)
   - `training_config`: List of training configurations used with token counts

2. **Root `model.yaml` file** that serves as a pointer to the current active model, specifying:
   - Where to find the deployed model
   - The Together API endpoint to query the model (optional)

Example of a version-specific model file:

```yaml
model_name: OIG
version: 0.13
training_config:
    - training_22_2_27.yaml for 524M tokens
    - training_22_2_28.yaml for 262M tokens
    - training_22_3_1.yaml for 367M tokens
```

### Repository Structure for Model Files

```mermaid
graph TD
    subgraph "Repository Structure"
        A["OpenDataHub Repository"] --> B["models/ directory"]
        A --> C["model.yaml"]
        A --> D["training_log/"]
        
        B --> E["oig_v0.11.yaml"]
        B --> F["oig_v0.13.yaml"]
        
        E --> G["model_name: OIG<br>version: 0.11<br>training_config:<br>- training_22_2_27.yaml for 524M tokens"]
        
        F --> H["model_name: OIG<br>version: 0.13<br>training_config:<br>- training_22_2_27.yaml for 524M tokens<br>- training_22_2_28.yaml for 262M tokens<br>- training_22_3_1.yaml for 367M tokens"]
        
        C --> I["Points to current model<br>and Together API endpoint"]
    end
```

Sources: [models/oig_v0.11.yaml](), [models/oig_v0.13.yaml](), [README.md:3-5]()

## Model Versioning System

OpenDataHub employs a structured versioning system to track model iterations over time. Each model version is identified by a unique version number and is defined by:

1. The base model name (e.g., OIG)
2. The specific training configurations used 
3. The number of tokens processed during training

Newer model versions typically build upon previous versions by incorporating additional training data. For example, OIG v0.13 includes all the training from v0.11 plus additional training with new configurations.

The following table compares the existing model versions:

| Model Version | Training Configurations | Total Tokens Processed |
|---------------|-------------------------|------------------------|
| OIG v0.11     | training_22_2_27.yaml   | 524M tokens            |
| OIG v0.13     | training_22_2_27.yaml   | 524M tokens            |
|               | training_22_2_28.yaml   | 262M tokens            |
|               | training_22_3_1.yaml    | 367M tokens            |

### Model Versioning Structure

```mermaid
graph TD
    A["models/ directory"] --> B["Model Versions"]
    B --> B1["oig_v0.11.yaml"]
    B --> B2["oig_v0.13.yaml"]
    
    B1 --> C1["Training Config v0.11"]
    C1 --> D1["training_22_2_27.yaml<br>524M tokens"]
    
    B2 --> C2["Training Config v0.13"]
    C2 --> D1
    C2 --> D2["training_22_2_28.yaml<br>262M tokens"]
    C2 --> D3["training_22_3_1.yaml<br>367M tokens"]
    
    B --> E["Together API Endpoint"]
```

Sources: [models/oig_v0.11.yaml](), [models/oig_v0.13.yaml]()

## Model Deployment Process

After a model has been trained, it goes through a deployment process to make it accessible for use. According to the README, this process involves:

1. A `training_log` is committed to the repository documenting the training process
2. A `model.yaml` file is created at the repository root, specifying:
   - Where to find the trained model
   - The Together API endpoint to query the model (optional)

The `model.yaml` file serves as a pointer to the current active model in the system and provides the necessary information for users to access it.

### Model Deployment Workflow

```mermaid
flowchart TD
    A["Training Process<br>with training.yaml"] --> B["Trained Model"]
    A --> C["training_log"]
    B --> D["Version-specific YAML<br>in models/ directory"]
    B & C & D --> E["model.yaml<br>Current Active Model"]
    E --> F["Together API Endpoint"]
    F --> G["User Access"]
```

Sources: [README.md:73-75]()

## Model Access

Models deployed in the OpenDataHub system can be accessed through the Together API endpoint specified in the `model.yaml` file. This provides a standardized interface for users to interact with the trained models.

### Model Access Flow

```mermaid
sequenceDiagram
    participant User
    participant API as "Together API"
    participant Model as "Deployed Model"
    
    User->>API: Send Query
    API->>Model: Process Query
    Model->>API: Generate Response
    API->>User: Return Response
```

Sources: [README.md:74-75]()

## Specialized Model Versions

As mentioned in the README, different specialized versions of the OpenChatKit bot can be found in different branches of the repository. This allows for customized versions of the model tailored to specific tasks or domains.

```mermaid
graph TD
    A["OpenDataHub Repository"] --> B["Main Branch<br>General Purpose Model"]
    A --> C["Specialized Branch 1<br>e.g., text2sql"]
    A --> D["Specialized Branch 2<br>e.g., Code Generation"]
    A --> E["Specialized Branch 3<br>e.g., Domain-Specific Model"]
    
    B --> F["Together API<br>General Endpoint"]
    C --> G["Together API<br>Specialized Endpoint 1"]
    D --> H["Together API<br>Specialized Endpoint 2"]
    E --> I["Together API<br>Specialized Endpoint 3"]
```

Sources: [README.md:7-8]()

---

# Page: Contribution Workflow

# Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/oig--new-data-source.md](.github/ISSUE_TEMPLATE/oig--new-data-source.md)
- [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md](.github/ISSUE_TEMPLATE/openchatkit--bug-report.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the processes by which users and community members can contribute to the OpenDataHub repository to improve the quality, capabilities, and performance of the models. It covers the complete workflow from issue reporting to data contribution and model improvement, with a focus on the practical steps required to make effective contributions.

For information about specific dataset structures and formats, see [Dataset Structure and Formats](#2.1). For details on the training system, see [Training System](#3).

Sources: [README.md:77-99]()

## Contribution Types Overview

OpenDataHub supports several types of contributions, each serving different purposes in the model improvement lifecycle:

| Contribution Type | Purpose | Output |
|-------------------|---------|--------|
| Finding Bugs | Identify model performance issues | GitHub issue |
| Fixing Bugs | Provide data to address known issues | Pull request with data |
| Adding New Data Sources | Expand model capabilities with new datasets | Pull request with dataset YAML |
| Creating Specializations | Develop task-specific models | New branch with specialized data |

The following diagram illustrates the high-level contribution workflow:

```mermaid
flowchart TD
    subgraph "Contribution Types"
        A["User/Community"] --> B{"Contribution Type"}
        B -->|"Bug Report"| C["Open Issue"]
        B -->|"Bug Fix"| D["Add Data & Pull Request"]
        B -->|"New Data Source"| E["Add Dataset YAML & Pull Request"]
        B -->|"Specialization"| F["Create New Branch"]
    end
    
    subgraph "Review Process"
        C --> G["OpenDataHub Team Review"]
        D --> G
        E --> G
        G --> H["Model Training"]
        H --> I["Model Update"]
    end

    F --> J["Independent Development"]
    J -.-> G["Optional Merge to Main"]
```

Sources: [README.md:77-99](), [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:1-33](), [.github/ISSUE_TEMPLATE/oig--new-data-source.md:1-35]()

## Bug Reporting Process

The bug reporting process is the first step in identifying model performance issues that need to be addressed.

### Reporting a Bug

To report a bug in the model's behavior:

1. Navigate to the Issues tab in the OpenDataHub repository
2. Create a new issue using the "OpenChatKit: Bug Report" template
3. Fill in the required information:
   - Clear description of the bug
   - Complete conversation log that demonstrates the issue
   - Expected behavior (what the model should have produced)
   - Version of the model being used
   - Potential fixes (if known)
   - Any additional context

```mermaid
sequenceDiagram
    participant User
    participant GitHub
    participant Team as "OpenDataHub Team"
    
    User->>GitHub: Create new issue
    User->>GitHub: Select "Bug Report" template
    User->>GitHub: Fill in bug details
    User->>GitHub: Submit issue
    GitHub->>Team: Notify about new issue
    Team->>GitHub: Review issue
    Team->>GitHub: Label & prioritize
    Team->>User: Request additional info (if needed)
```

Sources: [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:1-33](), [README.md:81-84]()

## Data Contribution Process

The data contribution process allows users to contribute fixes or improvements to the model by adding new training data.

### Contributing Data to Fix Issues

To contribute data to fix known issues:

1. Fork the OpenDataHub repository
2. Add your data to the `data` folder following the required format
3. Create a pull request, referencing the issue it addresses
4. The OpenDataHub team will review the contribution, train a model, and merge if approved

### Data Format Options

Users can contribute data in various formats, as outlined in the README:

1. **IOPairs** - Collection of input/output pairs:
```yaml
IOPairs:
- input: "User input text"
  output: "Expected model output"
- input: "Another input"
  output: "Another output"
```

2. **Text** - Pure text samples:
```yaml
Text:
- text: "Text sample 1"
- text: "Text sample 2"
```

3. **HuggingFace** - Link to a HuggingFace dataset:
```yaml
HuggingFace:
- link: "URL to HuggingFace dataset"
```

4. **OpenAIJsonl** - Link to dataset in OpenAI JSONL format:
```yaml
OpenAIJsonl:
- link: "URL to OpenAI format dataset"
```

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Add Data Files to data/ Directory"]
    B --> C{"Choose Data Format"}
    C -->|"IOPairs"| D["Create YAML with input/output pairs"]
    C -->|"Text"| E["Create YAML with text samples"]
    C -->|"HuggingFace"| F["Create YAML with dataset link"]
    C -->|"OpenAIJsonl"| G["Create YAML with JSONL dataset link"]
    D & E & F & G --> H["Create Pull Request"]
    H --> I["Reference Related Issue"]
    I --> J["Team Review & Model Training"]
    J --> K["PR Merged"]
```

Sources: [README.md:13-59](), [README.md:86-92]()

## Adding New Data Sources

Adding new data sources expands the model's capabilities and knowledge. This process has its own dedicated issue template.

### Proposing a New Data Source

1. Create a new issue using the "OIG: New Data Source" template
2. Provide metadata about the data source:
   - Name
   - License
   - Language
   - Multilinguality
   - Download link
   - Source
   - Task types
   - Processor information
   - Description
3. Include example prompts where this data source would be beneficial
4. The OpenDataHub team will review the proposal

### Contributing a New Data Source

After approval of a data source proposal:

1. Fork the repository
2. Create a YAML file in the `data` directory with the metadata and data
3. Submit a pull request with the new data source
4. Link to the original proposal issue

```mermaid
sequenceDiagram
    participant User
    participant GitHub
    participant Team as "OpenDataHub Team"
    
    User->>GitHub: Create "New Data Source" issue
    User->>GitHub: Fill metadata template
    User->>GitHub: Add example prompts
    GitHub->>Team: Notify about new proposal
    Team->>GitHub: Review proposal
    
    alt Proposal Approved
        Team->>User: Approve proposal
        User->>GitHub: Fork repository
        User->>GitHub: Add data YAML to data/
        User->>GitHub: Create pull request
        GitHub->>Team: Notify about pull request
        Team->>GitHub: Review data
        Team->>GitHub: Train with new data
        opt Data Improves Model
            Team->>GitHub: Merge pull request
            Team->>GitHub: Update model.yaml
        end
    end
```

Sources: [.github/ISSUE_TEMPLATE/oig--new-data-source.md:1-35](), [README.md:86-92]()

## Creating Specialized Bots

The OpenDataHub framework allows users to create specialized versions of bots for specific tasks or domains.

### Creating a Specialization

1. Create a new branch in the repository
2. Add specialized data to the `data` folder
3. Update `training.yaml` with specialized mixture weights if needed
4. Document the specialization purpose in the branch's README
5. Optionally, share the specialization by making a pull request to make it an official branch

```mermaid
flowchart TD
    subgraph "Specialization Process"
        A["Create New Branch"] --> B["Add Specialized Data"]
        B --> C["Configure training.yaml"]
        C --> D["Update README"]
        D --> E["Train Specialized Model"]
        
        E --> F{"Share Specialization?"}
        F -->|"Yes"| G["Create PR to Main Repository"]
        F -->|"No"| H["Keep as Personal Branch"]
    end
```

Sources: [README.md:94-97]()

## Contribution Review and Training Process

All contributions go through a review process before being incorporated into the model.

### Review Process

1. OpenDataHub team reviews the issue or pull request
2. For data contributions, the team evaluates data quality, format, and relevance
3. Approved data is used to train or fine-tune the model
4. Training results are logged in `training_log`
5. If successful, the contribution is merged and `model.yaml` is updated

### Training Process

Each merged pull request triggers (currently manually) the training of a model. The `training.yaml` file specifies:

- Training hyperparameters (learning rate, momentum, etc.)
- Dataset mixture weights 

After training, a `training_log` file is committed to the repository, and the `model.yaml` file is updated to point to the new model.

```mermaid
flowchart TD
    subgraph "Contribution to Model Update Process"
        A["User Contribution"] --> B["Team Review"]
        
        B --> C["Data Quality Evaluation"]
        C --> D["Update Data Mixture"]
        
        D --> E["Configure Training Parameters"]
        E --> F["Train/Fine-tune Model"]
        
        F --> G["Evaluate Model Performance"]
        
        G -->|"Improved"| H["Update training_log"]
        H --> I["Update model.yaml"]
        I --> J["Merge Contribution"]
        
        G -->|"Not Improved"| K["Request Refinements"]
        K --> A
    end
```

Sources: [README.md:61-75]()

## Complete Contribution Lifecycle

The following diagram illustrates the complete lifecycle of a contribution, from initial issue reporting to model improvement:

```mermaid
flowchart TD
    subgraph "Contribution Initiation"
        A["User Identifies Issue/Improvement"] --> B{"Issue Type"}
        B -->|"Bug in Model Behavior"| C["Open Bug Report Issue"]
        B -->|"Missing Knowledge"| D["Open Data Source Issue"]
        B -->|"Specialized Use Case"| E["Create Specialized Branch"]
    end
    
    subgraph "Data Preparation"
        C --> F["Collect Fix Data"]
        D --> G["Prepare New Dataset"]
        
        F & G --> H["Format Data According to Standards"]
        H --> I["Create YAML File in data/"]
    end
    
    subgraph "Submission Process"
        I --> J["Create Pull Request"]
        J --> K["Link to Original Issue"]
        K --> L["OpenDataHub Team Review"]
    end
    
    subgraph "Model Improvement Cycle"
        L --> M["Update training.yaml Mixture"]
        M --> N["Train/Fine-tune Model"]
        N --> O["Log Results in training_log"]
        O --> P["Update model.yaml"]
        P --> Q["Deploy Updated Model"]
        Q --> R["Close Original Issue"]
    end
    
    E --> S["Independent Development"]
    S -.-> L
```

Sources: [README.md:77-99](), [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:1-33](), [.github/ISSUE_TEMPLATE/oig--new-data-source.md:1-35]()

## Key Files in the Contribution Workflow

The contribution workflow interacts with several key files in the repository:

| File | Purpose | Edited By |
|------|---------|-----------|
| `data/*.yaml` | Dataset definitions | Contributors |
| `training.yaml` | Training configuration | OpenDataHub team |
| `training_log` | Record of training runs | Automated (post-training) |
| `model.yaml` | Pointer to latest model | OpenDataHub team |
| `README.md` | Documentation | OpenDataHub team |

Sources: [README.md:3-7](), [README.md:61-75]()

---

# Page: Bug Reporting and Fixing

# Bug Reporting and Fixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md](.github/ISSUE_TEMPLATE/openchatkit--bug-report.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the process for reporting and fixing bugs in the OpenDataHub system. The system follows a data-centric approach to bug fixes, where most issues with model behavior are addressed by contributing additional training data rather than modifying code. This page covers the end-to-end workflow from identifying and reporting bugs to implementing fixes and validating the improved model.

For information about contributing new data sources not related to specific bug fixes, see [Adding New Data Sources](#5.2).

## Bug Reporting Process

### Issue Creation

Users who identify bugs in the OpenChatKit bot's responses should report them through GitHub issues. The repository provides a specific template for bug reports to ensure all necessary information is captured.

### Required Information in Bug Reports

Each bug report should include:

| Component | Description |
|-----------|-------------|
| Bug Description | A clear and concise description of what the bot is doing incorrectly |
| Conversation Log | The complete conversation with the bot that demonstrates the bug |
| Expected Behavior | What the correct response should have been |
| OIG Version | The version of the model being used |
| Potential Fix | Suggestions for data sources that might help fix the issue |
| Additional Context | Any other relevant information |

Sources: [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:10-32](), [README.md:81-84]()

### Bug Report Template Example

The bug report template guides users to provide structured information in a consistent format:

```
**Describe the bug**

A clear and concise description of what the bug is.

**OIG Conversation**

Copy your conversation with the OIG bot that triggers this behavior

**Expected behavior**

Write down what you are expecting OIG to output 

**OIG Version**

Tell us the version of OIG that you are using

**Potential Fix**

Do you know potential data sources that we should include to improve OIG?
```

Sources: [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:10-28]()

## Bug Reporting Workflow

### Bug Reporting Flow Diagram

```mermaid
flowchart TD
    User["User"] -->|"Identifies issue in model response"| CreateIssue["Create GitHub issue"]
    CreateIssue --> FillTemplate["Fill bug report template"]
    FillTemplate --> DescribeBug["Describe bug"]
    FillTemplate --> IncludeLog["Include conversation log"]
    FillTemplate --> SpecifyBehavior["Specify expected behavior"]
    FillTemplate --> IndicateVersion["Indicate model version"]
    FillTemplate --> SuggestFix["Suggest potential fix"]
    
    DescribeBug & IncludeLog & SpecifyBehavior & IndicateVersion & SuggestFix --> SubmitIssue["Submit issue"]
    SubmitIssue --> TeamReview["OpenDataHub team review"]
    
    TeamReview --> ValidBug{"Is valid bug?"}
    ValidBug -->|"Yes"| Prioritize["Prioritize for fixing"]
    ValidBug -->|"No"| CloseIssue["Close issue with explanation"]
    
    Prioritize --> Backlog["Add to backlog or fix immediately"]
```

Sources: [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:1-33](), [README.md:81-84]()

## Bug Fixing Process

### Data-Centric Approach to Fixes

Most bugs in the system are fixed by adding appropriate training data rather than changing code. This reflects the fundamental approach of the OpenDataHub system, where model behavior is primarily controlled through the data it's trained on.

### Steps to Fix a Bug

To fix a bug:

1. Create or identify training examples that would teach the model the correct behavior
2. Add this data to the appropriate file in the `data` folder or create a new data file
3. Make a pull request that references the issue it's intended to fix

Sources: [README.md:86-92]()

### Data Format for Bug Fixes

Bug fixes can be provided in several formats:

| Format | Description | Example |
|--------|-------------|---------|
| IOPairs | Input/output pairs | `IOPairs:` <br> `- input: "What is 2+2?"` <br> `  output: "2+2=4"` |
| Text | Raw text examples | `Text:` <br> `- text: "Complete text example"` |
| HuggingFace | Links to HuggingFace datasets | `HuggingFace:` <br> `- link: "dataset-link"` |
| OpenAI JSONL | OpenAI JSONL format | `OpenAIJsonl:` <br> `- link: "jsonl-link"` |

Sources: [README.md:28-59]()

### Bug Fixing Workflow Diagram

```mermaid
flowchart TD
    TeamMember["OpenDataHub team or contributor"] --> IdentifyIssue["Identify issue to fix"]
    IdentifyIssue --> DevelopData["Develop training data to address issue"]
    DevelopData --> FormatData["Format data according to standards"]
    
    FormatData --> AddData["Add data to data/ folder"]
    AddData --> CreatePR["Create pull request"]
    CreatePR --> ReferenceIssue["Reference original issue in PR"]
    
    ReferenceIssue --> PRReview["PR review process"]
    PRReview --> Approved{"Approved?"}
    Approved -->|"Yes"| MergePR["Merge PR"]
    Approved -->|"No"| RequestChanges["Request changes"]
    RequestChanges --> FormatData
    
    MergePR --> RetrainModel["Retrain model"]
    RetrainModel --> UpdateModelYaml["Update model.yaml"]
    UpdateModelYaml --> VerifyFix["Verify bug is fixed"]
    VerifyFix --> CloseIssue["Close original issue"]
```

Sources: [README.md:86-92]()

## Model Training and Verification

### Training Process

When bug fixes are merged:

1. The model is retrained with the new data
2. Training parameters are specified in the `training.yaml` file
3. The training log is committed to the repository
4. The updated model is referenced in `model.yaml`

### Training Configuration

Training configuration is specified in `training.yaml`, which includes:

```yaml
Training:
  - lr: 0.0001
  - momentum: 0.99
Mixture:
  - pile: 0.5
  - soda: 0.5
```

This configuration determines both the training parameters and the dataset mixture weights.

Sources: [README.md:61-75]()

### Verification

After training, the fixed model should be tested against the original bug report to verify the issue has been resolved. This typically involves running the same conversation that triggered the bug and confirming the model now produces the expected output.

## System Integration

### Bug Report to Model Fix Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserConversation["User conversation with bot"]
        ExpectedResponse["Expected response"]
        ActualResponse["Actual response"]
        BugDescription["Bug description"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        IssueTemplate["GitHub Issue Template<br>openchatkit--bug-report.md"]
        DataYAML["data/ YAML files"]
        TrainingYAML["training.yaml configuration"]
        ModelYAML["model.yaml reference"]
        TrainingLog["training_log documentation"]
    end
    
    UserConversation & ExpectedResponse & ActualResponse --> BugDescription
    BugDescription --> IssueTemplate
    IssueTemplate --> DataYAML
    DataYAML --> TrainingYAML
    TrainingYAML --> TrainingLog
    TrainingLog --> ModelYAML
```

Sources: [README.md:3-5](), [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:10-32]()

### Data Flow for Bug Fixes

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ProblemResponse["Problematic bot response"]
        DesiredResponse["Desired bot response"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        DataFolder["data/ folder YAML files"]
        IOPairsFormat["IOPairs data format"]
        TextFormat["Text data format"]
        HuggingFaceFormat["HuggingFace data format"]
        JsonlFormat["OpenAIJsonl data format"]
        MixtureWeights["training.yaml Mixture weights"]
        TrainingProcess["Model Training Process"]
        TrainingLogOutput["training_log output"]
        ModelYamlRef["model.yaml reference"]
    end
    
    ProblemResponse & DesiredResponse --> DataFolder
    DataFolder --> IOPairsFormat & TextFormat & HuggingFaceFormat & JsonlFormat
    IOPairsFormat & TextFormat & HuggingFaceFormat & JsonlFormat --> MixtureWeights
    MixtureWeights --> TrainingProcess
    TrainingProcess --> TrainingLogOutput
    TrainingProcess --> ModelYamlRef
    ModelYamlRef --> ProblemResponse
```

Sources: [README.md:13-25](), [README.md:28-59](), [README.md:61-75]()

### Bug Life Cycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Reported: "User creates issue"
    Reported --> Triaged: "Team reviews issue"
    Triaged --> Accepted: "Valid bug identified"
    Triaged --> Rejected: "Not a bug or won't fix"
    Accepted --> InProgress: "Fix being developed"
    InProgress --> PRSubmitted: "Pull request created"
    PRSubmitted --> PRReviewed: "Team reviews PR"
    PRReviewed --> PRApproved: "Changes approved"
    PRReviewed --> PRChangesRequested: "Changes requested"
    PRChangesRequested --> PRSubmitted: "Updated PR"
    PRApproved --> Merged: "PR merged to main"
    Merged --> ModelTrained: "New model trained"
    ModelTrained --> Verified: "Fix validated"
    Verified --> [*]: "Issue closed"
    Rejected --> [*]: "Issue closed"
```

Sources: [README.md:77-92]()

## Best Practices for Bug Reporting and Fixing

### For Bug Reporters

1. **Be specific** about what behavior is incorrect
2. **Provide complete conversation logs** to show context
3. **Clearly state expected output** to guide the fix
4. **Suggest potential fixes** if possible, especially data sources
5. **Check if similar issues exist** before creating a new one

### For Bug Fixers

1. **Focus on data quality** over quantity when creating training examples
2. **Create counterexamples** that specifically address the incorrect behavior
3. **Ensure proper formatting** of the data files
4. **Reference the original issue** in your pull request
5. **Test your fix** with the original problematic input

## Conclusion

The bug reporting and fixing process in OpenDataHub focuses on a data-centric approach to improving model performance. By providing clear bug reports with conversation logs and expected outputs, contributors can help identify areas for improvement. Then, by adding appropriate training data, these issues can be addressed in a systematic way, leading to continuous model improvement over time.

---

# Page: Adding New Data Sources

# Adding New Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/oig--new-data-source.md](.github/ISSUE_TEMPLATE/oig--new-data-source.md)
- [README.md](README.md)
- [data/unified_flan.yaml](data/unified_flan.yaml)
- [data/unified_ni.yaml](data/unified_ni.yaml)
- [data/unified_p3.yaml](data/unified_p3.yaml)

</details>



## Purpose and Scope

This document explains how to contribute new data sources to the OpenDataHub to improve the performance of the OpenChatKit bot. It covers the data model, accepted data formats, the process for proposing and adding new data sources, and how these contributions are used in model training.

For information about reporting bugs in the bot's performance, see [Bug Reporting and Fixing](#5.1). For creating specialized versions of the bot for specific tasks, see [Creating Specialized Bots](#5.3).

Sources: [README.md:77-93]()

## Data Model Overview

In OpenDataHub, the training data is organized as a set of "slices," where each slice corresponds to a single file in the `data` folder. Each slice contains a set of input-output pairs or text sequences in a specific format.

```mermaid
graph TD
    subgraph "Data Model Structure"
        A["Training Set"] --> B1["Slice 1 (file1.yaml)"]
        A --> B2["Slice 2 (file2.yaml)"]
        A --> B3["Slice 3 (file3.yaml)"]
        A --> B4["..."]
        
        B1 --> C1["Input-Output Pairs"]
        B2 --> C2["Input-Output Pairs"]
        B3 --> C3["Input-Output Pairs"]
        
        C1 --> D1["Human-Bot Format<br>&lt;human&gt;: xxxx<br>&lt;bot&gt;: yyyy"]
        C2 --> D2["Human-Bot Format<br>&lt;human&gt;: xxxx<br>&lt;bot&gt;: yyyy"]
        C3 --> D3["Human-Bot Format<br>&lt;human&gt;: xxxx<br>&lt;bot&gt;: yyyy"]
    end
```

Different slices can be weighted differently during training, as specified in the `training.yaml` file. For example, one dataset might be weighted more heavily than others to emphasize certain types of interactions.

Sources: [README.md:11-26](), [data/unified_ni.yaml:1-17](), [data/unified_p3.yaml:1-17](), [data/unified_flan.yaml:1-17]()

## Supported Data Formats

OpenDataHub supports multiple data formats for contributions:

| Format | Description | Example Structure |
|--------|-------------|-------------------|
| IOPairs | Collection of input/output pairs | `IOPairs:` <br> `- input: "User query"` <br> `  output: "Bot response"` |
| Text | Collection of pure text | `Text:` <br> `- text: "Text content"` |
| HuggingFace | Link to a HuggingFace dataset | `HuggingFace:` <br> `- link: "URL to dataset"` |
| OpenAI JSONL | Link to dataset in OpenAI format | `OpenAIJsonl:` <br> `- link: "URL to dataset"` |

Most dialogue datasets in the repository follow a common format:
```
<human>: [user input text]
<bot>: [model response text]
```

Sources: [README.md:27-59](), [data/unified_ni.yaml:16-17](), [data/unified_p3.yaml:16-17](), [data/unified_flan.yaml:16-17]()

## Data Source Contribution Process

```mermaid
flowchart TD
    A["Identify Need for New Data Source"] --> B["Create Issue Using Template"]
    B --> C["Prepare Data Source YAML File"]
    C --> D["Prepare Dataset in Supported Format"]
    D --> E["Submit Pull Request"]
    E --> F["Review Process"]
    F --> G["Model Training"]
    G --> H["Updated Model Deployment"]
    
    subgraph "Required Metadata" 
        M1["pretty_name"]
        M2["license"]
        M3["language"]
        M4["multilinguality"]
        M5["download_link"]
        M6["source"]
        M7["task_types"]
        M8["processed_by"]
        M9["description"]
    end
    
    C -.-> M1
```

### 1. Create an Issue

To propose a new data source, start by creating an issue using the "OIG: New Data Source" template. This template contains fields for all the required metadata and a section for example prompts that you believe the data source will help the model perform well on.

Sources: [.github/ISSUE_TEMPLATE/oig--new-data-source.md:1-35]()

### 2. Prepare Data Source YAML File

Create a YAML file for your data source with the following metadata:

```mermaid
graph TD
    subgraph "Data Source YAML Structure"
        A["Data Source YAML File"] --> B1["pretty_name: Human-readable name"]
        A --> B2["license: Data license"]
        A --> B3["language: Language code(s)"]
        A --> B4["multilinguality: monolingual/multilingual"]
        A --> B5["download_link: URL to dataset"]
        A --> B6["source: Original source of data"]
        A --> B7["task_types: Purpose (e.g., dialogue)"]
        A --> B8["processed_by: Your username"]
        A --> B9["description: Format description"]
    end
```

Example data source YAML file structure:

```yaml
pretty_name: Dataset Name
license:
  - license-name
language:
  - en
multilinguality:
  - monolingual
download_link:
  - https://example.com/dataset.zip
source:
  - https://original-source.com
task_types:
  - dialogue
processed_by:
  - username
description:
  - "<human>: xxxx\n<bot>: yyyy"
```

Sources: [data/unified_ni.yaml:1-17](), [data/unified_p3.yaml:1-17](), [data/unified_flan.yaml:1-17](), [.github/ISSUE_TEMPLATE/oig--new-data-source.md:10-30]()

### 3. Prepare the Dataset

Format your dataset according to one of the supported formats (IOPairs, Text, HuggingFace, or OpenAI JSONL). Ensure the data is clean, high-quality, and follows the appropriate format for the task type.

For dialogue datasets, the most common format is:
```
<human>: [user query]
<bot>: [bot response]
```

Make the dataset available via a public download link that can be included in your YAML file.

Sources: [README.md:27-59](), [data/unified_ni.yaml:16-17]()

### 4. Submit a Pull Request

Submit a pull request that adds your data source YAML file to the `data` directory. Reference the issue number in your pull request.

```mermaid
graph TD
    subgraph "Pull Request to Model Process"
        A["Submit PR with new data/dataset.yaml"] --> B["PR Review"]
        B --> C["PR Merged"]
        C --> D["Update training.yaml with dataset weights"]
        D --> E["Train Model"]
        E --> F["Update model.yaml"]
        F --> G["Update training_log"]
    end
```

Sources: [README.md:61-75](), [README.md:86-93]()

## Testing and Validation

### Example Prompts

When proposing a new data source, include example prompts that demonstrate the value of your dataset. These prompts should be tasks or queries that you believe the model will handle better after training on your data.

Example:
```
Human: Explain the process of photosynthesis in simple terms.
Bot: [Expected improved response after training on your dataset]
```

### Model Training and Evaluation

After a pull request is merged, the OpenDataHub team will trigger a model training process. The hyperparameters for training, including the specific mixture of data, will be specified in `training.yaml`.

Example `training.yaml` structure:
```yaml
Training:
  - lr: 0.0001
  - momentum: 0.99
Mixture:
  - dataset1: 0.5
  - dataset2: 0.5
```

After training, the `training_log` file will be updated with training metrics, and `model.yaml` will be updated with information about the newly trained model, including its location and API endpoint for testing.

Sources: [README.md:61-75]()

## Best Practices for Data Source Contributions

1. **Quality over Quantity**: Focus on high-quality, diverse data that addresses specific weaknesses in the current model
2. **Documentation**: Provide clear metadata and documentation for your dataset
3. **License Compliance**: Ensure your dataset has an appropriate license for inclusion in OpenDataHub
4. **Format Consistency**: Follow the established format patterns for your data type
5. **Testing**: Include example prompts that demonstrate the value of your dataset

By following these guidelines, you can effectively contribute new data sources that improve the capabilities of the OpenChatKit bot.

Sources: [README.md:77-99]()

## Integration with Overall Contribution Workflow

```mermaid
flowchart TD
    A["Identify Issue"] -->|"Model doesn't perform well"| B["Bug Report (#5.1)"]
    A -->|"Missing capability"| C["New Data Source (#5.2)"]
    A -->|"Special use case"| D["Specialized Bot (#5.3)"]
    
    B --> E["Fix with Data"]
    C --> E
    D --> E
    
    E --> F["Data in data/"]
    F --> G["Training"]
    G --> H["Improved Model"]
    
    subgraph "New Data Source Process"
        C1["Create Issue with Template"] --> C2["Prepare YAML File"]
        C2 --> C3["Prepare Dataset"]
        C3 --> C4["Submit PR"]
    end
    
    C -.-> C1
```

This diagram shows how adding new data sources fits into the overall contribution workflow of the OpenDataHub project, connecting with bug reporting and specialized bot creation processes.

Sources: [README.md:77-99](), [.github/ISSUE_TEMPLATE/oig--new-data-source.md:1-35]()

---

# Page: Creating Specialized Bots

# Creating Specialized Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/unified_abstact_infill.yaml](data/unified_abstact_infill.yaml)
- [data/unified_cot_instructions.yaml](data/unified_cot_instructions.yaml)
- [data/unified_image_prompts_instructions.yaml](data/unified_image_prompts_instructions.yaml)

</details>



## Purpose and Scope

This document explains how to create specialized versions of the OpenChatKit bot for specific tasks or domains. Unlike contributing to the main bot, specialization involves creating a dedicated branch with custom training data and configurations tailored for a particular use case. For information about contributing to the main bot, see [Contribution Workflow](#5) and [Adding New Data Sources](#5.2).

## Overview of Bot Specialization

Specialization allows you to create purpose-built variations of the OpenChatKit bot optimized for specific tasks such as code generation, text-to-SQL, scientific reasoning, or creative writing. Specialized bots typically perform better on their target task than general-purpose models.

```mermaid
flowchart TD
    A["General Purpose Bot<br>(Main Branch)"] --> B["Specialized Bot Branch"]
    B --> C["Task-Specific Dataset"]
    B --> D["Custom Training Configuration"]
    C --> E["Specialized Model Training"]
    D --> E
    E --> F["Specialized Bot Deployment"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [README.md:94-97]()

## Creating a Specialization Branch

The first step in creating a specialized bot is to create a dedicated branch in the OpenDataHub repository. This branch will contain your specialized datasets, training configurations, and model definitions.

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create New Branch"]
    B --> C["Branch Naming<br>e.g., 'specialized/text2sql'"]
    C --> D["Push Branch to Repository"]
```

Sources: [README.md:94-97]()

## Preparing Task-Specific Datasets

Specialized bots require task-specific training data that focuses on the target capability. You can either select existing datasets from the repository or create new ones.

### Dataset Types for Specialization

The OpenDataHub supports various dataset formats suitable for different specialization needs:

| Dataset Type | Best For | Format Structure |
|--------------|----------|------------------|
| Input/Output Pairs | Task-oriented bots | `input`: query/instruction<br>`output`: desired response |
| Pure Text | Knowledge/style specialization | `text`: continuous text samples |
| HuggingFace Datasets | Leveraging existing resources | `link`: URL to HuggingFace dataset |
| OpenAI JSONL | Fine-tuning format compatibility | `link`: URL to JSONL file |

Sources: [README.md:28-59](), [data/unified_cot_instructions.yaml:1-17]()

### Example Task-Specific Datasets

The repository contains several specialized datasets that can serve as examples:

1. **Chain of Thought (CoT) Instructions** - For reasoning-focused bots
2. **Abstract Infilling** - For document completion tasks
3. **Image Prompts Instructions** - For generating image descriptions/prompts

Each specialized dataset is defined in a YAML file with metadata including language, source, task type, and processing information.

```mermaid
classDiagram
    class "SpecializedDataset" {
        pretty_name: String
        license: String[]
        language: String[]
        multilinguality: String[]
        download_link: String[]
        source: String[]
        task_types: String[]
        processed_by: String[]
        description: String[]
    }
    
    "SpecializedDataset" <|-- "CoTInstructions"
    "SpecializedDataset" <|-- "AbstractInfill"
    "SpecializedDataset" <|-- "ImagePrompts"
```

Sources: [data/unified_cot_instructions.yaml:1-17](), [data/unified_abstact_infill.yaml:1-17](), [data/unified_image_prompts_instructions.yaml:1-17]()

### Creating New Specialized Datasets

To create a new specialized dataset:

1. Create a new YAML file in the `data/` directory with a descriptive name
2. Define the dataset metadata (language, license, source, etc.)
3. Specify the dataset format and content
4. Provide a download link to the actual data

For dialogue datasets, follow the standard format:
```
<human>: [user input text]
<bot>: [desired bot response]
```

Sources: [data/unified_cot_instructions.yaml:16-17](), [README.md:28-59]()

## Configuring Training for Specialization

Once you have prepared your specialized datasets, you need to configure the training process to properly utilize them.

### Training Configuration File

The training configuration is defined in a `training.yaml` file that specifies:

1. Learning rate and optimization parameters
2. Dataset mixture weights
3. Model architecture settings (if needed)
4. Any specialized training techniques (e.g., reinforcement learning from human feedback)

```mermaid
graph TD
    subgraph "training.yaml"
        A["Training Parameters<br>lr, momentum, etc."] 
        B["Dataset Mixture<br>dataset1: weight1<br>dataset2: weight2"]
        C["Model Configuration<br>Architecture, size, etc."]
    end
    
    subgraph "Training Process"
        D["Dataset Loading"]
        E["Model Training"]
        F["Model Evaluation"]
        G["Model Checkpointing"]
    end
    
    A --> E
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
```

Sources: [README.md:62-75]()

### Dataset Mixing Strategy

For effective specialization, the dataset mixture is crucial. Typically, you'll want to:

1. Give higher weight to your specialized task datasets
2. Include some general-purpose data at lower weights to maintain general capabilities
3. Balance similar datasets to prevent overfitting to a particular data source

Example mixture configuration:
```yaml
Mixture:
  - specialized_dataset: 0.6
  - general_dialogue: 0.2
  - task_related_dataset: 0.2
```

Sources: [README.md:66-72]()

## Training and Deploying Specialized Models

### Training Process

When your specialized branch is ready with custom datasets and training configuration:

1. Initiate training using the configurations in your `training.yaml` file
2. Monitor the training process and collect logs
3. Evaluate the specialized model on your target task
4. Iterate on the dataset and configuration if necessary

After successful training, a `training_log` file will be created documenting the training process, and a `model.yaml` file will specify where to find the trained model.

```mermaid
sequenceDiagram
    participant U as User
    participant G as Git Branch
    participant T as Training System
    participant M as Model Registry
    
    U->>G: Create specialized branch
    U->>G: Add specialized datasets
    U->>G: Configure training.yaml
    G->>T: Trigger training
    T->>T: Train specialized model
    T->>G: Commit training_log
    T->>M: Register model
    M->>G: Create model.yaml
    G->>U: Specialized model ready
```

Sources: [README.md:73-75]()

### Model Versioning and Deployment

The specialized model will have its own versioning in the specialized branch, allowing for:

1. Sequential improvements to the specialized model
2. Tracking of performance metrics across versions
3. Deployment of the specialized model via API endpoints

For API deployment, the model details will be specified in the `model.yaml` file, which may include a Together API endpoint for accessing your specialized bot.

Sources: [README.md:73-75]()

## Example Specialization Use Cases

Here are some typical specialization scenarios:

| Specialization Type | Key Datasets | Training Focus | Example Use Case |
|---------------------|--------------|----------------|------------------|
| Text2SQL | SQL query/response pairs | Database schema understanding | Database query interface |
| Creative Writing | Story completions, writing examples | Creativity, style consistency | Story generation assistant |
| Mathematical Reasoning | Chain-of-thought math solutions | Step-by-step problem solving | Math tutor bot |
| Code Generation | Code examples, documentation | Syntax correctness, efficiency | Programming assistant |
| Image Prompting | Image descriptions/prompts | Descriptive language | AI art prompt generator |

Sources: [README.md:97](), [data/unified_image_prompts_instructions.yaml:1-17](), [data/unified_cot_instructions.yaml:1-17]()

## Specialization Best Practices

To create effective specialized bots:

1. **Focus your dataset**: Ensure your specialized dataset closely matches your target use case
2. **Maintain balance**: Include enough diversity to prevent overfitting
3. **Evaluate thoroughly**: Test your specialized bot on a variety of inputs within your target domain
4. **Iterate incrementally**: Make small, measurable improvements to your specialized bot
5. **Document clearly**: Describe your specialization clearly in your branch README

```mermaid
graph LR
    A["Define Specialization<br>Goal"] --> B["Gather/Create<br>Specialized Data"]
    B --> C["Configure<br>Training"]
    C --> D["Train<br>Specialized Model"]
    D --> E["Evaluate<br>Performance"]
    E -->|"Needs Improvement"| B
    E -->|"Satisfactory"| F["Deploy<br>Specialized Bot"]
```

Sources: [README.md:94-99]()

## Conclusion

Creating specialized bots in OpenDataHub allows you to leverage the foundation of the general-purpose model while optimizing for specific tasks or domains. By creating a dedicated branch with task-specific datasets and appropriate training configurations, you can develop high-performing specialized bots that excel at their target tasks while still maintaining the general capabilities of the base model.