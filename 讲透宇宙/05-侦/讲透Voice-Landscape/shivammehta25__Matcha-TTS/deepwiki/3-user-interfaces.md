<!-- source: DeepWiki mcp.deepwiki.com · repo shivammehta25/Matcha-TTS · page 3 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [matcha/app.py](matcha/app.py)
- [matcha/cli.py](matcha/cli.py)

</details>



This document provides detailed information about the user interfaces available in Matcha-TTS. These interfaces allow users to interact with the Matcha-TTS system for speech synthesis without needing to understand the internal details of the core components. For information about the underlying architecture, see [System Architecture](#2).

## Overview of Available Interfaces

Matcha-TTS offers multiple ways to interact with the system:

1. **Command Line Interface (CLI)** - For direct text-to-speech synthesis from the terminal
2. **Gradio Web Interface** - For interactive speech synthesis through a browser-based UI
3. **ONNX Export and Inference** - For optimized deployment and inference
4. **Jupyter Notebook** - For experimental and development usage

The following diagram shows how these interfaces relate to the core Matcha-TTS system:

```mermaid
flowchart TD
    User["User"]
    
    subgraph "User Interfaces"
        CLI["Command Line Interface\nmatcha-tts"]
        GradioApp["Gradio Web Interface\nmatcha-tts-app"]
        OnnxInfer["ONNX Inference\nmatcha.onnx.infer"]
        Notebook["Jupyter Notebook"]
    end
    
    subgraph "Core System"
        MModel["MatchaTTS Model"]
        TextProc["Text Processing"]
        Vocoder["HiFiGAN Vocoder"]
    end
    
    User --> CLI
    User --> GradioApp
    User --> OnnxInfer
    User --> Notebook
    
    CLI --> MModel
    GradioApp --> MModel
    OnnxInfer --> OnnxModel["ONNX Model"]
    Notebook --> MModel
    
    MModel --> TextProc
    MModel --> Vocoder
    OnnxModel --> TextProc
    OnnxModel --> Vocoder
```

Sources: [matcha/cli.py](), [matcha/app.py](), [README.md:62-75]()

## Command Line Interface

The Command Line Interface (CLI) provides a straightforward way to use Matcha-TTS from the terminal. It supports various options for controlling the synthesis process and handles both single utterances and batch processing.

### CLI Architecture

```mermaid
flowchart TD
    Start["CLI Entry\ncli()"] --> ParseArgs["Parse Arguments\nArgumentParser"]
    ParseArgs --> ValidArgs["Validate Arguments\nvalidate_args()"]
    ValidArgs --> LoadModels["Load Models\nload_matcha()\nload_vocoder()"]
    LoadModels --> ProcessText["Process Text\nprocess_text()"]
    
    ProcessText --> IsBatched{"Is Batched?"}
    IsBatched -- Yes --> BatchedSyn["Batched Synthesis\nbatched_synthesis()"]
    IsBatched -- No --> UnbatchedSyn["Unbatched Synthesis\nunbatched_synthesis()"]
    
    BatchedSyn --> SaveOutput["Save Output\nsave_to_folder()"]
    UnbatchedSyn --> SaveOutput
    
    subgraph "Data Flow"
        TextInput["Text Input"] --> Phonemes["Phoneme Conversion"]
        Phonemes --> MatchaTTS["MatchaTTS.synthesise()"]
        MatchaTTS --> MelSpec["Mel Spectrogram"]
        MelSpec --> Vocoder["to_waveform()\nHiFiGAN Vocoder"]
        Vocoder --> AudioOutput["Audio Output (.wav)"]
    end
```

Sources: [matcha/cli.py:207-419]()

### Available CLI Commands and Options

The CLI provides the following main options:

| Option | Description | Default |
|--------|-------------|---------|
| `--model` | Model to use (`matcha_ljspeech` or `matcha_vctk`) | `matcha_ljspeech` |
| `--checkpoint_path` | Path to custom model checkpoint | None |
| `--vocoder` | Vocoder to use | Model-specific default |
| `--text` | Text to synthesize | None |
| `--file` | Text file to synthesize | None |
| `--spk` | Speaker ID (for multi-speaker models) | None |
| `--temperature` | Sampling temperature | 0.667 |
| `--speaking_rate` | Speaking rate (higher values = slower speech) | Model-specific default |
| `--steps` | Number of ODE steps | 10 |
| `--cpu` | Use CPU instead of GPU | False |
| `--denoiser_strength` | Strength of vocoder bias denoiser | 0.00025 |
| `--output_folder` | Output folder for generated files | Current directory |
| `--batched` | Enable batched inference | False |
| `--batch_size` | Batch size for batched inference | 32 |

Sources: [matcha/cli.py:209-266](), [README.md:77-115]()

### CLI Usage Examples

Basic text synthesis:
```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking."
```

Synthesis from a file:
```bash
matcha-tts --file input.txt
```

Batched synthesis from a file:
```bash
matcha-tts --file input.txt --batched
```

Adjusting synthesis parameters:
```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking." --speaking_rate 0.85 --temperature 0.5 --steps 20
```

Using a specific speaker ID (for multi-speaker models):
```bash
matcha-tts --model matcha_vctk --text "Hello, this is Matcha-TTS speaking." --spk 16
```

Using a custom model:
```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking." --checkpoint_path path/to/model.ckpt
```

Sources: [README.md:77-115](), [matcha/cli.py:207-419]()

## Gradio Web Interface

The Gradio web interface provides an interactive, browser-based UI for Matcha-TTS. It allows users to experiment with different settings and hear the results immediately.

### Gradio Interface Architecture

```mermaid
flowchart TD
    Start["App Entry\nmain()"] --> CreateBlocks["Create Gradio Blocks"]
    CreateBlocks --> LoadModels["Load Default Models\nload_matcha()\nload_vocoder()"]
    
    subgraph "UI Components"
        ModelSelect["Model Selector\nRadio Buttons"]
        TextInput["Text Input\nTextbox"]
        SpeakerSlider["Speaker ID\nSlider"]
        ParamControls["Parameter Controls\nODE Steps, Length Scale, Temperature"]
        SynthButton["Synthesize Button"]
        OutputAudio["Audio Output"]
        OutputMel["Mel Spectrogram\nImage"]
        PhonetisedText["Phonetised Text\nTextbox"]
        ExampleSection["Pre-cached Examples"]
    end
    
    subgraph "Event Handlers"
        ModelChange["Model Change\nload_model_ui()"]
        SynthClick["Synthesize Click\nprocess_text_gradio() → synthesise_mel()"]
        ExampleClick["Example Click\n*_example_cacher()"]
    end
    
    ModelSelect --> ModelChange
    SynthButton --> SynthClick
    ExampleSection --> ExampleClick
    
    ModelChange --> LoadModel["Load Selected Model"]
    SynthClick --> ProcessText["Process Text"]
    ProcessText --> Synthesis["Synthesize Speech"]
    ExampleClick --> LoadExample["Load Example"]
    
    Synthesis --> OutputAudio
    Synthesis --> OutputMel
    ProcessText --> PhonetisedText
```

Sources: [matcha/app.py:149-357]()

### Gradio Interface Features

The Gradio web interface offers:

1. **Model Selection**: Choose between single-speaker (LJSpeech) and multi-speaker (VCTK) models
2. **Text Input**: Enter any text to be synthesized
3. **Speaker Selection**: For multi-speaker models, select from 108 different speakers (IDs 0-107)
4. **Synthesis Parameters**:
   - Number of ODE steps (1-100, default: 10)
   - Length scale/Speaking rate (0.5-1.5, default: model-dependent)
   - Sampling temperature (0.0-2.0, default: 0.667)
5. **Visual Feedback**:
   - Phonetised text display
   - Mel spectrogram visualization
   - Audio playback
6. **Pre-cached Examples**: Quick access to example utterances with various settings

Sources: [matcha/app.py:166-332]()

### Launching the Gradio Interface

To launch the Gradio web interface:

```bash
matcha-tts-app
```

This will automatically download the required models if they're not already available and start the Gradio server. The interface will be accessible through a web browser.

Sources: [README.md:70-72](), [matcha/app.py:352-353]()

## ONNX Export and Inference

Matcha-TTS supports exporting trained models to ONNX format for optimized deployment and inference.

### ONNX Export and Inference Flow

```mermaid
flowchart TD
    Start["Trained Matcha-TTS Model"] --> ExportCommand["ONNX Export Command\nmatcha.onnx.export"]
    ExportCommand --> OnnxGraph["ONNX Model Graph"]
    
    OnnxGraph --> InferCommand["ONNX Inference Command\nmatcha.onnx.infer"]
    
    subgraph "Export Options"
        Timesteps["N Timesteps\nHyperparameter"]
        VocoderEmbed["Optional Vocoder Embedding"]
    end
    
    subgraph "Inference Options"
        TextInput["Text Input"]
        TempControl["Temperature"]
        SpeakingRate["Speaking Rate"]
        SpeakerID["Speaker ID"]
        GPUUsage["GPU Usage (--gpu)"]
        ExtVocoder["External Vocoder"]
    end
    
    Timesteps --> ExportCommand
    VocoderEmbed --> ExportCommand
    
    TextInput --> InferCommand
    TempControl --> InferCommand
    SpeakingRate --> InferCommand
    SpeakerID --> InferCommand
    GPUUsage --> InferCommand
    ExtVocoder --> InferCommand
    
    InferCommand --> Output["Output\n.wav Files or Mel Spectrograms"]
```

Sources: [README.md:191-254]()

### ONNX Export Process

To export a Matcha-TTS model to ONNX format:

1. Install ONNX:
   ```bash
   pip install onnx
   ```

2. Run the export command:
   ```bash
   python3 -m matcha.onnx.export matcha.ckpt model.onnx --n-timesteps 5
   ```

3. Optional: Include a vocoder in the exported graph for end-to-end synthesis:
   ```bash
   python3 -m matcha.onnx.export matcha.ckpt model.onnx --n-timesteps 5 --vocoder-name hifigan --vocoder-checkpoint path/to/vocoder.ckpt
   ```

Sources: [README.md:197-215]()

### ONNX Inference Process

To run inference using an exported ONNX model:

1. Install ONNX Runtime:
   ```bash
   pip install onnxruntime
   pip install onnxruntime-gpu  # for GPU inference
   ```

2. Run the inference command:
   ```bash
   python3 -m matcha.onnx.infer model.onnx --text "Hello, this is Matcha-TTS speaking." --output-dir ./outputs
   ```

3. Control synthesis parameters:
   ```bash
   python3 -m matcha.onnx.infer model.onnx --text "Hello, this is Matcha-TTS speaking." --output-dir ./outputs --temperature 0.4 --speaking_rate 0.9 --spk 0
   ```

4. Use GPU acceleration:
   ```bash
   python3 -m matcha.onnx.infer model.onnx --text "Hello, this is Matcha-TTS speaking." --output-dir ./outputs --gpu
   ```

5. Use an external vocoder:
   ```bash
   python3 -m matcha.onnx.infer model.onnx --text "Hello, this is Matcha-TTS speaking." --output-dir ./outputs --vocoder hifigan.small.onnx
   ```

Sources: [README.md:217-253]()

## Jupyter Notebook Interface

Matcha-TTS also provides a Jupyter notebook (`synthesis.ipynb`) for interactive experimentation and development. The notebook interface offers a more flexible environment for testing and debugging the system.

While the specific details of the notebook are not provided in the given files, it's mentioned as an alternative way to interact with the system in the project's README.

Sources: [README.md:74-75]()

## Interface Implementation Details

### CLI Implementation

The CLI is implemented in `matcha/cli.py` and follows these key steps:

1. Parse and validate command line arguments
2. Set up the device (CPU/GPU)
3. Download or locate required models
4. Load the Matcha-TTS model and vocoder
5. Process the input text (convert to phonemes)
6. Synthesize speech (either in batched or unbatched mode)
7. Save the output files (mel spectrogram and audio)

The main processing happens in the functions:
- `cli()`: Entry point for the CLI
- `process_text()`: Converts text to phonemes
- `unbatched_synthesis()`: Processes one utterance at a time
- `batched_synthesis()`: Processes multiple utterances in batch mode
- `to_waveform()`: Converts mel spectrograms to audio using the vocoder

Sources: [matcha/cli.py:207-419]()

### Gradio Implementation

The Gradio web interface is implemented in `matcha/app.py` and uses the Gradio library to create an interactive UI. Key components include:

1. Model and vocoder loading functions that reuse functionality from the CLI
2. Event handlers for UI interactions:
   - `load_model_ui()`: Handles model selection changes
   - `process_text_gradio()`: Processes text input
   - `synthesise_mel()`: Generates mel spectrograms and audio
   - `*_example_cacher()`: Handles pre-cached examples

The interface is built using Gradio Blocks to create a structured layout with multiple sections.

Sources: [matcha/app.py:149-357]()

## Relationship to Core Components

All user interfaces interact with the same core components of Matcha-TTS:

1. **Text Processing**: Converts raw text to phoneme sequences using English cleaners
2. **MatchaTTS Model**: Processes phonemes to generate mel spectrograms
3. **HiFiGAN Vocoder**: Converts mel spectrograms to audio waveforms

The interfaces provide different ways to access these core components, but the underlying processing flow remains consistent across all interfaces.

```mermaid
flowchart LR
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        Gradio["Gradio Web Interface"]
        ONNX["ONNX Inference"]
        Notebook["Jupyter Notebook"]
    end
    
    subgraph "Text Processing"
        RawText["Raw Text"]
        Cleaners["text_to_sequence()\nenglish_cleaners2"]
        Phonemes["Phoneme Sequence"]
    end
    
    subgraph "MatchaTTS Model"
        TextEnc["Text Encoder"]
        DurPred["Duration Predictor"]
        CFM["Conditional Flow Matching"]
    end
    
    subgraph "Vocoder"
        HiFiGAN["HiFiGAN Generator"]
        Denoiser["Denoiser"]
    end
    
    CLI --> RawText
    Gradio --> RawText
    ONNX --> RawText
    Notebook --> RawText
    
    RawText --> Cleaners
    Cleaners --> Phonemes
    Phonemes --> TextEnc
    
    TextEnc --> DurPred
    TextEnc --> CFM
    DurPred --> CFM
    
    CFM --> MelSpec["Mel Spectrogram"]
    MelSpec --> HiFiGAN
    HiFiGAN --> Denoiser
    Denoiser --> Audio["Audio Waveform"]
```

Sources: [matcha/cli.py:37-132](), [matcha/app.py:100-122]()

---

