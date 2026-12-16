<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 6 Voice Cloning and Preset Voices · fetched 2026-11-12 -->

# Voice Cloning and Preset Voices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/ui_constants.py
- apps/ui_utils.py
- src/vieneu/assets/voices.json
- src/vieneu/assets/voices_v3_turbo.json
- src/vieneu/base.py

</details>



## Purpose and Scope

This page explains the instant voice cloning and preset voice management system in VieNeu-TTS. The architecture allows for "zero-shot" cloning, where a model can mimic a new speaker's voice using only a short (3-5 second) reference audio clip without any additional training or fine-tuning.

For deep technical details on the underlying mechanisms, see the child pages:
- [Preset Voice System](#6.1) — Details on `voices.json` schemas, built-in speaker tokens for v3 Turbo, and regional accent assets.
- [Zero-Shot Voice Cloning](#6.2) — Technical breakdown of the `encode_reference` pipeline, ONNX speaker encoders, and prompt injection strategies.

---

## Voice Cloning Overview

VieNeu-TTS implements **instant voice cloning** by encoding reference audio into discrete speech tokens or high-dimensional embeddings. These "codes" represent the speaker's unique vocal characteristics (timbre, prosody, and accent) and are injected into the LLM's context window to condition the generation process.

**Key Capabilities:**
- **Zero-Shot Adaptation**: Mimic any voice from 3-5s of audio [apps/ui_utils.py:127-131]().
- **Preset Library**: A collection of high-quality Vietnamese voices covering Northern and Southern regional accents [src/vieneu/assets/voices.json:12-151]().
- **Bilingual Support**: Reference voices can be used for both Vietnamese and English synthesis.
- **V3 Turbo Enhancements**: Support for built-in speaker tokens (reserved IDs) and emotion-tagged reference encoding [src/vieneu/assets/voices_v3_turbo.json:13-18]().

Sources: [src/vieneu/base.py:36-40](), [src/vieneu/assets/voices.json:1-11]()

---

## Voice Management Architecture

The system uses a unified discovery logic to load voices from local assets or remote HuggingFace repositories.

```mermaid
graph TD
    subgraph "Voice Sources"
        LocalJSON["voices.json / voices_v3_turbo.json"]
        HFHub["HuggingFace Hub Repo"]
        CustomUpload["Gradio File Upload"]
    end

    subgraph "BaseVieneuTTS Discovery"
        LoadVoices["_load_voices()"]
        LoadFile["_load_voices_from_file()"]
        LoadRepo["_load_voices_from_repo()"]
    end

    subgraph "Code Entity Space"
        VieneuSDK["Vieneu() Factory"]
        RefCodes["ref_codes (Tensors)"]
        SpeakerID["reserved_id (v3 Turbo)"]
    end

    LocalJSON --> LoadFile
    HFHub --> LoadRepo
    CustomUpload --> VieneuSDK
    
    LoadFile --> LoadVoices
    LoadRepo --> LoadVoices
    
    LoadVoices --> VieneuSDK
    VieneuSDK --> RefCodes
    VieneuSDK --> SpeakerID
```

**Discovery Logic:**
- The `BaseVieneuTTS` class handles voice discovery via `_load_voices` [src/vieneu/base.py:127-130]().
- It searches for `voices.json` in local directories or downloads them from HuggingFace using `hf_hub_download` [src/vieneu/base.py:132-153]().
- Voices are stored in `self._preset_voices` for quick retrieval during inference [src/vieneu/base.py:55]().

Sources: [src/vieneu/base.py:127-160]()

---

## Preset Voice System

The system provides bundled voice assets (North/South accents) consisting of `.wav` audio, `.txt` transcripts, and pre-encoded `.pt` code files.

| Feature | Standard Engine (v2) | v3 Turbo Engine |
| :--- | :--- | :--- |
| **Schema File** | `voices.json` | `voices_v3_turbo.json` |
| **Speaker ID** | N/A (Pure zero-shot) | `reserved_id` (13-42) |
| **Codec** | NeuCodec (24kHz) | MOSS-Audio-Tokenizer-Nano (48kHz) |
| **Default Voice** | "Binh" (North Male) | "Ngọc Linh" (North Female) |

In the v3 Turbo engine, preset voices use `reserved_id` tokens for maximum stability, while custom voices fall back to the emotion-tag path for zero-shot cloning [src/vieneu/assets/voices_v3_turbo.json:13-18]().

For details, see [Preset Voice System](#6.1).

Sources: [src/vieneu/assets/voices.json:11-13](), [src/vieneu/assets/voices_v3_turbo.json:1-18]()

---

## Zero-Shot Cloning Pipeline

The cloning pipeline converts raw audio into a format the LLM can understand as a "voice prompt".

```mermaid
graph LR
    subgraph "Audio Processing"
        RawWav["Reference .wav"]
        Mono["_load_ref_mono()"]
        Resample["Resample to 16kHz/24kHz/48kHz"]
    end

    subgraph "Encoding Logic"
        EncRef["encode_reference()"]
        ONNXEnc["ONNX Speaker Encoder"]
        NeuCodecEnc["NeuCodec Encoder"]
    end

    subgraph "Prompt Construction"
        FormatPrompt["_format_prompt()"]
        LLMInput["LLM Context Window"]
    end

    RawWav --> Mono
    Mono --> Resample
    Resample --> EncRef
    EncRef --> ONNXEnc
    EncRef --> NeuCodecEnc
    ONNXEnc --> FormatPrompt
    NeuCodecEnc --> FormatPrompt
    FormatPrompt --> LLMInput
```

**Key Pipeline Steps:**
1. **Preprocessing**: Audio is resampled and downmixed to mono using `_load_ref_mono` [src/vieneu/base.py:15-34]().
2. **Encoding**: The `encode_reference` method converts audio into discrete tokens [src/vieneu/base.py:212-223]().
3. **Prompting**: These tokens are injected into the prompt via `_format_prompt` to guide the backbone model's output [src/vieneu/base.py:230-245]().

For details, see [Zero-Shot Voice Cloning](#6.2).

Sources: [src/vieneu/base.py:15-34](), [src/vieneu/base.py:212-245]()

---

## Custom Voice Usage

Users can upload their own audio via the Gradio Web UI or the Python SDK.

**Requirements for Custom Audio:**
- **Ideal Duration**: 3 to 5 seconds. Audio longer than 5.1s triggers a warning in the UI [apps/ui_utils.py:127-131]().
- **Format**: High-quality `.wav` or `.mp3`.
- **Content**: Clean speech without background music or noise.

**SDK Example:**
```python
from vieneu import Vieneu

# Initialize engine
engine = Vieneu(mode="v3turbo")

# 1. Encode a custom voice
ref_codes = engine.encode_reference("my_voice.wav")

# 2. Synthesize using the custom codes
audio = engine.infer(
    text="Xin chào, đây là giọng nói mới của tôi.",
    ref_voice=ref_codes
)
```

Sources: [apps/ui_utils.py:122-134](), [src/vieneu/base.py:212-223]()

---

