<!-- source: DeepWiki mcp.deepwiki.com · repo jhj0517/Whisper-WebUI · page 5 Translation System · fetched 2026-11-25 -->

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [modules/translation/deepl_api.py](modules/translation/deepl_api.py)
- [modules/translation/nllb_inference.py](modules/translation/nllb_inference.py)
- [modules/translation/translation_base.py](modules/translation/translation_base.py)

</details>



## Purpose and Scope

The Translation System provides subtitle translation capabilities through both local machine learning models and cloud-based APIs. It translates subtitle files (SRT, WebVTT, TXT, LRC) from source to target languages while preserving timing information and format.

This page covers the translation architecture, language code mappings, file processing workflows, and parameter management. For information about the transcription pipeline that generates the subtitles to be translated, see [Transcription Pipeline](#3). For details on the NLLB-specific implementation, see [NLLB Translation](#5.1). For DeepL API integration, see [DeepL API Integration](#5.2).

**Sources:** [app.py:1-373](), [modules/translation/translation_base.py:1-187]()

---

## Architecture Overview

The translation system implements a dual-provider architecture supporting both local model-based translation (NLLB) and cloud API-based translation (DeepL).

### Translation Provider Architecture

```mermaid
graph TB
    subgraph "UI Layer [app.py:197-270]"
        T2T_TAB["T2T Translation Tab"]
        DEEPL_TAB["DeepL API Sub-Tab"]
        NLLB_TAB["NLLB Sub-Tab"]
    end
    
    subgraph "Translation Providers"
        TRANS_BASE["TranslationBase<br/>[translation_base.py:16-187]<br/>Abstract Interface"]
        NLLB_INF["NLLBInference<br/>[nllb_inference.py:9-83]<br/>Extends TranslationBase"]
        DEEPL_API["DeepLAPI<br/>[deepl_api.py:87-218]<br/>Standalone Implementation"]
    end
    
    subgraph "Core Methods"
        TRANSLATE_FILE["translate_file()<br/>Process subtitle files"]
        TRANSLATE["translate()<br/>Translate text"]
        UPDATE_MODEL["update_model()<br/>Load/switch models"]
        OFFLOAD["offload()<br/>Free memory"]
    end
    
    subgraph "Storage"
        NLLB_MODELS["NLLB_MODELS_DIR<br/>models/nllb/"]
        TRANSLATION_OUTPUT["TRANSLATION_OUTPUT_DIR<br/>outputs/translations/"]
        DEFAULT_PARAMS["default_parameters.yaml<br/>Cached parameters"]
    end
    
    T2T_TAB --> DEEPL_TAB
    T2T_TAB --> NLLB_TAB
    
    DEEPL_TAB --> DEEPL_API
    NLLB_TAB --> NLLB_INF
    
    NLLB_INF --> TRANS_BASE
    
    TRANS_BASE --> TRANSLATE_FILE
    TRANS_BASE --> OFFLOAD
    NLLB_INF --> TRANSLATE
    NLLB_INF --> UPDATE_MODEL
    DEEPL_API --> TRANSLATE_FILE
    
    NLLB_INF --> NLLB_MODELS
    NLLB_INF --> TRANSLATION_OUTPUT
    DEEPL_API --> TRANSLATION_OUTPUT
    
    TRANS_BASE --> DEFAULT_PARAMS
    DEEPL_API --> DEFAULT_PARAMS
    
    style TRANS_BASE fill:#f9f9f9
    style NLLB_INF fill:#f9f9f9
    style DEEPL_API fill:#f9f9f9
```

**Sources:** [app.py:37-43](), [modules/translation/translation_base.py:16-27](), [modules/translation/nllb_inference.py:9-22](), [modules/translation/deepl_api.py:87-95]()

---

## TranslationBase Abstract Interface

The `TranslationBase` class at [modules/translation/translation_base.py:16-187]() defines the abstract interface for translation implementations. Only `NLLBInference` extends this base class; `DeepLAPI` implements a similar interface independently.

### Class Structure

| Component | Type | Description |
|-----------|------|-------------|
| `model` | Any | Translation model instance |
| `model_dir` | str | Directory for cached models |
| `output_dir` | str | Directory for translated output files |
| `current_model_size` | str | Currently loaded model identifier |
| `device` | str | Compute device (cuda/xpu/mps/cpu) |

### Abstract Methods

```python
# Must be implemented by subclasses
translate(text: str, max_length: int) -> str
update_model(model_size: str, src_lang: str, tgt_lang: str, progress: gr.Progress)
```

**Sources:** [modules/translation/translation_base.py:16-44]()

### Concrete Methods

#### translate_file()

The `translate_file()` method at [modules/translation/translation_base.py:46-131]() orchestrates the complete file translation workflow:

```mermaid
flowchart TD
    START["translate_file()<br/>[translation_base.py:46]"] --> CACHE["cache_parameters()<br/>[translation_base.py:167-186]<br/>Save params to YAML"]
    CACHE --> UPDATE["update_model()<br/>Load/switch model"]
    UPDATE --> LOOP_FILES["Loop through fileobjs"]
    
    LOOP_FILES --> GET_WRITER["get_writer(file_ext, output_dir)<br/>Create format-specific writer"]
    GET_WRITER --> TO_SEGMENTS["writer.to_segments(fileobj)<br/>Parse subtitle segments"]
    TO_SEGMENTS --> LOOP_SEG["Loop through segments"]
    
    LOOP_SEG --> TRANSLATE["translate(segment.text, max_length)<br/>Translate single text"]
    TRANSLATE --> UPDATE_SEG["Update segment.text"]
    UPDATE_SEG --> NEXT_SEG{More segments?}
    NEXT_SEG -->|Yes| LOOP_SEG
    NEXT_SEG -->|No| GENERATE["generate_file()<br/>Write translated file"]
    
    GENERATE --> NEXT_FILE{More files?}
    NEXT_FILE -->|Yes| LOOP_FILES
    NEXT_FILE -->|No| CONCAT["Concatenate results"]
    CONCAT --> OFFLOAD["offload()<br/>[translation_base.py:143-155]<br/>Free memory"]
    OFFLOAD --> RETURN["Return [gr_str, output_paths]"]
```

**Parameters:**
- `fileobjs`: List of subtitle file paths from `gr.Files()`
- `model_size`: Model identifier (e.g., "facebook/nllb-200-3.3B")
- `src_lang`: Source language code
- `tgt_lang`: Target language code
- `max_length`: Maximum tokens per translation batch
- `add_timestamp`: Whether to append timestamp to output filename
- `progress`: Gradio progress indicator

**Sources:** [modules/translation/translation_base.py:46-131]()

#### Device Detection and Offloading

The `get_device()` method at [modules/translation/translation_base.py:132-141]() detects available compute devices:

```python
# Priority order: cuda > xpu > mps > cpu
if torch.cuda.is_available(): return "cuda"
if torch.xpu.is_available(): return "xpu"  # Intel XPU
if torch.backends.mps.is_available(): return "mps"  # Apple Metal
return "cpu"
```

The `offload()` method at [modules/translation/translation_base.py:143-155]() releases model memory:
- Deletes the model instance
- Clears device-specific caches (`torch.cuda.empty_cache()`, `torch.xpu.empty_cache()`)
- Resets memory statistics
- Runs garbage collection

**Sources:** [modules/translation/translation_base.py:132-155]()

---

## Language Code Systems

The translation system uses different language code standards for NLLB and DeepL, requiring mapping between user-facing names and internal codes.

### NLLB Language Codes

NLLB uses BCP-47 style codes with script identifiers. The `NLLB_AVAILABLE_LANGS` dictionary at [modules/translation/nllb_inference.py:85-290]() defines 200+ language mappings:

| Display Name | NLLB Code | Script |
|-------------|-----------|---------|
| English | `eng_Latn` | Latin |
| Japanese | `jpn_Jpan` | Japanese |
| Chinese (Simplified) | `zho_Hans` | Simplified Han |
| Chinese (Traditional) | `zho_Hant` | Traditional Han |
| Korean | `kor_Hang` | Hangul |
| Modern Standard Arabic | `arb_Arab` | Arabic |
| Acehnese (Arabic script) | `ace_Arab` | Arabic |
| Acehnese (Latin script) | `ace_Latn` | Latin |

The `validate_language()` function at [modules/translation/nllb_inference.py:40-48]() handles language code resolution:
- Accepts display names (keys) or NLLB codes (values)
- Returns the NLLB code for use with the model
- Raises `ValueError` for unsupported languages

**Sources:** [modules/translation/nllb_inference.py:85-290](), [modules/translation/nllb_inference.py:40-48]()

### DeepL Language Codes

DeepL uses ISO 639-1 codes with optional regional variants. Two separate dictionaries define available languages:

**Target Languages** ([modules/translation/deepl_api.py:17-51]()):
- 30+ languages including regional variants
- Examples: `EN-US`, `EN-GB`, `PT-BR`, `PT-PT`
- Used for translation output

**Source Languages** ([modules/translation/deepl_api.py:53-84]()):
- Includes `AUTOMATIC_DETECTION` option (value: `None`)
- Slightly different set than target languages
- Examples: `PT` (all Portuguese varieties) vs target's `PT-BR`/`PT-PT`

**Sources:** [modules/translation/deepl_api.py:17-84]()

### Language Code Caching

The `cache_parameters()` method validates and stores language codes in `default_parameters.yaml`:

```python
# For NLLB [translation_base.py:167-186]
def validate_lang(lang: str):
    if lang in list(nllb.NLLB_AVAILABLE_LANGS.values()):
        # Convert from NLLB code back to display name
        flipped = {value: key for key, value in nllb.NLLB_AVAILABLE_LANGS.items()}
        return flipped[lang]
    return lang  # Already a display name
```

This ensures the YAML stores display names rather than internal codes for readability.

**Sources:** [modules/translation/translation_base.py:167-186](), [modules/translation/deepl_api.py:203-217]()

---

## File Processing Workflow

Both translation implementations follow similar file processing patterns, though with different translation backends.

### Translation File Processing Flow

```mermaid
sequenceDiagram
    participant UI as "Gradio UI<br/>[app.py:197-270]"
    participant IMPL as "Translation Implementation<br/>(NLLB or DeepL)"
    participant WRITER as "SubtitleWriter<br/>[subtitle_manager.py]"
    participant FILE as "File System"
    
    UI->>IMPL: translate_file(fileobjs, params)
    IMPL->>IMPL: cache_parameters()
    IMPL->>IMPL: update_model() / setup API
    
    loop For each file
        IMPL->>WRITER: get_writer(file_ext, output_dir)
        WRITER-->>IMPL: Writer instance
        IMPL->>WRITER: to_segments(file_path)
        WRITER-->>IMPL: List[Segment]
        
        loop For each segment
            IMPL->>IMPL: translate(segment.text)
            IMPL->>IMPL: Update segment.text
        end
        
        IMPL->>WRITER: generate_file(output_dir, file_name, format, segments)
        WRITER->>FILE: Write translated file
        WRITER-->>IMPL: (subtitle_text, file_path)
    end
    
    IMPL->>IMPL: offload()
    IMPL-->>UI: [result_text, output_paths]
```

**Sources:** [modules/translation/translation_base.py:46-131](), [modules/translation/deepl_api.py:97-174]()

### Segment Structure

Subtitle segments maintain timing and text information during translation:

```python
# Segment attributes used during translation
segment.start      # Start time (seconds)
segment.end        # End time (seconds)  
segment.text       # Text content (modified during translation)
segment.words      # Optional word-level timing (preserved)
```

The translation process:
1. Parses segments using format-specific writers (SRT, WebVTT, etc.)
2. Translates only the `text` field
3. Preserves timing information (`start`, `end`, `words`)
4. Writes back to the same format with translated text

**Sources:** [modules/translation/translation_base.py:96-112]()

### Batch Processing Differences

**NLLB** processes segments individually:
- Each segment translated separately via `translate(segment.text, max_length)` at [modules/translation/translation_base.py:103]()
- Progress updated per segment

**DeepL** processes segments in batches:
- Groups up to 50 segments per API request at [modules/translation/deepl_api.py:147-154]()
- Reduces API calls and improves throughput
- Configurable via `self.max_text_batch_size` at [modules/translation/deepl_api.py:92]()

**Sources:** [modules/translation/translation_base.py:101-104](), [modules/translation/deepl_api.py:147-154]()

---

## Parameter Management

### Parameter Caching

Both implementations cache user parameters to `default_parameters.yaml` for persistence across sessions. The YAML structure:

```yaml
translation:
  add_timestamp: true
  deepl:
    api_key: "your-api-key-here"
    is_pro: false
    source_lang: "Auto-Detect"
    target_lang: "English"
  nllb:
    model_size: "facebook/nllb-200-distilled-600M"
    source_lang: "English"
    target_lang: "Japanese"
    max_length: 200
```

### Caching Implementation

**TranslationBase.cache_parameters()** at [modules/translation/translation_base.py:167-186]():
- Loads existing YAML configuration
- Updates `translation.nllb` section with provided parameters
- Validates language codes (converts NLLB codes to display names if needed)
- Saves updated configuration back to disk

**DeepLAPI.cache_parameters()** at [modules/translation/deepl_api.py:203-217]():
- Similar pattern for `translation.deepl` section
- Stores API key (sensitive data stored in YAML)
- Stores Pro user flag and language preferences

**Sources:** [modules/translation/translation_base.py:167-186](), [modules/translation/deepl_api.py:203-217]()

### Parameter Loading in UI

The UI loads default parameters at application startup [app.py:45]():

```python
self.default_params = load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)
```

These defaults populate Gradio components:

| Component | Parameter Path | Code Reference |
|-----------|---------------|----------------|
| NLLB Model | `translation.nllb.model_size` | [app.py:238]() |
| NLLB Source Lang | `translation.nllb.source_lang` | [app.py:241]() |
| NLLB Target Lang | `translation.nllb.target_lang` | [app.py:244]() |
| NLLB Max Length | `translation.nllb.max_length` | [app.py:247]() |
| DeepL API Key | `translation.deepl.api_key` | [app.py:204]() |
| DeepL Source Lang | `translation.deepl.source_lang` | [app.py:207]() |
| DeepL Target Lang | `translation.deepl.target_lang` | [app.py:211]() |
| DeepL Pro Flag | `translation.deepl.is_pro` | [app.py:214]() |
| Add Timestamp | `translation.add_timestamp` | [app.py:216, 250]() |

**Sources:** [app.py:99-102](), [app.py:197-270]()

---

## Device Management and Resource Handling

### Device Selection

Translation implementations automatically select the best available compute device:

```mermaid
graph TD
    START["get_device()<br/>[translation_base.py:132]"] --> CHECK_CUDA{"torch.cuda<br/>available?"}
    CHECK_CUDA -->|Yes| CUDA["Return 'cuda'"]
    CHECK_CUDA -->|No| CHECK_XPU{"torch.xpu<br/>available?"}
    CHECK_XPU -->|Yes| XPU["Return 'xpu'<br/>(Intel GPU)"]
    CHECK_XPU -->|No| CHECK_MPS{"torch.backends.mps<br/>available?"}
    CHECK_MPS -->|Yes| MPS["Return 'mps'<br/>(Apple Metal)"]
    CHECK_MPS -->|No| CPU["Return 'cpu'"]
```

The device is assigned during initialization:
- **NLLBInference**: Device set at [modules/translation/translation_base.py:28]() and used in pipeline creation at [modules/translation/nllb_inference.py:67]()
- **DeepL**: Device not applicable (cloud API)

**Sources:** [modules/translation/translation_base.py:132-141](), [modules/translation/nllb_inference.py:62-67]()

### Model Offloading

The `offload()` method at [modules/translation/translation_base.py:143-155]() ensures proper resource cleanup:

**Step 1: Delete Model**
```python
if self.model is not None:
    del self.model
    self.model = None
```

**Step 2: Device-Specific Cache Clearing**
```python
if self.device == "cuda":
    torch.cuda.empty_cache()
    torch.cuda.reset_max_memory_allocated()
elif self.device == "xpu":
    torch.xpu.empty_cache()
    torch.xpu.reset_accumulated_memory_stats()
    torch.xpu.reset_peak_memory_stats()
```

**Step 3: Garbage Collection**
```python
gc.collect()
```

**Offloading Trigger Points:**
- After `translate_file()` completes (success or failure) via `finally` block at [modules/translation/translation_base.py:130]()
- Not called for DeepL (no models to offload)

**Sources:** [modules/translation/translation_base.py:143-155](), [modules/translation/translation_base.py:126-130]()

---

## UI Integration

The translation UI is implemented as the "T2T Translation" tab at [app.py:197-270]() with two sub-tabs for different providers.

### UI Component Structure

```mermaid
graph TB
    subgraph "T2T Translation Tab [app.py:197]"
        FILE_INPUT["file_subs<br/>gr.Files<br/>Subtitle file upload<br/>[app.py:199]"]
        
        subgraph "DeepL API Sub-Tab [app.py:201]"
            DEEPL_KEY["tb_api_key<br/>gr.Textbox<br/>[app.py:203]"]
            DEEPL_SRC["dd_source_lang<br/>gr.Dropdown<br/>[app.py:206]"]
            DEEPL_TGT["dd_target_lang<br/>gr.Dropdown<br/>[app.py:210]"]
            DEEPL_PRO["cb_is_pro<br/>gr.Checkbox<br/>[app.py:214]"]
            DEEPL_TS["cb_timestamp<br/>gr.Checkbox<br/>[app.py:216]"]
            DEEPL_BTN["btn_run<br/>TRANSLATE SUBTITLE FILE<br/>[app.py:220]"]
        end
        
        subgraph "NLLB Sub-Tab [app.py:236]"
            NLLB_MODEL["dd_model_size<br/>gr.Dropdown<br/>[app.py:238]"]
            NLLB_SRC["dd_source_lang<br/>gr.Dropdown<br/>[app.py:240]"]
            NLLB_TGT["dd_target_lang<br/>gr.Dropdown<br/>[app.py:243]"]
            NLLB_MAX["nb_max_length<br/>gr.Number<br/>[app.py:247]"]
            NLLB_TS["cb_timestamp<br/>gr.Checkbox<br/>[app.py:250]"]
            NLLB_BTN["btn_run<br/>TRANSLATE SUBTITLE FILE<br/>[app.py:254]"]
            NLLB_VRAM["md_vram_table<br/>gr.HTML<br/>VRAM requirements<br/>[app.py:260]"]
        end
        
        OUTPUT["tb_indicator<br/>gr.Textbox<br/>Status output"]
        FILES["files_subtitles<br/>gr.Files<br/>Download links"]
        FOLDER["btn_openfolder<br/>Open output folder"]
    end
    
    FILE_INPUT --> DEEPL_BTN
    FILE_INPUT --> NLLB_BTN
    
    DEEPL_BTN --> DEEPL_API_CALL["self.deepl_api.translate_deepl()<br/>[app.py:226]"]
    NLLB_BTN --> NLLB_CALL["self.nllb_inf.translate_file()<br/>[app.py:262]"]
    
    DEEPL_API_CALL --> OUTPUT
    DEEPL_API_CALL --> FILES
    NLLB_CALL --> OUTPUT
    NLLB_CALL --> FILES
    
    FOLDER --> OPEN_FOLDER["outputs/translations/<br/>[app.py:232, 268]"]
```

**Sources:** [app.py:197-270]()

### Instance Initialization

Translation instances are created during application startup at [app.py:37-43]():

```python
self.nllb_inf = NLLBInference(
    model_dir=self.args.nllb_model_dir,
    output_dir=os.path.join(self.args.output_dir, "translations")
)
self.deepl_api = DeepLAPI(
    output_dir=os.path.join(self.args.output_dir, "translations")
)
```

Default directory paths from [modules/utils/paths.py]():
- `nllb_model_dir`: `models/nllb/`
- Output directory: `outputs/translations/`

**Sources:** [app.py:37-43]()

### Button Click Handlers

**DeepL Translation** at [app.py:226-229]():
```python
btn_run.click(
    fn=self.deepl_api.translate_deepl,
    inputs=[tb_api_key, file_subs, dd_source_lang, dd_target_lang, cb_is_pro, cb_timestamp],
    outputs=[tb_indicator, files_subtitles]
)
```

**NLLB Translation** at [app.py:262-265]():
```python
btn_run.click(
    fn=self.nllb_inf.translate_file,
    inputs=[file_subs, dd_model_size, dd_source_lang, dd_target_lang, nb_max_length, cb_timestamp],
    outputs=[tb_indicator, files_subtitles]
)
```

Both handlers return:
1. Status text for `tb_indicator` (includes preview of translated content)
2. List of file paths for `files_subtitles` (downloadable outputs)

**Sources:** [app.py:226-229](), [app.py:262-265]()

### Output Folder Access

Both sub-tabs provide folder open buttons at [app.py:231-234]() and [app.py:267-270]():

```python
btn_openfolder.click(
    fn=lambda: self.open_folder(os.path.join(self.args.output_dir, "translations")),
    inputs=None,
    outputs=None
)
```

The `open_folder()` method at [app.py:324-330]() opens the file explorer to the translations directory or creates it if missing.

**Sources:** [app.py:231-234](), [app.py:267-270](), [app.py:324-330]()

---

