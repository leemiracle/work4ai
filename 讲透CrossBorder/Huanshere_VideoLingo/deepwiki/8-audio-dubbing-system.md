<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 8 Audio Dubbing System · fetched 2026-11-17 -->

# Audio Dubbing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_10_gen_audio.py](core/_10_gen_audio.py)
- [core/_11_merge_audio.py](core/_11_merge_audio.py)
- [core/tts_backend/tts_main.py](core/tts_backend/tts_main.py)

</details>



The Audio Dubbing System in VideoLingo transforms translated text into synthesized speech that matches the original video's pacing and style. This system handles the entire lifecycle of a voiceover, from preparing synthesis tasks to final video muxing.

For information about subtitle generation and formatting without audio, see [Subtitle Generation and Formatting](#7).

## Overview

The Audio Dubbing System takes translated text segments, converts them to speech using configurable TTS engines, adjusts their timing to match the original video's pacing, and merges them into a complete dubbed audio track.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TRANS_SRT["output/trans.srt"]
        CLEAN_TXT["Cleaned Text"]
    end

    subgraph "Code Entity Space"
        GEN_TASK["_8_1_audio_task.py: gen_audio_task_main()"]
        TTS_MAIN["tts_main.py: tts_main()"]
        GEN_AUDIO["_10_gen_audio.py: generate_tts_audio()"]
        MERGE_AUDIO["_11_merge_audio.py: merge_full_audio()"]
    end

    subgraph "Audio Artifacts"
        AUDIO_TMP["output/audio/tmp/*.wav"]
        AUDIO_SEGS["output/audio/segments/*.wav"]
        DUB_MP3["output/dub.mp3"]
    end

    TRANS_SRT --> GEN_TASK
    GEN_TASK --> CLEAN_TXT
    CLEAN_TXT --> TTS_MAIN
    TTS_MAIN --> GEN_AUDIO
    GEN_AUDIO --> AUDIO_TMP
    AUDIO_TMP --> MERGE_AUDIO
    MERGE_AUDIO --> AUDIO_SEGS
    MERGE_AUDIO --> DUB_MP3
```

Sources: [core/tts_backend/tts_main.py:25-33](), [core/_10_gen_audio.py:76-123](), [core/_11_merge_audio.py:100-130]()

## Audio Task Preparation

Before synthesis, the system prepares a structured task list in `_8_1_audio_task.xlsx`. This involves parsing the translated SRT and ensuring each segment meets requirements for natural speech.

1.  **Text Cleaning**: The `clean_text_for_tts` function removes problematic characters like `&`, `®`, and `™` [core/tts_backend/tts_main.py:18-23]().
2.  **Short Text Handling**: If text is empty or a single character, the system generates 100ms of silence to avoid TTS engine bugs [core/tts_backend/tts_main.py:27-33]().
3.  **Duration Constraints**: The system calculates the gap between sentences and total available duration to determine if speed adjustment is necessary [core/_10_gen_audio.py:125-146]().

Sources: [core/tts_backend/tts_main.py:18-33](), [core/_10_gen_audio.py:125-147]()

## TTS Methods and Configuration

VideoLingo supports a wide array of TTS backends, dispatched through a central logic in `tts_main.py`. The system includes a retry mechanism that can even ask an LLM to "correct" text if synthesis fails repeatedly [core/tts_backend/tts_main.py:43-48]().

For detailed configuration of each backend, see [TTS Methods and Configuration](#8.1).

### Dispatch Logic
The `tts_main` function routes requests based on the `tts_method` key in the configuration [core/tts_backend/tts_main.py:40-66]().

| Backend | Function Name | File Reference |
| :--- | :--- | :--- |
| **OpenAI** | `openai_tts` | [core/tts_backend/openai_tts.py]() |
| **Azure** | `azure_tts` | [core/tts_backend/azure_tts.py]() |
| **Fish TTS** | `fish_tts` | [core/tts_backend/fish_tts.py]() |
| **SiliconFlow Fish** | `siliconflow_fish_tts_for_videolingo` | [core/tts_backend/sf_fishtts.py]() |
| **SiliconFlow CosyVoice2** | `cosyvoice_tts_for_videolingo` | [core/tts_backend/sf_cosyvoice2.py]() |
| **Edge TTS** | `edge_tts` | [core/tts_backend/edge_tts.py]() |
| **GPT-SoVITS** | `gpt_sovits_tts_for_videolingo` | [core/tts_backend/gpt_sovits_tts.py]() |
| **302.ai F5TTS** | `f5_tts_for_videolingo` | [core/tts_backend/_302_f5tts.py]() |
| **Custom** | `custom_tts` | [core/tts_backend/custom_tts.py]() |

Sources: [core/tts_backend/tts_main.py:49-66]()

## Audio Processing and Merging

Once individual audio chunks are synthesized, they are processed to fit the video's timeline. This involves speed adjustment and final merging. For details, see [Audio Processing and Merging](#8.2).

### Speed Adjustment
If synthesized audio is too long for its time slot, `adjust_audio_speed` uses FFmpeg's `atempo` filter to speed up the clip [core/_10_gen_audio.py:30-38](). It includes logic to trim minor duration overflows (up to 0.1s) for short clips [core/_10_gen_audio.py:48-53]().

### Merging and Final Integration
1.  **Segment Merging**: `merge_audio_segments` iterates through the task list, adding calculated silence between segments based on `new_sub_times` [core/_11_merge_audio.py:54-84]().
2.  **Audio Normalization**: The final merged track is exported as a mono MP3 at 16kHz and 64kbps [core/_11_merge_audio.py:126-127]().
3.  **Video Muxing**: The final step, `_12_dub_to_vid.py`, combines this audio with the original video stream.

```mermaid
graph LR
    subgraph "Merging Pipeline"
        direction LR
        SEG["Segments (.wav)"] --> PROC["process_audio_segment()"]
        PROC --> SILENCE["Add Silence Gaps"]
        SILENCE --> MERGE["merge_audio_segments()"]
        MERGE --> EXPORT["Export dub.mp3"]
    end

    subgraph "Entities"
        P_SEG["_11_merge_audio.py: process_audio_segment"]
        M_SEG["_11_merge_audio.py: merge_audio_segments"]
        D_VOCAL["DUB_VOCAL_FILE (output/dub.mp3)"]
    end

    PROC --- P_SEG
    MERGE --- M_SEG
    EXPORT --- D_VOCAL
```

Sources: [core/_10_gen_audio.py:30-63](), [core/_11_merge_audio.py:54-129]()

## Reference Audio Extraction
For voice-cloning backends (like GPT-SoVITS or F5TTS), the system extracts reference audio from the original video to maintain vocal consistency. This is handled by `_9_refer_audio.py`, which isolates clean vocal samples from the source.

Sources: [core/_9_refer_audio.py]()

---

