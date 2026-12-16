<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Manufacturing QA VLM Fine-Tuning · fetched 2026-11-26 -->

# Manufacturing QA VLM Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/.python-version](examples/car-maker-identification/.python-version)
- [examples/car-maker-identification/Makefile](examples/car-maker-identification/Makefile)
- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/car-maker-identification/configs/eval_lfm_1.6B_raw_generation.yaml](examples/car-maker-identification/configs/eval_lfm_1.6B_raw_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_1.6B_structured_generation.yaml](examples/car-maker-identification/configs/eval_lfm_1.6B_structured_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_100.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_100.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_1000.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_1000.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_200.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_200.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_500.yaml](examples/car-maker-identification/configs/eval_lfm_3B_checkpoint_500.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_raw_generation.yaml](examples/car-maker-identification/configs/eval_lfm_3B_raw_generation.yaml)
- [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml](examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



This page documents the car-maker-identification example, demonstrating a complete workflow for fine-tuning Vision-Language Models (VLMs) for manufacturing quality assurance and industrial classification tasks. The implementation utilizes Low-Rank Adaptation (LoRA), serverless GPU compute via Modal, and a model-agnostic evaluation framework.

Sources: [examples/car-maker-identification/README.md:1-6]()

## Overview and Purpose

In manufacturing environments, identifying specific components or brand markers is a common requirement for automated quality inspection. This example provides a systematic approach to:
1.  **Baseline Evaluation**: Assessing pre-trained LFM2-VL models on domain-specific data using `src.car_maker_identification.evaluate` [examples/car-maker-identification/Makefile:1-2]().
2.  **Structured Generation**: Using constrained decoding to enforce valid classification outputs.
3.  **Parameter-Efficient Fine-Tuning**: Improving accuracy using LoRA via `src.car_maker_identification.fine_tune` [examples/car-maker-identification/Makefile:7-8]().

Sources: [examples/car-maker-identification/README.md:26-34](), [examples/car-maker-identification/Makefile:1-8]()

## System Architecture

The workflow is designed to be model-agnostic, supporting various sizes of the LFM2-VL family (450M, 1.6B, and 3B parameters). It bridges high-level configuration (`EvaluationConfig` and YAML configs) with low-level inference and training execution.

### Logic Flow Diagram
The following diagram illustrates the data flow from raw dataset to fine-tuned model evaluation, mapping natural language objectives directly to code entities.

**Manufacturing QA Fine-Tuning Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawImageDataset"] --> B["EvaluationConfig"]
        C["YAMLConfigFiles"] --> B
    end

    subgraph "CodeEntitySpace"
        B --> D["src.car_maker_identification.evaluate"]
        B --> E["src.car_maker_identification.fine_tune"]
        D --> F["load_model_and_processor()"]
        E --> G["setup_lora_config()"]
    end

    subgraph "EvaluationOutputSpace"
        F --> H["EvalReport"]
        G --> I["LoRAAdapters"]
        H --> J["WeightsAndBiasesLogs"]
        I --> K["FineTunedEvaluation"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
```
Sources: [examples/car-maker-identification/README.md:153-165](), [examples/car-maker-identification/Makefile:1-8]()

## Key Implementation Components

### 1. Evaluation Framework
The evaluation logic is encapsulated in `src/car_maker_identification/evaluate.py`. It leverages Modal's serverless infrastructure to run benchmarks across different model variants specified via command-line arguments or Make targets [examples/car-maker-identification/Makefile:1-2]().

*   **Infrastructure**: Uses high-performance GPUs via Modal [examples/car-maker-identification/README.md:71-72]().
*   **Metric Tracking**: Integrates with Weights & Biases (`wandb`) to log accuracy and evaluation metrics [examples/car-maker-identification/README.md:73]().

Sources: [examples/car-maker-identification/README.md:71-75](), [examples/car-maker-identification/Makefile:1-2]()

### 2. Structured Generation
To ensure the VLM provides valid manufacturer names (and not conversational filler), the system supports structured output generation using Outlines.

*   **Mechanism**: Constrains the model's vocabulary to a predefined set of labels defined in configuration files like `configs/eval_lfm_3B_structured_generation.yaml` [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml:5-6]().
*   **Impact**: Increases response consistency and overall classification accuracy [examples/car-maker-identification/README.md:31-32]().

Sources: [examples/car-maker-identification/README.md:30-32](), [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml:1-6]()

### 3. Fine-Tuning with LoRA
Fine-tuning is performed to bridge the gap between general vision capabilities and specific industrial identification requirements.

*   **Approach**: Parameter-efficient fine-tuning (PEFT) using Low-Rank Adaptation (LoRA) to minimize VRAM requirements while maximizing performance [examples/car-maker-identification/README.md:32]().
*   **Configurations**: Provided for multiple scales (`finetune_lfm_450M.yaml`, `finetune_lfm_1.6B.yaml`, `finetune_lfm_3B.yaml`) [examples/car-maker-identification/README.md:57-62]().

Sources: [examples/car-maker-identification/README.md:32](), [examples/car-maker-identification/README.md:57-62]()

## Data and Configuration Space

The system relies on a clean separation between code and configuration. This allows for rapid experimentation without modifying the underlying inference or training logic.

**Configuration and Entity Mapping**
```mermaid
classDiagram
    class EvaluationConfig {
        +str model
        +str dataset
        +bool structured_generation
        +str system_prompt
        +int batch_size
        +from_yaml(file_name)
    }
    class EvalReport {
        +add_record(image, label, pred)
        +get_accuracy()
        +print_confusion_matrix()
        +to_csv()
    }
    class ModalInfrastructure {
        +get_modal_app()
        +get_volume()
        +get_docker_image()
    }
    EvaluationConfig --|> EvalReport : "drives"
    ModalInfrastructure --|> EvaluationConfig : "hosts"
```
Sources: [examples/car-maker-identification/configs/eval_lfm_3B_structured_generation.yaml:1-70]()

## Operational Workflow

### Setup and Environment
The project uses `uv` for dependency management and `Modal` for remote GPU execution [examples/car-maker-identification/README.md:69-72]().
1.  **Clone and Sync**: `uv sync` [examples/car-maker-identification/README.md:150]()
2.  **Modal Setup**: `uv run modal setup` [examples/car-maker-identification/README.md:108]()

### Execution Commands
Users can trigger different stages of the pipeline using `make` commands:

| Stage | Command | Purpose |
| :--- | :--- | :--- |
| **Baseline Eval** | `make evaluate config=eval_lfm_1.6B_raw_generation.yaml` | Evaluate out-of-the-box performance without structured generation. |
| **Structured Eval** | `make evaluate config=eval_lfm_1.6B_structured_generation.yaml` | Evaluate with constrained decoding. |
| **Fine-Tuning** | `make fine-tune config=finetune_lfm_1.6B.yaml` | Start LoRA training on Modal. |

Sources: [examples/car-maker-identification/Makefile:1-9](), [examples/car-maker-identification/README.md:43-62]()

## Summary of Dataset Requirements
A robust dataset for this QA task must satisfy:
*   **Accurate**: Labels must strictly match the expected manufacturer [examples/car-maker-identification/README.md:180-181]().
*   **Diverse**: Must include various angles, lighting conditions, and resolutions representing real-world operational environments [examples/car-maker-identification/README.md:157-158]().

Sources: [examples/car-maker-identification/README.md:157-181]()

---

