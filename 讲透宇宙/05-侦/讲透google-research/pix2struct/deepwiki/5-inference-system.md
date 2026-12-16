<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 5 Inference System · fetched 2026-11-24 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/configs/runs/inference.gin](pix2struct/configs/runs/inference.gin)
- [pix2struct/demo.py](pix2struct/demo.py)
- [pix2struct/demo_utils.py](pix2struct/demo_utils.py)
- [pix2struct/example_inference.py](pix2struct/example_inference.py)
- [pix2struct/inference_utils.py](pix2struct/inference_utils.py)
- [pix2struct/web/static/style.css](pix2struct/web/static/style.css)
- [pix2struct/web/templates/demo_screenshot.html](pix2struct/web/templates/demo_screenshot.html)

</details>



## Purpose and Scope

The Inference System in Pix2Struct provides functionality for using trained models to make predictions on images. This system handles loading model checkpoints, applying preprocessing, and serving inference capabilities through both command-line and web interfaces. The system focuses on extracting structured text from images, with optional support for answering questions about image content.

For information about using web and command-line demo applications, see [Demo Applications](#5.1).

Sources: [pix2struct/inference_utils.py:15-26](), [pix2struct/demo.py:15-19](), [pix2struct/example_inference.py:15-16]()

## System Architecture

The Inference System consists of several components working together to provide inference capabilities. The diagram below illustrates the high-level architecture:

```mermaid
graph TD
    subgraph "Inference Core"
        InferenceUtils["inference_utils.py<br/>get_inference_fns()"]
        ModelCheckpoint[("Model Checkpoint")]
        Tasks["SeqIO Tasks"]
        InferenceFunctions["Inference Functions<br/>{predict, intermediates}"]
    end
    
    subgraph "User Interfaces"
        WebDemo["demo.py<br/>ScreenshotHandler"]
        CLI["example_inference.py"]
    end
    
    subgraph "Utilities"
        DemoUtils["demo_utils.py<br/>{maybe_add_question, apply_single_inference}"]
        GinConfig["Gin Configuration<br/>runs/inference.gin"]
    end
    
    ModelCheckpoint --> InferenceUtils
    Tasks --> InferenceUtils
    GinConfig --> InferenceUtils
    GinConfig --> WebDemo
    GinConfig --> CLI
    
    InferenceUtils --> InferenceFunctions
    InferenceFunctions --> WebDemo
    InferenceFunctions --> CLI
    DemoUtils --> WebDemo
    DemoUtils --> CLI
    
    User(["User"]) --> WebDemo
    User --> CLI
```

The Inference System loads model checkpoints and provides inference functions through `inference_utils.py`. These functions can be accessed through either a web-based interface (`demo.py`) or a command-line interface (`example_inference.py`). Both interfaces use utilities from `demo_utils.py` for preprocessing inputs.

Sources: [pix2struct/inference_utils.py:26-95](), [pix2struct/demo.py:19-108](), [pix2struct/example_inference.py:16-51](), [pix2struct/demo_utils.py:15-43]()

## Core Inference Utilities

The main entry point for the inference system is the `get_inference_fns` function in `inference_utils.py`. This function loads a trained model from a checkpoint and provides functions for running inference.

```mermaid
flowchart TD
    A["get_inference_fns()"] --> B["Load SeqIO Task"]
    A --> C["Create Feature Converter"]
    B --> D["Initialize Train State"]
    C --> D
    D --> E["Restore from Checkpoint"]
    E --> F["Create Inference Functions"]
    F --> G["Return {predict, intermediates}"]
    
    subgraph "Input Parameters"
        Task["task_name"]
        BatchSize["batch_size"]
        SeqLength["sequence_length"]
        Model["model"]
        CheckpointPath["checkpoint_path"]
        Partitioner["partitioner"]
    end
    
    Task --> A
    BatchSize --> A
    SeqLength --> A
    Model --> A
    CheckpointPath --> A
    Partitioner --> A
```

The `get_inference_fns` function performs the following steps:

1. Loads the specified SeqIO task
2. Creates a feature converter for processing input data
3. Initializes the model's training state
4. Restores the model parameters from the checkpoint
5. Creates JIT-compiled functions for prediction and scoring
6. Returns a dictionary with the inference functions:
   - `predict`: Generates model predictions as decoded text
   - `intermediates`: Returns intermediate model states during inference

These functions accept a TensorFlow dataset as input and return an iterable of results.

Sources: [pix2struct/inference_utils.py:26-95]()

## Inference Interfaces

The Inference System provides two interfaces for users to interact with trained models:

### Web Demo Interface

The web demo in `demo.py` provides a user-friendly interface for uploading images, optionally providing questions, and viewing the model's predictions.

```mermaid
sequenceDiagram
    actor User
    participant WebUI as "Web UI<br/>(demo.py)"
    participant DemoUtils as "demo_utils.py"
    participant Inference as "inference_utils.py"
    
    User->>WebUI: Upload image
    User->>WebUI: Enter question (optional)
    WebUI->>DemoUtils: maybe_add_question()
    DemoUtils->>DemoUtils: Render question on image (if provided)
    WebUI->>DemoUtils: apply_single_inference()
    DemoUtils->>Inference: Call predict_fn with image
    Inference->>DemoUtils: Return prediction
    DemoUtils->>WebUI: Return prediction
    WebUI->>User: Display image and prediction
```

The web demo is implemented using Tornado and provides a simple HTML interface. Users can upload an image, optionally enter a question, and submit the form. The image is processed using `demo_utils.py` to add the question as a header (if provided), and the model generates a prediction that is displayed alongside the image.

Sources: [pix2struct/demo.py:19-108](), [pix2struct/web/templates/demo_screenshot.html:1-56](), [pix2struct/web/static/style.css:1-16]()

### Command-Line Interface

The command-line interface in `example_inference.py` provides a simple way to run inference on an image file with an optional text query.

```mermaid
flowchart TD
    A["example_inference.py"] --> B["Parse command-line arguments"]
    B --> C["Load Gin configuration"]
    C --> D["Get inference functions"]
    D --> E["Read image file"]
    E --> F["Add question (if provided)"]
    F --> G["Run inference"]
    G --> H["Print prediction"]
    
    subgraph "Command-Line Arguments"
        GinFile["--gin_file"]
        GinBindings["--gin_bindings"]
        GinSearchPaths["--gin_search_paths"]
        Image["--image"]
        Text["--text"]
    end
    
    GinFile --> B
    GinBindings --> B
    GinSearchPaths --> B
    Image --> E
    Text --> F
```

The command-line interface provides a simple way to:

1. Specify configuration through Gin files and bindings
2. Point to an image file for inference
3. Optionally provide a text query (e.g., a question about the image)
4. Get the model's prediction as console output

Sources: [pix2struct/example_inference.py:16-51]()

## Preprocessing for Inference

Before running inference, images and optional questions need to be processed to match the format expected by the model. The `demo_utils.py` module provides two key functions for this purpose:

1. `maybe_add_question`: If a question is provided, this function renders it as a header on the image.

2. `apply_single_inference`: Wraps an image in a TensorFlow dataset format expected by the inference functions.

```mermaid
flowchart TD
    A["maybe_add_question()"] --> B{Question provided?}
    B -->|Yes| C["Open image with PIL"]
    C --> D["Render question as header"]
    D --> E["Convert to bytes"]
    B -->|No| F["Return original image bytes"]
    E --> G["Return modified image bytes"]
    
    H["apply_single_inference()"] --> I["Create TF dataset with image"]
    I --> J["Call inference function"]
    J --> K["Return first result"]
```

The `maybe_add_question` function uses `preprocessing_utils.render_header` to add the question text to the top of the image. This allows the model to process the question and image together, enabling visual question answering capabilities.

Sources: [pix2struct/demo_utils.py:15-43]()

## Configuration System

The Inference System uses Gin for configuration, allowing flexible experimentation without code changes. The key configuration file for inference is `runs/inference.gin`.

| Configuration Parameter | Description |
|-------------------------|-------------|
| `TASK_FEATURE_LENGTHS`  | Dictionary specifying maximum sequence lengths for input features |
| `BATCH_SIZE`            | Number of examples processed at once |
| `CHECKPOINT_PATH`       | Path to the trained model checkpoint |
| `MIXTURE_OR_TASK_NAME`  | Name of the SeqIO task or mixture for inference |
| `MODEL`                 | The model architecture to use |

The Gin configuration system integrates with both the web demo and command-line interface, allowing users to specify different models, tasks, and parameters without changing code.

Example configuration usage:

```
inference_utils.get_inference_fns:
  task_name = %MIXTURE_OR_TASK_NAME
  batch_size = %BATCH_SIZE
  sequence_length = %TASK_FEATURE_LENGTHS
  model = %MODEL
  checkpoint_path = %CHECKPOINT_PATH
  partitioner = @partitioning.PjitPartitioner()
```

Sources: [pix2struct/configs/runs/inference.gin:1-21](), [pix2struct/demo.py:34-37](), [pix2struct/example_inference.py:23-25]()

## Inference Flow Example

The following example illustrates a typical inference flow using the command-line interface:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "example_inference.py"
    participant GinConfig as "inference.gin"
    participant Utils as "inference_utils.py"
    participant DemoUtils as "demo_utils.py"
    participant Model as "Loaded Model"
    
    User->>CLI: Run with image path and question
    CLI->>GinConfig: Load configuration
    CLI->>Utils: get_inference_fns_using_gin()
    Utils->>Model: Load checkpoint
    Utils->>CLI: Return predict_fn
    CLI->>CLI: Read image file
    CLI->>DemoUtils: maybe_add_question()
    DemoUtils->>CLI: Return processed image
    CLI->>DemoUtils: apply_single_inference()
    DemoUtils->>Model: Run inference
    Model->>DemoUtils: Return prediction
    DemoUtils->>CLI: Return prediction
    CLI->>User: Print prediction
```

This flow demonstrates how the various components of the Inference System work together to process an image, apply a model, and return predictions.

Sources: [pix2struct/example_inference.py:32-48](), [pix2struct/inference_utils.py:26-95](), [pix2struct/demo_utils.py:15-43]()

---

