<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audiocraft · page 6 Demo Applications · fetched 2026-12-09 -->

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/epic.wav](assets/epic.wav)
- [audiocraft/grids/musicgen/musicgen_stereo_finetune_32khz.py](audiocraft/grids/musicgen/musicgen_stereo_finetune_32khz.py)
- [audiocraft/utils/export_legacy.py](audiocraft/utils/export_legacy.py)
- [demos/musicgen_app.py](demos/musicgen_app.py)
- [demos/musicgen_style_app.py](demos/musicgen_style_app.py)
- [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

</details>



This document describes the demo applications in the AudioCraft repository that provide user-friendly interfaces to the audio generation models. These applications allow users to interact with the models without writing code, showcasing their capabilities through web interfaces and Jupyter notebooks.

For information about the underlying models, see [Core Models](#2), and for details on conditioning mechanisms, see [Conditioning Systems](#4).

## Demo Applications Overview

AudioCraft provides three main demo applications:

1. **MusicGen App**: A web UI for text-to-music generation with optional melody conditioning
2. **MusicGen Style App**: A web UI for style-conditioned music generation
3. **MusicGen Style Demo Notebook**: A Jupyter notebook with examples of using MusicGen-Style

## Architecture and Components

### Demo Applications Architecture

```mermaid
graph TD
    A["User"] --> B["Demo Applications"]
    B --> C1["MusicGen App<br>musicgen_app.py"]
    B --> C2["MusicGen Style App<br>musicgen_style_app.py"]
    B --> C3["MusicGen Style Notebook<br>musicgen_style_demo.ipynb"]
    
    C1 --> D["MusicGen.get_pretrained()"]
    C2 --> D
    C3 --> D
    
    C1 --> E["MultiBandDiffusion<br>(Optional)"]
    C2 --> E
    C3 --> E
    
    D --> F["Audio Generation"]
    E --> F
    
    F --> G["Generated Audio"]
    
    subgraph "Core Components"
        D
        E
        F
    end
```

Sources: [demos/musicgen_app.py](demos/musicgen_app.py), [demos/musicgen_style_app.py](demos/musicgen_style_app.py), [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

### Generation Pipeline Flow

```mermaid
flowchart TD
    A["User Input"] --> B["Input Processing"]
    B --> B1["Text Descriptions"]
    B --> B2["Audio Inputs<br>(Melody/Style)"]
    
    B1 --> C["Model Configuration"]
    B2 --> C
    C --> C1["Generation Parameters<br>(duration, top-k, etc.)"]
    
    C1 --> D["Audio Generation"]
    D --> D1["MODEL.generate()"] 
    D --> D2["MODEL.generate_with_chroma()"]
    
    D1 --> E{"Use MultiBand<br>Diffusion?"}
    D2 --> E
    
    E -->|"Yes"| F["Apply MBD"] 
    E -->|"No"| G["Default Output"]
    
    F --> H["Process Output"]
    G --> H
    
    H --> I["Return Results to UI"]
```

Sources: [demos/musicgen_app.py:112-171](demos/musicgen_app.py:112-171), [demos/musicgen_style_app.py:107-161](demos/musicgen_style_app.py:107-161)

## MusicGen App Implementation

The MusicGen App (`demos/musicgen_app.py`) provides a web interface for generating music from text descriptions and optional melody inputs.

### Key Components

```mermaid
classDiagram
    class MusicGenApp {
        +MODEL: global variable
        +MBD: global MultiBandDiffusion
        +USE_DIFFUSION: global flag
        +FileCleaner: utility class
    }
    
    class ModelManagement {
        +load_model(version)
        +load_diffusion()
    }
    
    class GenerationLogic {
        +_do_predictions(texts, melodies, duration, ...)
        +predict_full(model, text, melody, ...)
        +predict_batched(texts, melodies)
    }
    
    class UserInterface {
        +ui_full(launch_kwargs)
        +ui_batched(launch_kwargs)
        +toggle_audio_src(choice)
        +toggle_diffusion(choice)
    }
    
    class Utilities {
        +FileCleaner
        +make_waveform()
        +interrupt()
    }
    
    MusicGenApp --> ModelManagement
    MusicGenApp --> GenerationLogic
    MusicGenApp --> UserInterface
    MusicGenApp --> Utilities
    GenerationLogic --> ModelManagement
```

Sources: [demos/musicgen_app.py](demos/musicgen_app.py)

### Implementation Details

The app provides two UI modes:
- **Full UI** (`ui_full`): Extensive configuration options for advanced users
- **Batched UI** (`ui_batched`): Simplified interface for batch processing

Key functions:
- `load_model(version)`: Loads the specified MusicGen model
- `_do_predictions(texts, melodies, duration, ...)`: Core function that handles the generation process
- `predict_full(...)`: Handles prediction for the full UI, with extensive parameters
- `predict_batched(...)`: Simplified prediction for the batched UI

The UI includes:
- Text input for descriptions
- Audio input for melody conditioning
- Model selection dropdown
- Decoder selection (Default or MultiBand Diffusion)
- Parameter controls (duration, top-k, top-p, temperature, CFG coefficient)
- Output display for audio and visualization

Sources: [demos/musicgen_app.py:94-227](demos/musicgen_app.py:94-227), [demos/musicgen_app:244-384](demos/musicgen_app.py:244-384)

## MusicGen Style App Implementation

The MusicGen Style App (`demos/musicgen_style_app.py`) extends the basic MusicGen App with style conditioning capabilities.

### Key Components

```mermaid
classDiagram
    class MusicGenStyleApp {
        +MODEL: global variable
        +MBD: global MultiBandDiffusion
        +USE_DIFFUSION: global flag
        +FileCleaner: utility class
    }
    
    class ModelManagement {
        +load_model(version)
        +load_diffusion()
    }
    
    class GenerationLogic {
        +_do_predictions(texts, melodies, duration, ...)
        +predict_full(model, text, melody, ...)
    }
    
    class StyleFeatures {
        +set_style_conditioner_params(eval_q, excerpt_length)
        +Double CFG: text+style balance
    }
    
    class UserInterface {
        +ui_full(launch_kwargs)
        +toggle_audio_src(choice)
        +toggle_diffusion(choice)
    }
    
    MusicGenStyleApp --> ModelManagement
    MusicGenStyleApp --> GenerationLogic
    MusicGenStyleApp --> StyleFeatures
    MusicGenStyleApp --> UserInterface
    GenerationLogic --> StyleFeatures
```

Sources: [demos/musicgen_style_app.py](demos/musicgen_style_app.py)

### Style-Specific Features

The MusicGen Style App adds several features beyond the basic MusicGen App:

1. **Style Conditioning**:
   - Uses audio examples for style conditioning
   - Supports three modes: text-to-music, style-to-music, and text-and-style-to-music

2. **Double Classifier-Free Guidance (CFG)**:
   - Enhanced control for text-and-style conditioning
   - Two parameters: `cfg_coef` (alpha) for general guidance and `cfg_coef_beta` for text adherence

3. **Style Conditioner Parameters**:
   - `eval_q`: Controls the number of RVQ quantizers (1-6) in the style conditioner
   - `excerpt_length`: Controls the length of audio used for style extraction (up to 4.5 seconds)

The UI includes additional controls for these style-specific features along with explanations of how to use them effectively.

Sources: [demos/musicgen_style_app.py:107-161](demos/musicgen_style_app.py:107-161), [demos/musicgen_style_app.py:164-214](demos/musicgen_style_app.py:164-214), [demos/musicgen_style_app.py:234-331](demos/musicgen_style_app.py:234-331)

## MusicGen Style Demo Notebook

The MusicGen Style Demo notebook (`demos/musicgen_style_demo.ipynb`) provides examples for using MusicGen-Style programmatically.

### Key Examples

The notebook demonstrates three primary generation modes:

1. **Text-to-Music**:
   - Using only text descriptions
   - Basic Classifier-Free Guidance

2. **Style-to-Music**:
   - Using only audio style example without text
   - Shows how to configure the style conditioner

3. **Text-and-Style-to-Music**:
   - Combining text and style conditioning
   - Demonstrates Double CFG for balancing text and style adherence

Each example includes code for:
- Loading the model
- Setting generation parameters
- Configuring style conditioner parameters (when applicable)
- Generating and displaying audio

The notebook also provides explanations of key parameters and their effects on generation.

Sources: [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

## Technical Implementation Details

### Model Loading and Management

The demo applications dynamically load models and manage resources:

```python
def load_model(version='facebook/musicgen-melody'):
    global MODEL
    if MODEL is None or MODEL.name != version:
        # Clear PyTorch CUDA cache and delete model
        del MODEL
        torch.cuda.empty_cache()
        MODEL = None  # in case loading would crash
        MODEL = MusicGen.get_pretrained(version)
```

This approach:
- Efficiently manages GPU memory
- Allows switching between different models
- Guards against memory leaks with proper cleanup

Sources: [demos/musicgen_app.py:94-103](demos/musicgen_app.py:94-103), [demos/musicgen_style_app.py:89-98](demos/musicgen_style_app.py:89-98)

### Generation Pipeline

The core generation pipeline is implemented in the `_do_predictions` function:

1. Set generation parameters (duration, top-k, etc.)
2. Process input text descriptions
3. Prepare melody/style audio inputs (if provided)
4. Generate audio tokens using the appropriate model method
5. Optionally apply MultiBand Diffusion for enhanced quality
6. Convert tokens to audio and create visualizations
7. Return processed outputs to the UI

The function handles both text-only generation and audio-conditioned generation (melody or style) through different model methods.

Sources: [demos/musicgen_app.py:112-171](demos/musicgen_app.py:112-171), [demos/musicgen_style_app.py:107-161](demos/musicgen_style_app.py:107-161)

### MultiBand Diffusion Integration

For enhanced audio quality, the demos support optional MultiBand Diffusion:

```python
if USE_DIFFUSION:
    tokens = outputs[1]
    outputs_diffusion = MBD.tokens_to_wav(tokens)
    outputs = torch.cat([outputs[0], outputs_diffusion], dim=0)
```

This integration:
- Returns both standard and diffusion-enhanced outputs
- Uses the MultiBandDiffusion model from AudioCraft
- Applies diffusion only when selected by the user

Sources: [demos/musicgen_app.py:143-154](demos/musicgen_app.py:143-154), [demos/musicgen_style_app.py:143-144](demos/musicgen_style_app.py:143-144)

### File Management

The demos include a `FileCleaner` class for managing temporary files:

```python
class FileCleaner:
    def __init__(self, file_lifetime: float = 3600):
        self.file_lifetime = file_lifetime
        self.files = []

    def add(self, path: tp.Union[str, Path]):
        self._cleanup()
        self.files.append((time.time(), Path(path)))

    def _cleanup(self):
        # Clean up expired files
```

This ensures temporary files (like generated audio and visualizations) are properly managed and cleaned up after their lifetime expires.

Sources: [demos/musicgen_app.py:62-80](demos/musicgen_app.py:62-80), [demos/musicgen_style_app.py:57-75](demos/musicgen_style_app.py:57-75)

## Configuration Options

### Common Parameters

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| Model | MusicGen model variant | musicgen-melody | small, medium, large, melody, stereo variants |
| Duration | Length of generated audio | 10 seconds | 1-120 seconds |
| Top-k | Number of tokens to consider | 250 | ≥0 |
| Top-p | Probability threshold | 0.0 | 0.0-1.0 |
| Temperature | Sampling randomness | 1.0 | >0 |
| CFG coefficient | Classifier-free guidance | 3.0 | Typically 0-10 |

### MusicGen Style Parameters

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| eval_q | RVQ quantizers in style conditioner | 3 | 1-6 |
| excerpt_length | Length of conditioning audio used | 3.0 | ≤4.5 seconds |
| cfg_coef_beta | Double CFG coefficient for text | 5.0 | Typically 1-9 |
| Double CFG | Use text+style double guidance | Yes | Yes/No |

Sources: [demos/musicgen_app.py:266-284](demos/musicgen_app.py:266-284), [demos/musicgen_style_app.py:264-275](demos/musicgen_style_app.py:264-275)

## Running the Demo Applications

### MusicGen App

```bash
python demos/musicgen_app.py [options]
```

### MusicGen Style App

```bash
python demos/musicgen_style_app.py [options]
```

Common command-line options:
- `--listen`: IP address to listen on
- `--username` and `--password`: For authentication
- `--server_port`: Server port
- `--inbrowser`: Automatically open in browser
- `--share`: Create a public link

Sources: [demos/musicgen_app.py:477-526](demos/musicgen_app.py:477-526), [demos/musicgen_style_app.py:337-379](demos/musicgen_style_app.py:337-379)

## Usage Scenarios

### Text-to-Music Generation

1. Enter a text description (e.g., "80s pop track with bassy drums and synth")
2. Select a model
3. Configure generation parameters
4. Click "Submit"
5. Listen to and download the generated music

### Melody-Conditioned Generation

1. Enter a text description
2. Upload a melody file (or record with microphone)
3. Select a melody-capable model (e.g., "musicgen-melody")
4. Configure generation parameters
5. Click "Submit"
6. The generated music will follow both the text and melody

### Style-Conditioned Generation

1. Upload a style reference audio (e.g., "electronic.mp3")
2. Configure style conditioner parameters (eval_q, excerpt_length)
3. Optionally enter a text description
4. Configure double CFG parameters (alpha and beta) if using both text and style
5. Click "Submit"
6. The generated music will reflect the style and/or text description

Sources: [demos/musicgen_app.py:296-338](demos/musicgen_app.py:296-338), [demos/musicgen_style_app.py:287-327](demos/musicgen_style_app.py:287-327), [demos/musicgen_style_demo.ipynb](demos/musicgen_style_demo.ipynb)

## Conclusion

The AudioCraft demo applications provide user-friendly interfaces to the powerful audio generation models in the repository. They showcase the capabilities of MusicGen and MusicGen-Style through web UIs and example notebooks, allowing users to generate music from text descriptions, melody inputs, and style examples without writing code.

The applications are highly configurable, with options for controlling generation parameters, model selection, and specialized features like style conditioning and MultiBand Diffusion enhancement. The implementation includes efficient resource management, a clean pipeline architecture, and robust file handling.

For more information about the underlying models, see [Core Models](#2) and for details on the conditioning mechanisms used, see [Conditioning Systems](#4).

---

