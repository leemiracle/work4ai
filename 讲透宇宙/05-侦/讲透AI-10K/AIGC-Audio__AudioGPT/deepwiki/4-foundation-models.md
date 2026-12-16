<!-- source: DeepWiki mcp.deepwiki.com · repo AIGC-Audio/AudioGPT · page 4 Foundation Models · fetched 2026-11-19 -->

# Foundation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [NeuralSeq/inference/svs/ds_e2e.py](NeuralSeq/inference/svs/ds_e2e.py)
- [NeuralSeq/inference/svs/opencpop/map.py](NeuralSeq/inference/svs/opencpop/map.py)
- [README.md](README.md)
- [assets/7ef0ec0b.wav](assets/7ef0ec0b.wav)
- [audio-chatgpt.py](audio-chatgpt.py)
- [download.sh](download.sh)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document details the foundation models integrated into AudioGPT. These models provide the core AI capabilities that power the various audio processing, generation, and analysis features. For information about how these models connect within the overall system, see [System Architecture](#2).

## Overview of Model Integration

AudioGPT integrates numerous pre-trained AI models, each specialized for specific audio-related tasks. These models are downloaded and managed through a dedicated script and are initialized when their corresponding tool classes are instantiated.

```mermaid
graph TD
    AudioGPT["AudioGPT System"] -->|downloads| ModelCheckpoints["Model Checkpoints"]
    
    subgraph "Foundation Models"
        SpeechModels["Speech Processing Models"]
        AudioGenModels["Audio Generation Models"]
        AudioAnalysisModels["Audio Analysis Models"]
        VisualAudioModels["Visual-Audio Models"]
    end
    
    ModelCheckpoints -->|loaded by| SpeechModels
    ModelCheckpoints -->|loaded by| AudioGenModels
    ModelCheckpoints -->|loaded by| AudioAnalysisModels
    ModelCheckpoints -->|loaded by| VisualAudioModels
    
    SpeechModels -->|includes| TTS["Text-to-Speech"]
    SpeechModels -->|includes| ASR["Speech Recognition"]
    SpeechModels -->|includes| Binaural["Mono-to-Binaural"]
    
    AudioGenModels -->|includes| T2A["Text-to-Audio"]
    AudioGenModels -->|includes| I2A["Image-to-Audio"]
    AudioGenModels -->|includes| T2S["Text-to-Singing"]
    AudioGenModels -->|includes| Inpainting["Audio Inpainting"]
    
    AudioAnalysisModels -->|includes| A2T["Audio-to-Text"]
    AudioAnalysisModels -->|includes| SoundDetect["Sound Detection"]
    AudioAnalysisModels -->|includes| TargetDetect["Target Sound Detection"]
    AudioAnalysisModels -->|includes| SoundExtract["Sound Extraction"]
    
    VisualAudioModels -->|includes| T2I["Text-to-Image"]
    VisualAudioModels -->|includes| ImgCaption["Image Captioning"]
    VisualAudioModels -->|includes| TalkingHead["Talking Head Generation"]
```

Sources: [README.md:21-55](), [audio-chatgpt.py:37-46](), [download.sh:1-43]()

## Speech Processing Models

### Text-to-Speech (TTS) Models

AudioGPT incorporates multiple TTS models for different speech synthesis tasks:

1. **PortaSpeech**: A high-quality TTS model for general speech synthesis
   - Implemented in: `TTS` class
   - Checkpoint path: `checkpoints/ps_adv_baseline`

2. **GenerSpeech**: A style transfer TTS model that synthesizes speech in the style of a reference audio
   - Implemented in: `TTS_OOD` class
   - Checkpoint path: `checkpoints/GenerSpeech`
   - Uses an emotion encoder for style extraction

```mermaid
graph TD
    TTS["TTS Tool"] -->|uses| PortaSpeech["PortaSpeech Model"]
    PortaSpeech -->|loads from| PSCheckpoint["ps_adv_baseline Checkpoint"]
    
    TTS_OOD["TTS_OOD Tool"] -->|uses| GenerSpeech["GenerSpeech Model"]
    GenerSpeech -->|loads from| GSCheckpoint["GenerSpeech Checkpoint"]
    GenerSpeech -->|uses| EmotionEncoder["Emotion Encoder"]
    EmotionEncoder -->|loads from| EECheckpoint["Emotion_encoder.pt"]
```

Sources: [audio-chatgpt.py:275-296](), [audio-chatgpt.py:383-416](), [download.sh:16-24]()

### Speech Recognition (ASR) Models

1. **Whisper**: OpenAI's advanced speech recognition model used for transcribing speech to text
   - Implemented in: `ASR` class
   - Uses the "base" variant of the Whisper model
   - Supports both transcription and translation to English

Sources: [audio-chatgpt.py:560-577](), [README.md:27]()

### Mono-to-Binaural Conversion

1. **NeuralWarp**: Converts mono audio to binaural audio for spatial sound experience
   - Implemented in: `Binaural` class using `BinauralNetwork`
   - Checkpoint path: `mono2binaural/useful_ckpts/m2b/binaural_network.net`

Sources: [audio-chatgpt.py:713-773](), [README.md:31](), [download.sh:34-37]()

## Audio Generation Models

### Text-to-Audio (T2A) Models

1. **Make-An-Audio**: Generates realistic audio from textual descriptions
   - Implemented in: `T2A` class
   - Checkpoint path: `text_to_audio/Make_An_Audio/useful_ckpts/ta40multi_epoch=000085.ckpt`
   - Uses BigVGAN vocoder for high-quality audio synthesis
   - Uses CLAP for selecting the best generated sample

```mermaid
graph TD
    T2A["T2A Tool"] -->|uses| MakeAnAudio["Make-An-Audio Model"]
    MakeAnAudio -->|loads| MAACheckpoint["ta40multi Checkpoint"]
    
    MakeAnAudio -->|generates| MelSpectrogram["Mel Spectrogram"]
    MelSpectrogram -->|converted by| BigVGAN["BigVGAN Vocoder"]
    BigVGAN -->|produces| AudioWaveform["Audio Waveform"]
    
    T2A -->|creates multiple samples| MultipleAudios["Multiple Audio Samples"]
    MultipleAudios -->|evaluated by| CLAP["CLAP Model"]
    CLAP -->|selects| BestAudio["Best Audio Match"]
```

Sources: [audio-chatgpt.py:140-212](), [README.md:42](), [download.sh:10-14]()

### Image-to-Audio (I2A) Models

1. **Make-An-Audio (I2A variant)**: A variant of the text-to-audio model adapted for generating audio from images
   - Implemented in: `I2A` class
   - Checkpoint path: `text_to_audio/Make_An_Audio/useful_ckpts/ta54_epoch=000216.ckpt`
   - Also uses BigVGAN vocoder

Sources: [audio-chatgpt.py:214-273](), [README.md:44](), [download.sh:13]()

### Audio Inpainting Models

1. **Make-An-Audio Inpainting**: Fills in missing or corrupted segments in audio clips
   - Implemented in: `Inpaint` class
   - Checkpoint path: `text_to_audio/Make_An_Audio/useful_ckpts/inpaint7_epoch00047.ckpt`
   - Uses BigVGAN vocoder

Sources: [audio-chatgpt.py:418-558](), [README.md:43](), [download.sh:14]()

## Singing Voice Synthesis Models

1. **DiffSinger**: A diffusion-based singing voice synthesis model
   - Implemented in: `T2S` class 
   - Checkpoint path: `checkpoints/0831_opencpop_ds1000`
   - Uses a specialized end-to-end diffusion process described in `DiffSingerE2EInfer`

2. **VISinger**: An alternative singing voice synthesis model
   - Implemented in: `t2s_VISinger` class
   - Model tag: `AQuarterMile/opencpop_visinger1`
   - Uses ESPNet framework for singing generation

```mermaid
graph TD
    T2S["T2S Tool"] -->|uses| DiffSinger["DiffSinger Model"]
    DiffSinger -->|loads| DSCheckpoint["opencpop_ds1000 Checkpoint"]
    DiffSinger -->|uses| GaussianDiffusion["Gaussian Diffusion Process"]
    
    t2s_VISinger["t2s_VISinger Tool"] -->|uses| VISinger["VISinger Model"]
    VISinger -->|loads from| ESPNetModel["ESPNet Pretrained Model"]
```

Sources: [audio-chatgpt.py:298-339](), [audio-chatgpt.py:341-381](), [README.md:37](), [NeuralSeq/inference/svs/ds_e2e.py:13-47](), [NeuralSeq/inference/svs/opencpop/map.py:1-8](), [download.sh:5-8]()

## Audio Analysis Models

### Audio-to-Text (A2T) Models

1. **AudioCapModel**: Generates textual descriptions of audio content
   - Implemented in: `A2T` class
   - Checkpoint path: `audio_to_text/audiocaps_cntrstv_cnn14rnn_trm`

Sources: [audio-chatgpt.py:578-587](), [download.sh:27-30]()

### Sound Detection Models

1. **PVT (Pyramid Vision Transformer)**: Detects and classifies sounds in audio
   - Implemented in: `SoundDetection` class
   - Checkpoint path: `audio_detection/audio_infer/useful_ckpts/audio_detection.pth`
   - Outputs a classification matrix showing sound types over time

Sources: [audio-chatgpt.py:612-673](), [README.md:45](), [download.sh:32-33]()

### Target Sound Detection Models

1. **TSDNet**: Detects specific target sounds in audio based on textual descriptions
   - Implemented in: `TargetSoundDetection` class
   - Uses CLIP for cross-modal understanding between text and audio
   - Checkpoint path: `audio_detection/target_sound_detection/useful_ckpts/tsd/run_model_7_loss=-0.0724.pt`

Sources: [audio-chatgpt.py:775-802](), [README.md:46](), [download.sh:38-41]()

### Sound Extraction Models

1. **LASSNet**: Extracts specific sounds from audio based on textual descriptions
   - Implemented in: `SoundExtraction` class
   - Checkpoint path: `sound_extraction/useful_ckpts/LASSNet.pt`
   - Uses text query to guide the extraction process

Sources: [audio-chatgpt.py:675-711](), [README.md:47](), [download.sh:42-43]()

## Visual-Audio Conversion Models

### Text-to-Image (T2I) Models

1. **Stable Diffusion**: Generates images from textual descriptions
   - Implemented in: `T2I` class
   - Model path: `runwayml/stable-diffusion-v1-5`
   - Uses MagicPrompt for text refinement

Sources: [audio-chatgpt.py:104-124]()

### Image Captioning Models

1. **BLIP**: Generates textual descriptions of images
   - Implemented in: `ImageCaptioning` class
   - Model path: `Salesforce/blip-image-captioning-base`

Sources: [audio-chatgpt.py:126-138]()

### Talking Head Generation Models

1. **GeneFace**: Generates talking head videos synchronized to audio
   - Implemented in: `GeneFace` class
   - Custom implementation in `audio_to_face/GeneFace_binding.py`

Sources: [audio-chatgpt.py:589-610](), [README.md:54]()

## Common Model Components

### Vocoder Architecture

AudioGPT uses BigVGAN, a high-quality neural vocoder, to convert spectrograms to audio waveforms across multiple tools:

```mermaid
graph TD
    subgraph "BigVGAN Vocoder Architecture"
        InputMel["Mel Spectrogram"] -->|input to| UpsampleLayers["Upsample Layers"]
        UpsampleLayers -->|processed by| AMPBlocks["Anti-aliased Multi-Period Blocks"]
        AMPBlocks -->|activated with| SnakeActivation["Snake Activation Function"]
        SnakeActivation -->|produces| AudioWaveform["Audio Waveform"]
    end
    
    T2A["T2A Tool"] -->|uses| BigVGAN
    I2A["I2A Tool"] -->|uses| BigVGAN
    Inpaint["Inpaint Tool"] -->|uses| BigVGAN
```

Sources: [audio-chatgpt.py:145](), [audio-chatgpt.py:219](), [audio-chatgpt.py:423](), [audio-chatgpt.py:26]()

### Cross-Modal Understanding with CLIP

CLIP (Contrastive Language-Image Pre-training) is used for cross-modal understanding in several components:

```mermaid
graph TD
    CLIP["CLIP Model"] -->|provides| TextEmbeddings["Text Embeddings"]
    CLIP -->|provides| AudioEmbeddings["Audio Embeddings"]
    TextEmbeddings -->|compared with| AudioEmbeddings
    Comparison["Similarity Calculation"] -->|enables| CrossModalTasks["Cross-Modal Tasks"]
    
    CrossModalTasks -->|powers| TargetSoundDetection["Target Sound Detection"]
    CrossModalTasks -->|powers| AudioQualityEvaluation["Audio Quality Evaluation in T2A"]
```

Sources: [audio-chatgpt.py:186-196](), [audio-chatgpt.py:788]()

## Model Acquisition and Management

Foundation models are acquired through the `download.sh` script, which:

1. Creates necessary directories (`checkpoints`, `audio`, `image`, etc.)
2. Downloads model checkpoints from various sources (primarily Hugging Face)
3. Places them in the appropriate directories for use by the tools

The typical model initialization pattern in AudioGPT involves:

1. Loading model architecture definition
2. Loading weights from a checkpoint
3. Moving the model to the specified device (CPU or GPU)
4. Providing an inference interface through the tool's `inference` method

```mermaid
sequenceDiagram
    participant User
    participant AudioGPT
    participant Tool
    participant FoundationModel
    participant ModelCheckpoint
    
    User->>AudioGPT: Request
    AudioGPT->>Tool: Select appropriate tool
    Tool->>FoundationModel: Initialize model
    FoundationModel->>ModelCheckpoint: Load weights
    Tool->>FoundationModel: Process input
    FoundationModel->>Tool: Return output
    Tool->>AudioGPT: Return result
    AudioGPT->>User: Respond with result
```

Sources: [download.sh:1-43](), [audio-chatgpt.py:140-146]()

## Integration into the AudioGPT System

The foundation models are integrated into AudioGPT through a layered architecture:

```mermaid
graph TD
    User["User"] -->|interacts with| GradioUI["Gradio UI"]
    GradioUI -->|passes requests to| LangchainAgent["Langchain Agent"]
    LangchainAgent -->|selects| Tool["Appropriate Tool"]
    
    Tool -->|uses| FoundationModel["Foundation Model"]
    FoundationModel -->|processes| Input["Input Data"]
    FoundationModel -->|produces| Output["Output Data"]
    Output -->|returned to| Tool
    Tool -->|returns results to| LangchainAgent
    LangchainAgent -->|formulates response for| User
    
    subgraph "Foundation Model Management"
        download.sh["download.sh"] -->|downloads| ModelCheckpoints["Model Checkpoints"]
        ModelCheckpoints -->|loaded by| FoundationModel
    end
```

Sources: [audio-chatgpt.py:37-73](), [README.md:21-55]()

## Model Capabilities Matrix

The foundation models in AudioGPT support a wide range of transformations between different modalities:

| Model | Input Type | Output Type | Implemented In |
|-------|------------|-------------|----------------|
| PortaSpeech | Text | Speech | `TTS` class |
| GenerSpeech | Text + Reference Audio | Styled Speech | `TTS_OOD` class |
| Whisper | Speech | Text | `ASR` class |
| Make-An-Audio | Text | Audio | `T2A` class |
| Make-An-Audio | Image | Audio | `I2A` class |
| Make-An-Audio | Audio + Mask | Inpainted Audio | `Inpaint` class |
| DiffSinger | Text + Notes + Duration | Singing Voice | `T2S` class |
| VISinger | Text + Notes + Duration | Singing Voice | `t2s_VISinger` class |
| AudioCapModel | Audio | Text Description | `A2T` class |
| PVT | Audio | Sound Classification | `SoundDetection` class |
| TSDNet | Audio + Text | Target Sound Detection | `TargetSoundDetection` class |
| LASSNet | Audio + Text | Extracted Sound | `SoundExtraction` class |
| NeuralWarp | Mono Audio | Binaural Audio | `Binaural` class |
| Stable Diffusion | Text | Image | `T2I` class |
| BLIP | Image | Text Description | `ImageCaptioning` class |
| GeneFace | Audio | Talking Head Video | `GeneFace` class |

Sources: [README.md:21-55](), [audio-chatgpt.py:104-802]()

---

