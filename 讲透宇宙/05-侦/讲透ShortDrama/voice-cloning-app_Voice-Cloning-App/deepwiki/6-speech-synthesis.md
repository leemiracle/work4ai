<!-- source: DeepWiki mcp.deepwiki.com · repo voice-cloning-app/Voice-Cloning-App · page 6 Speech Synthesis · fetched 2026-11-12 -->

# Speech Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- application/static/synthesis-setup.html
- application/static/synthesis-setup.js
- application/static/train-hifigan.html
- application/views.py
- synthesis/synthesize.py
- tests/test_synthesis.py
- training/clean_text.py
- training/train.py
- training/voice_dataset.py

</details>



This document describes the Speech Synthesis system in the Voice Cloning App, which converts text into spoken audio using trained Tacotron2 models and HiFi-GAN vocoders. This system is the final step in the voice cloning pipeline, used after dataset creation ([Dataset Creation](#4)) and model training ([Model Training](#5)).

## System Overview

The Speech Synthesis system converts text input into natural-sounding speech that mimics the voice characteristics of the trained model. The process involves multiple stages of text processing, mel spectrogram generation, and audio waveform synthesis.

```mermaid
flowchart LR
    A["Text Input"] --> B["Text Cleaning"]
    B --> C["Text to Sequence"]
    C --> D["Tacotron2 Model"]
    D --> E["Mel Spectrogram"]
    E --> F["HiFi-GAN Vocoder"]
    F --> G["Audio Waveform"]
    
    E --> H["Generate Graph"]
    H --> I["Alignment Visualization"]
```

Sources: [synthesis/synthesize.py:113-204](), [application/views.py:327-374]()

## Core Components

The speech synthesis process consists of these key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Text Cleaner | Normalizes and prepares text for synthesis | `clean_text` in `training/clean_text.py` |
| Text-to-Sequence Converter | Converts text to numerical sequences | `text_to_sequence` in `synthesis/synthesize.py` |
| Tacotron2 Model | Generates mel spectrograms from text sequences | `Tacotron2` class loaded via `load_model` |
| HiFi-GAN Vocoder | Converts mel spectrograms to audio | `Hifigan` class from `synthesis/vocoders` |
| Alignment Visualizer | Creates graphs showing text-to-audio alignment | `generate_graph` in `synthesis/synthesize.py` |

Sources: [synthesis/synthesize.py:24-47](), [synthesis/synthesize.py:49-66](), [training/clean_text.py:39-90]()

## Text Processing

Before synthesis, text undergoes preprocessing to normalize representation and ensure consistent pronunciation:

```mermaid
flowchart TD
    A["Raw Text"] --> B["Convert to Lowercase"]
    B --> C["Convert Currency Symbols"]
    C --> D["Convert Ordinals to Words"]
    D --> E["Convert Numbers to Words"]
    E --> F["Replace Abbreviations"]
    F --> G["Remove Invalid Characters"]
    G --> H["Text to Symbol Sequence"]
```

The text cleaning function handles:
- Converting currency (e.g., "$100" → "100 dollars")
- Converting ordinals (e.g., "1st" → "first")
- Converting numbers (e.g., "100" → "one hundred")
- Expanding abbreviations (e.g., "Dr." → "doctor")
- Filtering characters not in the symbol set

After cleaning, the text is converted to a sequence of symbol IDs using the `text_to_sequence` function, which maps each valid character to its corresponding ID in the symbol set.

Sources: [training/clean_text.py:39-90](), [synthesis/synthesize.py:69-85]()

## Synthesis Process

### Single Sentence Synthesis

For a single sentence, the synthesis process follows these steps:

1. Clean the input text using `clean_text`
2. Convert text to a sequence of symbol IDs using `text_to_sequence`
3. Run the Tacotron2 model's inference method with the sequence
4. The model outputs a mel spectrogram and alignment data
5. The vocoder converts the mel spectrogram to an audio waveform
6. The alignment data is used to generate a visualization graph

### Multi-Sentence Synthesis

The system supports two approaches for handling longer texts:

1. **Paragraph Mode**: Text is automatically split into sentences using NLTK's sentence tokenizer when `split_text=True`
2. **Line-by-Line Mode**: User provides a list of text lines to synthesize separately

In both cases, the system:
1. Processes each sentence separately through the Tacotron2 model
2. Adds silence padding between segments
3. Concatenates the audio segments into a final output
4. Combines alignment graphs for visualization

Sources: [synthesis/synthesize.py:113-204](), [application/views.py:336-374]()

## Integration with Web Interface

The synthesis system is accessed through two main web routes:

```mermaid
flowchart TD
    A["User"] --> B["/synthesis-setup"]
    B --> C["Select Model/Checkpoint"]
    B --> D["Select Language"]
    B --> E["Select Vocoder"]
    C & D & E --> F["/synthesis"]
    F --> G["Input Text"]
    F --> H["Method Selection"]
    F --> I["Max Decoder Steps"]
    F --> J["Silence Duration"]
    G & H & I & J --> K["synthesize() Function"]
    K --> L["Audio Output"]
    K --> M["Alignment Visualization"]
```

The routes handle:

1. **/synthesis-setup**: Model configuration
   - Model selection (from trained models)
   - Checkpoint selection
   - Language selection (for text processing)
   - Vocoder selection

2. **/synthesis**: Synthesis operation
   - Text input (single or multiple lines)
   - Synthesis method (sentence by sentence or paragraph)
   - Configuration of synthesis parameters
   - Display of generated audio and alignment graph

Sources: [application/views.py:292-314](), [application/views.py:327-374](), [application/static/synthesis-setup.html:1-40]()

## Model Loading and Inference

The `load_model` function handles loading trained Tacotron2 models:

```mermaid
flowchart LR
    A["Model Path"] --> B["load_model()"]
    B --> C["Check CUDA Availability"]
    C -->|"Available"| D["Load Model on GPU"]
    C -->|"Not Available"| E["Load Model on CPU"]
    D & E --> F["Return Tacotron2 Model"]
```

The Tacotron2 model's inference method produces:
1. Mel spectrogram outputs
2. Attention alignment matrix

Sources: [synthesis/synthesize.py:24-47](), [training/train.py:260-264]()

## Alignment Visualization

The alignment visualization shows how the model maps text to audio features:

```mermaid
flowchart TD
    A["Alignment Matrix"] --> B["generate_graph()"]
    B --> C["Plot Heatmap"]
    C --> D["Save as PNG"]
```

A good alignment displays a clear diagonal pattern, indicating the model correctly attends to each text element in sequence. Alignment graphs are useful for:

1. Diagnosing synthesis issues
2. Evaluating model quality
3. Detecting problems with specific words or phonemes

Sources: [synthesis/synthesize.py:49-66](), [training/train.py:260-264]()

## Vocoder Integration

The system primarily uses HiFi-GAN vocoders to convert mel spectrograms to audio waveforms:

```mermaid
flowchart LR
    A["Mel Spectrogram"] --> B["HiFi-GAN Vocoder"]
    B --> C["Audio Waveform"]
    C --> D["WAV File"]
```

The system supports:
1. Pre-trained HiFi-GAN vocoders
2. Custom-trained vocoders for specific voices (via the [HiFi-GAN Training](#7.1) system)

Sources: [application/views.py:295-313](), [application/views.py:356-365]()

## Advanced Configuration

Several parameters can be adjusted to control the synthesis process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_decoder_steps` | Controls maximum sequence length for inference | 1000 |
| `silence_padding` | Duration of silence between sentences (seconds) | 0.15 |
| `split_text` | Whether to automatically split text into sentences | False |
| `sample_rate` | Audio sample rate (Hz) | 22050 |

These parameters can be configured through the web interface to optimize synthesis for different text types and voice models.

Sources: [synthesis/synthesize.py:113-204](), [application/views.py:352-364]()

## Integration with Training

The synthesis system is tightly integrated with the training process:

1. During training, the system generates samples at checkpoints to visualize model progress
2. The alignment visualization helps determine when to stop training
3. The same `load_model` function is used for both inference and evaluation

Sources: [training/train.py:247-268]()

## Example Usage

The synthesis process can be invoked programmatically:

1. Load a trained model and vocoder
2. Clean and process the input text
3. Generate the mel spectrogram
4. Convert to audio
5. Save the output files

The system also supports batch processing of multiple text inputs, which is useful for generating large amounts of synthetic speech.

Sources: [synthesis/synthesize.py:205-233](), [tests/test_synthesis.py:33-97]()

---

