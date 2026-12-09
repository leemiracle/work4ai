<!-- source: DeepWiki mcp.deepwiki.com · repo neuralmagic/sparseml · page 8 Development and Testing · fetched 2026-11-28 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Integrations-post-merge-check.yaml](.github/workflows/Integrations-post-merge-check.yaml)
- [.github/workflows/integrations-check.yaml](.github/workflows/integrations-check.yaml)
- [.github/workflows/test-check.yaml](.github/workflows/test-check.yaml)
- [src/sparseml/modifiers/obcq/utils/sgpt_wrapper.py](src/sparseml/modifiers/obcq/utils/sgpt_wrapper.py)
- [src/sparseml/transformers/compression/helpers.py](src/sparseml/transformers/compression/helpers.py)
- [src/sparseml/transformers/compression/sparsity_config.py](src/sparseml/transformers/compression/sparsity_config.py)
- [src/sparseml/transformers/sparsification/compressed_tensors_utils.py](src/sparseml/transformers/sparsification/compressed_tensors_utils.py)
- [src/sparseml/transformers/sparsification/sparse_model.py](src/sparseml/transformers/sparsification/sparse_model.py)
- [tests/sparseml/transformers/compression/recipes/new_quant_simple.yaml](tests/sparseml/transformers/compression/recipes/new_quant_simple.yaml)
- [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py](tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py)

</details>



This document covers the development workflow, testing infrastructure, and quality assurance processes for SparseML contributors and maintainers. It provides an overview of how code changes are validated, tested, and integrated into the main codebase.

For specific details about CI/CD workflows and quality checks, see [CI/CD and Quality Assurance](#8.1). For information about the integration testing framework, see [Integration Testing Framework](#8.2). For build system and packaging details, see [Build System and Packaging](#8.3).

## Development Workflow Overview

SparseML follows a comprehensive development workflow that ensures code quality through multiple layers of testing and validation. The workflow is designed to catch issues early and maintain compatibility across different framework integrations.

### Testing Architecture

The testing system is organized into multiple layers, each targeting different aspects of the codebase:

```mermaid
graph TD
    A["Code Changes"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["Framework-Specific Tests"]
    
    B --> E["test-setup job"]
    C --> F["integrations-tests job"]
    D --> G["Component Test Jobs"]
    
    E --> H["base-tests"]
    E --> I["deepsparse-tests"]
    E --> J["onnx-tests"]
    E --> K["pytorch-tests"]
    E --> L["transformers-tests"]
    E --> M["export-tests"]
    
    F --> N["testinteg make target"]
    
    G --> O["Component Validation"]
    H --> O
    I --> O
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O
    
    O --> P["Merge Approval"]
```

**Testing Layers Structure**

Sources: [.github/workflows/test-check.yaml:1-315](), [.github/workflows/integrations-check.yaml:1-78]()

## CI/CD Pipeline Architecture

The continuous integration system uses GitHub Actions to orchestrate testing across different components and framework integrations. The pipeline is designed to minimize resource usage by only running tests for changed components.

```mermaid
graph LR
    A["Pull Request"] --> B["test-setup"]
    A --> C["integrations-tests"]
    
    B --> D{Change Detection}
    D --> E["base-check"]
    D --> F["deepsparse-check"] 
    D --> G["onnx-check"]
    D --> H["pytorch-check"]
    D --> I["transformers-check"]
    D --> J["export-check"]
    
    E --> K["base-tests ubuntu-22.04"]
    F --> L["deepsparse-tests ubuntu-22.04"]
    G --> M["onnx-tests ubuntu-22.04"]
    H --> N["pytorch-tests k8s-eng-gpu-64G-v100-32G"]
    I --> O["transformers-tests k8s-eng-gpu-64G-v100-32G"]
    J --> P["export-tests ubuntu-22.04"]
    
    C --> Q["SPARSEML_TEST_CADENCE=pre-commit"]
    Q --> R["testinteg TARGETS"]
```

**CI/CD Job Architecture**

The system uses intelligent change detection to determine which test suites to run:

| Component | Detection Pattern | Test Environment | Dependencies |
|-----------|------------------|------------------|--------------|
| `base` | `[src\|tests]/sparseml\|setup.py\|.github` | `ubuntu-22.04` | `onnxruntime` |
| `deepsparse` | `[src\|tests]/sparseml/deepsparse` | `ubuntu-22.04` | `deepsparse,onnxruntime` |  
| `onnx` | `[src\|tests]/sparseml/onnx` | `ubuntu-22.04` | `torchvision,onnxruntime` |
| `pytorch` | `[src\|tests]/sparseml/modifiers\|pytorch` | `k8s-eng-gpu-64G-v100-32G` | `torchvision,transformers` |
| `transformers` | `[src\|tests]/sparseml/transformers` | `k8s-eng-gpu-64G-v100-32G` | `torch,transformers,onnxruntime` |
| `export` | `[src\|tests]/sparseml/export` | `ubuntu-22.04` | `torch,transformers,torchvision` |

Sources: [.github/workflows/test-check.yaml:34-69](), [.github/workflows/test-check.yaml:142-315]()

## Test Environment Configuration

### Environment Variables and Test Modes

The testing system uses several environment variables to control test behavior:

- `SPARSEZOO_TEST_MODE="true"` - Enables test-specific behavior in SparseZoo integration
- `SPARSEML_TEST_CADENCE` - Controls test scope (`"pre-commit"` vs `"commit"`)
- `CLEARML_*` - ClearML integration credentials for experiment tracking

### Dependency Management

Each test job installs specific dependency combinations to validate compatibility:

```mermaid
graph TD
    A["Test Job Setup"] --> B["Python Environment"]
    B --> C["sparsezoo/ checkout"]
    B --> D["compressed-tensors/ checkout"]
    
    C --> E["pip install sparsezoo/"]
    D --> F["pip install compressed-tensors/"]
    
    E --> G["Clean Directories"]
    F --> G
    
    G --> H["Install SparseML Variants"]
    H --> I[".[dev,onnxruntime]"]
    H --> J[".[dev,deepsparse,onnxruntime]"]
    H --> K[".[dev,torchvision,onnxruntime]"] 
    H --> L[".[dev,torchvision,onnxruntime,transformers]"]
    H --> M[".[dev,torch,transformers,onnxruntime]"]
    H --> N[".[dev,torch,transformers,torchvision,onnxruntime]"]
```

**Test Environment Setup Flow**

Sources: [.github/workflows/test-check.yaml:86-91](), [.github/workflows/test-check.yaml:163-178]()

## Testing Framework Components

### Unit Test Execution

Unit tests are executed using the `make test` target with optional component targeting:

```bash
make test                           # Run all unit tests
make test TARGETS=deepsparse       # Run deepsparse-specific tests  
make test TARGETS=pytorch          # Run pytorch-specific tests
make test TARGETS=transformers     # Run transformers-specific tests
```

### Integration Test Framework

Integration tests use the `make testinteg` target and are designed to validate end-to-end workflows:

```bash
make testinteg TARGETS=yolov5,transformers,image_classification
```

The integration test system supports different test cadences:
- `SPARSEML_TEST_CADENCE="pre-commit"` - Lightweight tests for PR validation
- `SPARSEML_TEST_CADENCE="commit"` - Comprehensive tests for post-merge validation

Sources: [.github/workflows/test-check.yaml:92-93](), [.github/workflows/integrations-check.yaml:76-77]()

## Model Testing and Validation

### Sparse Model Testing Infrastructure

The testing system includes comprehensive validation for sparse model functionality, including model loading, compression, and format conversion:

```mermaid
graph TD
    A["SparseAutoModelForCausalLM.from_pretrained"] --> B["Model Loading Tests"]
    A --> C["Compression Tests"] 
    A --> D["Format Conversion Tests"]
    
    B --> E["test_sparse_model_reload"]
    C --> F["test_dense_model_save"]
    D --> G["test_quant_model_reload"]
    
    E --> H["ModelCompressor.from_pretrained"]
    F --> I["SparsityConfigMetadata.infer_global_sparsity"]
    G --> J["compress_quantized_weights"]
    
    H --> K["Decompression Validation"]
    I --> L["Sparsity Statistics"]
    J --> M["Quantization Status Check"]
```

**Model Testing Components**

The test infrastructure validates multiple model formats and compression configurations:

| Test Type | Configuration | Validation Target |
|-----------|---------------|-------------------|
| Sparse Model Reload | `compressed=True/False`, `BitmaskConfig/DenseSparsityConfig` | Model state preservation |
| Dense Model Save | `skip_compression_stats`, `save_compressed` | Compression metadata |
| Quantized Model Reload | `"dense"/"int_quantized"` formats | Quantization accuracy |

Sources: [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py:37-121](), [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py:123-151]()

## Quality Assurance Process

### Compression and Quantization Validation

The testing framework includes specialized validation for model compression and quantization:

- **Sparsity Structure Inference**: Tests validate that `SparsityConfigMetadata.infer_sparsity_structure()` correctly identifies sparsity patterns
- **Global Sparsity Calculation**: Verification that `SparsityConfigMetadata.infer_global_sparsity()` produces accurate measurements  
- **Quantization Status Tracking**: Tests ensure `QuantizationStatus.FROZEN` and `QuantizationStatus.COMPRESSED` states are properly maintained

### Model Format Compatibility

The system validates compatibility across different model formats and precision levels:

```python
# Test matrix includes combinations of:
dtype_options = [torch.float32, torch.float16, torch.bfloat16]
compression_configs = [None, DenseSparsityConfig(), BitmaskConfig()]  
compression_flags = [True, False]
```

Sources: [tests/sparseml/transformers/sparsification/test_compress_tensor_utils.py:228-284](), [src/sparseml/transformers/compression/sparsity_config.py:30-141]()

## Development Environment Requirements

### Hardware Requirements

Different test components have specific hardware requirements:

- **CPU-only tests**: `ubuntu-22.04` runners for base, deepsparse, onnx, and export tests
- **GPU tests**: `k8s-eng-gpu-64G-v100-32G` runners for pytorch and transformers tests
- **Python versions**: Primary testing on Python 3.11, compatibility testing on Python 3.9

### External Dependencies

The system integrates with several external repositories and services:

- **SparseZoo**: Model repository integration with branch-aware checkouts
- **Compressed-Tensors**: Compression library with coordinated releases  
- **ClearML**: Experiment tracking for GPU-based tests
- **Kubernetes**: GPU test execution on internal infrastructure

Sources: [.github/workflows/test-check.yaml:143-180](), [.github/workflows/integrations-check.yaml:52-77]()

---

