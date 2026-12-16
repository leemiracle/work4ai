<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-TTS · page 7 CLI and Web Demo · fetched 2026-11-18 -->

# CLI and Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [qwen_tts/cli/demo.py](qwen_tts/cli/demo.py)

</details>



This page documents the `qwen-tts-demo` command-line tool and its Gradio-based web interface for interacting with Qwen3-TTS models. This covers the basic architecture, invocation, and high-level design of the demo system. For detailed documentation of the Gradio interface features for each model type, see [Demo Interface Features](#7.1). For command-line arguments and server configuration options, see [Demo Configuration](#7.2).

## Overview

The `qwen-tts-demo` command provides a quick way to launch a local web interface for any Qwen3-TTS model. The demo automatically detects the model type (CustomVoice, VoiceDesign, or Base) and presents an appropriate interface with model-specific controls. The system is implemented as a Gradio application that wraps the Python API documented in [Python API Reference](#5).

**Purpose:**
- Provide immediate hands-on experience with Qwen3-TTS without writing code
- Support all three model variants with specialized interfaces
- Enable voice cloning workflow with save/load functionality
- Serve as a reference implementation for integrating Qwen3-TTS into web applications

Sources: [pyproject.toml:39-39](), [qwen_tts/cli/demo.py:16-30]()

## Command-Line Entry Point

The demo is installed as a console script entry point named `qwen-tts-demo` [pyproject.toml:39-39](). When invoked, it accepts a model checkpoint (either a local path or HuggingFace model ID) and optional configuration arguments.

**Basic invocation patterns:**

```bash
# CustomVoice model
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice

# VoiceDesign model with custom port
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --port 8000 --ip 127.0.0.1

# Base model with specific device
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-Base --device cuda:0

# With model loading options
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice --dtype bfloat16 --no-flash-attn
```

The checkpoint can be specified as a positional argument `checkpoint_pos` [qwen_tts/cli/demo.py:79-83]() or via the `-c/--checkpoint` flag [qwen_tts/cli/demo.py:84-89](). The parser is defined in `build_parser()` [qwen_tts/cli/demo.py:62-168]() and supports both model loading parameters and Gradio server configuration.

Sources: [qwen_tts/cli/demo.py:62-168](), [pyproject.toml:38-40]()

## System Architecture

The demo system follows a three-layer architecture that separates command-line parsing, model loading, and UI construction:

Title: Demo System Architecture
```mermaid
flowchart TD
    CLI["qwen-tts-demo CLI Entry Point<br/>main()"]
    ArgParser["Argument Parser<br/>build_parser()"]
    ModelLoader["Model Loading<br/>Qwen3TTSModel.from_pretrained()"]
    TypeDetect["Model Type Detection<br/>_detect_model_kind()"]
    DemoBuilder["Demo Builder<br/>build_demo()"]
    GradioUI["Gradio Interface<br/>gr.Blocks"]
    
    subgraph "Model-Specific UI Components"
        CV_UI["CustomVoice UI<br/>Speaker + Instruction"]
        VD_UI["VoiceDesign UI<br/>Voice Description"]
        Base_UI["Base UI<br/>Clone + Save/Load Tabs"]
    end
    
    subgraph "Generation Functions"
        CV_Gen["run_instruct()<br/>generate_custom_voice()"]
        VD_Gen["run_voice_design()<br/>generate_voice_design()"]
        Clone_Gen["run_voice_clone()<br/>generate_voice_clone()"]
        SaveLoad["save_prompt() / load_prompt_and_gen()<br/>create_voice_clone_prompt()"]
    end
    
    CLI --> ArgParser
    ArgParser --> ModelLoader
    ModelLoader --> TypeDetect
    TypeDetect --> DemoBuilder
    
    DemoBuilder --> CV_UI
    DemoBuilder --> VD_UI
    DemoBuilder --> Base_UI
    
    CV_UI --> CV_Gen
    VD_UI --> VD_Gen
    Base_UI --> Clone_Gen
    Base_UI --> SaveLoad
    
    CV_Gen --> GradioUI
    VD_Gen --> GradioUI
    Clone_Gen --> GradioUI
    SaveLoad --> GradioUI
```

**Flow description:**

1. **CLI Entry Point** [qwen_tts/cli/demo.py:595-634](): The `main()` function orchestrates the entire flow.
2. **Argument Parsing** [qwen_tts/cli/demo.py:62-168](): `build_parser()` creates an `ArgumentParser` with model, server, and generation options.
3. **Model Loading** [qwen_tts/cli/demo.py:608-613](): Loads the model with specified device, dtype, and attention implementation.
4. **Type Detection** [qwen_tts/cli/demo.py:246-251](): `_detect_model_kind()` inspects `tts.model.tts_model_type` to determine interface type.
5. **Demo Construction** [qwen_tts/cli/demo.py:254-592](): `build_demo()` creates the appropriate Gradio interface based on model type.
6. **Server Launch** [qwen_tts/cli/demo.py:616-630](): Configures and launches the Gradio server with queue concurrency.

Sources: [qwen_tts/cli/demo.py:595-634](), [qwen_tts/cli/demo.py:246-251](), [qwen_tts/cli/demo.py:254-592]()

## Model Type Detection

The demo determines which interface to present by inspecting the loaded model's `tts_model_type` attribute. This attribute is set during model initialization and indicates which specialized capabilities are available.

Title: Model Type Logic
```mermaid
flowchart LR
    Model["Qwen3TTSModel Instance"]
    Attr["tts.model.tts_model_type"]
    
    subgraph "Type Detection Logic"
        Check["_detect_model_kind()"]
    end
    
    subgraph "Interface Selection"
        CV["'custom_voice' → CustomVoice UI"]
        VD["'voice_design' → VoiceDesign UI"]
        Base["'base' → Base UI"]
    end
    
    Model --> Attr
    Attr --> Check
    Check --> CV
    Check --> VD
    Check --> Base
```

The detection logic [qwen_tts/cli/demo.py:246-251]() validates that the model type is one of the three supported values. If an unexpected type is encountered, it raises a `ValueError`. This ensures the demo only operates with properly configured Qwen3-TTS models.

Sources: [qwen_tts/cli/demo.py:246-251]()

## Gradio Interface Construction

The `build_demo()` function [qwen_tts/cli/demo.py:254-592]() constructs a `gr.Blocks` interface tailored to the detected model type. All three interfaces share common infrastructure but differ in their input components and generation handlers.

**Shared infrastructure:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Theme | Soft theme with Source Sans Pro font | `gr.themes.Soft()` [qwen_tts/cli/demo.py:257-257]() |
| CSS | Removes max-width constraint | `.gradio-container {max-width: none !important;}` [qwen_tts/cli/demo.py:258-258]() |
| Language dropdown | Standardized language selection | Built from `tts.model.get_supported_languages()` [qwen_tts/cli/demo.py:271-271]() |
| Display mapping | Title-case display names | `_build_choices_and_map()` maps display names to internal codes [qwen_tts/cli/demo.py:39-44]() |
| Audio normalization | Converts various audio formats to float32 | `_normalize_audio()` handles int/float conversion and clipping [qwen_tts/cli/demo.py:192-221]() |
| Error handling | Try-catch in all generation handlers | Returns error messages to status textbox [qwen_tts/cli/demo.py:318-335]() |

**Language and speaker mapping:**

The demo builds display-friendly dropdown choices by calling model methods:
- `tts.model.get_supported_languages()` [qwen_tts/cli/demo.py:271-271]() → returns list like `["Chinese", "English", "Auto", ...]`
- `tts.model.get_supported_speakers()` [qwen_tts/cli/demo.py:276-276]() → returns list like `["Vivian", "Ryan", ...]`

These are converted to title-case for display using `_title_case_display()` [qwen_tts/cli/demo.py:33-36](), and a reverse mapping is maintained to convert user selections back to internal codes [qwen_tts/cli/demo.py:39-44]().

Sources: [qwen_tts/cli/demo.py:254-284](), [qwen_tts/cli/demo.py:33-44](), [qwen_tts/cli/demo.py:257-266](), [qwen_tts/cli/demo.py:271-275]()

## Audio Processing Pipeline

The demo implements a robust audio handling pipeline that normalizes various input formats into a consistent internal representation:

Title: Audio Processing Flow
```mermaid
flowchart TD
    Input["Audio Input<br/>Multiple formats"]
    
    subgraph "Input Format Detection"
        Tuple["Tuple Format<br/>(sr, ndarray)"]
        Dict["Dict Format<br/>{'sampling_rate': sr, 'data': ndarray}"]
    end
    
    Normalize["_normalize_audio()<br/>Convert to float32"]
    
    subgraph "Normalization Steps"
        IntCheck["Integer dtype?"]
        IntConv["Scale by max value<br/>to [-1, 1]"]
        FloatCheck["Float dtype?"]
        FloatScale["Scale if |max| > 1"]
        Clip["Clip to [-1, 1]"]
        Mono["Convert to mono<br/>if multichannel"]
    end
    
    ToTuple["_audio_to_tuple()<br/>Returns (ndarray, sr)"]
    Model["Pass to model API"]
    
    Input --> Tuple
    Input --> Dict
    
    Tuple --> ToTuple
    Dict --> ToTuple
    
    ToTuple --> Normalize
    
    Normalize --> IntCheck
    IntCheck -->|Yes| IntConv
    IntCheck -->|No| FloatCheck
    FloatCheck -->|Yes| FloatScale
    IntConv --> Clip
    FloatScale --> Clip
    Clip --> Mono
    Mono --> Model
```

**Audio format handling functions:**

1. **`_audio_to_tuple()`** [qwen_tts/cli/demo.py:224-238](): Detects whether input is a `(sr, wav)` tuple or Gradio's dict format with `sampling_rate` and `data` keys. Returns standardized `(ndarray, sr)` tuple or `None`.

2. **`_normalize_audio()`** [qwen_tts/cli/demo.py:192-221](): Converts audio to float32 in the range [-1, 1]:
   - Integer inputs: Divides by the max value of the dtype (handles signed/unsigned).
   - Float inputs: Scales only if values exceed 1.0.
   - Always clips to [-1, 1].
   - Converts multichannel to mono by averaging.

3. **`_wav_to_gradio_audio()`** [qwen_tts/cli/demo.py:241-243](): Converts model output back to Gradio's expected `(sr, ndarray)` format.

Sources: [qwen_tts/cli/demo.py:192-243]()

## Generation Handler Pattern

Each model type implements generation handlers that follow a consistent pattern:

```python
def run_<type>(input_params...):
    try:
        # 1. Validate inputs
        if not text or not text.strip():
            return None, "Error message"
        
        # 2. Convert UI selections to internal codes
        language = lang_map.get(lang_disp, "Auto")
        speaker = spk_map.get(spk_disp, spk_disp)
        
        # 3. Collect default generation kwargs
        kwargs = _gen_common_kwargs()
        
        # 4. Call model API
        wavs, sr = tts.generate_<method>(
            text=text.strip(),
            language=language,
            ...,
            **kwargs,
        )
        
        # 5. Convert output and return success
        return _wav_to_gradio_audio(wavs[0], sr), "Finished."
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"
```

This pattern is implemented in:
- **`run_instruct()`** [qwen_tts/cli/demo.py:317-335](): Calls `generate_custom_voice()` for CustomVoice models.
- **`run_voice_design()`** [qwen_tts/cli/demo.py:364-380](): Calls `generate_voice_design()` for VoiceDesign models.
- **`run_voice_clone()`** [qwen_tts/cli/demo.py:420-444](): Calls `generate_voice_clone()` for Base models.

The `_collect_gen_kwargs()` function [qwen_tts/cli/demo.py:178-189]() processes generation parameters passed via command-line arguments (like `--max-new-tokens`, `--temperature`, etc.), allowing users to customize sampling behavior without modifying code.

Sources: [qwen_tts/cli/demo.py:317-380](), [qwen_tts/cli/demo.py:420-444](), [qwen_tts/cli/demo.py:178-189]()

## Voice Clone Prompt Persistence

The Base model interface includes a unique "Save / Load Voice" tab that enables reusable voice prompts. This solves the problem of repeatedly extracting features from the same reference audio.

Title: Voice Prompt Persistence
```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio UI"
    participant SaveHandler as "save_prompt()"
    participant API as "create_voice_clone_prompt()"
    participant File as "Prompt File (.pt)"
    participant LoadHandler as "load_prompt_and_gen()"
    participant GenAPI as "generate_voice_clone()"
    
    User->>UI: Upload ref audio + text
    UI->>SaveHandler: ref_aud, ref_txt, use_xvec
    SaveHandler->>API: ref_audio, ref_text, x_vector_only_mode
    API-->>SaveHandler: List[VoiceClonePromptItem]
    SaveHandler->>SaveHandler: Convert to dict with asdict()
    SaveHandler->>File: torch.save(payload, path)
    File-->>User: Download prompt file
    
    Note over User,File: --- Later session ---
    
    User->>UI: Upload prompt file + new text
    UI->>LoadHandler: file_obj, text, language
    LoadHandler->>File: torch.load(path)
    File-->>LoadHandler: payload dict
    LoadHandler->>LoadHandler: Reconstruct VoiceClonePromptItem objects
    LoadHandler->>GenAPI: text, language, voice_clone_prompt=items
    GenAPI-->>LoadHandler: wavs, sr
    LoadHandler-->>User: Generated audio
```

**Implementation details:**

1. **Saving** [qwen_tts/cli/demo.py:501-524]():
   - Calls `tts.create_voice_clone_prompt()` to extract voice features.
   - Converts `VoiceClonePromptItem` objects to dicts using `asdict()`.
   - Stores as `{"items": [dict, ...]}` using `torch.save()`.
   - Returns path to temporary file for user download.

2. **Loading** [qwen_tts/cli/demo.py:526-579]():
   - Reads file using `torch.load()` with `weights_only=True` for security.
   - Validates payload structure (must have `items` list).
   - Reconstructs `VoiceClonePromptItem` objects from dicts.
   - Passes reconstructed items to `generate_voice_clone()`.

Sources: [qwen_tts/cli/demo.py:452-582]()

## HTTPS and Server Configuration

The demo supports HTTPS configuration via command-line arguments to enable microphone access in browsers, which requires a secure context.

**Launching with HTTPS:**

```bash
qwen-tts-demo Qwen/Qwen3-TTS-12Hz-1.7B-Base \
  --ip 0.0.0.0 --port 8000 \
  --ssl-certfile cert.pem \
  --ssl-keyfile key.pem \
  --no-ssl-verify
```

The SSL configuration [qwen_tts/cli/demo.py:138-154]() is passed to Gradio's `launch()` method [qwen_tts/cli/demo.py:618-627](). The demo also supports adjusting queue concurrency via the `--concurrency` argument [qwen_tts/cli/demo.py:131-134](), which defaults to 16 [qwen_tts/cli/demo.py:133-133]().

Sources: [qwen_tts/cli/demo.py:131-154](), [qwen_tts/cli/demo.py:618-630]()

---

