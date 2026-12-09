<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/resemble-enhance · page 7 Web Demo · fetched 2026-12-09 -->

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



The Web Demo is a browser-based interface for the Resemble Enhance audio enhancement system. It provides a user-friendly way to access the core denoising and enhancement functionality without writing code. This document explains the technical implementation of the web demo and how it integrates with the core enhancement engine.

For information about the underlying audio processing algorithms, see [Enhancer Module](#4) and [Denoiser and Enhancer Pipeline](#3.1).

## Implementation Overview

The Web Demo is built using [Gradio](https://gradio.app/), a Python library for creating web interfaces for machine learning models. The implementation is contained entirely in the [`app.py`]() file at the repository root.

```mermaid
graph TD
    subgraph "Web Demo Architecture"
        AppPy["app.py"]
        GradioInterface["Gradio Interface"]
        ProcessFunc["_fn Processing Function"]
    end
    
    subgraph "Core Components"
        EnhancerAPI["resemble_enhance.enhancer.inference"]
        DenoiseFunc["denoise()"]
        EnhanceFunc["enhance()"]
    end
    
    AppPy --> GradioInterface
    GradioInterface --> ProcessFunc
    ProcessFunc --> DenoiseFunc
    ProcessFunc --> EnhanceFunc
    DenoiseFunc --> EnhancerAPI
    EnhanceFunc --> EnhancerAPI
```

Sources: [app.py]()

## Access Methods

The Web Demo can be accessed in two ways:

1. **Hosted Version**: A publicly accessible version is available on HuggingFace Spaces at the URL referenced in the repository's README.

2. **Local Deployment**: Run locally by executing:
   ```bash
   python app.py
   ```

This launches a local web server (typically at http://127.0.0.1:7860) with the interface.

Sources: [README.md:40-46]()

## Technical Components

### Processing Function

The core functionality is implemented in the `_fn` function in [`app.py:13-30`](), which processes audio files with user-specified parameters:

```mermaid
flowchart TD
    Input["Input:\n- path: Audio file path\n- solver: ODE solver type\n- nfe: Number of function evaluations\n- tau: Prior temperature\n- denoising: Denoising flag"] --> ValidatePath{"path is None?"}
    
    ValidatePath -- "Yes" --> ReturnNull["Return None, None"]
    ValidatePath -- "No" --> NormalizeParams["Normalize parameters:\n- solver.lower()\n- int(nfe)\n- Set lambd based on denoising flag"]
    
    NormalizeParams --> LoadAudio["Load audio:\n- dwav, sr = torchaudio.load(path)\n- dwav = dwav.mean(dim=0) (mono conversion)"]
    
    LoadAudio --> ProcessAudio["Process audio:"]
    ProcessAudio --> Denoise["wav1, new_sr = denoise(dwav, sr, device)"]
    ProcessAudio --> Enhance["wav2, new_sr = enhance(dwav, sr, device, nfe, solver, lambd, tau)"]
    
    Denoise --> ConvertOutput["Convert tensors to numpy:"]
    Enhance --> ConvertOutput
    ConvertOutput --> ReturnResults["Return:\n(new_sr, wav1), (new_sr, wav2)"]
```

This function:
1. Validates input parameters
2. Loads audio using `torchaudio`
3. Processes the audio through both denoising and enhancement pathways
4. Converts the results to the format expected by Gradio
5. Returns both processed outputs for display

Sources: [app.py:13-30]()

### Gradio Interface Definition

The interface is defined in the `main` function in [`app.py:33-55`]():

```mermaid
classDiagram
    class GradioComponents {
        +inputs: List[GradioInput]
        +outputs: List[GradioOutput]
    }
    
    class GradioInput {
        +gr.Audio("Input Audio")
        +gr.Dropdown("CFM ODE Solver")
        +gr.Slider("CFM Number of Function Evaluations")
        +gr.Slider("CFM Prior Temperature")
        +gr.Checkbox("Denoise Before Enhancement")
    }
    
    class GradioOutput {
        +gr.Audio("Output Denoised Audio")
        +gr.Audio("Output Enhanced Audio")
    }
    
    class GradioInterface {
        +fn: _fn
        +title: "Resemble Enhance"
        +description: String
        +inputs: GradioInput
        +outputs: GradioOutput
        +launch()
    }
    
    GradioComponents <|-- GradioInput
    GradioComponents <|-- GradioOutput
    GradioInterface o-- GradioInput
    GradioInterface o-- GradioOutput
```

The interface defines:
1. Five input components for audio upload and parameter configuration
2. Two output components for displaying processed audio
3. Connection to the processing function
4. Interface configuration and server launch

Sources: [app.py:33-55]()

## Parameter Configuration

The Web Demo exposes the following parameters that control the enhancement process:

| Parameter | Type | Default | Range | Implementation Detail |
|-----------|------|---------|-------|----------------------|
| CFM ODE Solver | String | "Midpoint" | "Midpoint", "RK4", "Euler" | Passed directly to `enhance()` as `solver` |
| Number of Function Evaluations | Integer | 64 | 1-128 | Passed to `enhance()` as `nfe` |
| CFM Prior Temperature | Float | 0.5 | 0-1 | Passed to `enhance()` as `tau` |
| Denoise Before Enhancement | Boolean | False | True/False | Affects `lambd` value (0.9 if True, 0.1 if False) |

These parameters correspond directly to the configuration options available in the Enhancer module as described in [Configuration Parameters](#4.2).

Sources: [app.py:35-39]()

## Data Flow

The following sequence diagram illustrates the complete data flow through the Web Demo:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant ProcessingFn as "_fn Function"
    participant TorchAudio
    participant EnhancerAPI as "resemble_enhance.enhancer.inference"
    
    User->>GradioUI: Upload audio & set parameters
    GradioUI->>ProcessingFn: Call with inputs
    
    ProcessingFn->>TorchAudio: Load audio file
    TorchAudio-->>ProcessingFn: Return audio tensor
    
    ProcessingFn->>EnhancerAPI: denoise(dwav, sr, device)
    EnhancerAPI-->>ProcessingFn: Return denoised audio (wav1, new_sr)
    
    ProcessingFn->>EnhancerAPI: enhance(dwav, sr, device, nfe, solver, lambd, tau)
    EnhancerAPI-->>ProcessingFn: Return enhanced audio (wav2, new_sr)
    
    ProcessingFn->>ProcessingFn: Convert tensors to numpy arrays
    ProcessingFn-->>GradioUI: Return (new_sr, wav1), (new_sr, wav2)
    GradioUI-->>User: Display processed audio
```

Sources: [app.py:13-30]()

## Technical Details

### Device Selection

The Web Demo automatically selects the processing device based on hardware availability:

```python
if torch.cuda.is_available():
    device = "cuda"
else:
    device = "cpu"
```

This allows the demo to leverage GPU acceleration when available, falling back to CPU processing when necessary.

Sources: [app.py:6-10]()

### Audio Processing Pipeline

The audio processing follows a two-path approach:

1. **Denoiser Path**: Applies only the denoising stage
   ```python
   wav1, new_sr = denoise(dwav, sr, device)
   ```

2. **Enhancer Path**: Applies the full enhancement pipeline with user-specified parameters
   ```python
   wav2, new_sr = enhance(dwav, sr, device, nfe=nfe, solver=solver, lambd=lambd, tau=tau)
   ```

This allows users to compare the results of denoising alone versus the complete enhancement process.

Sources: [app.py:24-25]()

### Parameter Handling

The `lambd` parameter, which controls denoising strength, is derived from the "Denoise Before Enhancement" checkbox:

```python
lambd = 0.9 if denoising else 0.1
```

A higher value (0.9) applies stronger denoising, while a lower value (0.1) applies minimal denoising, focusing more on the enhancement process.

Sources: [app.py:18]()

## Usage Example

When a user uploads an audio file and configures parameters in the interface, the following process occurs:

1. The Gradio interface collects all inputs and passes them to the `_fn` function
2. The audio is loaded and processed through both denoising and enhancement paths
3. Both outputs are displayed in the interface, allowing direct comparison

This provides an intuitive way to experiment with different enhancement parameters and immediately hear the results.

Sources: [app.py:13-55]()