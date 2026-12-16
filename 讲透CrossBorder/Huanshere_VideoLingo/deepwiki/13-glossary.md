<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 13 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OneKeyStart.bat](OneKeyStart.bat)
- [README.md](README.md)
- [batch/tasks_setting.xlsx](batch/tasks_setting.xlsx)
- [batch/utils/batch_processor.py](batch/utils/batch_processor.py)
- [batch/utils/settings_check.py](batch/utils/settings_check.py)
- [batch/utils/video_processor.py](batch/utils/video_processor.py)
- [config.yaml](config.yaml)
- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [core/prompts.py](core/prompts.py)
- [core/spacy_utils/load_nlp_model.py](core/spacy_utils/load_nlp_model.py)
- [core/spacy_utils/split_by_comma.py](core/spacy_utils/split_by_comma.py)
- [core/spacy_utils/split_by_connector.py](core/spacy_utils/split_by_connector.py)
- [core/spacy_utils/split_by_mark.py](core/spacy_utils/split_by_mark.py)
- [core/spacy_utils/split_long_by_root.py](core/spacy_utils/split_long_by_root.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [installer.py](installer.py)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)
- [translations/en.json](translations/en.json)
- [translations/zh-CN.json](translations/zh-CN.json)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the VideoLingo project. It serves as a reference for onboarding engineers to understand the internal logic and naming conventions.

## 1. Transcription & ASR Concepts

### WhisperX
The primary Automatic Speech Recognition (ASR) engine used for transcribing audio into text. Unlike standard Whisper, VideoLingo utilizes WhisperX to obtain word-level timestamps and perform forced alignment using phoneme-based models like `wav2vac` [README.md:173-175]().
*   **Local Runtime**: Runs the `large-v3` or `large-v3-turbo` model on the local GPU [config.yaml:28-34]().
*   **Cloud Runtime**: Offloads transcription to the `302.ai` API [config.yaml:33-36]().

### Forced Alignment
The process of synchronizing text with audio by mapping individual words to specific time intervals. VideoLingo uses this to ensure "Netflix-quality" subtitle timing [README.md:20-22](). It is implemented in `whisperX_local.py` and is sensitive to numeric characters which `wav2vac` cannot map [README.md:173-175]().

### Vocal Separation (Demucs)
A preprocessing step that separates vocals from background music/noise to improve transcription accuracy [config.yaml:24-25](). It is particularly recommended for videos with loud soundtracks [README.md:173-175]().

**Transcription Logic Flow**
```mermaid
graph TD
    A["Audio Input"] --> B{"Demucs Enabled?"}
    B -- "Yes" --> C["demucs_vl.py: vocal separation"]
    B -- "No" --> D["_2_asr.py: transcribe"]
    C --> D
    D --> E["whisperX_local.py: Transcription"]
    E --> F["whisperX_local.py: Alignment (wav2vac)"]
    F --> G["output/log/cleaned_chunks.xlsx"]
```
Sources: [README.md:173-180](), [config.yaml:24-34](), [core/asr_backend/whisperX_local.py]().

---

## 2. NLP & Segmentation Terms

### Meaning Split
The process of using a Large Language Model (LLM) to break down long sentences into smaller, semantically coherent segments that fit within subtitle length constraints [core/prompts.py:6-44](). This follows a multi-stage spaCy-based rule split [core/spacy_utils/load_nlp_model.py:31-33]().

### [br] Tag
A specific marker used in LLM prompts to indicate where a subtitle line should be split [core/prompts.py:22-24](). The LLM is instructed to insert `[br]` at natural breaking points like punctuation or conjunctions [core/prompts.py:17-18]().

### Connector Split
A segmentation stage where sentences are split based on linguistic connectors (e.g., "because", "but", "which") using spaCy's dependency parsing [core/spacy_utils/split_by_connector.py:8-18]().

**Segmentation Pipeline**
| Stage | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Mark Split** | `split_by_mark.py` | Splits text by hard punctuation (. ! ?) [core/spacy_utils/split_by_mark.py:10-11](). |
| **Comma Split** | `split_by_comma.py` | Splits long sentences at commas. |
| **Connector Split** | `split_by_connector.py` | Splits at conjunctions using dependency tags [core/spacy_utils/split_by_connector.py:21-67](). |
| **Meaning Split** | `_3_2_split_meaning.py` | Uses LLM to refine splits for readability [core/prompts.py:6-44](). |

Sources: [core/prompts.py:6-44](), [core/spacy_utils/split_by_connector.py:8-83](), [core/spacy_utils/split_by_mark.py:10-59](), [core/spacy_utils/load_nlp_model.py:31-33]().

---

## 3. Translation Workflow

### Translate-Reflect-Adaptation
A three-step translation strategy designed to eliminate "machine translation" stiffness:
1.  **Faithfulness**: Direct translation focusing on accuracy [core/prompts.py:155-173]().
2.  **Expressiveness**: Reflection on the direct translation and generation of a "free" translation for better flow [core/prompts.py:204-208]().
3.  **Adaptation**: Final adjustment for subtitle constraints.

### Terminology Injection
The process of extracting key terms and professional names before translation [core/_4_1_summarize.py](). These terms are then injected into the translation prompts as "Points to Note" to ensure consistency across the video [core/prompts.py:141-142]().

### json_repair
A utility used in `ask_gpt.py` to fix malformed JSON responses from LLMs. This is critical because the pipeline relies on strict JSON formats for data flow between steps [README.md:175-176]().

**Translation Data Flow**
```mermaid
graph LR
    subgraph "core/prompts.py"
        P1["get_summary_prompt"]
        P2["get_prompt_faithfulness"]
        P3["get_prompt_expressiveness"]
    end

    subgraph "Translation Process"
        S1["_4_1_summarize.py: get_summary"]
        S2["_4_2_translate.py: translate_all"]
        GPT["ask_gpt.py: ask_gpt"]
    end

    P1 --> S1
    S1 -->|"terminology.json"| P2
    P2 --> S2
    S2 --> GPT
    GPT -->|"json_repair"| S2
    S2 --> P3
```
Sources: [README.md:26-28](), [core/prompts.py:128-208](), [core/utils/ask_gpt.py](), [core/_4_1_summarize.py]().

---

## 4. Audio & Dubbing Jargon

### Speed Factor
A configuration range (`min`, `accept`, `max`) that determines how much the synthesized audio can be sped up or slowed down to match the original video's timing [config.yaml:123-126]().

### Refer Mode (GPT-SoVITS)
Specific to the GPT-SoVITS TTS engine, defining how reference audio is selected:
*   **Mode 1**: Uses a fixed provided reference audio [translations/en.json:40]().
*   **Mode 2**: Uses the first segment of the original video audio as a reference [translations/en.json:41]().
*   **Mode 3**: Uses the corresponding segment from the original video as a reference for each line (voice cloning) [translations/en.json:42]().

### Dub Chunks
Intermediate audio segments generated for each subtitle line before being merged into the final full audio track. Managed by modules like `_8_2_dub_chunks.py`.

Sources: [config.yaml:123-132](), [translations/en.json:39-43](), [config.yaml:73-74]().

---

## 5. System & Infrastructure

### TaskRunner
A state machine logic (often found in `st.py` or `task_runner.py`) that manages the execution of the pipeline stages. It tracks states such as `idle`, `running`, `paused`, `completed`, `stopped`, and `error` [translations/zh-CN.json:117-124]().

### Idempotency (check_file_exists)
A pattern used throughout the `_step_` modules where the system checks for the existence of output artifacts (e.g., `output/output_sub.mp4`) to decide whether to skip a completed step or resume from a failure.

### uv / OneKeyStart
The recommended environment manager and startup scripts. `uv` handles Python versioning and dependency isolation [README.md:97-119](). `OneKeyStart.bat` provides a single-click entry point for Windows users [OneKeyStart.bat:1-12]().

**System Component Map**
```mermaid
graph TD
    subgraph "User Interface (st.py)"
        UI["Streamlit UI"]
        TR["Task Management Logic"]
    end

    subgraph "Core Pipeline (core/)"
        P1["_2_asr.py"]
        P2["_3_1_split_nlp.py"]
        P3["_4_2_translate.py"]
        P4["_12_dub_to_vid.py"]
    end

    subgraph "Configuration (config_utils.py)"
        C1["load_key()"]
        C2["update_key()"]
    end

    UI --> TR
    TR --> P1 & P2 & P3 & P4
    P1 & P2 & P3 & P4 -.-> C1
    UI -.-> C2
```
Sources: [README.md:97-121](), [OneKeyStart.bat:1-87](), [batch/utils/batch_processor.py:14-23](), [core/utils/config_utils.py:5]().