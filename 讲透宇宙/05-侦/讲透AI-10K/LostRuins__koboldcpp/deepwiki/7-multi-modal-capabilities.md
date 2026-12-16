<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 7 Multi-Modal Capabilities · fetched 2026-11-19 -->

# Multi-Modal Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embd_res/kcpp_musicui.embd](embd_res/kcpp_musicui.embd)
- [otherarch/acestep/ace-qwen3.cpp](otherarch/acestep/ace-qwen3.cpp)
- [otherarch/acestep/dit-vae.cpp](otherarch/acestep/dit-vae.cpp)
- [otherarch/acestep/music_adapter.cpp](otherarch/acestep/music_adapter.cpp)
- [otherarch/acestep/request.cpp](otherarch/acestep/request.cpp)
- [otherarch/embeddings_adapter.cpp](otherarch/embeddings_adapter.cpp)
- [otherarch/tts_adapter.cpp](otherarch/tts_adapter.cpp)
- [otherarch/utils.cpp](otherarch/utils.cpp)
- [otherarch/utils.h](otherarch/utils.h)
- [otherarch/whispercpp/whisper_adapter.cpp](otherarch/whispercpp/whisper_adapter.cpp)
- [tools/mtmd/clip-impl.h](tools/mtmd/clip-impl.h)
- [tools/mtmd/clip-model.h](tools/mtmd/clip-model.h)
- [tools/mtmd/clip.cpp](tools/mtmd/clip.cpp)
- [tools/mtmd/clip.h](tools/mtmd/clip.h)
- [tools/mtmd/models/models.h](tools/mtmd/models/models.h)
- [tools/mtmd/mtmd-cli.cpp](tools/mtmd/mtmd-cli.cpp)
- [tools/mtmd/mtmd-helper.cpp](tools/mtmd/mtmd-helper.cpp)
- [tools/mtmd/mtmd-helper.h](tools/mtmd/mtmd-helper.h)
- [tools/mtmd/mtmd-image.cpp](tools/mtmd/mtmd-image.cpp)
- [tools/mtmd/mtmd-image.h](tools/mtmd/mtmd-image.h)
- [tools/mtmd/mtmd.cpp](tools/mtmd/mtmd.cpp)
- [tools/mtmd/mtmd.h](tools/mtmd/mtmd.h)
- [tools/mtmd/tests.sh](tools/mtmd/tests.sh)

</details>



KoboldCpp extends text generation with multi-modal support for vision (image understanding), image generation, speech recognition, text-to-speech, text embeddings, and music generation. Each modality integrates through specialized adapter modules in the C++ backend, with vision being uniquely integrated into the LLM's attention mechanism.

This page provides an overview of the multi-modal system architecture. Vision capabilities merge directly with text tokens in the generation pipeline, while other modalities operate as independent services. For specific modality implementations, see pages 7.1-7.5.

## Vision Integration Architecture

Vision support differs fundamentally from other modalities by injecting image embeddings directly into the LLM's token stream, enabling models like LLaVA to "see" images during inference. This is handled by the `mtmd` (Multi-Modal) subsystem, which coordinates between CLIP vision encoders and the text model.

**Vision Processing Pipeline**

```mermaid
graph TB
    subgraph "Input Processing"
        IMG_IN["Image Input<br/>Base64/File"]
        IMG_DECODE["Base64 Decoder<br/>koboldcpp.py"]
    end

    subgraph "CLIP Vision Encoder"
        CLIP_CTX["clip_ctx ctx_v<br/>tools/mtmd/clip.cpp:199"]
        CLIP_IMG["clip_image_u8<br/>Raw Image Storage"]
        CLIP_PREPROC["Image Preprocessing<br/>clip_image_preprocess"]
        CLIP_ENCODE["CLIP Encoder<br/>clip_image_encode"]
        CLIP_EMBD["Image Embeddings<br/>float array"]
    end

    subgraph "LLaVA Projection"
        LLAVA_PROJ["LLaVA Projector<br/>mmproj_filename<br/>tools/mtmd/mtmd.cpp:163"]
        VISION_TOKENS["Vision Token Array<br/>mtmd_image_tokens"]
    end

    subgraph "Media Token System"
        MEDIA_ID_A["MEDIA_TOKEN_IDENTIFIER_A<br/>-998"]
        MEDIA_ID_B["MEDIA_TOKEN_IDENTIFIER_B<br/>-999"]
        MEDIA_MARKER["media_marker<br/>&lt;__media__&gt;"]
    end

    subgraph "Token Stream Integration"
        TEXT_TOKENS["Text Tokens<br/>llama_tokenize"]
        MEDIA_MERGE["mtmd_input_chunk<br/>tools/mtmd/mtmd.h:53"]
        CONTEXT_BUILDER["Context Builder<br/>llama_batch"]
    end

    IMG_IN --> IMG_DECODE
    IMG_DECODE --> CLIP_CTX
    CLIP_CTX --> CLIP_IMG
    CLIP_IMG --> CLIP_PREPROC
    CLIP_PREPROC --> CLIP_ENCODE
    CLIP_ENCODE --> CLIP_EMBD

    CLIP_EMBD --> LLAVA_PROJ
    LLAVA_PROJ --> VISION_TOKENS

    VISION_TOKENS --> MEDIA_ID_A
    VISION_TOKENS --> MEDIA_ID_B
    MEDIA_MARKER --> MEDIA_MERGE

    MEDIA_ID_A --> MEDIA_MERGE
    MEDIA_ID_B --> MEDIA_MERGE

    TEXT_TOKENS --> MEDIA_MERGE
    MEDIA_MERGE --> CONTEXT_BUILDER
```

The vision pipeline uses special placeholder tokens (`MEDIA_TOKEN_IDENTIFIER_A` = -998, `MEDIA_TOKEN_IDENTIFIER_B` = -999) that alternate when images change. These placeholders are replaced with actual image embeddings during batch processing, allowing the LLM to attend to visual information alongside text.

Sources: [tools/mtmd/mtmd.cpp:71-96](), [tools/mtmd/clip.cpp:199-224](), [tools/mtmd/mtmd.h:53-57]()

**Audio Multi-Modal Support**

Similar to vision, audio inputs can be processed through `mtmd-audio` preprocessing and injected as embeddings using the same `clip_ctx` architecture:

```mermaid
graph LR
    AUDIO_IN["Audio Input<br/>PCM F32"]
    AUDIO_PREPROC["mtmd_audio_preprocessor<br/>audio_preproc<br/>tools/mtmd/mtmd.cpp:158"]
    AUDIO_MODEL["Audio Model<br/>clip_ctx ctx_a<br/>tools/mtmd/mtmd.h:133"]
    AUDIO_TOKENS["mtmd_audio_tokens<br/>tools/mtmd/mtmd.h:64"]

    AUDIO_IN --> AUDIO_PREPROC
    AUDIO_PREPROC --> AUDIO_MODEL
    AUDIO_MODEL --> AUDIO_TOKENS
```

Audio tokens use the same media identifier system and merge into the context similarly to vision tokens, enabling audio-aware LLM inference for models like Qwen2.5-Omni.

Sources: [tools/mtmd/mtmd.cpp:56-69](), [tools/mtmd/mtmd.h:133-134](), [tools/mtmd/mtmd.h:64]()

## Adapter Architecture

### Multi-Modal Adapter System

Each modality follows a consistent adapter pattern with modality-specific backends. Vision and multi-modal audio are handled via the `mtmd` subsystem integrated into the main text generation pipeline.

**Complete Multi-Modal System Architecture**

```mermaid
graph TB
    subgraph "Python Orchestration koboldcpp.py"
        GLOBALS["Global State<br/>friendlysdmodelname<br/>fullwhispermodelpath<br/>ttsmodelpath"]
        CTYPES["ctypes Bindings<br/>sd_load_model<br/>whisper_load_model<br/>tts_load_model"]
    end

    subgraph "C API Layer expose.h expose.cpp"
        LOAD_FUNCS["Load Functions<br/>sd_load_model<br/>whisper_load_model<br/>tts_load_model"]
        GEN_FUNCS["Generation Functions<br/>sd_generate<br/>whisper_generate<br/>tts_generate"]
    end

    subgraph "Adapter Implementations"
        SDTYPE["otherarch/sdcpp/sdtype_adapter.cpp<br/>sd_ctx_t<br/>SDParams"]

        WHISPERTYPE["otherarch/whispercpp/whisper_adapter.cpp<br/>whisper_adapter"]

        TTSTYPE["otherarch/tts_adapter.cpp<br/>tts_adapter"]

        EMBEDDINGSTYPE["otherarch/embeddings_adapter.cpp<br/>embeddings_adapter"]

        MUSICTYPE["otherarch/acestep/music_adapter.cpp<br/>music_adapter"]

        MTMD["tools/mtmd/mtmd.cpp<br/>mtmd_context<br/>clip_ctx"]
    end

    subgraph "Backend Libraries"
        SDBACKEND["stable-diffusion.cpp<br/>StableDiffusionGGML<br/>otherarch/sdcpp/stable-diffusion.cpp:107"]

        WHISPERBACK["whisper.cpp<br/>whisper_context"]

        TTSBACK["TTS Engines<br/>Qwen3TTS<br/>Kokoro<br/>OuteTTS<br/>otherarch/tts_adapter.cpp:30-54"]

        EMBEDDINGSBACK["llama.cpp<br/>llama_embeddings"]

        MUSICBACK["acestep/dit-vae.cpp<br/>DiTGGML<br/>VAEGGML<br/>otherarch/acestep/dit-vae.cpp:42-52"]

        CLIPBACK["tools/mtmd/clip.cpp<br/>clip_model<br/>clip_image_encode"]
    end

    GLOBALS --> CTYPES
    CTYPES --> LOAD_FUNCS
    CTYPES --> GEN_FUNCS

    LOAD_FUNCS --> SDTYPE
    LOAD_FUNCS --> WHISPERTYPE
    LOAD_FUNCS --> TTSTYPE
    LOAD_FUNCS --> EMBEDDINGSTYPE
    LOAD_FUNCS --> MUSICTYPE

    SDTYPE --> SDBACKEND
    WHISPERTYPE --> WHISPERBACK
    TTSTYPE --> TTSBACK
    EMBEDDINGSTYPE --> EMBEDDINGSBACK
    MUSICTYPE --> MUSICBACK
    MTMD --> CLIPBACK
```

**Vision/Audio (MTMD) Initialization Flow**

Multi-modal initialization for LLMs involves loading a projector model (mmproj) and configuring preprocessors:

```mermaid
sequenceDiagram
    participant PY as "koboldcpp.py"
    participant Expose as "expose.cpp"
    participant MTMD as "mtmd.cpp"
    participant CLIP as "clip.cpp"

    PY->>Expose: load_model(mmproj_path)
    Expose->>MTMD: mtmd_init_from_file
    
    MTMD->>CLIP: clip_init(mmproj_fname)
    CLIP->>CLIP: Load GGUF metadata<br/>Initialize Backends
    CLIP-->>MTMD: Return clip_init_result (ctx_v, ctx_a)
    
    MTMD->>MTMD: Detect Model Type<br/>(MiniCPM, LLaVA, Qwen2VL)
    MTMD->>MTMD: Initialize Preprocessors<br/>(audio_preproc, image_preproc)
    
    MTMD-->>Expose: Return mtmd_context
    Expose-->>PY: Success status
```

Sources: [tools/mtmd/mtmd.h:133-134](), [tools/mtmd/mtmd.h:107-110]()

## Image Generation (Stable Diffusion)

Image generation is integrated via `otherarch/sdcpp/sdtype_adapter.cpp`, which adapts the `stable-diffusion.cpp` library. It supports a wide range of models including SD1.5, SDXL, Flux, and Wan. For details, see [Image Generation (Stable Diffusion)](#7.2).

**SD Adapter Key Entities**
- `SDParams`: Holds generation parameters like CFG scale, steps, and paths [otherarch/sdcpp/sdtype_adapter.cpp:105-144]().
- `StableDiffusionGGML`: The core C++ class managing the diffusion model, CLIP, and VAE [otherarch/sdcpp/stable-diffusion.cpp:107-160]().
- `sd_ctx_t`: Opaque context handle for the loaded SD model [otherarch/sdcpp/sdtype_adapter.cpp:151]().

Sources: [otherarch/sdcpp/sdtype_adapter.cpp:105-153](), [otherarch/sdcpp/stable-diffusion.cpp:107-160]()

## Speech Recognition (Whisper)

Speech recognition is handled by `otherarch/whispercpp/whisper_adapter.cpp`, which wraps the `whisper.cpp` library. This enables transcription of audio inputs into text. For details, see [Speech Recognition (Whisper)](#7.3).

Sources: [otherarch/whispercpp/whisper_adapter.cpp]()

## Text-to-Speech Synthesis

Text-to-Speech (TTS) capabilities are provided through `otherarch/tts_adapter.cpp`, supporting various TTS models like Qwen3TTS, Kokoro, OuteTTS, Parler, Dia, and Orpheus. This adapter manages voice synthesis and cloning. For details, see [Text-to-Speech Synthesis](#7.4).

Sources: [otherarch/tts_adapter.cpp:30-54]()

## Text Embeddings and Music Generation

KoboldCpp also supports generating text embeddings via `otherarch/embeddings_adapter.cpp` and music generation using the Ace Step model, integrated through `otherarch/acestep/music_adapter.cpp`. The music generation leverages a DiT/VAE architecture. For details, see [Text Embeddings and Music Generation](#7.5).

Sources: [otherarch/embeddings_adapter.cpp](), [otherarch/acestep/music_adapter.cpp](), [otherarch/acestep/dit-vae.cpp:42-52]()

## Media Token System

The vision and audio integration relies on a special token replacement system that allows multi-modal embeddings to be injected into the text token stream.

**Media Token Architecture**

The system uses `mtmd_input_chunk` to represent different types of input (Text, Image, Audio) and handles the conversion of these chunks into `llama_batch` entries for inference.

| Chunk Type | Data Structure | Purpose |
|------------|----------------|---------|
| `TEXT` | `std::vector<llama_token>` | Standard text tokens |
| `IMAGE` | `mtmd_image_tokens` | Preprocessed image patches/embeddings |
| `AUDIO` | `mtmd_audio_tokens` | Preprocessed audio features/embeddings |

Sources: [tools/mtmd/mtmd.h:53-57]()

## Hardware Acceleration Configuration

All multi-modal adapters support hardware acceleration, primarily through the GGML backend system.

**Hardware Setup Implementation Pattern**

```mermaid
graph LR
    INPUT["sd_ctx_params_t<br/>otherarch/sdcpp/stable-diffusion.h:164"]
    BACKEND["init_backend()<br/>otherarch/sdcpp/stable-diffusion.cpp:185"]
    CUDA["ggml_backend_cuda_init"]
    METAL["ggml_backend_metal_init"]
    VULKAN["ggml_backend_vulkan_init"]

    INPUT --> BACKEND
    BACKEND --> CUDA
    BACKEND --> METAL
    BACKEND --> VULKAN
```

For Stable Diffusion, device selection can be controlled via environment variables like `SD_VK_DEVICE` or `SD_CUDA_DEVICE` [otherarch/sdcpp/stable-diffusion.cpp:191-208](). Similarly, the CLIP vision encoder can be configured to use GPU or CPU [tools/mtmd/clip.cpp:193-197]().

Sources: [otherarch/sdcpp/stable-diffusion.cpp:185-220](), [tools/mtmd/clip.cpp:193-215](), [otherarch/sdcpp/stable-diffusion.h:164-206]()

## Supported Modalities and Models

KoboldCpp's multi-modal support is broad, covering various architectures:

### Vision and OCR
- **LLaVA / LLaVA-v1.5 / LLaVA-v1.6** [tools/mtmd/clip.cpp:66]()
- **Qwen2-VL / Qwen3-VL** [tools/mtmd/clip.cpp:70-71]()
- **MiniCPM-V** [tools/mtmd/clip.cpp:67]()
- **InternVL** [tools/mtmd/clip.cpp:61]()
- **OCR Models**: DeepSeek-OCR, HunyuanOCR, PaddleOCR [tools/mtmd/clip.cpp:60,68,76]()

### Image Generation
- **Stable Diffusion**: SD1.5, SD2.1, SDXL [otherarch/sdcpp/stable-diffusion.cpp:27-42]()
- **Next-Gen Models**: Flux, Wan 2.x, Qwen Image [otherarch/sdcpp/stable-diffusion.cpp:43-51]()

### Audio and Speech
- **Speech-to-Text**: Whisper (integrated via `whisper_adapter.cpp`) [tools/mtmd/clip.cpp:75]()
- **Audio-LLM**: Ultravox, Qwen2.5-Omni, Gemma-4-E2B [tools/mtmd/tests.sh:96-100]()
- **Text-to-Speech**: Qwen3TTS, Kokoro, OuteTTS, Parler, Dia, Orpheus [otherarch/tts_adapter.cpp:30-44]()

Sources: [tools/mtmd/clip.cpp:54-79](), [otherarch/sdcpp/stable-diffusion.cpp:27-57](), [tools/mtmd/tests.sh:72-102](), [otherarch/tts_adapter.cpp:30-44]()

---

