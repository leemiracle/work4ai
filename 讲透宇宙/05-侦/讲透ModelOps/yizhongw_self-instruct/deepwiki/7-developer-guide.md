<!-- source: DeepWiki mcp.deepwiki.com · repo yizhongw/self-instruct · page 7 Developer Guide · fetched 2026-11-28 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides comprehensive documentation for developers who want to use, extend, or contribute to the Self-Instruct framework. It covers environment setup, system usage, customization options, and troubleshooting tips. For an overview of the Self-Instruct framework, see [Overview](#1). For details about the system architecture, see [System Architecture](#2).

## Environment Setup

### Prerequisites

Before using the Self-Instruct framework, ensure you have:

1. Python 3.7+
2. OpenAI API key (required for generating instructions and instances)
3. Git (for cloning the repository)

### Installation

```bash
# Clone the repository
git clone https://github.com/yizhongw/self-instruct.git
cd self-instruct

# Set up environment variables
export OPENAI_API_KEY=your_api_key_here
```

Sources: [README.md:36-38]()

## System Usage Workflow

The Self-Instruct framework follows a pipeline architecture where each component processes data and passes it to the next component. The following diagram illustrates the high-level workflow:

**Self-Instruct Development Workflow**

```mermaid
flowchart LR
    A["Seed Tasks"] --> B["Instruction Generation"]
    B --> C["Classification Detection"]
    C --> D["Instance Generation"]
    D --> E["Data Preparation"]
    E --> F["Fine-tuning"]
    F --> G["Improved Model"]
    
    I["generate_instructions.sh"] -.-> B
    J["is_clf_or_not.sh"] -.-> C
    K["generate_instances.sh"] -.-> D
    L["prepare_for_finetuning.sh"] -.-> E
    M["finetune_gpt3.sh"] -.-> F
```

Sources: [README.md:39-53]()

### Step 1: Generate Instructions

Run the instruction generation script to create new instructions based on seed tasks.

```bash
./scripts/generate_instructions.sh
```

This script uses `bootstrap_instructions.py` to:
1. Load seed tasks from `data/seed_tasks.jsonl`
2. Generate new instructions using GPT-3
3. Filter out similar or low-quality instructions
4. Save results to `machine_generated_instructions.jsonl`

Sources: [README.md:42-43](), [scripts/generate_instructions.sh]()

### Step 2: Classify Instructions

Run the classification detection script to identify whether each instruction represents a classification task.

```bash
./scripts/is_clf_or_not.sh
```

This uses `identify_clf_or_not.py` to determine if each instruction is a classification task and saves the results to `is_clf_or_not_*.jsonl`.

Sources: [README.md:45-46](), [scripts/is_clf_or_not.sh]()

### Step 3: Generate Instances

Generate input-output pairs for each instruction.

```bash
./scripts/generate_instances.sh
```

This script uses `generate_instances.py` to create instances for each instruction and saves them to `machine_generated_instances.jsonl`.

Sources: [README.md:48-49](), [scripts/generate_instances.sh]()

### Step 4: Prepare Data for Fine-tuning

Process and format the generated data for fine-tuning.

```bash
./scripts/prepare_for_finetuning.sh
```

This script uses `prepare_for_finetuning.py` to filter, process, and reformat the data into a format suitable for fine-tuning GPT-3.

Sources: [README.md:51-52](), [scripts/prepare_for_finetuning.sh]()

### Step 5: Fine-tune the Model

Fine-tune a language model using the prepared data.

```bash
./scripts/finetune_gpt3.sh
```

This script fine-tunes GPT-3 on the prepared data using the OpenAI API.

Sources: [README.md:27](), [scripts/finetune_gpt3.sh]()

## Component Architecture

The following diagram maps the natural language components to code entities:

**Self-Instruct Component Architecture**

```mermaid
graph TD
    A["Seed Tasks\n(data/seed_tasks.jsonl)"] --> B["Instruction Generator\n(bootstrap_instructions.py)"]
    B --> C["Instruction Set\n(machine_generated_instructions.jsonl)"]
    
    C --> D["Classification Detector\n(identify_clf_or_not.py)"]
    D --> E["Classification Info\n(is_clf_or_not_*.jsonl)"]
    
    C --> F["Instance Generator\n(generate_instances.py)"]
    E --> F
    F --> G["Instances\n(machine_generated_instances.jsonl)"]
    
    G --> H["Data Preparer\n(prepare_for_finetuning.py)"]
    A -.-> H
    H --> I["Training Data\n(gpt3_finetuning_data.jsonl)"]
    
    I --> J["Fine-tuner\n(finetune_gpt3.sh)"]
    J --> K["Fine-tuned Model"]
```

Sources: [README.md:39-53]()

## Data Flow Details

The following diagram shows the detailed data flow between components, including file formats and transformations:

**Self-Instruct Data Flow**

```mermaid
sequenceDiagram
    participant ST as "seed_tasks.jsonl"
    participant BI as "bootstrap_instructions.py"
    participant MGI as "machine_generated_instructions.jsonl"
    participant ICON as "identify_clf_or_not.py"
    participant ICLF as "is_clf_or_not_*.jsonl"
    participant GI as "generate_instances.py"
    participant MGInst as "machine_generated_instances.jsonl"
    participant PFT as "prepare_for_finetuning.py"
    participant FTD as "gpt3_finetuning_data.jsonl"
    participant FT as "finetune_gpt3.sh"
    participant LM as "Fine-tuned LM"
    
    ST->>BI: Seed tasks as JSON objects
    BI->>MGI: Generated instructions
    MGI->>ICON: Instructions for classification
    ICON->>ICLF: Classification results
    MGI->>GI: Instructions for instance generation
    ICLF->>GI: Classification information
    GI->>MGInst: Generated instances
    MGInst->>PFT: Instances for processing
    ST-->>PFT: Optional additional seed tasks
    PFT->>FTD: Formatted training data
    FTD->>FT: Training data for fine-tuning
    FT->>LM: API calls to OpenAI
```

Sources: [README.md:39-53]()

## Customization Options

### Using Custom Seed Tasks

You can use your own seed tasks by creating a JSONL file with the following format:

```
{"instruction": "your instruction", "instances": [{"input": "example input", "output": "example output"}]}
```

Place your custom seed tasks file in the appropriate location and modify the scripts to use it.

### Using Different Language Models

The current implementation uses GPT-3 via the OpenAI API. To use a different model:

1. Modify the API calls in the Python modules
2. Update the prompts to match the capabilities of your model
3. Adjust the fine-tuning process as needed

## Evaluation Framework

Self-Instruct includes a framework for evaluating instruction-following capabilities. For detailed information, refer to [Evaluation Framework](#5).

### Key Evaluation Files

| File | Description |
|------|-------------|
| `human_eval/user_oriented_instructions.jsonl` | 252 expert-written tasks for evaluation |
| `human_eval/README.md` | Documentation for the human evaluation process |

Sources: [README.md:32-33]()

## Troubleshooting

### Common Issues

1. **API Rate Limiting**: The OpenAI API has rate limits. If you encounter errors, consider adding delays between API calls.

2. **Low-Quality Generations**: If the generated instructions or instances are of low quality:
   - Adjust the temperature and other generation parameters
   - Modify the filtering criteria
   - Use more diverse seed tasks

3. **Memory Issues**: For large datasets, you may encounter memory issues. Consider processing data in batches.

## Data Quality Considerations

The Self-Instruct data is generated by a language model and may contain errors or biases. According to the analysis in the paper, about 46% of the data points may have issues. Consider implementing additional filtering mechanisms or manual review processes for critical applications.

Sources: [README.md:29-30]()

## Contributing Guidelines

### Code Style

- Follow PEP 8 guidelines for Python code
- Add docstrings to all functions and classes
- Write descriptive variable names

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request with a clear description of the changes

### Documentation

- Update the relevant documentation when making changes
- Include examples where appropriate
- Document any new features or parameters

## Advanced Usage: Integration with Other Systems

**Self-Instruct Integration Architecture**

```mermaid
graph TD
    A["Your Application"] --> B["Custom Seed Tasks"]
    B --> C["Self-Instruct Pipeline"]
    C --> D["Fine-tuned Model"]
    D --> A
    
    E["Evaluation System"] --> D
    E --> F["Performance Metrics"]
    F --> A
    
    G["Data Filtering System"] --> C
    A --> G
```

Sources: [README.md:36-38]()