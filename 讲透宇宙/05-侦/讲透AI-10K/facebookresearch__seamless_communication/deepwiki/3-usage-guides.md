<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/seamless_communication · page 3 Usage Guides · fetched 2026-11-19 -->

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [docs/m4t/README.md](docs/m4t/README.md)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cli/m4t/predict/README.md](src/seamless_communication/cli/m4t/predict/README.md)
- [src/seamless_communication/cli/m4t/predict/predict.py](src/seamless_communication/cli/m4t/predict/predict.py)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



This guide introduces the different ways to use the Seamless Communication models for tasks such as speech and text translation. It covers installation, CLI tools, Python API, and GGML integration. For specific details about each model's architecture, see [Model Architecture](#2), and for advanced features like fine-tuning, see [Advanced Features](#4).

## Installation

To install Seamless Communication, run:

```bash
pip install .
```

Note that one of the prerequisites is [fairseq2](https://github.com/facebookresearch/fairseq2) which has pre-built packages available only for Linux x86-64 and Apple-silicon Mac computers. It also depends on `libsndfile`, which might not be installed on your machine.

Sources: [README.md:73-81]()

## Model and Task Overview

Seamless Communication provides multiple models that support different tasks and languages:

### Available Models

- **SeamlessM4T** - Multilingual and multimodal translation model
  - v2-Large: 2.3B parameters
  - v1-Large: 2.3B parameters
  - v1-Medium: 1.2B parameters

- **SeamlessExpressive** - Preserves prosody and voice style across languages

- **SeamlessStreaming** - Real-time translation with streaming capability

- **Seamless** - Unified model for expressive streaming translations

### Supported Tasks

| Task | Description | Input | Output |
|------|-------------|-------|--------|
| S2ST | Speech-to-Speech Translation | Audio | Audio |
| S2TT | Speech-to-Text Translation | Audio | Text |
| T2ST | Text-to-Speech Translation | Text | Audio |
| T2TT | Text-to-Text Translation | Text | Text |
| ASR | Automatic Speech Recognition | Audio | Text (same language) |

### Language Support

The models support a wide range of languages, with SeamlessM4T supporting:
- 101 languages for speech input
- 96 languages for text input/output
- 35 languages for speech output

Refer to [SeamlessM4T README](#2.1) for a complete list of supported languages.

Sources: [README.md:29-37](), [docs/m4t/README.md:1-15](), [docs/m4t/README.md:236-247]()

## Usage Workflow

The following diagram shows the typical workflow for using Seamless Communication models:

```mermaid
graph TD
    A["Input Selection"] --> B{"Input Type?"}
    B -->|"Audio (.wav)"| C["Speech Input"]
    B -->|"Text String"| D["Text Input"]
    
    C --> E{"Task Selection"}
    D --> F{"Task Selection"}
    
    E -->|"S2ST"| G["Speech-to-Speech Translation"]
    E -->|"S2TT"| H["Speech-to-Text Translation"]
    E -->|"ASR"| I["Automatic Speech Recognition"]
    
    F -->|"T2ST"| J["Text-to-Speech Translation"]
    F -->|"T2TT"| K["Text-to-Text Translation"]
    
    G --> L["Audio Output"]
    J --> L
    
    H --> M["Text Output"]
    I --> M
    K --> M
    
    subgraph "Optional Preprocessing"
        N["Denoising (Demucs)"]
        O["Segmentation (Silero VAD)"]
    end
    
    C -.-> N
    N -.-> O
    O -.-> E
```

Sources: [README.md:87-101](), [src/seamless_communication/cli/m4t/predict/predict.py:26-156]()

## Usage Methods

There are three main ways to use the Seamless Communication models:

```mermaid
graph TD
    A["Seamless Communication Models"] --> B["Command Line Interface (CLI)"]
    A --> C["Python API"]
    A --> D["GGML (C++ Runtime)"]
    
    B --> B1["m4t_predict"]
    B --> B2["expressivity_predict"]
    B --> B3["streaming_predict"]
    
    C --> C1["Translator Class"]
    C --> C2["Transcriber Class"]
    
    D --> D1["unity.cpp"]
    
    subgraph "Model Selection"
        E1["SeamlessM4T_v2_large"]
        E2["SeamlessM4T_large"]
        E3["SeamlessM4T_medium"]
        E4["SeamlessExpressive"]
        E5["SeamlessStreaming"]
    end
    
    B1 --> E1
    B1 --> E2
    B1 --> E3
    B2 --> E4
    B3 --> E5
    
    C1 --> E1
    C1 --> E2
    C1 --> E3
    C2 --> E1
    C2 --> E2
    C2 --> E3
```

Sources: [README.md:85-101](), [README.md:104-118](), [docs/m4t/README.md:42-64]()

### 1. Command Line Interface (CLI)

The CLI tools provide a simple way to run inference directly from the command line.

#### SeamlessM4T CLI

For SeamlessM4T models, use the `m4t_predict` command:

```bash
# Speech-to-Speech Translation (S2ST)
m4t_predict <path_to_input_audio> --task s2st --tgt_lang <tgt_lang> --output_path <path_to_save_audio> --model_name seamlessM4T_v2_large

# Speech-to-Text Translation (S2TT)
m4t_predict <path_to_input_audio> --task s2tt --tgt_lang <tgt_lang> --model_name seamlessM4T_v2_large

# Text-to-Text Translation (T2TT)
m4t_predict <input_text> --task t2tt --tgt_lang <tgt_lang> --src_lang <src_lang> --model_name seamlessM4T_v2_large

# Text-to-Speech Translation (T2ST)
m4t_predict <input_text> --task t2st --tgt_lang <tgt_lang> --src_lang <src_lang> --output_path <path_to_save_audio> --model_name seamlessM4T_v2_large

# Automatic Speech Recognition (ASR)
m4t_predict <path_to_input_audio> --task asr --tgt_lang <tgt_lang> --model_name seamlessM4T_v2_large
```

Important parameters:
- `--model_name`: Model to use (`seamlessM4T_v2_large`, `seamlessM4T_large`, or `seamlessM4T_medium`)
- `--vocoder_name`: Vocoder model (`vocoder_v2` for v2, `vocoder_36langs` for v1)
- `--task`: Task to perform (`s2st`, `s2tt`, `t2st`, `t2tt`, `asr`)
- `--tgt_lang`: Target language code
- `--src_lang`: Source language code (required for text input)
- `--output_path`: Path to save audio output (for S2ST and T2ST)

For more details, see [CLI Tools](#3.1).

Sources: [README.md:89-100](), [docs/m4t/README.md:49-64](), [src/seamless_communication/cli/m4t/predict/README.md:1-31]()

#### SeamlessExpressive CLI

For expressive speech translation:

```bash
expressivity_predict <path_to_input_audio> --tgt_lang <tgt_lang> --model_name seamless_expressivity --vocoder_name vocoder_pretssel --output_path <path_to_save_audio>
```

Sources: [README.md:108-112]()

#### SeamlessStreaming CLI

For streaming translation:

```bash
# See the streaming README for detailed instructions
streaming_predict <path_to_input_audio> --task s2st --tgt_lang <tgt_lang> --output_path <path_to_save_audio>
```

Sources: [README.md:116-117]()

### 2. Python API

The Python API provides programmatic access to the models through classes like `Translator` and `Transcriber`.

#### Using the Translator Class

```python
import torch
from seamless_communication.inference import Translator

# Initialize a Translator object with a multitask model and vocoder
model_name = "seamlessM4T_v2_large"
vocoder_name = "vocoder_v2"  # Use "vocoder_36langs" for v1 models
translator = Translator(
    model_name,
    vocoder_name,
    device=torch.device("cuda:0"),
    dtype=torch.float16
)

# Set generation options
from fairseq2.generation import NGramRepeatBlockProcessor
text_generation_opts = SequenceGeneratorOptions(
    beam_size=5,
    soft_max_seq_len=(1, 200)
)
unit_generation_opts = SequenceGeneratorOptions(
    beam_size=5,
    soft_max_seq_len=(25, 50)
)

# S2ST Example
text_output, speech_output = translator.predict(
    input="path/to/audio.wav",
    task_str="S2ST",
    tgt_lang="fra",  # Target language code
    text_generation_opts=text_generation_opts,
    unit_generation_opts=unit_generation_opts
)

# Save the translated audio
import torchaudio
torchaudio.save(
    "output.wav",
    speech_output.audio_wavs[0][0].cpu(),
    sample_rate=speech_output.sample_rate
)

# T2TT Example
text_output, _ = translator.predict(
    input="Hello, how are you?",
    task_str="T2TT",
    tgt_lang="deu",  # Target language code
    src_lang="eng",  # Source language code
    text_generation_opts=text_generation_opts,
    unit_generation_opts=None
)
print(text_output[0])  # Print translated text
```

For more details, see [Python API](#3.2).

Sources: [docs/m4t/README.md:66-126](), [src/seamless_communication/cli/m4t/predict/README.md:32-126](), [Seamless_Tutorial.ipynb:144-154]()

#### Using the Transcriber Class with Preprocessing

```python
import torch
from seamless_communication.inference import Transcriber
from seamless_communication.denoise.demucs import DenoisingConfig

# Initialize Transcriber
transcriber = Transcriber(
    "seamlessM4T_v2_large",
    device=torch.device("cuda:0"),
    dtype=torch.float16
)

# With denoising
denoise_config = DenoisingConfig(float32=True)
text = transcriber.transcribe(
    audio="path/to/audio.wav",
    src_lang="eng",
    denoise=True,
    denoise_config=denoise_config
)

# With segmentation
text = transcriber.transcribe(
    audio="path/to/long_audio.wav",
    src_lang="eng",
    chunk_size_sec=10,  # Segment chunks of 10 seconds
    pause_length_sec=0.5  # 0.5 seconds of silence between segments
)
```

Sources: [src/seamless_communication/inference/README.md:18-94]()

### 3. GGML Integration (C++ Runtime)

For on-device deployment or running without Python, the GGML integration (unity.cpp) provides a C++ implementation:

```bash
./ggml/bin/unity --model seamlessM4T_medium.ggml input.wav
```

For more details, see [GGML Integration](#3.3).

Sources: [README.md:235-244]()

## Audio Preprocessing Utilities

The Seamless Communication framework includes utilities for preprocessing audio inputs:

```mermaid
graph TD
    A["Raw Audio Input"] --> B{"Noisy?"}
    B -->|"Yes"| C["Demucs Denoiser"]
    B -->|"No"| D{"Length?"}
    
    C --> D
    D -->|"Short (< 20s)"| E["Direct Processing"]
    D -->|"Long (> 20s)"| F["Silero VAD Segmenter"]
    
    F --> G["Audio Segments"]
    G --> E
    
    E --> H["Model Inference"]
```

### Denoising with Demucs

Demucs provides audio denoising capabilities:

```python
from seamless_communication.inference import Transcriber
from seamless_communication.denoise.demucs import DenoisingConfig

# Configure denoising
denoise_config = DenoisingConfig(
    float32=True,  # Use float32 precision
    num_workers=4,  # Number of worker threads
    device="cuda:0"  # Device to use
)

# Use with Transcriber
transcriber = Transcriber("seamlessM4T_v2_large")
text = transcriber.transcribe(
    audio="noisy_audio.wav",
    src_lang="eng",
    denoise=True,  # Enable denoising
    denoise_config=denoise_config
)
```

Sources: [src/seamless_communication/inference/README.md:22-40]()

### Segmentation with Silero VAD

For long audio files, Silero VAD provides automatic segmentation:

```python
from seamless_communication.inference import Transcriber

# Use with Transcriber
transcriber = Transcriber("seamlessM4T_v2_large")
text = transcriber.transcribe(
    audio="long_recording.wav",
    src_lang="eng",
    chunk_size_sec=10,  # Segment chunks of 10 seconds
    pause_length_sec=0.5  # 0.5 seconds of silence between segments
)
```

The segmenter will automatically split audio longer than `chunk_size_sec` (default: 20 seconds) based on speech detection, which improves translation quality for long recordings.

Sources: [src/seamless_communication/inference/README.md:62-94]()

## Using Hugging Face Transformers

SeamlessM4T is also available in the 🤗 Transformers library with minimal dependencies:

```python
import torchaudio
from transformers import AutoProcessor, SeamlessM4Tv2Model

# Load model and processor
processor = AutoProcessor.from_pretrained("facebook/seamless-m4t-v2-large")
model = SeamlessM4Tv2Model.from_pretrained("facebook/seamless-m4t-v2-large")

# From text to speech
text_inputs = processor(text="Hello, my dog is cute", src_lang="eng", return_tensors="pt")
audio_array_from_text = model.generate(**text_inputs, tgt_lang="rus")[0].cpu().squeeze()

# From audio to speech
audio, orig_freq = torchaudio.load("input.wav")
audio = torchaudio.functional.resample(audio, orig_freq=orig_freq, new_freq=16_000)
audio_inputs = processor(audios=audio, return_tensors="pt")
audio_array_from_audio = model.generate(**audio_inputs, tgt_lang="rus")[0].cpu().squeeze()

# Listen to or save the results
from IPython.display import Audio
Audio(audio_array_from_text, rate=model.config.sampling_rate)

# Save to file
torchaudio.save(
    "output.wav",
    audio_array_from_audio.unsqueeze(0),
    sample_rate=model.config.sampling_rate,
)
```

For text-only tasks, you can use dedicated models which load only the required components:

```python
from transformers import AutoProcessor, SeamlessM4Tv2ForTextToText

processor = AutoProcessor.from_pretrained("facebook/seamless-m4t-v2-large")
model = SeamlessM4Tv2ForTextToText.from_pretrained("facebook/seamless-m4t-v2-large")

src_lang, tgt_lang = "eng", "bul"
text_inputs = processor(text='Hello, my dog is cute', src_lang=src_lang, return_tensors="pt")
decoder_input_ids = model.generate(**text_inputs, tgt_lang=tgt_lang)[0].tolist()
translated_text = processor.decode(decoder_input_ids, skip_special_tokens=True)
print(f"{tgt_lang}: {translated_text}")
```

For more details, see the [SeamlessM4T Transformers docs](https://huggingface.co/docs/transformers/main/en/model_doc/seamless_m4t_v2).

Sources: [docs/m4t/README.md:162-229]()

## Demo Applications

You can run the provided demo applications locally:

### SeamlessM4T & SeamlessExpressive Gradio Demo

```bash
cd demo
pip install -r requirements.txt
python app.py
```

### SeamlessStreaming Demo

You can duplicate the [SeamlessStreaming HF space](https://huggingface.co/spaces/facebook/seamless-streaming?duplicate=true) or run it locally by cloning the repository.

Sources: [README.md:126-133](), [README.md:120-124]()

---

