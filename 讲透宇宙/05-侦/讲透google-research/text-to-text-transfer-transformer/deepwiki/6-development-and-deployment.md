<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/text-to-text-transfer-transformer · page 6 Development and Deployment · fetched 2026-11-24 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [setup.py](setup.py)

</details>



This page covers the development workflow, installation procedures, and deployment options for the T5 (Text-to-Text Transfer Transformer) framework. It focuses on practical aspects of working with the codebase, including setting up a development environment, running models, and deploying T5 in production settings. For information about the model architecture and components, see [Model Components](#3).

## Installation and Dependencies

T5 is distributed as a Python package with several dependencies. The framework provides flexible installation options depending on your use case.

### Basic Installation

```
pip install t5
```

### Development Installation

For development purposes, install directly from the repository:

```
git clone https://github.com/google-research/text-to-text-transfer-transformer.git
cd text-to-text-transfer-transformer
pip install -e .
```

### Optional Dependencies

T5 provides several optional dependency groups:

```mermaid
graph TD
    T5["T5 Core Package"] --> CoreDeps["Core Dependencies"]
    T5 --> OptionalDeps["Optional Dependencies"]
    
    subgraph "Core Dependencies"
        MeshTF["mesh-tensorflow[transformer]"]
        SeqIO["seqio-nightly"]
        TFDS["tfds-nightly"]
        Transformers["transformers>=2.7.0"]
        GinConfig["gin-config"]
        Other["Other utilities\n(absl, numpy, etc.)"]
    end
    
    subgraph "Optional Dependencies"
        GCP["GCP Integration\n(-e .[gcp])"]
        CacheTasks["Task Caching\n(-e .[cache-tasks])"]
        Test["Testing\n(-e .[test])"]
    end
    
    GCP --> GCPDeps["google-cloud-storage\ngoogle-api-python-client\netc."]
    CacheTasks --> ApacheBeam["apache-beam"]
    Test --> TestDeps["pytest\ntorch"]
```

Sources: [setup.py:44-79]()

### Package Structure

The T5 package is organized into several modules that handle different aspects of the text-to-text transfer framework.

```mermaid
graph TD
    T5["T5 Package"] --> Data["t5.data\nData Processing"]
    T5 --> Models["t5.models\nModel Implementations"]
    T5 --> Eval["t5.evaluation\nEvaluation Tools"]
    
    Models --> MeshTF["mesh_transformer\nTensorFlow Implementation"]
    Models --> HFModel["hf_model\nHuggingFace PyTorch Implementation"]
    
    T5 --> EntryPoints["Command-Line Entry Points"]
    EntryPoints --> MeshTransformer["t5_mesh_transformer"]
    EntryPoints --> CacheTasks["t5_cache_tasks"]
    EntryPoints --> InspectTasks["t5_inspect_tasks"]
```

Sources: [setup.py:30-104]()

## Development Workflow

### Development Environment Setup

The recommended development workflow for T5 involves setting up a development environment with testing capabilities.

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["Install Dev Dependencies\npip install -e .[test]"]
    Install --> Develop["Develop/Modify Code"]
    Develop --> Test["Run Tests\npytest"]
    Test -->|Pass| Commit["Commit Changes"]
    Test -->|Fail| Develop
    Commit --> Push["Push Changes"]
    Push --> CI["CI Pipeline Runs"]
```

Sources: [.github/workflows/build.yml:4-17]()

### Continuous Integration

T5 uses GitHub Actions for continuous integration. The CI pipeline runs on each push and executes the test suite to ensure code quality.

```mermaid
flowchart TD
    Push["Push to Repository"] --> Workflow["GitHub Actions Workflow"]
    Workflow --> Setup["Setup Python 3.8"]
    Setup --> Install["Install Dependencies\npip install -e .[cache-tasks,test]"]
    Install --> RunTests["Run pytest"]
    RunTests --> Report["Report Status"]
```

Sources: [.github/workflows/build.yml:1-35]()

## Running T5 Models

T5 provides several command-line entry points for common operations:

### Entry Points and Their Relationships to Code

```mermaid
flowchart LR
    subgraph "Entry Points"
        MeshTrans["t5_mesh_transformer"]
        CacheTasks["t5_cache_tasks"]
        InspectTasks["t5_inspect_tasks"]
    end
    
    subgraph "Code Implementation"
        MeshTransMain["t5.models.mesh_transformer_main"]
        SeqIOCache["seqio.scripts.cache_tasks_main"]
        SeqIOInspect["seqio.scripts.inspect_tasks_main"]
    end
    
    MeshTrans --> MeshTransMain
    CacheTasks --> SeqIOCache
    InspectTasks --> SeqIOInspect
```

Sources: [setup.py:80-95]()

### Training a Model

The primary entry point for training and evaluating T5 models is the `t5_mesh_transformer` command, which interfaces with the `t5.models.mesh_transformer_main` module.

```
t5_mesh_transformer \
  --model_dir=/path/to/model_dir \
  --gin_file=t5/models/defaults/operative_config.gin \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '2x2'" \
  --gin_param="MIXTURE_NAME = 'glue_v002/cola'" \
  --gin_param="utils.run.mode = 'train'"
```

### Caching Task Data

For improved performance, especially with large datasets, you can pre-cache task data:

```
t5_cache_tasks \
  --tasks=glue_v002/cola \
  --output_cache_dir=/path/to/cache \
  --module_import=t5.data.mixtures
```

### Inspecting Tasks

To inspect task configurations and sample examples:

```
t5_inspect_tasks \
  --tasks=glue_v002/cola \
  --module_import=t5.data.mixtures
```

Sources: [setup.py:80-95]()

## Deployment Options

T5 models can be deployed in various environments, depending on your computational resources and requirements.

### Deployment Environments

```mermaid
flowchart TD
    T5["T5 Models"] --> TPUs["TPU Deployment"]
    T5 --> GPUs["GPU Deployment"]
    T5 --> CPUs["CPU Deployment"]
    
    subgraph "TPU Deployment"
        TPUs --> MeshTF["Mesh TensorFlow Implementation"]
        MeshTF --> TPUPod["TPU Pod Configuration"]
        MeshTF --> TPUType["TPU v2/v3/v4"]
    end
    
    subgraph "GPU Deployment"
        GPUs --> HF["HuggingFace Implementation"]
        HF --> SingleGPU["Single GPU"]
        HF --> MultiGPU["Multi-GPU with DataParallel"]
    end
    
    subgraph "CPU Deployment"
        CPUs --> Inference["Inference-only Deployment"]
        CPUs --> LightTraining["Lightweight Training"]
    end
```

Sources: [setup.py:44-95]()

### Google Cloud Platform Integration

T5 provides specific integrations for Google Cloud Platform, which can be installed with the `gcp` extra:

```
pip install -e .[gcp]
```

This enables:
- Direct integration with Google Cloud Storage for model checkpoints
- Tools for TPU provisioning and management
- API clients for GCP services

GCP-specific dependencies include:
- `google-cloud-storage` for checkpoint storage
- `google-api-python-client` for API access
- `google-compute-engine` for VM management

Sources: [setup.py:70-76]()

## Development Tools and Utilities

### Package Testing

T5 uses pytest for testing. To run the test suite:

```
pip install -e .[test]
pytest
```

The test dependencies include:
- `pytest` for test runner
- `torch` for testing PyTorch integrations

Sources: [setup.py:78](), [.github/workflows/build.yml:16-17]()

### Common Development Tasks

#### Adding a New Task

To add a new task to T5:

1. Define a new task in a module imported by `t5.data.mixtures`
2. Register the task using `TaskRegistry.add_task()`
3. Add the task to relevant mixtures
4. Test the task with `t5_inspect_tasks`

#### Adding a New Model Configuration

To add a new model configuration:

1. Create a new gin configuration file
2. Include model architecture parameters
3. Reference the configuration file in the `t5_mesh_transformer` command

#### Extending Evaluation Metrics

To add new evaluation metrics:

1. Define a metric function in `t5.evaluation.metrics`
2. Register the metric with tasks that will use it
3. Test with `t5_mesh_transformer` in evaluation mode

## Conclusion

This page covered the essential aspects of developing with and deploying T5 models. The framework provides a flexible and modular architecture that supports a wide range of development and deployment scenarios, from research experimentation to production deployment.

For more detailed information on specific components, refer to the [Model Components](#3) and [Evaluation System](#4) pages.

---

