<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-Video · page 5 Development and Extension · fetched 2026-11-19 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



This document provides information for developers looking to extend or contribute to the LTX-Video system. It covers the codebase structure, extension mechanisms, testing procedures, and contribution guidelines. For usage information, please refer to the [Usage Guide](#3), and for a technical overview of the architecture, see [Architecture](#2).

## Package Structure and Organization

The LTX-Video system is organized as a Python package with clearly defined modules and entry points.

### Core Package Structure

```mermaid
graph TB
    subgraph "ltx-video Package"
        pyproject[pyproject.toml] --> ltx_video[ltx_video/]
        pyproject --> inference[inference.py]
        pyproject --> tests[tests/]
        
        ltx_video --> models[models/]
        ltx_video --> pipeline[pipeline.py]
        ltx_video --> common[common/]
        ltx_video --> configs[configs/]
        
        models --> transformer[transformer_3d.py]
        models --> autoencoders[autoencoders/]
        models --> transformers[transformers/]
        models --> attention[attention.py]
        models --> schedulers[schedulers/]
        
        autoencoders --> causal_vae[causal_video_autoencoder.py]
        transformers --> transformer3d[transformer_3d_model.py]
        schedulers --> rectified_flow[rectified_flow.py]
        
        common --> image_processor[image_processor.py]
        common --> patchifier[patchifier.py]
        
        configs --> yaml_configs[*.yaml]
    end
```

### Key Code Entities and Their Locations

| Component | Class/Function | File Path |
|-----------|---------------|-----------|
| Main Pipeline | `LTXVideoPipeline` | `ltx_video/pipeline.py` |
| Multi-Scale Pipeline | `LTXMultiScalePipeline` | `ltx_video/pipeline.py` |
| 3D Transformer | `Transformer3DModel` | `ltx_video/models/transformers/transformer_3d_model.py` |
| Video Autoencoder | `CausalVideoAutoencoder` | `ltx_video/models/autoencoders/causal_video_autoencoder.py` |
| Flow Scheduler | `RectifiedFlowScheduler` | `ltx_video/models/schedulers/rectified_flow.py` |
| Patchifier | `SymmetricPatchifier` | `ltx_video/common/patchifier.py` |
| Inference Entry | `infer()` | `inference.py` |

Sources: [pyproject.toml:5-6](), [pyproject.toml:38-42]()

## Extension Points and Development APIs

The LTX-Video system provides several extension points through its modular architecture and standardized interfaces.

### Core Extension Architecture

```mermaid
flowchart TB
    subgraph "Core Components"
        LTXVideoPipeline[LTXVideoPipeline]
        LTXMultiScalePipeline[LTXMultiScalePipeline]
        Transformer3DModel[Transformer3DModel]
        CausalVideoAutoencoder[CausalVideoAutoencoder]
        RectifiedFlowScheduler[RectifiedFlowScheduler]
    end
    
    subgraph "Extension Interfaces"
        CustomTransformer["Custom Transformer3DModel"]
        CustomVAE["Custom VAE"]
        CustomScheduler["Custom Scheduler"]
        CustomPipeline["Custom Pipeline"]
        PipelineExtensions["Pipeline Extensions"]
    end
    
    subgraph "Integration Points"
        diffusers_api["diffusers.DiffusionPipeline"]
        comfyui_nodes["ComfyUI Nodes"]
        huggingface_hub["huggingface_hub"]
        torch_compile["torch.compile"]
    end
    
    Transformer3DModel --> CustomTransformer
    CausalVideoAutoencoder --> CustomVAE
    RectifiedFlowScheduler --> CustomScheduler
    LTXVideoPipeline --> CustomPipeline
    LTXMultiScalePipeline --> PipelineExtensions
    
    CustomPipeline --> diffusers_api
    CustomPipeline --> comfyui_nodes
    LTXVideoPipeline --> huggingface_hub
    Transformer3DModel --> torch_compile
```

### Extensible Component Interfaces

| Component | Base Class | Extension Method | Key Methods |
|-----------|------------|------------------|-------------|
| Transformer Model | `Transformer3DModel` | Subclass and override | `forward()`, `_set_attention_slice()` |
| VAE | `CausalVideoAutoencoder` | Subclass and override | `encode()`, `decode()` |
| Scheduler | `RectifiedFlowScheduler` | Subclass and override | `step()`, `set_timesteps()` |
| Pipeline | `LTXVideoPipeline` | Subclass and override | `__call__()`, `_encode_prompt()` |
| Attention | `AttnProcessor2_0` | Custom processor | `__call__()` |

### Integration Options

LTX-Video can be integrated with other frameworks through standardized interfaces:

| Integration | Description | Features |
|-------------|-------------|----------|
| [ComfyUI Integration](https://github.com/Lightricks/ComfyUI-LTXVideo/) | Nodes for the ComfyUI workflow editor | Visual workflow creation, node-based interface |
| [ComfyUI-LTXTricks](https://github.com/logtd/ComfyUI-LTXTricks) | Additional advanced nodes | RF-Inversion, RF-Edit, FlowEdit, I+V2V workflows |
| [Diffusers Integration](https://huggingface.co/docs/diffusers/main/en/api/pipelines/ltx_video) | Pipeline for the Diffusers library | Standard API, 8-bit model support |

Sources: [README.md:169-175](), [README.md:207-219]()

### Training and Fine-tuning

The system supports various approaches for training and fine-tuning LTX-Video models:

1. **Diffusers LoRA Training**: Fine-tune the model using Low-Rank Adaptation
   - Implemented in the Diffusers library
   - Training script available in [finetrainers](https://github.com/a-r-r-o-w/finetrainers)

2. **Diffusion-Pipe**: An experimental framework with pipeline parallelism
   - Enables training across multiple GPUs
   - Supports checkpointing and resumption
   - Pre-caches latents and text embeddings for efficiency

Sources: [README.md:252-267]()

### Community Extensions

Several community-developed extensions enhance LTX-Video's capabilities:

1. **LTX-VideoQ8**: 8-bit optimized version for faster performance
   - Up to 3x speed-up with no accuracy loss
   - Lower VRAM requirements
   - Available through Diffusers integration

2. **TeaCache for LTX-Video**: Training-free caching approach
   - Accelerates inference by up to 2x
   - Adjustable trade-offs between speed and quality
   - Works with existing models without retraining

Sources: [README.md:221-243]()

## Development Environment Setup

Setting up a proper development environment is the first step for contributing to LTX-Video.

### Package Dependencies and Requirements

The package dependencies are defined in `pyproject.toml` with specific version constraints:

```mermaid
graph TB
    subgraph "Core Dependencies"
        torch["torch>=2.1.0"]
        diffusers["diffusers>=0.28.2"]
        transformers["transformers>=4.47.2,<4.52.0"]
        sentencepiece["sentencepiece>=0.1.96"]
        huggingface_hub["huggingface-hub~=0.30"]
        einops["einops"]
        timm["timm"]
    end
    
    subgraph "Optional Dependencies"
        inference_deps["inference dependencies"]
        test_deps["test dependencies"]
    end
    
    subgraph "Development Tools"
        pytest["pytest"]
        imageio["imageio[ffmpeg]"]
        av["av"]
        torchvision["torchvision"]
    end
    
    inference_deps --> imageio
    inference_deps --> av
    inference_deps --> torchvision
    test_deps --> pytest
```

### Installation Process

1. **Prerequisites**: Python >= 3.10 as specified in `pyproject.toml`

2. **Clone and setup**:
   ```bash
   git clone https://github.com/Lightricks/LTX-Video.git
   cd LTX-Video
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. **Install with development dependencies**:
   ```bash
   # Install package in editable mode with optional dependencies
   pip install -e .[inference,test]
   ```

4. **Verify installation**:
   ```python
   import ltx_video
   from ltx_video.pipeline import LTXVideoPipeline
   ```

### Package Configuration Details

The package is configured with the following metadata:

| Property | Value | Location |
|----------|-------|----------|
| Package name | `ltx-video` | [pyproject.toml:6]() |
| Version | `0.1.2` | [pyproject.toml:7]() |
| Python requirement | `>=3.10` | [pyproject.toml:12]() |
| Package data | `configs/*.yaml` | [pyproject.toml:42]() |
| Package discovery | `ltx_video*` | [pyproject.toml:39]() |

Sources: [pyproject.toml:5-26](), [pyproject.toml:28-36](), [pyproject.toml:38-42]()

## Testing Framework and Development Workflow

The LTX-Video testing framework uses `pytest` for comprehensive validation of system components.

### Test Structure and Organization

```mermaid
graph TB
    subgraph "Test Framework"
        pytest_config["pytest configuration"]
        conftest["conftest.py"]
        test_files["test_*.py files"]
    end
    
    subgraph "Test Categories"
        unit_tests["Unit Tests"]
        integration_tests["Integration Tests"]
        pipeline_tests["Pipeline Tests"]
        model_tests["Model Tests"]
    end
    
    subgraph "Test Targets"
        test_inference["test_inference.py"]
        test_pipeline["test_pipeline.py"]
        test_transformer["test_transformer.py"]
        test_vae["test_vae.py"]
        test_scheduler["test_scheduler.py"]
        test_configs["test_configs.py"]
    end
    
    pytest_config --> conftest
    conftest --> test_files
    test_files --> unit_tests
    test_files --> integration_tests
    
    unit_tests --> test_transformer
    unit_tests --> test_vae
    unit_tests --> test_scheduler
    
    integration_tests --> test_pipeline
    integration_tests --> test_inference
    integration_tests --> test_configs
```

### Test Dependency Management

The testing dependencies are managed through `pyproject.toml`:

```toml
[project.optional-dependencies]
test = [
    "pytest",
]
```

### Running Tests

Execute tests using pytest with various options:

```bash
# Install test dependencies
pip install -e .[test]

# Run all tests
pytest

# Run specific test categories
pytest tests/unit/
pytest tests/integration/

# Run with coverage and verbose output
pytest -v --cov=ltx_video

# Run specific test file
pytest tests/test_pipeline.py

# Run specific test function
pytest tests/test_pipeline.py::test_ltx_video_pipeline
```

### Test Development Guidelines

When contributing new features:

1. **Unit Tests**: Test individual classes like `Transformer3DModel`, `CausalVideoAutoencoder`
2. **Integration Tests**: Test component interactions within `LTXVideoPipeline`
3. **End-to-End Tests**: Test complete workflows through `inference.py`
4. **Configuration Tests**: Validate YAML configs and pipeline configurations

Sources: [pyproject.toml:34-36]()

## Contributing to LTX-Video

Contributions to LTX-Video are welcome from the community. This section outlines the development workflow and contribution standards.

### Development Workflow

```mermaid
flowchart LR
    subgraph "Development Process"
        fork["Fork Repository"]
        clone["Clone Locally"]
        branch["Create Feature Branch"]
        develop["Develop Changes"]
        test["Run Tests"]
        commit["Commit Changes"]
        push["Push Branch"]
        pr["Create Pull Request"]
    end
    
    subgraph "Quality Checks"
        lint["Code Linting"]
        format["Code Formatting"]
        type_check["Type Checking"]
        test_coverage["Test Coverage"]
    end
    
    fork --> clone
    clone --> branch
    branch --> develop
    develop --> test
    test --> commit
    commit --> push
    push --> pr
    
    develop --> lint
    develop --> format
    develop --> type_check
    test --> test_coverage
```

### Code Standards and Quality

The project maintains code quality through:

1. **Python Standards**: Follow PEP 8 naming conventions and structure
2. **Documentation**: Include comprehensive docstrings for all public APIs
3. **Type Hints**: Use type hints for function signatures and class attributes
4. **Testing**: Maintain test coverage for new features and bug fixes

### Contribution Areas

| Area | Description | Key Files |
|------|-------------|-----------|
| Core Models | Extend `Transformer3DModel`, `CausalVideoAutoencoder` | `ltx_video/models/` |
| Pipeline Logic | Enhance `LTXVideoPipeline`, `LTXMultiScalePipeline` | `ltx_video/pipeline.py` |
| Schedulers | Improve `RectifiedFlowScheduler` | `ltx_video/models/schedulers/` |
| Attention Mechanisms | Optimize attention processors | `ltx_video/models/attention.py` |
| Configuration | Add new pipeline configs | `ltx_video/configs/` |
| Testing | Expand test coverage | `tests/` |

### Pull Request Guidelines

When submitting a pull request:

1. **Clear Description**: Explain the problem being solved and the approach
2. **Test Coverage**: Include tests for new functionality
3. **Documentation**: Update relevant documentation and docstrings
4. **Backward Compatibility**: Ensure existing APIs continue to work
5. **Performance**: Consider performance implications of changes

Sources: [pyproject.toml:5-42]()

## Advanced Development Techniques

For developers looking to extend LTX-Video's capabilities, several advanced techniques and customization points are available.

### Custom Model Implementation

To create custom models that integrate with the LTX-Video pipeline:

```mermaid
graph TB
    subgraph "Custom Model Development"
        BaseModel["Base Model Classes"]
        CustomImpl["Custom Implementation"]
        Integration["Pipeline Integration"]
    end
    
    subgraph "Implementation Steps"
        inherit["Inherit Base Class"]
        override["Override Methods"]
        register["Register with Pipeline"]
        test["Test Integration"]
    end
    
    subgraph "Key Classes to Extend"
        Transformer3DModel["Transformer3DModel"]
        CausalVideoAutoencoder["CausalVideoAutoencoder"]
        RectifiedFlowScheduler["RectifiedFlowScheduler"]
        AttnProcessor2_0["AttnProcessor2_0"]
    end
    
    BaseModel --> inherit
    inherit --> override
    override --> register
    register --> test
    
    Transformer3DModel --> CustomImpl
    CausalVideoAutoencoder --> CustomImpl
    RectifiedFlowScheduler --> CustomImpl
    AttnProcessor2_0 --> CustomImpl
```

### Pipeline Customization Patterns

Common patterns for extending pipeline functionality:

| Pattern | Implementation | Use Case |
|---------|---------------|----------|
| **Custom Scheduler** | Extend `RectifiedFlowScheduler` | Alternative denoising strategies |
| **Custom VAE** | Extend `CausalVideoAutoencoder` | Different compression ratios |
| **Custom Transformer** | Extend `Transformer3DModel` | Novel attention mechanisms |
| **Custom Pipeline** | Extend `LTXVideoPipeline` | New conditioning methods |
| **Custom Attention** | Implement `AttnProcessor2_0` | Optimized attention patterns |

### Performance Optimization Strategies

Advanced techniques for optimizing LTX-Video performance:

1. **Model Quantization**: 8-bit and 16-bit precision optimization
2. **Attention Optimization**: Custom attention processors for specific hardware
3. **Memory Management**: Efficient VAE encoding/decoding strategies
4. **Compilation**: `torch.compile` integration for JIT optimization
5. **Caching**: Implement caching strategies for repeated operations

Sources: [pyproject.toml:18-26]()

## Conclusion

This document provides an overview of the development and extension capabilities of LTX-Video. By understanding the architecture, code structure, and extension points, developers can effectively contribute to or extend the functionality of LTX-Video.

For more detailed information about the system architecture, refer to the [Architecture](#2) wiki page, and for advanced usage scenarios, see the [Advanced Topics](#4) wiki page.

---

