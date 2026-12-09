<!-- source: DeepWiki mcp.deepwiki.com · repo MoonInTheRiver/DiffSinger · page 5 Inference and Interfaces · fetched 2026-12-09 -->

# Inference and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference/svs/base_svs_infer.py](inference/svs/base_svs_infer.py)

</details>



This document provides an overview of the inference systems and user interfaces for the DiffSinger codebase. It covers how to use trained models for inference through different interfaces, the architecture of the inference system, and the data flow from user input to audio output.

## 1. Overview of the Inference Architecture

DiffSinger provides a flexible inference architecture that supports multiple models, pipelines, and interfaces. The inference system is designed to handle both Singing Voice Synthesis (SVS) and Text-to-Speech (TTS) tasks with various model architectures.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br>run.py"]
        Gradio["Gradio Web Interface<br>HuggingFace Spaces"]
        PythonAPI["Python API"]
    end

    subgraph "Base Inference System"
        BaseSVSInfer["BaseSVSInfer<br>Abstract Base Class"]
    end

    subgraph "Specific Inference Implementations"
        DiffSingerCascade["DiffSingerCascadeInfer<br>Cascade Model"]
        DiffSingerE2E["DiffSingerE2EInfer<br>End-to-End Model"]
        DiffSpeech["DiffSpeechInfer<br>TTS Model"]
    end

    subgraph "Model Components"
        FastSpeech2["FastSpeech2"]
        DiffusionModel["Diffusion Model"]
        Vocoder["Vocoder<br>HifiGAN/NSF-HifiGAN"]
    end

    BaseSVSInfer --> DiffSingerCascade
    BaseSVSInfer --> DiffSingerE2E
    BaseSVSInfer --> DiffSpeech

    CLI --> BaseSVSInfer
    Gradio --> BaseSVSInfer
    PythonAPI --> BaseSVSInfer

    DiffSingerCascade --> FastSpeech2
    DiffSingerCascade --> DiffusionModel
    DiffSingerE2E --> DiffusionModel
    DiffSpeech --> FastSpeech2
    DiffSpeech --> DiffusionModel

    DiffSingerCascade --> Vocoder
    DiffSingerE2E --> Vocoder
    DiffSpeech --> Vocoder
```

Sources: [README.md:1-96](), [inference/svs/base_svs_infer.py:1-265]()

## 2. Base Inference System

The core of the inference system is the `BaseSVSInfer` abstract base class, which provides common functionality for all inference implementations.

### 2.1 BaseSVSInfer Class

The `BaseSVSInfer` class implements the foundational inference pipeline and is designed to be extended by specific model implementations.

```mermaid
classDiagram
    class BaseSVSInfer {
        +__init__(hparams, device)
        +build_model() [abstract]
        +forward_model(inp) [abstract]
        +build_vocoder()
        +run_vocoder(c, **kwargs)
        +preprocess_input(inp, input_type)
        +preprocess_word_level_input(inp)
        +preprocess_phoneme_level_input(inp)
        +input_to_batch(item)
        +postprocess_output(output)
        +infer_once(inp)
        +example_run(inp) [classmethod]
    }

    class DiffSingerCascadeInfer {
        +build_model()
        +forward_model(inp)
    }

    class DiffSingerE2EInfer {
        +build_model()
        +forward_model(inp)
    }

    BaseSVSInfer <|-- DiffSingerCascadeInfer
    BaseSVSInfer <|-- DiffSingerE2EInfer
```

Sources: [inference/svs/base_svs_infer.py:18-40]()

### 2.2 Key Methods and Responsibilities

The `BaseSVSInfer` class includes several key methods that define the inference pipeline:

1. **Model and Vocoder Initialization**: The class initializes the model and vocoder, loading the necessary checkpoints.

   ```python
   # Initializes model and vocoder
   def __init__(self, hparams, device=None):
       # Initialize model
       self.model = self.build_model()
       self.model.eval()
       self.model.to(self.device)
       # Initialize vocoder
       self.vocoder = self.build_vocoder()
       self.vocoder.eval()
       self.vocoder.to(self.device)
   ```

2. **Input Preprocessing**: Converts user inputs (text, notes, durations) into model-compatible formats.

3. **Model Execution**: The abstract `forward_model` method is implemented by subclasses to run the specific model architecture.

4. **Waveform Generation**: Uses the vocoder to convert model outputs (usually mel-spectrograms) into waveforms.

5. **Complete Inference Pipeline**: The `infer_once` method ties everything together, providing a single entry point for inference.

Sources: [inference/svs/base_svs_infer.py:40-47](), [inference/svs/base_svs_infer.py:228-242]()

## 3. Input Processing

The inference system supports two types of input formats: word-level and phoneme-level.

### 3.1 Word-Level Input

Word-level input is processed by the `preprocess_word_level_input` method, which takes three key components:

- **Text**: The lyrics or text to be synthesized
- **Notes**: Musical notes for each word (e.g., "C#4/Db4")
- **Notes Duration**: Duration of each note in seconds

Example input format:
```python
{
    'text': '小酒窝长睫毛AP是你最美的记号',
    'notes': 'C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4 | F#4/Gb4 C#4/Db4 | C#4/Db4 | rest | C#4/Db4 | A#4/Bb4 | G#4/Ab4 | A#4/Bb4 | G#4/Ab4 | F4 | C#4/Db4',
    'notes_duration': '0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420 | 0.315400 0.235020 | 0.361660 | 0.223070 | 0.377270 | 0.340550 | 0.299620 | 0.344510 | 0.283770 | 0.323390 | 0.360340'
}
```

The processor converts this into a sequence of phonemes, MIDI values, durations, and slur indicators.

Sources: [inference/svs/base_svs_infer.py:72-139]()

### 3.2 Phoneme-Level Input

Phoneme-level input is processed by the `preprocess_phoneme_level_input` method, which takes a more structured input format similar to the Opencpop dataset:

```python
{
    'ph_seq': 'x iao j iu w o ch ang ang j ie ie m ao AP sh i n i z ui m ei d e j i h ao',
    'note_seq': 'C#4/Db4 C#4/Db4 F#4/Gb4 F#4/Gb4 G#4/Ab4 G#4/Ab4 A#4/Bb4 A#4/Bb4 F#4/Gb4',
    'note_dur_seq': '0.407140 0.407140 0.376190 0.376190 0.242180 0.242180 0.509550 0.509550 0.183420',
    'is_slur_seq': '0 0 0 0 0 0 0 0 1'
}
```

Sources: [inference/svs/base_svs_infer.py:141-153]()

## 4. Inference Data Flow

This diagram illustrates the complete data flow through the inference system, from user input to audio output:

```mermaid
graph LR
    Input["User Input<br>Text/Notes/Durations"] --> Preprocess["Input Preprocessing<br>preprocess_input()"]
    Preprocess --> Tokenize["Tokenization<br>ph_encoder.encode()"]
    Tokenize --> Batch["Batch Formation<br>input_to_batch()"]
    Batch --> Model["Model Execution<br>forward_model()"]
    Model --> MelSpec["Mel-Spectrogram"]
    MelSpec --> Vocoder["Vocoder<br>run_vocoder()"]
    Vocoder --> Waveform["Audio Waveform"]
```

The process involves these key steps:

1. **Input Preprocessing**: Converting text and musical information into a format the model can use
2. **Tokenization**: Converting phonemes to token IDs
3. **Batch Formation**: Creating a batch for model input
4. **Model Execution**: Running the specific model implementation
5. **Vocoder Processing**: Converting mel-spectrograms to audio waveforms

Sources: [inference/svs/base_svs_infer.py:155-242]()

## 5. User Interfaces

The DiffSinger codebase provides multiple interfaces for interacting with the inference system:

### 5.1 Command Line Interface

The main entry point for command-line inference is through `run.py`. This interface allows users to generate speech or singing outputs by providing input files or parameters directly.

Example command:
```bash
python run.py --input_file input.json --output_file output.wav --model_type e2e
```

### 5.2 Gradio Web Interface

DiffSinger provides a user-friendly web interface using Gradio, which is deployed on Hugging Face Spaces. This allows users to interact with the models through a web browser without needing to install anything locally.

- TTS Demo: [HuggingFace🤗 TTS](https://huggingface.co/spaces/NATSpeech/DiffSpeech)
- SVS Demo: [HuggingFace🤗 SVS](https://huggingface.co/spaces/Silentlin/DiffSinger)

```mermaid
graph TD
    User["Web User"] --> GradioUI["Gradio Interface<br>Web UI Components"]
    GradioUI --> Preprocessing["Input Preprocessing"]
    Preprocessing --> ModelExecution["Model Execution<br>DiffSingerE2EInfer"]
    ModelExecution --> AudioOutput["Audio Output<br>Playback in Browser"]
```

### 5.3 Python API

The system can also be used as a Python API, allowing for programmatic integration into other applications.

Example usage:
```python
from inference.svs.opencpop_e2e import DiffSingerE2EInfer
from utils.hparams import set_hparams

# Set hyperparameters
set_hparams()

# Create inference object
infer = DiffSingerE2EInfer(hparams)

# Prepare input
inp = {
    'text': '小酒窝长睫毛AP是你最美的记号',
    'notes': 'C#4/Db4 | F#4/Gb4 | G#4/Ab4 | A#4/Bb4 F#4/Gb4',
    'notes_duration': '0.407140 | 0.376190 | 0.242180 | 0.509550 0.183420'
}

# Generate audio
output = infer.infer_once(inp)
```

Sources: [README.md:5-6](), [inference/svs/base_svs_infer.py:234-242]()

## 6. Model-Specific Inference Implementations

The inference system includes several model-specific implementations that extend the `BaseSVSInfer` class. These implementations define the `build_model` and `forward_model` methods according to their specific architecture.

| Inference Implementation | Model Type | Purpose |
|--------------------------|------------|---------|
| DiffSingerCascadeInfer | Cascade | SVS with explicit F0 prediction, using MIDI input |
| DiffSingerE2EInfer | End-to-End | SVS with implicit F0 prediction, using MIDI input |
| DiffSpeechInfer | TTS | Text-to-speech without musical input |

Each implementation follows this flow:

```mermaid
graph TD
    subgraph "Inference Implementation Pattern"
        BuildModel["build_model()<br>Load Model Architecture & Weights"]
        ForwardModel["forward_model()<br>Process Input & Run Model"]
        PostProcess["postprocess_output()<br>Format Output for Vocoder"]
    end

    BuildModel --> ForwardModel
    ForwardModel --> PostProcess
```

## 7. Integrating with Custom Applications

To integrate DiffSinger inference into custom applications, developers can extend the `BaseSVSInfer` class or use the existing implementations. The system's modular design allows for flexible integration and customization.

Key integration points:
1. Input format adaptation
2. Model and vocoder configuration
3. Output processing for specific use cases

For detailed information about training and configuration, see [Training and Configuration](#6).

---

This document provides an overview of the inference systems and interfaces in DiffSinger. For specific details about implementing custom models or extending the inference system, refer to the source code and documentation in the repository.

---

