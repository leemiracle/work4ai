<!-- source: DeepWiki mcp.deepwiki.com · repo index-tts/index-tts · page 6 Examples and Use Cases · fetched 2026-11-19 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli_v2_usage.md](docs/cli_v2_usage.md)
- [examples/batch/auto-output.jsonl](examples/batch/auto-output.jsonl)
- [examples/batch/batch-concat.jsonl](examples/batch/batch-concat.jsonl)
- [examples/batch/concat-audio.jsonl](examples/batch/concat-audio.jsonl)
- [examples/batch/demo.jsonl](examples/batch/demo.jsonl)
- [examples/batch/texts/second.txt](examples/batch/texts/second.txt)
- [examples/cases.jsonl](examples/cases.jsonl)
- [indextts/utils/presets.py](indextts/utils/presets.py)
- [tests/cases.jsonl](tests/cases.jsonl)
- [tests/regression_test.py](tests/regression_test.py)
- [tools/i18n/locale/en_US.json](tools/i18n/locale/en_US.json)
- [tools/i18n/locale/zh_CN.json](tools/i18n/locale/zh_CN.json)

</details>



This page provides practical examples demonstrating how to use IndexTTS2 effectively. It covers the structure of example manifests, batch processing configurations, common usage patterns, and troubleshooting guidance.

For detailed API documentation, see **3.3 Python API Reference**. For advanced emotion control techniques, see **5.1 Emotion Control Methods**.

---

## Example Cases Overview

IndexTTS2 includes a curated collection of example cases in `examples/cases.jsonl`. These examples demonstrate the four emotion control modes and serve as templates for creating custom synthesis scenarios.

### Cases File Structure

The `cases.jsonl` file contains one JSON object per line. These are used by the Web UI to load presets and by developers for regression testing.

**Key Fields in `cases.jsonl`:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `prompt_audio` | string | Yes | Path to speaker reference audio (relative to `examples/`) |
| `text` | string | Yes | Text to synthesize |
| `emo_mode` | integer | Yes | Emotion control mode (0-3) |
| `lang` | string | Optional | Language code (ZH, EN, JA, ES, AR) |
| `emo_audio` | string | Conditional | Path to emotion reference audio (required for mode 1) |
| `emo_weight` | float | Optional | Emotion influence weight (0.0-1.0) |
| `emo_text` | string | Conditional | Emotion description text (for mode 3) |
| `emo_vec_1` to `emo_vec_8` | float | Conditional | Individual 8D emotion vector values (for mode 2) |

Sources: [examples/cases.jsonl:1-14](), [tools/i18n/locale/en_US.json:111]()

---

## Emotion Control Mode Examples

### Mode 0: Emotion from Speaker Audio
The simplest mode where emotion is derived directly from the speaker reference audio.

**System Flow (Mode 0)**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserText["'Translate for me...'"]
        VoiceFile["'voice_01.wav'"]
    end

    subgraph "Code Entity Space"
        CLIV2["indextts/cli_v2.py:main()"]
        InferV2["indextts/infer_v2.py:IndexTTS2.infer()"]
        GPT["indextts/gpt/model_v2.py:UnifiedVoice"]
        
        UserText --> CLIV2
        VoiceFile --> CLIV2
        CLIV2 -->|"spk_audio_prompt"| InferV2
        InferV2 -->|"emo_mode=0"| GPT
    end
    
    Output["hello.wav"]
    GPT --> Output
```

**CLI Example:**
```bash
indextts2 synth --text "Hello world" --voice examples/voice_01.wav --output out.wav
```
Sources: [docs/cli_v2_usage.md:239-240](), [examples/cases.jsonl:3]()

### Mode 1: Emotion from Reference Audio
Provides an additional audio file to control the emotional expression while maintaining the speaker's voice characteristics.

**JSONL Entry:**
```json
{"prompt_audio": "voice_07.wav", "emo_mode": 1, "lang": "ZH", "text": "你看看你，对我还有没有一点父子之间的信任了。", "emo_audio": "emo_hate.wav", "emo_weight": 0.65}
```
Sources: [examples/cases.jsonl:10]()

### Mode 2: Emotion from Vector Control
Provides fine-grained control through an 8-dimensional emotion vector. The sum of vectors should not exceed **1.5**.

**8D Emotion Vector Mapping:**
1. Happy (`emo_vec_1`) | 2. Angry (`emo_vec_2`) | 3. Sad (`emo_vec_3`) | 4. Afraid (`emo_vec_4`) | 5. Disgusted (`emo_vec_5`) | 6. Melancholic (`emo_vec_6`) | 7. Surprised (`emo_vec_7`) | 8. Calm (`emo_vec_8`)

**CLI Example:**
```bash
indextts2 synth --text "Vector test" --voice voice.wav --emotion-vector 0,0,0.8,0,0,0,0,0 --output out.wav
```
Sources: [tools/i18n/locale/en_US.json:11-22](), [docs/cli_v2_usage.md:302-306]()

---

## Batch Processing Manifests

IndexTTS2 supports batch processing via JSON Lines (`.jsonl`) manifests. This is handled by the `batch` and `concat` subcommands.

### Batch Synthesis (`indextts2 batch`)
Used to generate multiple independent audio files or a single concatenated file from a list of prompts.

**Manifest Example (`examples/batch/demo.jsonl`):**
```json
{"text": "First segment.", "output": "out/001.wav"}
{"text_file": "texts/second.txt", "emotion_audio": "../emo_sad.wav", "output": "out/002.wav"}
{"text": "Third segment.", "emotion_vector": [0, 0, 0.6, 0, 0, 0, 0, 0], "output": "out/003.wav"}
```
Sources: [examples/batch/demo.jsonl:1-5](), [docs/cli_v2_usage.md:14]()

### Audio Concatenation (`indextts2 concat`)
Used to join existing WAV files with specific silence intervals.

**Manifest Example (`examples/batch/concat-audio.jsonl`):**
```json
{"audio": "../emo_hate.wav", "silence_after_ms": 300}
{"audio": "../emo_sad.wav", "silence_after_ms": 500}
```
Sources: [examples/batch/concat-audio.jsonl:1-3]()

---

## Preset Management

The Web UI uses a preset system to save and reload complex configurations. Presets are stored in `outputs/presets/<name>/` and include a `preset.json` file along with local copies of reference audio.

**Preset Logic Flow**
```mermaid
graph TD
    subgraph "UI Interaction"
        SaveBtn["Save Preset Button"]
        LoadBtn["Load Preset Button"]
    end

    subgraph "Code Entity Space"
        Utils["indextts/utils/presets.py"]
        SaveFunc["save_preset()"]
        LoadFunc["load_preset()"]
        Storage["outputs/presets/NAME/preset.json"]
    end

    SaveBtn --> SaveFunc
    SaveFunc --> Storage
    LoadBtn --> LoadFunc
    Storage --> LoadFunc
    LoadFunc -->|"Dict Config"| Utils
```

Sources: [indextts/utils/presets.py:4-18](), [tools/i18n/locale/en_US.json:69-82]()

---

## Parameter Recommendations

| Parameter | Recommended Range | Purpose |
|-----------|-------------------|---------|
| `max_text_tokens_per_segment` | 80 - 200 | Balancing VRAM usage and speech coherence. |
| `duration_factor` | 0.5 - 2.0 | Controls speech speed (1.0 is normal). |
| `emo_weight` | 0.6 - 0.8 | Optimal balance between speaker identity and emotion. |
| `emotion_vector_sum` | <= 1.5 | Stability limit for the acoustic model. |

Sources: [tools/i18n/locale/en_US.json:22-36](), [examples/cases.jsonl:5-13]()

---

## Troubleshooting Tips

1.  **Missing Model Files**: Run `indextts2 check` to verify that all required files (e.g., `gpt.pth`, `s2mel.pth`, `bpe.model`) are in the model directory.
    *   Sources: [docs/cli_v2_usage.md:120-136](), [docs/cli_v2_usage.md:204]()
2.  **Output Overwrite**: The CLI defaults to safety. Use `--force` to overwrite existing files.
    *   Sources: [docs/cli_v2_usage.md:270-274]()
3.  **Invalid Emotion Vector**: If audio sounds distorted, check if the sum of your emotion vector exceeds 1.5.
    *   Sources: [tools/i18n/locale/en_US.json:22]()
4.  **Path Issues**: When using batch JSONL, paths for `prompt_audio` or `emo_audio` are relative to the directory containing the JSONL file unless they are absolute.
    *   Sources: [indextts/utils/presets.py:137-140]()

---

