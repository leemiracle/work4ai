<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/seamless_communication · page 5 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_requirements.txt](dev_requirements.txt)
- [setup.py](setup.py)
- [src/seamless_communication/cli/m4t/finetune/dataset.py](src/seamless_communication/cli/m4t/finetune/dataset.py)

</details>



This page provides essential resources for developers who want to work with, extend, or contribute to the Seamless Communication framework. It covers development environment setup, workflow practices, and the key tools available to developers. For specific implementation details, see the following dedicated pages:

- For fine-tuning models to specific tasks or languages, see [Fine-tuning](#5.1)
- For converting models between formats, see [Model Conversion](#5.2)
- For setting up and running demo applications, see [Demo Applications](#5.3)

## Development Environment Setup

To set up a development environment for working with the Seamless Communication codebase, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/facebookresearch/seamless_communication.git
   cd seamless_communication
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows, use venv\Scripts\activate
   ```

3. Install the package in development mode with development dependencies:
   ```bash
   pip install -e .
   pip install -r dev_requirements.txt
   ```

The development dependencies include tools for code quality, testing, and additional components:

| Tool | Purpose |
|------|---------|
| `black` | Code formatter |
| `flake8` | Linter for style enforcement |
| `isort` | Import statement organizer |
| `mypy` | Static type checker |
| `pre-commit` | Git hooks for code quality |
| `pytest` | Testing framework |
| `audiocraft` | Audio generation library |

Sources: [setup.py:1-49](), [dev_requirements.txt:1-8]()

## Development Workflow and Architecture

The Seamless Communication codebase is organized into a modular architecture that allows for extension and customization of different components.

```mermaid
graph TD
    subgraph "Development Entry Points"
        CLI["CLI Tools\n(entry_points)"]
        API["Python API"]
    end
    
    subgraph "Core Components"
        Models["Model Implementations"]
        DataPrep["Dataset Preparation"]
        Trainers["Training & Fine-tuning\nLogic"]
        Evaluation["Evaluation & Metrics"]
    end
    
    subgraph "Utility Modules"
        AudioProcessing["Audio Processing"]
        TextProcessing["Text Processing"]
        UnitConversion["Audio-to-Units\nConversion"]
    end
    
    CLI -->|"m4t_finetune"| Trainers
    CLI -->|"m4t_prepare_dataset"| DataPrep
    CLI -->|"m4t_audio_to_units"| UnitConversion
    CLI -->|"m4t_predict/evaluate"| Evaluation
    
    DataPrep --> Models
    Trainers --> Models
    Models --> Evaluation
    
    AudioProcessing --> DataPrep
    TextProcessing --> DataPrep
    UnitConversion --> DataPrep
```

**Diagram: Development Architecture and Workflow in Seamless Communication**

Sources: [setup.py:36-47]()

## Command-Line Tools for Development

The codebase provides several command-line interfaces (CLIs) that serve as entry points for different development tasks:

```mermaid
graph LR
    subgraph "CLI Entry Points"
        FT["m4t_finetune"]
        DP["m4t_prepare_dataset"]
        AU["m4t_audio_to_units"]
        PE["m4t_predict/evaluate"]
        EE["expressivity_evaluate/predict"]
        SE["streaming_evaluate"]
    end
    
    subgraph "Development Tasks"
        T1["Model Fine-tuning"]
        T2["Dataset Preparation"]
        T3["Audio Unit Extraction"]
        T4["Model Evaluation"]
        T5["Expressivity Testing"]
        T6["Streaming Evaluation"]
    end
    
    FT --> T1
    DP --> T2
    AU --> T3
    PE --> T4
    EE --> T5
    SE --> T6
```

**Diagram: CLI Tools and Their Development Tasks**

These command-line tools are defined as entry points in the `setup.py` file and provide the following functionality:

| CLI Tool | Purpose | Entry Point Path |
|----------|---------|------------------|
| `m4t_finetune` | Fine-tune models for specific tasks | `seamless_communication.cli.m4t.finetune.finetune:main` |
| `m4t_prepare_dataset` | Prepare datasets for fine-tuning | `seamless_communication.cli.m4t.finetune.dataset:main` |
| `m4t_audio_to_units` | Convert audio to discrete units | `seamless_communication.cli.m4t.audio_to_units.audio_to_units:main` |
| `m4t_evaluate` | Evaluate model performance | `seamless_communication.cli.m4t.evaluate.evaluate:main` |
| `m4t_predict` | Run inference with models | `seamless_communication.cli.m4t.predict.predict:main` |
| `expressivity_evaluate` | Evaluate expressivity models | `seamless_communication.cli.expressivity.evaluate.evaluate:main` |
| `expressivity_predict` | Run inference with expressivity models | `seamless_communication.cli.expressivity.predict.predict:main` |
| `streaming_evaluate` | Evaluate streaming models | `seamless_communication.cli.streaming.evaluate:main` |

Sources: [setup.py:36-47]()

## Dataset Preparation for Development

A critical part of development is preparing datasets for training and fine-tuning. The `m4t_prepare_dataset` tool helps automate this process.

```mermaid
flowchart TD
    subgraph "Dataset Preparation Workflow"
        Start["Start Preparation"] --> DatasetChoice{"Choose Dataset Source"}
        
        DatasetChoice -->|"FLEURS"| FleursPrepare["Prepare FLEURS Dataset"]
        DatasetChoice -->|"GigaSpeech"| GigaPrepare["Prepare GigaSpeech Dataset"]
        
        FleursPrepare --> InitTokenizer["Initialize Unit\nSpeech Tokenizer"]
        GigaPrepare --> GigaDownload["Download GigaSpeech"]
        
        InitTokenizer --> ExtractUnits["Extract Units from\nTarget Audio"]
        GigaDownload --> CreateManifest2["Create Manifest Files"]
        
        ExtractUnits --> CreateManifest1["Create Manifest Files"]
        
        CreateManifest1 --> End["End: Dataset Ready\nfor Fine-tuning"]
        CreateManifest2 --> End
    end
```

**Diagram: Dataset Preparation Process**

The dataset preparation process involves:

1. **Dataset Source Selection**: Currently supports FLEURS and GigaSpeech datasets
2. **Language Mapping**: Maps between M4T language codes and dataset-specific language codes
3. **Unit Extraction**: Uses `UnitExtractor` to convert audio to discrete units
4. **Manifest Creation**: Produces manifest files that the fine-tuning process can consume

Example command for preparing a FLEURS dataset:

```bash
m4t_prepare_dataset \
    --name google/fleurs \
    --source_lang eng \
    --target_lang fra \
    --split train \
    --save_dir /path/to/save/directory
```

The dataset preparation code supports multiple source datasets:

| Dataset | Description | Requirements |
|---------|-------------|--------------|
| `google/fleurs` | Multilingual speech dataset | None |
| `speechcolab/gigaspeech` | Large English speech dataset | HuggingFace token |

Sources: [src/seamless_communication/cli/m4t/finetune/dataset.py:33-245]()

## Model Customization and Extension

When developing extensions to the Seamless Communication models, you'll typically work with the following components:

```mermaid
flowchart TD
    subgraph "Model Customization Components"
        Tokenizers["Speech/Text\nTokenizers"] --> Encoders["Speech/Text\nEncoders"]
        Encoders --> Decoders["Text/Unit\nDecoders"]
        Decoders --> Vocoders["Vocoders"]
        
        subgraph "Fine-tuning Components"
            FTDataset["Dataset\nPreparation"]
            FTTrainer["UnitY\nFine-tuning"]
            FTConfig["Fine-tuning\nConfiguration"]
        end
        
        FTDataset --> FTTrainer
        FTConfig --> FTTrainer
        
        Tokenizers -.-> FTDataset
        Encoders -.-> FTTrainer
        Decoders -.-> FTTrainer
    end
```

**Diagram: Model Customization Components**

The model customization process typically involves:

1. **Preparing custom datasets**: Using the dataset preparation tools to create compatible data formats
2. **Defining model configurations**: Specifying architecture modifications or hyperparameters
3. **Fine-tuning**: Using the `m4t_finetune` tool to train models on custom data
4. **Evaluation**: Testing the performance of customized models

The primary tools for these tasks are:

- `UnitSpeechTokenizer`: For converting speech to discrete units
- Dataset builder classes: For preparing training data
- Fine-tuning scripts: For modifying model weights

Sources: [src/seamless_communication/cli/m4t/finetune/dataset.py:105-117]()

## Development Best Practices

When developing with the Seamless Communication codebase, consider the following best practices:

1. **Use the pre-commit hooks**: Install the pre-commit hooks to ensure code quality
   ```bash
   pre-commit install
   ```

2. **Test changes thoroughly**: Use the provided evaluation tools to test any model changes

3. **Follow the existing code structure**: Maintain consistency with the existing architecture

4. **Document your changes**: Add appropriate documentation for new features or changes

5. **Contribute back**: Consider contributing improvements back to the main repository

Sources: [dev_requirements.txt:1-8]()

---

