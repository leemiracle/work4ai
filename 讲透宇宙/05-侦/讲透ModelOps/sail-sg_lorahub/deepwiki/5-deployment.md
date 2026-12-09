<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/lorahub · page 5 Deployment · fetched 2026-11-28 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cog.yaml](cog.yaml)
- [predict.py](predict.py)

</details>



This document covers the production deployment of LoRAHub using Cog containerization. LoRAHub provides a containerized web service that allows users to perform dynamic LoRA module composition through a REST API. The deployment system packages the core learning algorithms into a GPU-enabled container that can be deployed on cloud platforms.

For information about the core algorithms being deployed, see [Core Algorithm](#2). For training the LoRA modules that are used during deployment, see [Training Pipeline](#4).

## Deployment Architecture

LoRAHub deployment uses Cog, a containerization platform designed for machine learning models. The deployment consists of two main components: the Cog configuration that defines the runtime environment, and the prediction interface that handles incoming requests.

```mermaid
graph TB
    subgraph "External Interface"
        USER["User Request"]
        API["REST API Endpoint"]
    end
    
    subgraph "Cog Container"
        PREDICT["predict.py::Predictor"]
        SETUP["Predictor.setup()"]
        PREDICT_METHOD["Predictor.predict()"]
    end
    
    subgraph "Core Components"
        ALGORITHM["lorahub.algorithm"]
        LEARNING["lorahub_learning()"]
        CONSTANTS["lorahub.constant"]
        MODULE_NAMES["LORA_MODULE_NAMES"]
    end
    
    subgraph "External Resources"
        HF_MODULES["Hugging Face Hub<br/>LoRA Modules"]
        GPU["GPU Resources"]
    end
    
    USER --> API
    API --> PREDICT
    PREDICT --> SETUP
    PREDICT --> PREDICT_METHOD
    
    PREDICT_METHOD --> LEARNING
    LEARNING --> ALGORITHM
    PREDICT_METHOD --> MODULE_NAMES
    MODULE_NAMES --> CONSTANTS
    
    LEARNING --> HF_MODULES
    SETUP --> GPU
    PREDICT_METHOD --> GPU
    
    style PREDICT fill:#e1f5fe
    style LEARNING fill:#fff3e0
    style MODULE_NAMES fill:#f3e5f5
```

*Sources: cog.yaml, predict.py*

## Container Configuration

The Cog configuration is defined in [cog.yaml:1-17](). This file specifies the runtime environment, dependencies, and entry point for the containerized service.

### Build Environment

The container is configured with GPU support and Python 3.11:

| Configuration | Value |
|---------------|-------|
| GPU Support | `true` |
| Python Version | `3.11` |
| Entry Point | `predict.py:Predictor` |

### Dependencies

The deployment includes pinned versions of core dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | `2.0.1` | Deep learning framework |
| `transformers` | `4.31.0` | Hugging Face transformers |
| `peft` | `0.4.0` | Parameter-efficient fine-tuning |
| `nevergrad` | `0.11.0` | Gradient-free optimization |
| `datasets` | `2.14.3` | Dataset handling |
| `numpy` | `1.25.2` | Numerical computing |
| `tqdm` | `4.65.0` | Progress bars |

*Sources: cog.yaml:4-15*

## Prediction Interface

The `Predictor` class in [predict.py:19-95]() implements the Cog prediction interface. It handles HTTP requests and orchestrates the LoRAHub learning process.

### Request Parameters

The prediction interface accepts the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `example_inputs` | `str` | Input examples, one per line | Sample date inference task |
| `example_outputs` | `str` | Output examples, one per line | Corresponding answers |
| `lora_modules_specified` | `str` | Comma-separated LoRA module names | `None` (random selection) |
| `num_random_lora_modules` | `int` | Number of modules to sample | `20` |
| `max_inference_step` | `int` | Optimization iterations | `40` |
| `seed` | `int` | Random seed for reproducibility | `None` (random) |

*Sources: predict.py:24-52*

### Prediction Flow

The prediction process follows a structured flow from request validation to model composition:

```mermaid
graph TD
    subgraph "Request Processing"
        REQUEST["predict() method"]
        VALIDATE["Input Validation"]
        SEED_GEN["Seed Generation"]
    end
    
    subgraph "Module Selection"
        MODULE_CHECK{"lora_modules_specified?"}
        PARSE_MODULES["Parse specified modules"]
        RANDOM_SAMPLE["random.sample(LORA_MODULE_NAMES)"]
        VALIDATE_MODULES["Validate against LORA_MODULE_NAMES"]
    end
    
    subgraph "Learning Process"
        SPLIT_INPUTS["Split input/output lines"]
        LORAHUB_LEARNING["lorahub_learning()"]
        WEIGHTS_OUTPUT["Print module weights"]
    end
    
    subgraph "Response"
        SAVE_MODEL["torch.save(model)"]
        RETURN_PATH["Return Path(/tmp/out.bin)"]
    end
    
    REQUEST --> VALIDATE
    VALIDATE --> SEED_GEN
    SEED_GEN --> MODULE_CHECK
    
    MODULE_CHECK -->|"Yes"| PARSE_MODULES
    MODULE_CHECK -->|"No"| RANDOM_SAMPLE
    PARSE_MODULES --> VALIDATE_MODULES
    
    VALIDATE_MODULES --> SPLIT_INPUTS
    RANDOM_SAMPLE --> SPLIT_INPUTS
    SPLIT_INPUTS --> LORAHUB_LEARNING
    LORAHUB_LEARNING --> WEIGHTS_OUTPUT
    WEIGHTS_OUTPUT --> SAVE_MODEL
    SAVE_MODEL --> RETURN_PATH
    
    style LORAHUB_LEARNING fill:#fff3e0
    style MODULE_CHECK fill:#e8f5e8
    style RETURN_PATH fill:#e1f5fe
```

*Sources: predict.py:54-95*

### Module Validation

The system validates LoRA module specifications against the registry of available modules. When specific modules are provided via `lora_modules_specified`, each module name is checked against `LORA_MODULE_NAMES` from [lorahub.constant:16](). If no modules are specified, the system randomly samples from the available modules.

*Sources: predict.py:60-67*

### Learning Orchestration

The core learning process is orchestrated through the `lorahub_learning` function call at [predict.py:76-86](). The prediction interface provides the following configuration:

- **Module List**: Either user-specified or randomly sampled modules
- **Examples**: Parsed input/output pairs from the request
- **Optimization**: Maximum iteration steps and loss functions
- **Regularization**: L1 regularization with default coefficients
- **Model Path**: Automatic selection based on LoRA module configurations

The learning process returns optimized module weights, the composed model, and the tokenizer. The weights are logged for user inspection, and the final model is serialized using `torch.save()` and returned as a file path.

*Sources: predict.py:76-95, lorahub/algorithm.py (via import)*

## Deployment Considerations

### Resource Requirements

The deployment requires GPU resources due to the nature of transformer model inference and the optimization process. The container automatically handles model loading and GPU memory management.

### Model Persistence

The prediction interface saves the composed model to `/tmp/out.bin` and returns the path. This allows clients to download the optimized model for subsequent use or analysis.

### Error Handling

The system includes validation for:
- Module name verification against the registry
- Input/output length matching
- Parameter bounds for iteration steps and module counts

*Sources: predict.py:62-73*

---

