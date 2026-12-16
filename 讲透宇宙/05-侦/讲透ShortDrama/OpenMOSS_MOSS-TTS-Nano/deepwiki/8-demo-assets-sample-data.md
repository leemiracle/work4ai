<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 8 Demo Assets & Sample Data · fetched 2026-11-12 -->

# Demo Assets & Sample Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/audio/jp_2.wav
- assets/demo.jsonl
- assets/images/moss_tts_family.jpeg
- assets/videos/demo_video.mp4

</details>



The `assets/` directory contains the essential data files required for the MOSS-TTS-Nano demonstration environment and web UI. This includes a structured manifest of sample texts, a library of high-quality reference audio files across multiple languages, and visual media for documentation. These assets are primarily consumed by the Gradio-based web interface to provide users with one-click synthesis examples and reference voices for zero-shot cloning.

## Directory Structure

The assets are organized by media type and locale:

*   `assets/demo.jsonl`: The primary configuration file mapping display names to audio files and text prompts [assets/demo.jsonl:1-11]().
*   `assets/audio/`: A collection of WAV files used as reference speakers [assets/audio/jp_2.wav:1]().
    *   `zh_*.wav`: Mandarin Chinese samples (e.g., standard, news, emotional, dialects) [assets/demo.jsonl:1-6]().
    *   `en_*.wav`: English samples (e.g., news, literary, persona-based) [assets/demo.jsonl:7-11]().
    *   `jp_*.wav`: Japanese samples [assets/audio/jp_2.wav:1]().
*   `assets/images/`: Visual assets such as `moss_tts_family.jpeg` [assets/images/moss_tts_family.jpeg:1]().
*   `assets/videos/`: Demonstration media such as `demo_video.mp4` [assets/videos/demo_video.mp4:1]().

## System Interaction Diagram

The following diagram illustrates how the `app.py` server utilizes these assets to populate the frontend and initialize synthesis requests.

**Asset Consumption Flow**
```mermaid
graph TD
    subgraph "Storage_assets_dir"
        ["demo.jsonl"]
        ["audio_wav_files"]
    end

    subgraph "Server_Logic"
        ["app_py_Gradio_Interface"]
        ["synthesize_logic"]
    end

    subgraph "Client_Web_UI"
        ["Dropdown_Selection"]
        ["Audio_Player"]
    end

    ["demo.jsonl"] -->| "Parses_JSONL_Lines" | ["app_py_Gradio_Interface"]
    ["app_py_Gradio_Interface"] -->| "Populates_Examples" | ["Dropdown_Selection"]
    ["Dropdown_Selection"] -->| "User_Selects_Preset" | ["synthesize_logic"]
    ["audio_wav_files"] -->| "Reference_Prompt_Speech" | ["synthesize_logic"]
    ["synthesize_logic"] -->| "Generated_Waveform" | ["Audio_Player"]
```
Sources: [assets/demo.jsonl:1-11](), [assets/audio/jp_2.wav:1]()

## Demo Manifest (demo.jsonl)

The `demo.jsonl` file serves as the registry for the "Demo Examples" section in the web UI. Each line is a JSON object containing:
*   `name`: The display label shown in the UI dropdown, typically including emoji flags (e.g., "🇨🇳 深夜温柔晚安") [assets/demo.jsonl:2]().
*   `role`: The relative path to the reference audio file in `assets/audio/` [assets/demo.jsonl:1]().
*   `text`: The default text prompt associated with that voice, ranging from short greetings to long literary passages [assets/demo.jsonl:1-6]().

For details on the schema and content categories, see [Demo Manifest (demo.jsonl)](#8.1).

Sources: [assets/demo.jsonl:1-11]()

## Audio Sample Library

The `assets/audio/` directory contains the source material for the system's voice cloning capabilities. These files are typically RIFF/WAV containers [assets/audio/jp_2.wav:1](). The library includes diverse speaking styles, such as:
*   **Narrative/News**: Clear, professional delivery (e.g., `en_4.wav` for English News, `zh_10.wav` for Cultural Logic) [assets/demo.jsonl:5,9]().
*   **Emotional/Gentle**: Softer tones for storytelling (e.g., `zh_6.wav` "Late Night Goodnight", `en_3.wav` "A Gentle Reminder") [assets/demo.jsonl:2,10]().
*   **Persona/Dialect**: Specific character voices or regional accents like "Taiwanese accent" (`zh_4.wav`) or "Beijing Hutong chat" (`zh_3.wav`) [assets/demo.jsonl:3,4]().
*   **Celebrity/Style**: Persona-based clones like "Taylor Swift" (`en_7.wav`) or "Yang Mi" (`zh_11.wav`) [assets/demo.jsonl:6,11]().

For details on formats and naming conventions, see [Audio Sample Library](#8.2).

Sources: [assets/demo.jsonl:1-11](), [assets/audio/jp_2.wav:1]()

## Media & Visuals

The codebase includes high-level documentation assets to assist with onboarding and public demonstrations.

| Asset | Path | Description |
| :--- | :--- | :--- |
| **Family Diagram** | `assets/images/moss_tts_family.jpeg` | Visual representation of the MOSS-TTS model family [assets/images/moss_tts_family.jpeg:1](). |
| **Demo Video** | `assets/videos/demo_video.mp4` | A recorded walkthrough of the TTS capabilities and UI features [assets/videos/demo_video.mp4:1](). |

Sources: [assets/images/moss_tts_family.jpeg:1](), [assets/videos/demo_video.mp4:1]()

## Asset Integration in Code

The assets are integrated into the runtime primarily through the web server initialization. The system uses these paths to resolve the `prompt_speech` parameter during a synthesis request.

**Code Entity Relationship**
```mermaid
graph LR
    subgraph "Code_Entities"
        ["app_py"]
        ["NanoTTSService"]
        ["VoicePreset_Dataclass"]
    end

    subgraph "Asset_Entities"
        ["demo_jsonl"]
        ["audio_wav_library"]
    end

    ["demo_jsonl"] -->| "Loaded_into_UI_Examples" | ["app_py"]
    ["app_py"] -->| "Instantiates" | ["VoicePreset_Dataclass"]
    ["audio_wav_library"] -->| "Passed_as_prompt_speech" | ["NanoTTSService"]
    ["NanoTTSService"] -->| "Audio_Tokenizer_Encoding" | ["audio_wav_library"]
```
Sources: [assets/demo.jsonl:1-11](), [assets/audio/jp_2.wav:1]()

---

