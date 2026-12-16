<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-TTS · page 4 Model Variants · fetched 2026-11-18 -->

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetuning/prepare_data.py](finetuning/prepare_data.py)
- [qwen_tts/inference/qwen3_tts_model.py](qwen_tts/inference/qwen3_tts_model.py)

</details>



This page documents the three model variants provided by Qwen3-TTS: **CustomVoice**, **VoiceDesign**, and **Base**. Each variant serves a distinct use case and exposes different generation capabilities through variant-specific API methods.

For detailed API usage of each variant, see [Voice Cloning API](#5.2), [Custom Voice Generation API](#5.3), and [Voice Design API](#5.4). For information on fine-tuning Base models to create custom speakers, see [Fine-tuning Guide](#6).

## Overview of Model Variants

Qwen3-TTS provides three model types that differ in their input requirements, generation modes, and intended use cases:

| Variant | Sizes Available | Primary Use Case | Input Requirements |
|---------|----------------|------------------|-------------------|
| **CustomVoice** | 0.6B, 1.7B | Speech generation with predefined premium speakers | Text + Speaker ID + Language |
| **VoiceDesign** | 1.7B | Voice creation from natural language descriptions | Text + Voice Description + Language |
| **Base** | 0.6B, 1.7B | Voice cloning from audio samples + Fine-tuning foundation | Text + Reference Audio/Embedding + Language |

All variants:
- Support 10 languages (Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, Italian) [README.md:50-50]()
- Support streaming generation via Dual-Track hybrid architecture [README.md:54-54]()
- Output 24kHz audio [README.md:52-52]()
- Use the same underlying `Qwen3TTSForConditionalGeneration` architecture [qwen_tts/inference/qwen3_tts_model.py:65-65]()

**Sources:** [README.md:73-79](), [README.md:50-56](), [qwen_tts/inference/qwen3_tts_model.py:54-68]()

## Model Variant Architecture

The following diagram maps high-level generation tasks to the specific `Qwen3TTSModel` methods and their internal logic.

### Natural Language to Code Entity Mapping
```mermaid
graph TB
    subgraph "Model Variant Decision"
        Config["Qwen3TTSConfig<br/>tts_model_type field"]
        
        Config -->|"custom_voice"| CustomVoice["CustomVoice Variant"]
        Config -->|"voice_design"| VoiceDesign["VoiceDesign Variant"]
        Config -->|"base"| Base["Base Variant"]
    end
    
    subgraph "CustomVoice Features"
        CV_API["Qwen3TTSModel.generate_custom_voice()"]
        CV_Input["Input: text + speaker + language + instruct*"]
        CV_Speakers["9 Premium Speakers<br/>Vivian, Serena, Uncle_Fu, etc."]
        CV_Embed["codec_embedding[speaker_id]<br/>Pretrained embeddings"]
        CV_Instruct["Instruction Control<br/>1.7B only"]
        
        CV_API --> CV_Input
        CV_Input --> CV_Speakers
        CV_Input --> CV_Instruct
        CV_Speakers --> CV_Embed
    end
    
    subgraph "VoiceDesign Features"
        VD_API["Qwen3TTSModel.generate_voice_design()"]
        VD_Input["Input: text + instruct + language"]
        VD_NL["Natural Language<br/>Voice Description"]
        VD_Creative["Creative Synthesis<br/>No Reference Audio"]
        
        VD_API --> VD_Input
        VD_Input --> VD_NL
        VD_Input --> VD_Creative
    end
    
    subgraph "Base Features"
        B_API["Qwen3TTSModel.generate_voice_clone()"]
        B_Create["create_voice_clone_prompt()"]
        B_Input["Input: text + ref_audio + ref_text"]
        B_ICL["ICL Mode<br/>ref_code + ref_text"]
        B_XVec["X-Vector Mode<br/>speaker_embedding only"]
        B_FT["Fine-tunable<br/>Create CustomVoice"]
        
        B_API --> B_Input
        B_Create --> B_Input
        B_Input --> B_ICL
        B_Input --> B_XVec
        Base --> B_FT
    end
    
    CustomVoice --> CV_API
    VoiceDesign --> VD_API
    Base --> B_API
    Base --> B_Create
```

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:54-68](), [qwen_tts/inference/qwen3_tts_model.py:469-475](), [qwen_tts/inference/qwen3_tts_model.py:636-642](), [qwen_tts/inference/qwen3_tts_model.py:731-737]()

## Model Naming Convention

All released models follow a consistent naming pattern:

```
Qwen3-TTS-{tokenizer_hz}Hz-{size}B-{variant}
```

Where:
- `{tokenizer_hz}`: Tokenizer frame rate, currently `12` (V2 architecture) [README.md:20-20]()
- `{size}`: Model parameter count, either `0.6` or `1.7` [README.md:78-79]()
- `{variant}`: Model type, either `CustomVoice`, `VoiceDesign`, or `Base` [README.md:75-77]()

### Released Model Matrix

| Model Name | Tokenizer | Size | Variant | HuggingFace ID |
|------------|-----------|------|---------|----------------|
| Qwen3-TTS-12Hz-1.7B-CustomVoice | 12Hz (V2) | 1.7B | CustomVoice | `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` |
| Qwen3-TTS-12Hz-0.6B-CustomVoice | 12Hz (V2) | 0.6B | CustomVoice | `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice` |
| Qwen3-TTS-12Hz-1.7B-VoiceDesign | 12Hz (V2) | 1.7B | VoiceDesign | `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` |
| Qwen3-TTS-12Hz-1.7B-Base | 12Hz (V2) | 1.7B | Base | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` |
| Qwen3-TTS-12Hz-0.6B-Base | 12Hz (V2) | 0.6B | Base | `Qwen/Qwen3-TTS-12Hz-0.6B-Base` |

The model variant is determined at load time by the `tts_model_type` field in the model's `config.json`. This field controls which generation methods are available and how the model processes inputs.

**Sources:** [README.md:73-79](), [README.md:81-101](), [qwen_tts/inference/qwen3_tts_model.py:108-110]()

## Variant Detection and Validation

The `Qwen3TTSModel` wrapper validates model variant compatibility at generation time by checking the `tts_model_type` configuration field.

### Runtime Validation Logic
```mermaid
graph LR
    subgraph "Qwen3TTSModel Runtime Validation"
        GenCall["User calls generate method"]
        
        GenCall -->|"generate_custom_voice()"| CheckCV["Check: tts_model_type == 'custom_voice'"]
        GenCall -->|"generate_voice_design()"| CheckVD["Check: tts_model_type == 'voice_design'"]
        GenCall -->|"generate_voice_clone()"| CheckBase["Check: tts_model_type == 'base'"]
        
        CheckCV -->|"Match"| ProceedCV["Proceed with CustomVoice generation"]
        CheckCV -->|"Mismatch"| ErrorCV["ValueError: model does not support generate_custom_voice"]
        
        CheckVD -->|"Match"| ProceedVD["Proceed with VoiceDesign generation"]
        CheckVD -->|"Mismatch"| ErrorVD["ValueError: model does not support generate_voice_design"]
        
        CheckBase -->|"Match"| ProceedBase["Proceed with voice clone generation"]
        CheckBase -->|"Mismatch"| ErrorBase["ValueError: model does not support generate_voice_clone"]
    end
```

The validation logic is implemented in the respective generation methods:
- `generate_custom_voice()` validates at [qwen_tts/inference/qwen3_tts_model.py:788-794]()
- `generate_voice_design()` validates at [qwen_tts/inference/qwen3_tts_model.py:686-692]()
- `generate_voice_clone()` validates at [qwen_tts/inference/qwen3_tts_model.py:548-554]()

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:788-794](), [qwen_tts/inference/qwen3_tts_model.py:686-692](), [qwen_tts/inference/qwen3_tts_model.py:548-554]()

## CustomVoice Variant

The CustomVoice variant provides speech generation with 9 predefined premium speaker voices. Each speaker has distinct characteristics optimized for specific languages and use cases.

### Key Characteristics

- **9 Premium Speakers:** Vivian, Serena, Uncle_Fu, Dylan, Eric, Ryan, Aiden, Ono_Anna, Sohee [README.md:188-199]()
- **Instruction Control:** 1.7B model supports optional natural language style instructions; 0.6B model does not support instructions [qwen_tts/inference/qwen3_tts_model.py:799-800]()
- **Speaker Embeddings:** Each speaker ID maps to a pretrained embedding in the model's `codec_embedding` layer.
- **Speaker Validation:** Runtime validation ensures requested speakers are supported via `get_supported_speakers()` [qwen_tts/inference/qwen3_tts_model.py:165-186]()

For details, see [CustomVoice Model](#4.2).

**Sources:** [README.md:188-199](), [qwen_tts/inference/qwen3_tts_model.py:799-800](), [qwen_tts/inference/qwen3_tts_model.py:165-186]()

## VoiceDesign Variant

The VoiceDesign variant enables voice creation from natural language descriptions without requiring reference audio. This variant is only available as a 1.7B model.

### Key Characteristics

- **Natural Language Voice Control:** Accepts free-form text descriptions of desired voice characteristics [README.md:55-55]()
- **Zero-Shot Voice Creation:** Generates voices without reference audio samples.
- **Creative Synthesis:** Interprets semantic attributes (age, gender, emotion, timbre, prosody).
- **Instruction Required:** Voice description (`instruct` parameter) is the primary control mechanism [qwen_tts/inference/qwen3_tts_model.py:636-642]()
- **1.7B Only:** This capability is exclusive to the larger model size [README.md:75-75]()

For details, see [VoiceDesign Model](#4.3).

**Sources:** [README.md:75-75](), [README.md:55-55](), [qwen_tts/inference/qwen3_tts_model.py:636-642]()

## Base Variant

The Base variant provides voice cloning capabilities from short reference audio samples and serves as the foundation for fine-tuning custom speaker models.

### Key Characteristics

- **Voice Cloning:** Clone voice characteristics from 3-second audio samples [README.md:77-77]()
- **Two Operation Modes:** ICL (In-Context Learning) and X-Vector-Only [qwen_tts/inference/qwen3_tts_model.py:449-450]()
- **Fine-tunable:** Can be trained on custom data to create CustomVoice models [README.md:77-77]()
- **Prompt Reusability:** `create_voice_clone_prompt()` enables efficient batch generation [qwen_tts/inference/qwen3_tts_model.py:356-362]()
- **No Instruction Control:** Unlike CustomVoice 1.7B and VoiceDesign, Base models do not support instruction text.

### ICL Mode vs X-Vector Mode

| Aspect | ICL Mode (`x_vector_only_mode=False`) | X-Vector Mode (`x_vector_only_mode=True`) |
|--------|----------------------------------------|-------------------------------------------|
| **Reference Audio** | Required | Required |
| **Reference Text** | Required (transcript of reference audio) | Not required |
| **Conditioning** | In-context learning with codes + text + embedding | Speaker embedding only |
| **Quality** | Higher quality, better timbre matching | Lower quality, reduced clone fidelity |

For details, see [Base Model - Voice Cloning](#4.1).

**Sources:** [qwen_tts/inference/qwen3_tts_model.py:356-458](), [qwen_tts/inference/qwen3_tts_model.py:449-450](), [README.md:77-77]()

## Model Selection Decision Tree

```mermaid
graph TD
    Start["Select Model Variant"]
    
    Start --> Q1["Do you need predefined<br/>professional speaker voices?"]
    Q1 -->|"Yes"| Q2["Do you need instruction control<br/>over tone/emotion?"]
    Q1 -->|"No"| Q3["Do you have reference audio<br/>for voice cloning?"]
    
    Q2 -->|"Yes"| CV17["CustomVoice 1.7B<br/>9 speakers + instruct"]
    Q2 -->|"No"| Q4["What model size?"]
    Q4 -->|"Smaller"| CV06["CustomVoice 0.6B<br/>9 speakers, no instruct"]
    Q4 -->|"Larger"| CV17
    
    Q3 -->|"Yes"| Q5["Which clone mode?"]
    Q3 -->|"No"| Q6["Can you describe voice<br/>in natural language?"]
    
    Q5 -->|"ICL: ref_audio + ref_text"| Base["Base Model<br/>ICL mode<br/>x_vector_only_mode=False"]
    Q5 -->|"X-Vector: ref_audio only"| BaseXV["Base Model<br/>X-Vector mode<br/>x_vector_only_mode=True"]
    
    Q6 -->|"Yes"| VD["VoiceDesign 1.7B<br/>Natural language voice control"]
    Q6 -->|"No"| Q7["Do you want to fine-tune<br/>on custom speaker data?"]
    
    Q7 -->|"Yes"| BaseFT["Base Model<br/>Fine-tune → CustomVoice"]
    Q7 -->|"No"| Reconsider["Use CustomVoice<br/>or VoiceDesign"]
```

**Sources:** [README.md:73-79](), [README.md:188-199]()

---

