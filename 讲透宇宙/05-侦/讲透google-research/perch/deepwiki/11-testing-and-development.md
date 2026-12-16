<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 11 Testing and Development · fetched 2026-11-24 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ci_no_jaxtrain.yml](.github/workflows/ci_no_jaxtrain.yml)
- [chirp/inference/tests/embed_test.py](chirp/inference/tests/embed_test.py)
- [chirp/preprocessing/pipeline.py](chirp/preprocessing/pipeline.py)
- [chirp/train_tests/pipeline_test.py](chirp/train_tests/pipeline_test.py)
- [chirp/train_tests/train_test.py](chirp/train_tests/train_test.py)

</details>



This document covers the testing infrastructure, CI/CD workflows, and development best practices for the Perch bioacoustics research framework. It describes the comprehensive test suite that validates model training, inference pipelines, data processing, and deployment workflows.

For information about model training workflows, see [Model Training](#5). For details about inference and embedding generation, see [Inference and Embeddings](#6).

## Testing Infrastructure Overview

Perch implements a multi-layered testing strategy that validates functionality across different components and dependency configurations. The testing infrastructure is designed to ensure reliability in both research and production environments.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Directory Structure"
        A[chirp/tests/] --> B["Core functionality tests"]
        C[chirp/train_tests/] --> D["Training workflow tests"]
        E[chirp/inference/tests/] --> F["Inference pipeline tests"]
    end
    
    subgraph "Test Categories"
        G["Unit Tests"] --> H["FeaturesPreprocessOp"]
        G --> I["DatasetPreprocessOp"]
        G --> J["EmbedFn"]
        
        K["Integration Tests"] --> L["Pipeline"]
        K --> M["classifier.train"]
        K --> N["embed_lib.build_run_pipeline"]
        
        O["Model Tests"] --> P["TaxonomyModel"]
        O --> Q["EfficientNet"]
        O --> R["PlaceholderModel"]
    end
    
    subgraph "CI/CD Workflows"
        S["GitHub Actions"] --> T["ci.yml"]
        S --> U["ci_no_jaxtrain.yml"]
        T --> V["Full JAX training tests"]
        U --> W["Inference-only tests"]
    end
    
    A --> G
    C --> K
    E --> O
    T --> B
    T --> D
    T --> F
    U --> B
    U --> F
```

**Test Infrastructure Architecture**

Sources: [.github/workflows/ci.yml:1-39](), [.github/workflows/ci_no_jaxtrain.yml:1-37](), [chirp/inference/tests/embed_test.py:1-15](), [chirp/train_tests/train_test.py:1-15](), [chirp/train_tests/pipeline_test.py:1-15]()

## CI/CD Workflows

The continuous integration system uses GitHub Actions to validate code changes across multiple Python versions and dependency configurations.

### Workflow Configuration

| Workflow | Purpose | Dependencies | Test Scope |
|----------|---------|--------------|------------|
| `ci.yml` | Full testing with JAX training | `--with jaxtrain` | All tests including training |
| `ci_no_jaxtrain.yml` | Inference-only testing | `--without jaxtrain` | Core and inference tests only |

### CI Pipeline Steps

```mermaid
graph TB
    subgraph "CI Pipeline Flow"
        A["Checkout Code"] --> B["Setup Poetry"]
        B --> C["Setup Python 3.10/3.11"]
        C --> D["Install Dependencies"]
        D --> E["Install System Packages"]
        E --> F["Run Test Suites"]
        
        F --> G["unittest discover chirp/tests"]
        F --> H["unittest discover chirp/train_tests"]
        F --> I["unittest discover chirp/inference/tests"]
    end
    
    subgraph "Dependency Variants"
        J["Full JAX Training"] --> K["poetry install --with jaxtrain"]
        L["Inference Only"] --> M["poetry install --without jaxtrain"]
    end
    
    subgraph "System Requirements"
        N["libsndfile1"] --> O["Audio file handling"]
        P["ffmpeg"] --> Q["Media processing"]
    end
    
    D --> J
    D --> L
    E --> N
    E --> P
```

**CI/CD Pipeline Architecture**

Sources: [.github/workflows/ci.yml:19-38](), [.github/workflows/ci_no_jaxtrain.yml:19-36]()

## Core Testing Components

### EmbedTest Class

The `EmbedTest` class provides comprehensive testing for embedding generation and model inference workflows. It validates the core `EmbedFn` functionality that powers large-scale audio processing.

```mermaid
graph TB
    subgraph "EmbedTest Test Coverage"
        A["test_embed_fn"] --> B["EmbedFn configuration"]
        A --> C["Model output validation"]
        A --> D["TensorFlow Example serialization"]
        
        E["test_embed_fn_from_config"] --> F["Config loading"]
        E --> G["embedding_config_v0"]
        E --> H["embedding_config_v1"]
        
        I["test_embed_fn_source_variations"] --> J["SourceInfo handling"]
        I --> K["Window size validation"]
        I --> L["Audio length edge cases"]
        
        M["test_beam_pipeline"] --> N["Apache Beam integration"]
        M --> O["build_run_pipeline"]
        M --> P["Metrics collection"]
    end
    
    subgraph "Model Integration Tests"
        Q["test_logits_output_head"] --> R["LogitsOutputHead"]
        Q --> S["Model save/restore"]
        
        T["test_handcrafted_features"] --> U["HandcraftedFeaturesModel"]
        T --> V["BEANS baseline validation"]
    end
    
    subgraph "Data Processing Tests"
        W["test_tfrecord_multiwriter"] --> X["EmbeddingsTFRecordMultiWriter"]
        W --> Y["Batch processing"]
        
        Z["test_create_source_infos"] --> AA["Source file discovery"]
        Z --> AB["Automatic sharding"]
    end
```

**EmbedTest Component Architecture**

Sources: [chirp/inference/tests/embed_test.py:59-612]()

### Pipeline Testing

The pipeline testing infrastructure validates data preprocessing operations that transform raw audio into model-ready inputs.

```mermaid
graph TB
    subgraph "Pipeline Test Components"
        A["PipelineTest"] --> B["Preprocessing operation validation"]
        
        C["test_mixin"] --> D["MixAudio operation"]
        C --> E["MultiHot encoding"]
        C --> F["Label combination logic"]
        
        G["test_process_example"] --> H["OnlyJaxTypes"]
        G --> I["RandomSlice"]
        G --> J["RandomNormalizeAudio"]
        
        K["test_convert_bird_taxonomy_labels"] --> L["ConvertBirdTaxonomyLabels"]
        K --> M["Namespace mapping"]
        K --> N["Taxonomic label generation"]
    end
    
    subgraph "Audio Processing Tests"
        O["test_melspec"] --> P["MelSpectrogram"]
        O --> Q["Frontend model compatibility"]
        
        R["test_extract_strided_slices"] --> S["ExtractStridedWindows"]
        R --> T["Window overlap handling"]
        R --> U["Padding validation"]
        
        V["test_repeat_padding"] --> W["RepeatPadding"]
        V --> X["Audio duration normalization"]
    end
    
    subgraph "Data Integration Tests"
        Y["test_get_dataset"] --> Z["Dataset construction"]
        Y --> AA["Pipeline application"]
        
        BB["test_AddTensorOp"] --> CC["Dataset merging"]
        BB --> DD["Tensor shape unification"]
    end
```

**Pipeline Testing Architecture**

Sources: [chirp/train_tests/pipeline_test.py:36-638]()

## Training Tests

### TrainTest Class

The `TrainTest` class validates model training workflows, including initialization, single-step training, evaluation, and model export.

```mermaid
graph TB
    subgraph "Training Test Components"
        A["TrainTest"] --> B["Model initialization"]
        A --> C["Training workflow"]
        A --> D["Model export"]
        
        E["test_init"] --> F["baseline config"]
        E --> G["baseline_attention config"]
        E --> H["baseline_mel_conformer config"]
        
        I["test_train_one_step"] --> J["classifier.train"]
        I --> K["ConstantEncoder model"]
        I --> L["Checkpoint validation"]
        
        M["test_eval_one_step"] --> N["classifier.evaluate"]
        M --> O["Evaluation metrics"]
        
        P["test_export_model"] --> Q["export_tf_model"]
        P --> R["SavedModel creation"]
        P --> S["TensorFlow Lite export"]
    end
    
    subgraph "Model Configurations"
        T["_add_const_model_config"] --> U["ConstantEncoder"]
        V["_add_b0_model_config"] --> W["EfficientNet.B0"]
        X["_add_pcen_melspec_frontend"] --> Y["MelSpectrogram + PCEN"]
    end
    
    subgraph "Test Data Pipeline"
        Z["_get_test_config"] --> AA["Pipeline configuration"]
        Z --> BB["ConvertBirdTaxonomyLabels"]
        Z --> CC["MixAudio"]
        Z --> DD["RandomSlice"]
        Z --> EE["RandomNormalizeAudio"]
    end
```

**Training Test Architecture**

Sources: [chirp/train_tests/train_test.py:61-284]()

## Test Execution Patterns

### Parameterized Testing

The test suite uses parameterized testing to validate functionality across different configurations and model types.

```mermaid
graph TB
    subgraph "Parameterized Test Patterns"
        A["@parameterized.parameters"] --> B["Multiple config variations"]
        
        C["EmbedTest.test_embed_fn"] --> D["Output type combinations"]
        C --> E["Tensor dtype variations"]
        C --> F["Model configuration options"]
        
        G["TrainTest.test_init"] --> H["baseline"]
        G --> I["baseline_attention"]
        G --> J["baseline_mel_conformer"]
        
        K["PipelineTest.test_melspec"] --> L["ScalingConfig variants"]
        K --> M["LogScalingConfig"]
        K --> N["No scaling"]
    end
    
    subgraph "Test Data Generation"
        O["fake_dataset.FakeDataset"] --> P["Synthetic audio data"]
        O --> Q["Controlled test environment"]
        
        R["ConstantEncoder"] --> S["Deterministic model outputs"]
        R --> T["Fast test execution"]
        
        U["PlaceholderModel"] --> V["Lightweight inference testing"]
        U --> W["Model interface validation"]
    end
```

**Test Execution Pattern Architecture**

Sources: [chirp/inference/tests/embed_test.py:75-105](), [chirp/train_tests/train_test.py:160-224](), [chirp/train_tests/pipeline_test.py:330-333]()

## Development Best Practices

### Test Configuration Management

Test configurations are designed to be lightweight while maintaining structural compatibility with production configurations.

| Configuration Type | Purpose | Key Modifications |
|-------------------|---------|-------------------|
| `_get_test_config` | Reduced resource usage | `num_train_steps=1`, `window_size_s=1` |
| `_add_const_model_config` | Fast model testing | `ConstantEncoder` with fixed outputs |
| `_add_pcen_melspec_frontend` | Audio processing validation | Minimal feature dimensions |

### Error Handling and Validation

```mermaid
graph TB
    subgraph "Test Validation Patterns"
        A["Assertion Patterns"] --> B["assertIsNotNone"]
        A --> C["assertSequenceEqual"]
        A --> D["assertLen"]
        A --> E["assertSetEqual"]
        
        F["Exception Testing"] --> G["assertRaises(ValueError)"]
        F --> H["Config validation errors"]
        F --> I["Invalid tensor operations"]
        
        J["Numerical Validation"] --> K["np.testing.assert_allclose"]
        J --> L["np.testing.assert_equal"]
        J --> M["Model output consistency"]
    end
    
    subgraph "Mock and Fixture Usage"
        N["tempfile.TemporaryDirectory"] --> O["Isolated test environments"]
        P["mock.MagicMock"] --> Q["Dataset info mocking"]
        R["FakeDataset"] --> S["Controlled test data"]
    end
```

**Test Validation Architecture**

Sources: [chirp/inference/tests/embed_test.py:138-196](), [chirp/train_tests/pipeline_test.py:445-450](), [chirp/train_tests/train_test.py:65-71]()

### Import Testing

The test suite includes explicit import testing to validate that external dependencies are properly configured:

```python
def test_imports(self):
    # Test that imports work in external github environment.
    # This explicitly tests that libraries commonly used in Colab workflows
    # can be imported when Perch is installed without Jax training dependencies.
```

This ensures compatibility across different installation configurations, particularly for users who only need inference capabilities without full training dependencies.

Sources: [chirp/inference/tests/embed_test.py:61-74]()