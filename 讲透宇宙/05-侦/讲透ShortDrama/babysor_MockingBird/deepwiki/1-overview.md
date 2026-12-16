<!-- source: DeepWiki mcp.deepwiki.com · repo babysor/MockingBird · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-CN.md
- README.md
- control/toolbox/ui.py
- gen_voice.py
- models/vocoder/wavernn/audio.py
- requirements.txt

</details>



MockingBird is a real-time voice cloning system that enables the generation of speech in a target speaker's voice from arbitrary text input. The system is primarily designed for Mandarin Chinese, though it has been tested with various Chinese datasets and has broader capabilities.

This page provides a high-level overview of the MockingBird system, explaining its architecture, core components, and primary features. For detailed installation instructions, see the [Installation Guide](#1.2).

## System Architecture

MockingBird follows a modular three-part architecture that separates the voice cloning process into distinct components: encoder, synthesizer, and vocoder.

### Core Components Diagram

```mermaid
graph TD
    ReferenceAudio["Reference Audio"] --> Encoder["Encoder (models.encoder.inference)"]
    Encoder --> SpeakerEmbedding["Speaker Embedding (numpy array)"]
    InputText["Input Text"] --> Synthesizer["Synthesizer (models.synthesizer.inference.Synthesizer)"]
    SpeakerEmbedding --> Synthesizer
    Synthesizer --> MelSpectrogram["Mel Spectrogram (numpy array)"]
    MelSpectrogram --> Vocoder["Vocoder (models.vocoder.hifigan.inference)"]
    Vocoder --> GeneratedSpeech["Generated Speech (numpy array)"]
```

Sources: [gen_voice.py:1-3](), [gen_voice.py:52-71]()

### Encoder

The encoder extracts speaker-specific voice characteristics from reference audio, creating a fixed-dimensional speaker embedding. This component allows the system to capture the unique vocal qualities of the target speaker.

```python
# Load encoder model and extract speaker embedding
encoder.load_model(enc_model_fpath)
encoder_wav = synthesizer.load_preprocess_wav(in_fpath)
embed, partial_embeds, _ = encoder.embed_utterance(encoder_wav, return_partials=True)
```

Sources: [gen_voice.py:69-74]()

### Synthesizer

The synthesizer takes text input and a speaker embedding to generate mel spectrograms that represent the text spoken in the target voice. It combines linguistic content (text) with voice characteristics (speaker embedding).

```python
# Initialize synthesizer and generate spectrograms
synthesizer = Synthesizer(syn_model_fpath)
specs = synthesizer.synthesize_spectrograms(texts, embeds, style_idx=-1, min_stop_token=4, steps=400)
```

Sources: [gen_voice.py:70](), [gen_voice.py:19]()

### Vocoder

The vocoder converts mel spectrograms into audio waveforms, producing the final speech output. MockingBird supports multiple vocoder implementations, including WaveRNN, HiFi-GAN, and Fre-GAN.

```python
# Convert spectrogram to audio waveform
generated_wav, output_sample_rate = vocoder.infer_waveform(spec)
```

Sources: [gen_voice.py:27]()

## Voice Generation Process

The complete voice generation process in MockingBird is orchestrated by the `gen_voice.py` script, which connects all components in a pipeline.

### Voice Generation Pipeline

```mermaid
sequenceDiagram
    participant User
    participant GenVoice as gen_voice.py
    participant Encoder as models.encoder.inference
    participant Synthesizer as models.synthesizer.inference.Synthesizer
    participant Vocoder as models.vocoder.hifigan.inference
    
    User->>GenVoice: Input text file and reference audio
    GenVoice->>Encoder: load_model(enc_model_fpath)
    GenVoice->>Synthesizer: Synthesizer(syn_model_fpath)
    GenVoice->>Vocoder: load_model(voc_model_fpath)
    GenVoice->>Encoder: embed_utterance(encoder_wav)
    Note over Encoder: Extracts speaker embedding
    GenVoice->>GenVoice: Process text input
    GenVoice->>Synthesizer: synthesize_spectrograms(texts, embeds)
    Note over Synthesizer: Generates spectrograms
    GenVoice->>Vocoder: infer_waveform(spec)
    Note over Vocoder: Converts to audio
    GenVoice->>User: Return generated audio file
```

Sources: [gen_voice.py:52-97]()

The generation process follows these steps:
1. Load pre-trained models for each component
2. Extract speaker embedding from reference audio
3. Process input text (including segmentation for long texts)
4. Generate mel spectrograms using the synthesizer
5. Convert spectrograms to audio waveforms using the vocoder
6. Post-process and save the resulting audio

## User Interfaces

MockingBird provides three different interfaces for user interaction, each serving different use cases.

### Interface Options

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface (gen_voice.py)"]
    User --> WebUI["Web Interface (web.py)"]
    User --> Toolbox["Toolbox Interface (demo_toolbox.py)"]
    
    CLI --> Core["Core Voice Cloning Components"]
    WebUI --> Core
    Toolbox --> Core
    
    Core --> Encoder["models.encoder.inference"]
    Core --> Synthesizer["models.synthesizer.inference.Synthesizer"]
    Core --> Vocoder["models.vocoder.hifigan.inference"]
```

Sources: [README.md:147-157](), [README-CN.md:149-161]()

### Command Line Interface

The command line interface in `gen_voice.py` allows for batch processing of text-to-speech conversion:

```
python gen_voice.py <text_file.txt> <reference_audio.wav>
```

This interface is suitable for automated processing or integration with other scripts.

Sources: [gen_voice.py:98-118]()

### Web Interface

The web interface (`web.py`) provides a browser-based UI for voice cloning, accessed at `http://localhost:8080` by default when running:

```
python web.py
```

This interface is useful for remote access or when a graphical interface is preferred without installing additional dependencies.

Sources: [README.md:148-149](), [README-CN.md:152-156]()

### Toolbox Interface

The toolbox interface (`demo_toolbox.py`) offers a desktop application with an interactive UI for experimentation:

```
python demo_toolbox.py -d <datasets_root>
```

The toolbox provides advanced features including:
- Visual representation of speaker embeddings
- Mel spectrogram visualization
- Interactive text input and voice generation
- Voice conversion capabilities
- Recording new reference audio

Sources: [README.md:152-153](), [README-CN.md:157-161](), [control/toolbox/ui.py:43-700]()

## Audio Processing

MockingBird includes comprehensive audio processing utilities for handling different audio formats and representations.

Key audio processing functions include:
- Loading and saving WAV files
- Generating mel spectrograms from raw audio
- Converting between different audio representations
- Normalizing and preprocessing audio signals

```python
# Loading WAV files
def load_wav(path):
    return librosa.load(str(path), sr=hp.sample_rate)[0]

# Generating mel spectrograms
def melspectrogram(y):
    D = stft(y)
    S = amp_to_db(linear_to_mel(np.abs(D)))
    return normalize(S)
```

Sources: [models/vocoder/wavernn/audio.py:19-22](), [models/vocoder/wavernn/audio.py:78-81]()

## Voice Conversion

In addition to text-to-speech synthesis, MockingBird supports voice conversion (VC), allowing conversion of speech from one voice to another without changing the content.

Voice conversion can be accessed through the toolbox interface with the `-vc` flag:

```
python demo_toolbox.py -vc -d <datasets_root>
```

This feature uses two additional components:
1. PPG (Phonetic Posterior Grams) extractor - extracts content from source speech
2. PPG2Mel converter - converts content to target voice's mel spectrograms

Sources: [README-CN.md:163-191]()

## Model Training

MockingBird supports training of all its components, allowing users to create custom models tailored to specific voices or languages.

Training processes include:
1. Data preprocessing - preparing audio datasets for training
2. Encoder training - learning to extract speaker embeddings
3. Synthesizer training - learning to generate spectrograms from text and embeddings
4. Vocoder training - learning to convert spectrograms to waveforms

For detailed instructions on training specific components, see the [Model Training](#4) section.

Sources: [README.md:96-146](), [README-CN.md:96-148]()

## Supported Datasets

MockingBird has been tested with multiple Chinese datasets:

| Dataset | Description | Source |
|---------|-------------|--------|
| aidatatang_200zh | 200-hour Mandarin speech corpus | OpenSLR |
| magicdata | Mandarin speech corpus | OpenSLR |
| aishell3 | Multi-speaker Mandarin speech corpus | OpenSLR |
| data_aishell | Mandarin speech corpus | OpenSLR |

For more information on dataset acquisition and preparation, see the [Dataset Acquisition](#3.1) section.

Sources: [README.md:175-180](), [README-CN.md:208-214]()

## Technical Requirements

MockingBird requires:
- Python 3.7 or higher
- PyTorch
- ffmpeg
- Various Python packages (specified in `requirements.txt`)

The system is compatible with:
- Windows
- Linux
- MacOS (including M1 chips with specific setup)

Sources: [README.md:23-46](), [README-CN.md:22-46](), [requirements.txt:1-35]()

## Getting Started

To get started with MockingBird:
1. Install the required dependencies
2. Prepare pre-trained models (or train your own)
3. Use one of the interfaces to generate speech

For a step-by-step installation guide, see the [Installation Guide](#1.2).
For model preparation instructions, see the [Core Components](#2) section.

Sources: [README.md:23-146](), [README-CN.md:22-148]()

---

