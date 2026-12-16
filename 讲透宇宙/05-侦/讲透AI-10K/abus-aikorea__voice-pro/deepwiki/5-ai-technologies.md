<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 5 AI Technologies · fetched 2026-11-19 -->

# AI Technologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [requirements-voice-cpu.txt](requirements-voice-cpu.txt)
- [requirements-voice-gpu.txt](requirements-voice-gpu.txt)
- [src/aicover/mdx.py](src/aicover/mdx.py)

</details>



This page provides a comprehensive overview of all artificial intelligence models, engines, and technologies integrated into Voice-Pro. The system combines multiple state-of-the-art AI technologies across five primary domains: speech recognition, text-to-speech synthesis, audio separation, translation, and media processing.

Voice-Pro's AI stack is built on PyTorch 2.5.1 with CUDA 12.4 support, providing GPU-accelerated processing for all core AI operations. The system integrates both open-source models and commercial cloud services, offering users flexibility between local processing and premium cloud-based solutions.

For detailed implementation guides on specific technologies, refer to the following pages:
- [Speech Recognition Models](5.1) - Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX
- [Text-to-Speech Engines](5.2) - Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro, Azure TTS
- [Audio Separation Technologies](5.3) - Demucs voice separation and noise removal
- [Translation Services](5.4) - Deep-Translator, Azure Translator, and spaCy NLP
- [Media Download and Processing](5.5) - yt-dlp and FFmpeg integration

## AI Technology Overview

Voice-Pro's AI capabilities are organized into five technology domains, each implemented through multiple specialized engines and models:

| Domain | Technologies | Primary Use Cases |
|--------|--------------|-------------------|
| **Speech Recognition** | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX | Transcription, subtitle generation, word-level timing |
| **Text-to-Speech** | Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro | Voice synthesis, zero-shot cloning, multilingual dubbing |
| **Audio Separation** | Demucs | Voice isolation, background noise removal, stem extraction |
| **Translation** | Deep-Translator, Azure Translator, spaCy | Multilingual translation, sentence segmentation, NLP processing |
| **Media Processing** | yt-dlp, FFmpeg | YouTube downloads, format conversion, audio extraction |

Sources: [README.md:85-91](), [requirements-voice-gpu.txt:1-83]()

### Dependency Architecture

**AI Technology Stack and Dependencies**

```mermaid
graph TB
    subgraph "AI_Models"
        openai_whisper["openai-whisper==20240930"]
        faster_whisper["faster-whisper==1.1.0"]
        whisper_timestamped["whisper-timestamped==1.15.8"]
        whisperx["whisperx==3.3.1"]
        
        edge_tts["edge-tts"]
        f5_tts["f5-tts==1.0.8"]
        cosyvoice["CosyVoice"]
        kokoro["kokoro"]
        
        demucs["demucs==4.0.1"]
        deep_translator["deep-translator"]
        spacy["spacy[cuda12x]==3.7.5"]
    end
    
    subgraph "ML_Framework"
        torch["torch==2.5.1+cu124"]
        torchvision["torchvision==0.20.1+cu124"]
        torchaudio["torchaudio==2.5.1+cu124"]
        onnxruntime_gpu["onnxruntime-gpu==1.20.1"]
        conformer["conformer==0.3.2"]
        diffusers["diffusers==0.29.0"]
    end
    
    subgraph "Media_Processing"
        yt_dlp["yt-dlp==2025.09.26"]
        ffmpeg_python["ffmpeg-python==0.2.0"]
        librosa["librosa==0.10.1"]
        pyworld["pyworld==0.3.4"]
        pydub["pydub==0.25.1"]
    end
    
    subgraph "Infrastructure"
        gradio["gradio==5.14.0"]
        huggingface_hub["huggingface-hub==0.27.1"]
        nvidia_cudnn["nvidia-cudnn-cu12==8.9.7.29"]
    end
    
    openai_whisper --> torch
    faster_whisper --> onnxruntime_gpu
    whisper_timestamped --> torch
    whisperx --> torch
    
    f5_tts --> torch
    cosyvoice --> torch
    cosyvoice --> conformer
    cosyvoice --> diffusers
    kokoro --> torch
    
    demucs --> torch
    spacy --> torch
    
    torch --> nvidia_cudnn
    onnxruntime_gpu --> nvidia_cudnn
    
    f5_tts --> huggingface_hub
    cosyvoice --> huggingface_hub
```

Sources: [requirements-voice-gpu.txt:5-8](), [requirements-voice-gpu.txt:35-36](), [requirements-voice-gpu.txt:55](), [requirements-voice-gpu.txt:12](), [requirements-voice-gpu.txt:57-60](), [requirements-voice-gpu.txt:62-63](), [requirements-voice-gpu.txt:74](), [requirements-voice-gpu.txt:79](), [requirements-voice-gpu.txt:82-83]()

## Integration Architecture

Voice-Pro integrates AI technologies through a modular architecture where web interface tabs orchestrate specialized processing engines. The system manages model loading, caching, and configuration through a unified pipeline.

**Code-Level AI Integration Architecture**

```mermaid
graph TB
    subgraph "Gradio_WebUI"
        tab_dubbing["Dubbing Studio Tab<br/>All-in-one processing"]
        tab_whisper["Whisper Caption Tab<br/>Subtitle generation"]
        tab_translate["Translation Tab<br/>Real-time translation"]
        tab_speech["Speech Generation Tab<br/>Voice synthesis"]
    end
    
    subgraph "ASR_Engines"
        whisper_load["whisper.load_model()"]
        faster_whisper_init["faster_whisper.WhisperModel()"]
        whisperx_load["whisperx.load_model()"]
        timestamped_transcribe["whisper_timestamped.transcribe()"]
    end
    
    subgraph "TTS_Engines"
        edge_communicate["edge_tts.Communicate()"]
        f5_tts_class["F5TTS.from_pretrained()"]
        cosyvoice_class["CosyVoice()"]
        kokoro_class["kokoro.load()"]
        azure_synthesizer["SpeechSynthesizer()"]
    end
    
    subgraph "Audio_Processors"
        demucs_separate["demucs.separate()"]
        ytdlp_extract["YoutubeDL.extract_info()"]
        ffmpeg_convert["ffmpeg.input().output()"]
    end
    
    subgraph "NLP_Translators"
        google_translator["GoogleTranslator()"]
        azure_client["TextTranslationClient()"]
        spacy_nlp["spacy.load()"]
    end
    
    subgraph "Storage_Config"
        model_dir["models/<br/>Local model storage"]
        hf_cache_dir["huggingface_hub.constants.HUGGINGFACE_HUB_CACHE"]
        config_json["config/config_user.json5"]
    end
    
    tab_dubbing --> whisper_load
    tab_dubbing --> edge_communicate
    tab_dubbing --> demucs_separate
    tab_dubbing --> ytdlp_extract
    
    tab_whisper --> faster_whisper_init
    tab_whisper --> whisperx_load
    
    tab_translate --> timestamped_transcribe
    tab_translate --> google_translator
    tab_translate --> azure_client
    
    tab_speech --> f5_tts_class
    tab_speech --> cosyvoice_class
    tab_speech --> kokoro_class
    
    whisper_load -.->|"Load from"| model_dir
    f5_tts_class -.->|"Cache in"| hf_cache_dir
    cosyvoice_class -.->|"Load from"| model_dir
    
    config_json -.->|"Configure"| whisper_load
    config_json -.->|"Configure"| edge_communicate
    config_json -.->|"Configure"| google_translator
```

The diagram shows how Gradio web interface tabs interact with AI engine classes and functions. Each tab invokes specific model loading functions and processing methods, with models stored in local directories or HuggingFace cache.

Sources: [requirements-voice-gpu.txt:5-8](), [requirements-voice-gpu.txt:35-36](), [requirements-voice-gpu.txt:55](), [requirements-voice-gpu.txt:74]()

## Speech Recognition Technologies

Voice-Pro implements four Whisper-based speech recognition engines, each optimized for different use cases:

| Technology | Version | Optimization | Use Case |
|------------|---------|--------------|----------|
| `openai-whisper` | 20240930 | Accuracy | General-purpose transcription, highest quality |
| `faster-whisper` | 1.1.0 | Speed | Real-time processing, 4x faster inference |
| `whisper-timestamped` | 1.15.8 | Timing | Word-level timestamps, precise alignment |
| `whisperX` | 3.3.1 | Speaker separation | Multi-speaker audio, diarization |

### Model Sizes and Compute Types

All Whisper variants support multiple model sizes with different VRAM requirements:

| Model Size | Parameters | VRAM (float32) | VRAM (int8) | Typical Use Case |
|------------|------------|----------------|-------------|------------------|
| `tiny` | 39M | ~1GB | ~500MB | Fast preview, limited accuracy |
| `base` | 74M | ~1GB | ~600MB | Quick processing, decent quality |
| `small` | 244M | ~2GB | ~1GB | Balanced performance |
| `medium` | 769M | ~5GB | ~2.5GB | High accuracy, moderate speed |
| `large` | 1550M | ~10GB | ~5GB | Maximum accuracy, slower |

Compute types affect both performance and quality:
- `float32` - Highest quality, maximum VRAM usage
- `float16` - Good quality, reduced VRAM (GPU only)
- `int8` - Quantized model, fastest inference, ~50% VRAM reduction

Detailed implementation information is available on the [Speech Recognition Models](5.1) page.

Sources: [requirements-voice-gpu.txt:5-8](), [README.md:87](), [README.md:454-456]()

## Text-to-Speech Technologies

Voice-Pro integrates six TTS engines ranging from lightweight cloud services to advanced zero-shot voice cloning models:

### TTS Engine Comparison

| Engine | Type | Model Size | Voices | Key Features |
|--------|------|------------|--------|--------------|
| `edge-tts` | Cloud API | N/A | 400+ | 100+ languages, free, no GPU required |
| `f5-tts` | Local model | ~1GB | Zero-shot | Voice cloning, fine-tuned multilingual models |
| `E2-TTS` | Local model | ~1GB | Zero-shot | Alternative cloning implementation |
| `CosyVoice` | Local model | 9GB | Zero-shot | CozyVoice2-0.5B, advanced cloning |
| `kokoro` | Local model | ~500MB | Preset | HuggingFace TTS Arena #2 ranking |
| `Azure TTS` | Cloud API | N/A | Premium | Microsoft Azure, subscription only |

### Zero-Shot Voice Cloning

F5-TTS, E2-TTS, and CosyVoice support zero-shot voice cloning, enabling voice synthesis from short reference audio samples (typically 10-30 seconds). The cloning process requires:

1. **Reference audio** - Clean voice sample in WAV or FLAC format
2. **Target text** - Text to synthesize in the cloned voice
3. **Language model** - Appropriate fine-tuned model for target language

### F5-TTS Fine-Tuned Models (v3.1)

Version 3.1 added support for language-specific F5-TTS models:

| Language | Model Repository | Specialization |
|----------|------------------|----------------|
| English/Chinese | `SWivid/F5-TTS_v1` | Base multilingual |
| Finnish | `AsmoKoskinen/F5-TTS_Finnish_Model` | Finnish optimization |
| French | `RASPIAUDIO/F5-French-MixedSpeakers-reduced` | French speakers |
| Hindi | `SPRINGLab/F5-Hindi-24KHz` | Hindi language |
| Italian | `alien79/F5-TTS-italian` | Italian language |
| Japanese | `Jmica/F5TTS/JA_21999120` | Japanese language |
| Russian | `hotstone228/F5-TTS-Russian` | Russian language |
| Spanish | `jpgallegoar/F5-Spanish` | Spanish language |

Detailed TTS implementation information is available on the [Text-to-Speech Engines](5.2) page.

Sources: [requirements-voice-gpu.txt:35-36](), [requirements-voice-gpu.txt:55](), [requirements-voice-gpu.txt:74-78](), [README.md:88-89](), [README.md:108-118](), [README.md:232-236]()

## CosyVoice Advanced Integration

CosyVoice provides state-of-the-art voice cloning using a 9GB model (CozyVoice2-0.5B) that downloads automatically on first use. The download can take over an hour depending on network speed.

### CosyVoice Dependencies

CosyVoice requires specialized dependencies for diffusion-based synthesis:

| Package | Version | Purpose |
|---------|---------|---------|
| `conformer` | 0.3.2 | Attention mechanism for speech modeling |
| `diffusers` | 0.29.0 | Diffusion model components |
| `lightning` | 2.2.4 | PyTorch Lightning training framework |
| `modelscope` | 1.15.0 | Model repository management |
| `WeTextProcessing` | 1.0.3 | Chinese text normalization |
| `HyperPyYAML` | 1.2.2 | Configuration management |

CosyVoice optimizes for Chinese and English languages, providing high-quality voice cloning with natural prosody and emotion transfer.

Sources: [requirements-voice-gpu.txt:62-72](), [README.md:136-137]()

## Audio Separation and Processing

### Demucs Voice Separation

Voice-Pro uses `demucs==4.0.1` for audio source separation, extracting clean vocals from mixed audio containing music, background noise, or other sounds. Demucs separates audio into four stems:

1. **Vocals** - Isolated voice track
2. **Drums** - Percussion elements
3. **Bass** - Bass frequencies
4. **Other** - Remaining audio content

### Noise Reduction Levels

The system provides three denoise levels with different VRAM requirements:

| Denoise Level | VRAM Required | Processing | Quality |
|---------------|---------------|------------|---------|
| `0` | Minimal (~2GB) | No separation | Original audio, fastest |
| `1` | Moderate (~4GB) | Basic separation | Clean vocals, good balance |
| `2` | High (~8GB+) | Advanced separation | Maximum clarity, slowest |

Higher denoise levels provide cleaner voice isolation but require more GPU memory. Level 2 requires at least 8GB VRAM for stable operation.

### Audio Processing Tools

Voice-Pro integrates multiple audio processing libraries:

| Library | Version | Purpose |
|---------|---------|---------|
| `librosa` | 0.10.1 | Audio analysis, feature extraction |
| `pyworld` | 0.3.4 | Pitch and formant manipulation |
| `pydub` | 0.25.1 | Audio format conversion |
| `soundfile` | Latest | Audio I/O operations |

Detailed audio separation information is available on the [Audio Separation Technologies](5.3) page.

Sources: [requirements-voice-gpu.txt:12](), [requirements-voice-gpu.txt:46](), [requirements-voice-gpu.txt:53-54](), [README.md:223](), [README.md:450](), [README.md:456]()

## Translation and NLP Services

Voice-Pro supports translation through both open-source and commercial services, with spaCy providing natural language processing for sentence segmentation.

### Translation Services

| Service | Package | Version Tiers | Languages |
|---------|---------|---------------|-----------|
| **Deep-Translator** | `deep-translator` | Trial, Contributor | 100+ languages via Google Translate |
| **Azure Translator** | `azure-ai-translation-text` | Subscription only | 100+ languages, premium quality |

### spaCy NLP Integration

The system uses `spacy[cuda12x]==3.7.5` with CUDA acceleration for natural language processing:

**Key Capabilities:**
- **Sentence segmentation** - Splits transcriptions into natural sentence boundaries
- **Text normalization** - Prepares text for translation and TTS
- **Language detection** - Identifies source language automatically
- **GPU acceleration** - CUDA 12.x support for fast processing

### NLP Processing Flow

1. **Input** - Raw transcription text from Whisper engines
2. **spaCy processing** - `spacy.load(language_model)` loads appropriate model
3. **Sentence segmentation** - Text split into natural sentences
4. **Translation** - Sentences translated via Deep-Translator or Azure
5. **Output** - Translated sentences ready for TTS synthesis

spaCy enables natural, sentence-by-sentence translation instead of word-by-word or paragraph-level translation, producing more natural dubbing results.

Detailed translation implementation is available on the [Translation Services](5.4) page.

Sources: [requirements-voice-gpu.txt:37-38](), [requirements-voice-gpu.txt:49-50](), [requirements-voice-gpu.txt:79](), [README.md:91](), [README.md:139]()

## Media Download and Processing

### YouTube Download Integration

Voice-Pro uses `yt-dlp==2025.09.26` for YouTube video processing:

**Key Features:**
- Downloads videos from YouTube and 1000+ other sites
- Extracts audio in multiple quality levels
- Retrieves video metadata (title, duration, description)
- Handles age-restricted content via `browser_cookie3`
- Supports playlist processing

**Common yt-dlp Operations:**
- `YoutubeDL().extract_info()` - Download and extract video
- Audio format selection - Automatic best quality audio extraction
- Cookie authentication - Browser cookie integration for restricted content

### FFmpeg Media Processing

Media format conversion is handled by `ffmpeg-python==0.2.0`:

**Supported Formats:**
- **Input**: All ffmpeg-compatible formats (MP4, AVI, MKV, WebM, MOV, WMV, FLV, etc.)
- **Output Audio**: WAV, FLAC, MP3
- **Output Video**: MP4 with embedded audio/subtitles

**FFmpeg Operations:**
- Audio extraction from video files
- Format conversion (lossy to lossless, codec changes)
- Audio/subtitle stream merging
- Bitrate and sample rate conversion

Detailed media processing information is available on the [Media Download and Processing](5.5) page.

Sources: [requirements-voice-gpu.txt:20-21](), [requirements-voice-gpu.txt:10](), [README.md:90](), [README.md:249]()

## Model Management and Caching

### Hugging Face Integration

The system manages AI models through `huggingface-hub==0.27.1`:

- Automatic model downloading and caching
- Model repository management for F5-TTS variants
- Version control and update handling
- Local model storage in `/model/` directory

### Performance Optimization

GPU acceleration is provided through:

- `torch==2.5.1+cu124` - CUDA-optimized PyTorch
- `onnxruntime-gpu==1.20.1` - Optimized inference runtime
- `nvidia-cudnn-cu12==8.9.7.29` - CUDA Deep Neural Network library

Compute type selection allows users to balance quality vs. performance:
- `float32` - Highest quality, maximum VRAM usage
- `int8` - Quantized models, reduced VRAM requirements
- `int4` - Maximum speed, minimal VRAM usage

Sources: [requirements-voice-gpu.txt:27](), [requirements-voice-gpu.txt:57-60](), [requirements-voice-gpu.txt:82-83](), [README.md:451](), [README.md:455]()

---

