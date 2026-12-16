<!-- source: DeepWiki mcp.deepwiki.com · repo hexgrad/kokoro · page 5 Deployment · fetched 2026-11-25 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro/__main__.py](kokoro/__main__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides comprehensive information on deploying the Kokoro TTS system in various environments. It covers deployment options, hardware considerations, optimization techniques, and best practices for production usage. For specific information about exporting the model to ONNX format, see the detailed guide in [ONNX Export](#5.1).

## Deployment Requirements

Before deploying Kokoro, ensure your environment meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Python Version | >=3.10, <3.13 |
| Key Dependencies | huggingface_hub, loguru, misaki[en]>=0.9.4, numpy, torch, transformers |
| Optional Hardware | CUDA-capable GPU (for acceleration) |
| Disk Space | ~300MB for base model |

Sources: [pyproject.toml:19-27]()

## Deployment Architecture

Kokoro supports multiple deployment options to accommodate different use cases, from simple command-line usage to integration in web applications.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        direction TB
        CLI["Command Line Interface<br/>kokoro command"]
        PythonAPI["Python API<br/>KPipeline, KModel"]
        JS["JavaScript Integration<br/>kokoro.js"]
        ONNX["ONNX Deployment<br/>KModelForONNX"]
    end

    subgraph "Runtime Environments"
        direction TB
        Shell["Terminal Environment"]
        PyApps["Python Applications"]
        Web["Web Browsers"]
        NodeJS["Node.js Applications"]
        Prod["Production Services"]
    end

    CLI --> Shell
    PythonAPI --> PyApps
    JS --> Web
    JS --> NodeJS
    ONNX --> Prod
    PythonAPI --> Prod
```

Sources: [kokoro/model.py:11-21](), [pyproject.toml:29-30]()

## Device Selection

Kokoro can run on both CPU and GPU (CUDA) devices. Device selection significantly impacts performance and should be considered based on your deployment environment.

```mermaid
flowchart LR
    Start["Deployment<br/>KPipeline Initialization"] --> DeviceCheck{"Device<br/>Selection"}
    DeviceCheck -->|"device='cuda'"| CUDA["GPU Acceleration<br/>Faster Inference"]
    DeviceCheck -->|"device='cpu'"| CPU["CPU Processing<br/>Wider Compatibility"]
    DeviceCheck -->|"device=None"| Auto["Automatic Selection<br/>Uses CUDA if available"]
    
    CUDA --> Deploy["Deployed<br/>KPipeline Instance"]
    CPU --> Deploy
    Auto --> Deploy
```

### Performance Considerations

The device selection has significant impact on synthesis performance:

| Device | Relative Performance | Best For |
|--------|---------------------|----------|
| CUDA (GPU) | 5-10x faster | High-volume production, real-time applications |
| CPU | Baseline | Development, environments without GPU |
| Automatic | Depends on hardware | General purpose deployment |

Sources: [examples/device_examples.py:14-22]()

## Deployment Options

### Command Line Deployment

The simplest deployment option is through the command line interface, which is automatically installed as the `kokoro` command when the package is installed:

```
$ kokoro --text "Hello world" --voice "af_bella" --output "hello.wav"
```

The CLI provides a straightforward way to generate speech without writing code and is suitable for script integration.

Sources: [pyproject.toml:29-30]()

### Python Application Integration

For integration into Python applications, use the `KPipeline` class which provides the complete TTS pipeline:

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant KP as "KPipeline"
    participant KM as "KModel"
    participant Voice as "Voice Loader"
    participant Audio as "Audio Output"
    
    App->>KP: "Initialize(lang_code, device)"
    KP->>KM: "Load model"
    App->>KP: "Call with text and voice"
    KP->>Voice: "Load voice"
    KP->>KM: "Generate audio"
    KM-->>KP: "Return waveform"
    KP-->>App: "Return audio data"
    App->>Audio: "Play or save audio"
```

#### Model Sharing

For applications that need to support multiple languages or pipelines, you can optimize memory usage by sharing the KModel instance across multiple KPipeline instances:

```python
# First pipeline initializes the model
en_pipeline = KPipeline(lang_code='a')
# Second pipeline reuses the model
jp_pipeline = KPipeline(lang_code='j', model=en_pipeline.model)
```

This approach reduces memory usage and initialization time when working with multiple language pipelines.

Sources: [examples/device_examples.py:24-36](), [kokoro/model.py:11-21]()

### JavaScript/Web Deployment

Kokoro provides JavaScript bindings through `kokoro.js`, enabling TTS functionality in web browsers and Node.js applications. This deployment option is ideal for web-based interfaces and JavaScript applications requiring speech synthesis.

The JavaScript API communicates with the Python backend, so both components must be properly deployed.

Sources: Based on system architecture diagrams

### ONNX Deployment for Production

For optimized production deployment, Kokoro supports export to ONNX format. ONNX (Open Neural Network Exchange) provides improved inference performance and broader platform compatibility.

```mermaid
flowchart TD
    KModel["KModel<br/>Pytorch Implementation"] --> KModelForONNX["KModelForONNX<br/>ONNX Export Wrapper"]
    KModelForONNX --> Export["export_onnx()<br/>ONNX Conversion"]
    Export --> ONNXModel["kokoro.onnx<br/>Optimized Model"]
    ONNXModel --> ONNXRuntime["ONNX Runtime<br/>Inference Engine"]
    ONNXRuntime --> Production["Production Deployment"]
```

Key benefits of ONNX deployment:
- Improved inference performance
- Platform independence
- Optimized for production environments
- Reduced dependencies

For detailed instructions on ONNX export, refer to [ONNX Export](#5.1).

Sources: [examples/export.py:11-39](), [kokoro/model.py:139-151]()

## Deployment Best Practices

### Resource Optimization

1. **Model Sharing**: When deploying multiple pipelines (e.g., for different languages), share the `KModel` instance to reduce memory usage.
   
2. **Device Selection**: Use `device='cuda'` when a GPU is available for maximum performance, especially for production deployments.

3. **Batch Processing**: For high-volume applications, batch process TTS requests rather than generating them individually.

### Production Considerations

1. **Model Preloading**: Initialize the KModel at application startup to avoid initialization delays during request processing.

2. **Error Handling**: Implement robust error handling around TTS generation, especially for user-provided text that may contain unexpected characters.

3. **Resource Monitoring**: Monitor GPU/CPU usage when deploying on shared infrastructure, as TTS models can be resource-intensive.

4. **ONNX Optimization**: For performance-critical deployments, use the ONNX export functionality to optimize inference speed.

Sources: [examples/device_examples.py:14-37](), [examples/export.py:11-39]()

## Deployment Examples

### Basic CPU Deployment

```python
from kokoro import KPipeline

# Initialize pipeline on CPU
pipeline = KPipeline(lang_code='a', device='cpu')

# Generate audio
for gs, ps, audio in pipeline("Hello world", voice="af_bella"):
    # Process or save audio
    pass
```

### GPU-Accelerated Deployment

```python
from kokoro import KPipeline

# Initialize pipeline on GPU
pipeline = KPipeline(lang_code='a', device='cuda')

# Generate audio
for gs, ps, audio in pipeline("Hello world", voice="af_bella"):
    # Process or save audio
    pass
```

### Multi-Language Deployment with Shared Model

```python
from kokoro import KPipeline

# Initialize primary pipeline
en_pipeline = KPipeline(lang_code='a')

# Create additional pipelines sharing the same model
jp_pipeline = KPipeline(lang_code='j', model=en_pipeline.model)
zh_pipeline = KPipeline(lang_code='z', model=en_pipeline.model)

# Generate audio in different languages using the same model
for gs, ps, audio in en_pipeline("Hello world", voice="af_bella"):
    # Process English audio
    pass

for gs, ps, audio in jp_pipeline("こんにちは世界", voice="jf_sakura"):
    # Process Japanese audio
    pass
```

Sources: [examples/device_examples.py:8-45](), [kokoro/model.py:11-138]()

---

