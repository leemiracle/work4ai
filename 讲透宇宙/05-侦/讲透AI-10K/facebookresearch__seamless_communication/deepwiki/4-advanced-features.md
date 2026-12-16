<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/seamless_communication · page 4 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



This page provides an overview of the additional capabilities in the Seamless Communication framework that enhance the core translation functionality. These features work alongside the primary models to handle challenging real-world inputs, ensure safety, and enable key processing steps in the speech translation pipeline.

For information about the core models and their architectures, see [Model Architecture](#2).
For usage guides on how to use these models through various interfaces, see [Usage Guides](#3).

## Audio Preprocessing

The Seamless Communication framework includes specialized tools for preprocessing audio inputs, particularly important when dealing with real-world recordings that may be noisy or lengthy.

### Denoising with Demucs

Demucs is integrated into the framework to remove background noise from speech inputs, significantly improving translation quality for audio recorded in challenging environments.

#### How Denoising Works

Demucs works by separating the audio into different sources (voice, noise, etc.) and then isolating the voice component. The implementation in Seamless Communication provides a configurable interface through the `DenoisingConfig` class.

#### Using Denoising

Denoising is integrated into the `Transcriber` class and can be enabled when performing translation or transcription:

```python
from seamless_communication.inference import Transcriber
from seamless_communication.denoise.demucs import DenoisingConfig

transcriber = Transcriber(
    "seamlessM4T_v2_large",
    device=torch.device("cpu"),
    dtype=torch.float32,
)

denoise_config = DenoisingConfig(float32=True)
txt = transcriber.transcribe(
    audio="example.wav", 
    src_lang="eng", 
    denoise=True, 
    denoise_config=denoise_config
)
```

### Segmentation with Silero VAD

For long audio inputs, the framework provides automatic segmentation using Silero VAD (Voice Activity Detection), which divides audio recordings into manageable chunks based on speech presence.

#### How Segmentation Works

Silero VAD detects speech by computing speech probabilities using sliding windows, then creating segments based on these probabilities. The implementation automatically handles resampling and ensures efficient processing.

#### Using Segmentation

Segmentation is automatically applied when the audio length exceeds a specified chunk size:

```python
transcriber = Transcriber(
    "seamlessM4T_v2_large",
    device=torch.device("cpu"),
    dtype=torch.float32,
)

txt = transcriber.transcribe(
    audio="long_recording.wav", 
    src_lang="eng", 
    chunk_size_sec=10, 
    pause_length_sec=0.5
)
```

The parameters `chunk_size_sec` (default: 20 seconds) and `pause_length_sec` (default: 1 second) control the maximum segment length and the required silence duration between segments.

**Audio Preprocessing Pipeline**

```mermaid
graph TD
    Audio["Input Audio"] --> Transcriber["Transcriber.transcribe()"]
    
    subgraph "Internal Processing"
        DenoisingCheck{"denoise=True?"}
        Demucs["Demucs.denoise()"]
        ChunkCheck{"Length > chunk_size_sec?"}
        Segmenter["SileroVADSegmenter"]
        FbankExtraction["WaveformToFbankConverter"]
    end
    
    Transcriber --> DenoisingCheck
    DenoisingCheck -->|"Yes"| Demucs
    DenoisingCheck -->|"No"| ChunkCheck
    Demucs --> ChunkCheck
    ChunkCheck -->|"Yes"| Segmenter
    ChunkCheck -->|"No"| FbankExtraction
    Segmenter --> FbankExtraction
    FbankExtraction --> M4TModel["SeamlessM4T Model"]
    M4TModel --> Output["Translation Result"]
```

Sources: [src/seamless_communication/inference/README.md:18-95]()

## Toxicity Detection

The Seamless Communication framework includes multilingual toxicity detection capabilities to help ensure safe and appropriate use of the translation capabilities.

### ETOX: Multilingual Text Toxicity Detection

ETOX provides toxicity detection for text content across multiple languages. This MIT-licensed tool helps identify and filter potentially harmful content in text inputs or outputs.

### MuTox: Universal Multilingual Audio-based Toxicity Detection

MuTox extends toxicity detection to the audio domain, providing zero-shot detection capabilities for potentially harmful speech content. This tool works directly with audio inputs, enabling content moderation without requiring a separate speech-to-text step first.

**Toxicity Detection System**

```mermaid
graph TD
    Input["User Input"] --> InputType{"Input Type"}
    InputType -->|"Text"| EToxDetector["EToxDetector"]
    InputType -->|"Audio"| MuToxDetector["MuToxDetector"]
    
    EToxDetector --> TextPrediction["EToxDetector.predict()"]
    TextPrediction --> TextResult["EToxResult"]
    TextResult --> TextToxic{"is_toxic?"}
    
    MuToxDetector --> AudioDetection["MuToxDetector.detect()"]
    AudioDetection --> AudioResult["MuToxResult"]
    AudioResult --> AudioToxic{"is_toxic?"}
    
    TextToxic -->|"Yes"| BlockText["Block or Flag Content"]
    TextToxic -->|"No"| ProcessText["Process Translation"]
    
    AudioToxic -->|"Yes"| BlockAudio["Block or Flag Content"]
    AudioToxic -->|"No"| ProcessAudio["Process Translation"]
```

Sources: [README.md:302-308]()

## Audio to Units Conversion

The Seamless models use discrete speech units as an intermediate representation for speech synthesis. The framework provides tools for converting raw audio to these units, which are then used for generating speech outputs.

### Reduced vs. Non-Reduced Units

Different models in the framework use different types of units:
- SeamlessM4T v1 uses **reduced units**
- Other models (including SeamlessM4T v2, SeamlessExpressive, and SeamlessStreaming) use **non-reduced units**

The conversion process handles both types appropriately based on the target model. The CLI tool for audio-to-units conversion can be used as follows:

```bash
m4t_audio_to_units <path_to_input_audio> --output_path <path_to_save_units>
```

**Audio to Units Conversion Process**

```mermaid
graph TD
    AudioInput["Raw Audio Input"] --> AudioDecoder["AudioDecoder"]
    AudioDecoder --> FbankConverter["WaveformToFbankConverter"]
    FbankConverter --> SpeechEncoder["W2v-BERT 2.0 Speech Encoder"]
    SpeechEncoder --> UnitExtractor["UnitExtractor"]
    
    UnitExtractor --> ModelType{"Target Model?"}
    ModelType -->|"SeamlessM4T v1"| ReducedUnits["Reduced Units"]
    ModelType -->|"Other models"| NonReducedUnits["Non-Reduced Units"]
    
    ReducedUnits --> UnitFile["Discrete Units File"]
    NonReducedUnits --> UnitFile
    
    UnitFile --> Usage["Used for:"]
    Usage --> UsageA["1. Speech Synthesis"]
    Usage --> UsageB["2. Model Training"]
    Usage --> UsageC["3. Evaluation"]
```

Sources: [README.md:254-255]()

## W2v-BERT 2.0 Speech Encoder

The W2v-BERT 2.0 speech encoder, also known as Conformer-Shaw, is a foundational component of all Seamless models. This 600M parameter model provides high-quality speech representations that power the translation capabilities.

### Architecture

The encoder uses a Conformer architecture with self-attention windowing through the Sliding Hidden Access Memory (SHAW) approach, which enables efficient processing of long sequences. As described in the Seamless paper, this encoder builds on the original wav2vec 2.0 and w2v-BERT designs with improvements for multilingual speech processing.

### Usage

The W2v-BERT 2.0 speech encoder can be loaded and used independently:

```python
from seamless_communication.models.conformer_shaw import load_conformer_shaw_model

model = load_conformer_shaw_model("conformer_shaw", device=device, dtype=dtype)
model.eval()

# Process audio input
with torch.inference_mode():
  seqs, padding_mask = model.encoder_frontend(seqs, padding_mask)
  seqs, padding_mask = model.encoder(seqs, padding_mask)
```

**W2v-BERT 2.0 Architecture and Processing Flow**

```mermaid
graph TD
    Input["Audio Input"] --> AudioDecoder["AudioDecoder"]
    AudioDecoder --> FbankConverter["WaveformToFbankConverter"]
    FbankConverter --> GetSeqsAndMask["get_seqs_and_padding_mask()"]
    
    subgraph "W2v-BERT 2.0 Model"
        EncoderFrontend["model.encoder_frontend()"]
        EncoderStack["model.encoder()"]
    end
    
    GetSeqsAndMask --> EncoderFrontend
    EncoderFrontend --> EncoderStack
    EncoderStack --> EncodedRepresentations["Encoded Speech Representations"]
    
    EncodedRepresentations --> Applications["Applications:"]
    Applications --> App1["Speech Translation"]
    Applications --> App2["Speech Recognition"]
    Applications --> App3["Audio Encoding"]
```

Sources: [src/seamless_communication/cards/conformer_shaw.yaml:1-11](), [README.md:162-165](), [README.md:178-205]()

## Summary

The advanced features in the Seamless Communication framework provide essential capabilities for:

1. **Audio Preprocessing**: Improving input quality through denoising and segmentation
2. **Toxicity Detection**: Ensuring safe content in multiple languages and modalities
3. **Audio to Units Conversion**: Enabling the discrete representation needed for speech synthesis
4. **Speech Encoding**: Providing high-quality speech representations with W2v-BERT 2.0

These features work together with the core models to deliver accurate, efficient, and safe translation capabilities across languages and modalities.

---

