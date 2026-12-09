<!-- source: DeepWiki mcp.deepwiki.com · repo neuralmagic/sparseml · page 6 Model Export and Deployment · fetched 2026-11-28 -->

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sparseml/export/__init__.py](src/sparseml/export/__init__.py)
- [src/sparseml/export/export.py](src/sparseml/export/export.py)
- [src/sparseml/export/export_data.py](src/sparseml/export/export_data.py)
- [src/sparseml/export/helpers.py](src/sparseml/export/helpers.py)
- [src/sparseml/integration_helper_functions.py](src/sparseml/integration_helper_functions.py)
- [src/sparseml/pytorch/image_classification/integration_helper_functions.py](src/sparseml/pytorch/image_classification/integration_helper_functions.py)
- [src/sparseml/transformers/integration_helper_functions.py](src/sparseml/transformers/integration_helper_functions.py)
- [src/sparseml/transformers/utils/helpers.py](src/sparseml/transformers/utils/helpers.py)
- [src/sparseml/transformers/utils/load_task_dataset.py](src/sparseml/transformers/utils/load_task_dataset.py)
- [tests/sparseml/export/image_classification/test_image_classification.py](tests/sparseml/export/image_classification/test_image_classification.py)
- [tests/sparseml/export/transformers/test_generative_transformers.py](tests/sparseml/export/transformers/test_generative_transformers.py)
- [tests/sparseml/export/transformers/test_transformers.py](tests/sparseml/export/transformers/test_transformers.py)
- [tests/sparseml/transformers/test_integration_helper_functions.py](tests/sparseml/transformers/test_integration_helper_functions.py)
- [tests/sparseml/transformers/utils/test_initializers.py](tests/sparseml/transformers/utils/test_initializers.py)

</details>



This page explains how to export trained SparseML models to formats suitable for deployment, and describes the process of preparing models for inference in production environments. For information about training with SparseML, see [Core Concepts](#3) and [Framework Integrations](#5).

## Export Overview

SparseML provides a unified export system through the `export()` function that converts trained PyTorch models into optimized ONNX format for deployment. The export process includes:

1. Loading and preparing the model using integration-specific helpers
2. Converting models to ONNX format with appropriate optimizations
3. Generating sample inputs/outputs for testing
4. Creating a deployment package with all necessary files
5. Validating the exported model for correctness and structure

The primary export format is **ONNX** for deployment with DeepSparse or other ONNX-compatible runtimes.

Export Process Flow:
```mermaid
flowchart TD
    SourcePath["source_path"] --> ExportFunction["export()"]
    Model["model (PyTorch)"] --> ExportFunction
    ExportFunction --> ResolveIntegration["resolve_integration()"]
    
    ResolveIntegration --> CreateModel["helper_functions.create_model()"]
    ResolveIntegration --> CreateDataLoader["helper_functions.create_data_loader()"]
    
    CreateModel --> ModelExport["helper_functions.export()"]
    CreateDataLoader --> ModelExport
    
    ModelExport --> ONNXFile["model.onnx"]
    ONNXFile --> ApplyOptimizations["helper_functions.apply_optimizations()"]
    
    ApplyOptimizations --> CreateDeployment["create_deployment_folder()"]
    CreateDeployment --> DeploymentPackage["deployment/"]
    
    DeploymentPackage --> ValidateStructure["validate_structure()"]
    DeploymentPackage --> ValidateCorrectness["validate_correctness()"]
```

Sources: [src/sparseml/export/export.py:89-386](), [src/sparseml/integration_helper_functions.py:38-78]()

## Export Architecture

The export functionality in SparseML is built around the `IntegrationHelperFunctions` registry system and the main `export()` function:

Integration Helper Functions Architecture:
```mermaid
flowchart TD
    ExportFunction["export()"] --> ResolveIntegration["resolve_integration()"]
    
    ResolveIntegration --> LoadRegistry["IntegrationHelperFunctions.load_from_registry()"]
    
    LoadRegistry --> TransformersHelper["Transformers()"]
    LoadRegistry --> ImageClassificationHelper["ImageClassification()"]
    
    subgraph "Helper Function Interface"
        CreateModel["create_model()"]
        CreateDataLoader["create_data_loader()"]
        CreateDummyInput["create_dummy_input()"]
        ExportModel["export()"]
        ApplyOptimizations["apply_optimizations()"]
        CreateDataSamples["create_data_samples()"]
    end
    
    TransformersHelper --> CreateModel
    TransformersHelper --> CreateDataLoader
    TransformersHelper --> CreateDummyInput
    TransformersHelper --> ExportModel
    TransformersHelper --> ApplyOptimizations
    TransformersHelper --> CreateDataSamples
    
    ImageClassificationHelper --> CreateModel
    ImageClassificationHelper --> CreateDataLoader
    ImageClassificationHelper --> CreateDummyInput
    ImageClassificationHelper --> ExportModel
    ImageClassificationHelper --> CreateDataSamples
```

### Core Components

1. **export()**: The main export function that orchestrates the entire export process
2. **IntegrationHelperFunctions**: Registry-based system for framework-specific export functionality
3. **create_deployment_folder()**: Creates standardized deployment packages
4. **Integration-specific optimizations**: Framework-specific graph optimizations like KV-cache injection for transformers

The `IntegrationHelperFunctions` class defines the contract for framework-specific operations:

| Function | Purpose | Returns |
|----------|---------|---------|
| `create_model()` | Load and prepare model for export | `(torch.nn.Module, Dict[str, Any])` |
| `create_data_loader()` | Create data loader for sampling/validation | `(DataLoader, Dict[str, Any])` |
| `create_dummy_input()` | Generate dummy input for export | `torch.Tensor` |
| `export()` | Convert model to ONNX | `str` (path to exported model) |
| `apply_optimizations()` | Apply framework-specific optimizations | `None` |
| `create_data_samples()` | Generate sample inputs/outputs | `(List, List, List)` |

Sources: [src/sparseml/export/export.py:89-386](), [src/sparseml/integration_helper_functions.py:137-231](), [src/sparseml/transformers/integration_helper_functions.py:229-264]()

## Export Format

SparseML exports models to **ONNX format** for deployment with DeepSparse or other ONNX-compatible runtimes. The export process produces:

| File | Purpose | Required |
|------|---------|----------|
| `model.onnx` | Main ONNX model file | ✅ |
| `model.data` | External weight data (for large models) | Optional |
| `config.json` | Model configuration | ✅ |
| Sample files | Input/output samples for testing | Optional |

### External Data Handling

For large models, weights can be stored externally to improve loading performance:

```python
export(
    source_path="path/to/model",
    target_path="path/to/export", 
    save_with_external_data=True,
    external_data_chunk_size_mb=100  # Split into 100MB chunks
)
```

Sources: [src/sparseml/export/export.py:366-371](), [src/sparseml/export/helpers.py:304-335]()

## Export Process

### Using the Export API

The high-level export API simplifies the export process:

```python
from sparseml import export

# Export from a file path
export(
    source_path="path/to/model",
    target_path="path/to/export",
    task="text-generation",  # For transformers
    num_export_samples=10,
    validate_correctness=True
)

# Or export directly from model objects
export(
    model=my_pytorch_model,
    tokenizer=my_tokenizer,  # For transformers
    target_path="path/to/export",
    task="text-generation",
    num_export_samples=10
)
```

Sources: [src/sparseml/export/export.py:89-385]()

### Export Configuration Options

The `export()` function provides comprehensive configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `source_path` | `str/Path` | - | Path to model directory or model file |
| `target_path` | `str/Path` | `source_path` | Export destination directory |
| `model` | `torch.nn.Module` | `None` | Direct model object (alternative to `source_path`) |
| `tokenizer` | `PreTrainedTokenizer` | `None` | Tokenizer for transformer models |
| `onnx_model_name` | `str` | `"model.onnx"` | Name of exported ONNX file |
| `deployment_target` | `str` | `"deepsparse"` | Target deployment engine |
| `opset` | `int` | Latest | ONNX opset version |
| `num_export_samples` | `int` | `0` | Number of sample inputs/outputs to generate |
| `recipe` | `str/Path` | `None` | Sparsification recipe to apply |
| `graph_optimizations` | `str/List[str]` | `"all"` | Optimizations to apply |
| `validate_correctness` | `bool` | `False` | Validate output correctness |
| `validate_structure` | `bool` | `True` | Validate deployment folder structure |
| `integration` | `str` | Auto-detect | Force specific integration |
| `task` | `str` | `None` | Task type (required for transformers) |

Sources: [src/sparseml/export/export.py:89-180]()

### Framework-Specific Export

SparseML provides specialized export functionality through integration-specific helper functions:

#### Transformers Integration

The `Transformers` helper class handles transformer models with task-specific configurations:

```mermaid
flowchart TD
    CreateModel["create_model()"] --> InitializeConfig["initialize_config()"]
    CreateModel --> InitializeTokenizer["initialize_tokenizer()"]
    CreateModel --> InitializeSparseModel["initialize_sparse_model()"]
    
    CreateDataLoader["create_data_loader()"] --> LoadTaskDataset["load_task_dataset()"]
    LoadTaskDataset --> TextGeneration["TextGenerationDataset"]
    LoadTaskDataset --> QADataset["QA Dataset"]
    LoadTaskDataset --> TokenClassification["Token Classification Dataset"]
    
    Export["export()"] --> ExportTorchModel["export_model()"]
    ExportTorchModel --> ONNXModel["model.onnx"]
    
    ApplyOptimizations["apply_optimizations()"] --> KVCacheInjection["apply_kv_cache_injection()"]
```

**Task-Specific Features:**

| Task | Required Files | Optimizations | Special Handling |
|------|---------------|---------------|------------------|
| `text-generation` | `special_tokens_map.json`, `model-orig.onnx` | KV-cache injection | Past key-value removal from config |
| `qa`, `text-classification` | Standard tokenizer files | None | Standard transformer export |
| `token-classification` | Standard tokenizer files | None | Label mapping handling |

#### Image Classification Integration  

The `ImageClassification` helper handles computer vision models:

| Feature | Implementation | Files |
|---------|---------------|-------|
| Model loading | `create_image_classification_model()` | `model.pth` |
| Data handling | `get_dataset_and_dataloader()` | Dataset-specific |
| Dummy input | Configurable image size | Generated tensors |

Sources: [src/sparseml/transformers/integration_helper_functions.py:54-264](), [src/sparseml/pytorch/image_classification/integration_helper_functions.py:34-152]()

## Deployment Structure

The `create_deployment_folder()` function creates a standardized deployment package structure:

Deployment Folder Structure:
```mermaid
flowchart TD
    TargetPath["target_path/"] --> DeploymentDir["deployment/"]
    
    DeploymentDir --> ModelONNX["model.onnx"]
    DeploymentDir --> ConfigJSON["config.json"]
    
    subgraph "Transformers Mandatory Files"
        DeploymentDir --> TokenizerConfig["tokenizer_config.json"]
    end
    
    subgraph "Transformers Optional Files"
        DeploymentDir --> TokenizerJSON["tokenizer.json"]
        DeploymentDir --> TokenizerModel["tokenizer.model"]
    end
    
    subgraph "Text Generation Specific"
        DeploymentDir --> SpecialTokensMap["special_tokens_map.json"]
        DeploymentDir --> ModelOrig["model-orig.onnx"]
        DeploymentDir --> VocabJSON["vocab.json"]
        DeploymentDir --> MergesTXT["merges.txt"]
    end
    
    subgraph "Large Model Support"
        DeploymentDir --> ModelData["model.data"]
        DeploymentDir --> ModelDataChunks["model.data.0, model.data.1, ..."]
    end
```

### Deployment File Categories

The deployment structure is defined by integration-specific file lists:

**Transformers Integration:**
```python
MANDATORY_DEPLOYMENT_FILES = {
    "model.onnx",
    "tokenizer_config.json", 
    "config.json"
}

# For text generation tasks:
NLG_MANDATORY_DEPLOYMENT_FILES = {
    "special_tokens_map.json"
}

NLG_OPTIONAL_DEPLOYMENT_FILES = {
    "model-orig.onnx",  # Pre-optimization model
    "vocab.json",
    "merges.txt"
}
```

**Image Classification Integration:**
```python
deployment_directory_files_mandatory = ["model.onnx"]
deployment_directory_files_optional = []
```

### File Movement Logic

The `create_deployment_folder()` function implements specific logic for file handling:

1. **ONNX files** (`.onnx`, `.data`): Moved from `target_path` to deployment folder
2. **Framework files**: Copied from `source_path` to deployment folder  
3. **Generated files**: Created directly in deployment folder (config, tokenizer for instantiated models)

Sources: [src/sparseml/export/helpers.py:114-186](), [src/sparseml/transformers/utils/helpers.py:79-98](), [src/sparseml/transformers/integration_helper_functions.py:240-245]()

## Optimizations

SparseML applies various optimizations to exported models:

### Common Optimizations

- **Batch Norm Fusing**: Folding batch normalization layers into convolutions
- **Identity Folding**: Removing unnecessary identity operations
- **Constant Folding**: Pre-computing constant parts of the graph
- **Quantization Conversions**: Converting QAT models to fully quantized ONNX models

### Framework-Specific Optimizations

- **Transformers**: KV-cache injection for faster text generation inference
- **Image Classification**: Image preprocessing optimizations

Sources: [src/sparseml/pytorch/utils/exporter.py:417-598](). [src/sparseml/transformers/utils/optimizations.py:1-100](). [src/sparseml/transformers/integration_helper_functions.py:211-226]()

## Validation

The export process includes validation steps to ensure the exported model behaves correctly:

1. **Correctness Validation**: Comparing outputs between the original and exported models
2. **Structure Validation**: Ensuring all required files are present in the deployment folder

Sources: [src/sparseml/export/export.py:346-385](). [src/sparseml/export/validators.py:1-100]()

## External Data Handling

For large models, the ONNX export can split weight data into external files:

```python
# Export with external data
export(
    source_path="path/to/model",
    target_path="path/to/export",
    save_with_external_data=True,
    external_data_chunk_size_mb=100  # Size of each chunk in MB
)
```

This approach improves loading times and memory efficiency for large models like transformers.

Sources: [src/sparseml/export/helpers.py:257-299](). [src/sparseml/export/export.py:89-385]()

## Command Line Interface

The export CLI provides comprehensive options for model export:

```bash
sparseml.export SOURCE_PATH \
    --target_path path/to/export \
    --onnx_model_name model.onnx \
    --deployment_target deepsparse \
    --opset 13 \
    --num_export_samples 10 \
    --recipe path/to/recipe.yaml \
    --deployment_directory_name deployment \
    --device cpu \
    --graph_optimizations all \
    --validate_correctness False \
    --validate_structure True \
    --integration transformers \
    --sample_data path/to/samples.npz \
    --task text-generation
```

### Available CLI Options

| Option | Type | Description |
|--------|------|-------------|
| `--target_path` | `str` | Export destination (defaults to source_path) |
| `--onnx_model_name` | `str` | ONNX filename (default: `model.onnx`) |
| `--deployment_target` | `str` | Target engine (`deepsparse` or `onnx`) |
| `--opset` | `int` | ONNX opset version |  
| `--save_with_external_data` | `bool` | Store weights externally |
| `--external_data_chunk_size_mb` | `int` | External data chunk size |
| `--num_export_samples` | `int` | Sample count to generate |
| `--recipe` | `str` | Sparsification recipe path |
| `--deployment_directory_name` | `str` | Deployment folder name |
| `--device` | `str` | Export device (`cpu`, `cuda`, etc.) |
| `--graph_optimizations` | `str` | Optimizations (`all`, `none`, or CSV list) |
| `--validate_correctness` | `bool` | Enable correctness validation |
| `--validate_structure` | `bool` | Enable structure validation |
| `--integration` | `str` | Force integration type |
| `--sample_data` | `str` | Path to numpy sample data |
| `--task` | `str` | Task type for transformers |

The CLI supports additional keyword arguments that are passed through to the integration helpers.

Sources: [src/sparseml/export/export.py:388-538]()

## Integration Examples

### Transformers Example

```python
from sparseml import export
from sparseml.transformers import SparseAutoModelForCausalLM, SparseAutoTokenizer

# Export from source path
export(
    source_path="roneneldan/TinyStories-1M",
    target_path="export-dir", 
    task="text-generation",
    num_export_samples=5,
    validate_correctness=True,
    data_args={"dataset": "ultrachat-200k"}
)

# Export from instantiated model
export(
    model=SparseAutoModelForCausalLM.from_pretrained("roneneldan/TinyStories-1M"),
    tokenizer=SparseAutoTokenizer.from_pretrained("roneneldan/TinyStories-1M"),
    target_path="export-dir",
    task="text-generation",
    sequence_length=384,
    num_export_samples=2
)
```

### Image Classification Example

```python
from sparseml import export
from sparseml.pytorch.image_classification.utils.helpers import create_model

# Export from model path
export(
    source_path="path/to/model", 
    target_path="export-dir",
    integration="image-classification",
    arch_key="resnet50",
    num_classes=1000,
    image_size=224,
    num_export_samples=10,
    dataset_name="imagenette",
    dataset_path="path/to/dataset"
)

# Export instantiated model
model, _ = create_model(
    checkpoint_path="model.pth",
    arch_key="resnet50", 
    num_classes=1000
)

export(
    model=model,
    target_path="export-dir",
    integration="image-classification",
    image_size=224,
    validate_correctness=True,
    num_export_samples=10
)
```

Sources: [tests/sparseml/export/transformers/test_generative_transformers.py:45-71](), [tests/sparseml/export/image_classification/test_image_classification.py:57-82]()

## Export for DeepSparse

The primary deployment target for SparseML is the DeepSparse Engine, which provides optimized inference for sparse models:

1. Export your model following the steps above
2. The deployment folder contains all files needed for DeepSparse
3. Load the model in DeepSparse:

```python
from deepsparse import Pipeline

# Load a transformer model
qa_pipeline = Pipeline.create(
    task="question-answering",
    model_path="path/to/deployment"
)

# Or load an image classification model
img_pipeline = Pipeline.create(
    task="image_classification",
    model_path="path/to/deployment"
)
```

Sources: [src/sparseml/export/export.py:89-146]()

---

