<!-- source: DeepWiki mcp.deepwiki.com · repo usefulsensors/moonshine · page 7 Integration with External Frameworks · fetched 2026-11-25 -->

# Integration with External Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to integrate Moonshine speech-to-text models with external machine learning frameworks. Moonshine provides several integration paths to fit different deployment scenarios and leverage existing ecosystems. For information about the core Moonshine API, see [API Reference](#4), and for details about the ONNX implementation, see [ONNX Implementation](#3).

## Integration Overview

Moonshine supports integration with several external frameworks, allowing you to leverage existing ecosystems and deployment tools. The current integration options include:

- HuggingFace Transformers (fully supported)
- CTranslate2 (experimental, pending PR merge)
- Web browser integration (via ONNX Runtime Web)

Planned future integrations include:
- MLX support
- HuggingFace transformers.js

```mermaid
flowchart LR
    subgraph "Moonshine Models"
        tiny["moonshine/tiny (190MB)"]
        base["moonshine/base (400MB)"]
    end

    subgraph "Integration Pathways"
        hf["HuggingFace Transformers"]
        ct["CTranslate2 (Experimental)"]
        onnx["ONNX Runtime"]
        web["Web Browser (via ONNX)"]
    end

    tiny --> hf
    base --> hf
    tiny --> ct
    base --> ct
    tiny --> onnx
    base --> onnx
    onnx --> web

    subgraph "Deployment Targets"
        server["Server Environments"]
        edge["Edge Devices"]
        browser["Web Browsers"]
    end

    hf --> server
    ct --> server
    ct --> edge
    onnx --> edge
    web --> browser
```

Sources: [README.md:147-189]()

## HuggingFace Transformers Integration

Moonshine models are available on the HuggingFace Hub and can be used with the standard HuggingFace Transformers API. This integration provides a familiar interface for those already working with the Transformers ecosystem.

### Available Models

The following Moonshine models are available on HuggingFace Hub:

| Model Name | HuggingFace Hub ID | Size |
|------------|-------------------|------|
| Moonshine Tiny | UsefulSensors/moonshine-tiny | ~190MB |
| Moonshine Base | UsefulSensors/moonshine-base | ~400MB |

### Usage Example

Using Moonshine with HuggingFace Transformers is straightforward, following the standard Transformers pattern:

1. Import the required components
2. Load the processor and model
3. Process audio and generate transcriptions

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Processor as "AutoProcessor"
    participant Model as "MoonshineForConditionalGeneration"
    participant Audio as "Audio Data"
    
    App->>Processor: from_pretrained("UsefulSensors/moonshine-tiny")
    App->>Model: from_pretrained("UsefulSensors/moonshine-tiny")
    App->>Audio: Load audio data
    App->>Processor: processor(audio_array, return_tensors="pt")
    Processor-->>App: inputs
    App->>Model: model.generate(**inputs)
    Model-->>App: generated_ids
    App->>Processor: processor.batch_decode(generated_ids)
    Processor-->>App: transcription
```

Sources: [README.md:151-172]()

### Implementation Details

To use Moonshine with HuggingFace Transformers, you need to:

```python
import torch
from transformers import AutoProcessor, MoonshineForConditionalGeneration
from datasets import load_dataset

processor = AutoProcessor.from_pretrained("UsefulSensors/moonshine-tiny")
model = MoonshineForConditionalGeneration.from_pretrained("UsefulSensors/moonshine-tiny")

# Load audio data (example using HF datasets)
ds = load_dataset("hf-internal-testing/librispeech_asr_dummy", "clean", split="validation")
audio_array = ds[0]["audio"]["array"]

# Process audio and generate transcription
inputs = processor(audio_array, return_tensors="pt")
generated_ids = model.generate(**inputs)
transcription = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
print(transcription)
```

Sources: [README.md:155-172]()

## CTranslate2 Integration (Experimental)

CTranslate2 is a C++ inference engine for Transformer models that focuses on efficiency. Moonshine's integration with CTranslate2 is currently experimental but offers potential performance benefits for deployment.

### Current Status

The CTranslate2 integration is complete but depends on a pull request being merged into the main CTranslate2 repository. Until then, you can use the experimental branch to test this integration.

```mermaid
flowchart TD
    subgraph "CTranslate2 Integration Status"
        moonshine["Moonshine Models"]
        files["CTranslate2 Model Files<br>(on HuggingFace Hub)"]
        pr["Pull Request<br>#1808"]
        branch["Experimental Branch"]
        usage["Usage via<br>Example Script"]
    end
    
    moonshine --> files
    files --> pr
    pr -.- branch
    branch --> usage
    
    subgraph "File Locations"
        hfFiles["huggingface.co/UsefulSensors/moonshine<br>/tree/main/ctranslate2"]
        expBranch["github.com/njeffrie/CTranslate2/tree/master"]
    end
    
    files -.- hfFiles
    branch -.- expBranch
```

Sources: [README.md:147-149]()

### Using CTranslate2 with Moonshine

To use Moonshine with CTranslate2:

1. The model files are available at: huggingface.co/UsefulSensors/moonshine/tree/main/ctranslate2
2. You'll need to use the experimental branch: github.com/njeffrie/CTranslate2/tree/master
3. An example script is available in the PR comments: github.com/OpenNMT/CTranslate2/pull/1808#issuecomment-2439725339

Once the PR is merged, CTranslate2 integration will be available in the main CTranslate2 repository.

Sources: [README.md:147-149]()

## Web Browser Integration via ONNX

Moonshine models can run directly in web browsers using the ONNX Runtime Web. This enables in-browser speech recognition without server dependency.

### Web Demo

The Moonshine repository includes a web demo that showcases browser-based transcription:

```mermaid
flowchart TD
    subgraph "Browser Integration Components"
        audio["Audio Input"]
        js["moonshine.js"]
        ort["onnxruntime-web"]
        tokenizer["llama-tokenizer-js"]
        model["ONNX Model Files"]
        output["Transcription Output"]
    end
    
    audio --> js
    js --> ort
    js --> tokenizer
    model --> ort
    ort --> output
    tokenizer --> output
```

Sources: [README.md:143-146]()

### Implementation Details

The web browser integration:

1. Uses ONNX Runtime Web to execute the Moonshine ONNX models
2. Requires special JavaScript tokenizer implementation (llama-tokenizer-js)
3. Processes audio directly in the browser
4. Generates transcriptions without server-side processing

You can try a live demo at the HuggingFace space: huggingface.co/spaces/UsefulSensors/moonshine-web

The source code for this demo is available in the repository at `/demo/moonshine-web/` and serves as a starting point for building web-based applications with Moonshine.

Sources: [README.md:143-146]()

## Planned Future Integrations

Moonshine has several planned integrations on its roadmap:

### MLX Support

MLX is Apple's machine learning framework optimized for Apple Silicon. Integration with MLX would enable efficient execution of Moonshine models on Apple devices.

### HuggingFace Transformers.js

Support for HuggingFace's Transformers.js would provide an alternative path for running Moonshine models in web browsers, potentially with a more familiar API for developers accustomed to the Transformers ecosystem.

Sources: [README.md:183-189]()

## Integration Architecture

The integration architecture of Moonshine follows a modular design that allows for flexible deployment options across different frameworks:

```mermaid
graph TD
    subgraph "Core Moonshine Implementations"
        keras["Keras Models<br>(PyTorch/TensorFlow/JAX backends)"]
        onnx["ONNX Models"]
        
        keras --> |convert_to_onnx.py| onnx
    end
    
    subgraph "External Frameworks"
        hft["HuggingFace Transformers"]
        ct2["CTranslate2"]
        ortw["ONNX Runtime Web"]
        mlx["MLX (Planned)"]
        tfjs["Transformers.js (Planned)"]
    end
    
    keras --> hft
    keras --> ct2
    keras --> mlx
    onnx --> ortw
    hft --> tfjs
    
    subgraph "Application Types"
        server["Server Applications"]
        edge["Edge Device Applications"]
        browser["Browser Applications"]
    end
    
    hft --> server
    ct2 --> server
    ct2 --> edge
    ortw --> browser
    mlx --> edge
    tfjs --> browser
```

Sources: [README.md:62-121](), [README.md:147-189]()

## Performance Considerations

When choosing an integration path, consider the following performance factors:

| Integration | Strengths | Limitations | Ideal Use Cases |
|-------------|-----------|-------------|----------------|
| HuggingFace Transformers | Familiar API, full feature set | Larger memory footprint | Server environments, research |
| CTranslate2 | Optimized inference, reduced memory | Experimental status | Production server deployments, edge devices |
| ONNX Runtime | Cross-platform, optimized | Requires ONNX conversion | Resource-constrained devices |
| ONNX Runtime Web | In-browser execution | Browser performance limitations | Web applications, no-server setups |
| MLX (planned) | Apple Silicon optimization | Apple devices only | macOS/iOS applications |

All Moonshine integration paths benefit from its key optimization of scaling compute with audio length, unlike Whisper models that process fixed 30-second chunks.

Sources: [README.md:43-45]()

## Troubleshooting and Common Issues

When integrating Moonshine with external frameworks, you might encounter specific issues:

### HuggingFace Transformers

When using PyTorch with HuggingFace Transformers, you might see this warning:
```
UserWarning: You are using a softmax over axis 3 of a tensor of shape torch.Size([1, 8, 1, 1])
```

This is a benign warning arising from Keras. For the first token in the decoding loop, the attention score matrix's shape is 1x1, which triggers this warning. You can safely ignore it, or run with `python -W ignore` to suppress the warning.

Sources: [README.md:195-196]()