<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 7 Subtitle Generation and Formatting · fetched 2026-11-17 -->

# Subtitle Generation and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/_12_dub_to_vid.py](core/_12_dub_to_vid.py)
- [core/_4_1_summarize.py](core/_4_1_summarize.py)
- [core/_5_split_sub.py](core/_5_split_sub.py)
- [core/_6_gen_sub.py](core/_6_gen_sub.py)
- [core/_7_sub_into_vid.py](core/_7_sub_into_vid.py)
- [core/prompts.py](core/prompts.py)
- [core/utils/ask_gpt.py](core/utils/ask_gpt.py)

</details>



## Purpose and Scope

This document details the subtitle generation and formatting system in VideoLingo. It covers the splitting of subtitles for readability, timeline alignment between transcribed text and translations, and the final merging of subtitles into video files. The system ensures "Netflix-quality" standards by balancing character length, display duration, and visual formatting.

## Subtitle Splitting and CJK Weighting

Before generation, subtitles are analyzed for length. If a translation or source line exceeds the maximum allowed length, it is split into multiple parts using LLM-based semantic splitting.

### Character Length Calculation
VideoLingo uses a weighted calculation in `calc_len` to account for the visual density of different scripts. CJK (Chinese, Japanese, Korean) characters are given higher weights because they occupy more visual space per character compared to Latin scripts.

| Character Type | Weight | Range/Condition |
| :--- | :--- | :--- |
| Chinese and Japanese | 1.75 | `0x4E00-0x9FFF`, `0x3040-0x30FF` |
| Korean | 1.5 | `0xAC00-0xD7A3`, `0x1100-0x11FF` |
| Thai | 1.0 | `0x0E00-0x0E7F` |
| Full-width symbols | 1.75 | `0xFF01-0xFF5E` |
| English and half-width symbols | 1.0 | Default |

Sources: [core/_5_split_sub.py:16-31]()

### Semantic Splitting Logic
The `split_for_sub_main` function orchestrates the splitting process. It attempts to split lines up to 3 times to meet length requirements defined in `config.yaml` (`max_length` and `target_multiplier`). It uses `split_sentence` to determine natural break points via LLM and `align_subs` to ensure the translation is split at the same semantic point as the source.

Sources: [core/_5_split_sub.py:96-129](), [core/_5_split_sub.py:61-94](), [core/_5_split_sub.py:33-59]()

## Timestamp Alignment Process

The alignment system synchronizes word-level timestamps from WhisperX with sentence-level translations. This ensures that subtitles appear precisely when the words are spoken.

### Alignment Workflow
The `get_sentence_timestamps` function builds a position mapping from the raw transcript and matches the cleaned sentences against it using a sliding window approach.

```mermaid
graph TD
    subgraph "Code Entity: _6_gen_sub.py"
        A["get_sentence_timestamps()"] --> B["remove_punctuation()"]
        B --> C["Build full_words_str & position_to_word_idx"]
        C --> D["Sliding Window Match (clean_sentence)"]
        D --> E["Extract start/end_word_idx"]
        F["align_timestamp()"] --> A
        F --> G["convert_to_srt_format()"]
    end
    
    subgraph "Natural Language Space"
        H["Cleaned Sentences (_5_split_sub.xlsx)"]
        I["Word-level Transcripts (_2_cleaned_chunks.xlsx)"]
    end

    H --> F
    I --> F
```

Sources: [core/_6_gen_sub.py:59-101](), [core/_6_gen_sub.py:103-141]()

### Gap Removal and Polishing
To improve visual flow, `align_timestamp` removes small gaps (less than 1 second) between consecutive subtitles by extending the end time of the preceding subtitle to the start time of the next. It also strips punctuation like `，` and `。` for display purposes.

Sources: [core/_6_gen_sub.py:118-128]()

## SRT Generation and Output Formats

The system generates several SRT configurations in the `output/` and `output/audio/` directories to support different viewing and processing modes.

| Filename | Content | Source Column |
| :--- | :--- | :--- |
| `src.srt` | Source language only | `Source` |
| `trans.srt` | Translation only | `Translation` |
| `src_trans.srt` | Bilingual (Source on top) | `Source`, `Translation` |
| `trans_src.srt` | Bilingual (Translation on top) | `Translation`, `Source` |
| `src_subs_for_audio.srt` | Source for TTS alignment | `Source` |
| `trans_subs_for_audio.srt`| Translation for TTS alignment | `Translation` |

Sources: [core/_6_gen_sub.py:11-21](), [core/_6_gen_sub.py:131-141](), [core/_6_gen_sub.py:160-163]()

## Burning Subtitles into Video

The final stage uses FFmpeg to hardcode (burn) subtitles into the video stream. This is handled by `_7_sub_into_vid.py` for standard translation and `_12_dub_to_vid.py` for dubbed versions.

### Visual Styling
Subtitles are styled using FFmpeg's `subtitles` filter with specific `force_style` parameters:
- **Source Subtitles**: White text (`&HFFFFFF`) with a black outline, Arial font (or Noto Sans CJK on Linux).
- **Translated Subtitles**: Cyan text (`&H00FFFF`) with a semi-transparent background box (`&H33000000`) and a vertical margin of 27 to prevent overlap with the source line.

### Hardware Acceleration
The system checks for NVIDIA GPU availability via `check_gpu_available` and uses the `h264_nvenc` encoder if `ffmpeg_gpu` is enabled in the configuration.

```mermaid
graph LR
    subgraph "Video Processing Space"
        V["Input Video"] --> F["FFmpeg Filter Complex"]
        S1["src.srt"] --> F
        S2["trans.srt"] --> F
        F --> VO["output_sub.mp4"]
    end

    subgraph "Code Entity: _7_sub_into_vid.py"
        C["merge_subtitles_to_video()"]
        G["check_gpu_available()"]
        ST["force_style config"]
    end

    C --> F
    G -.-> F
    ST --> F
```

Sources: [core/_7_sub_into_vid.py:43-92](), [core/_7_sub_into_vid.py:8-30](), [core/_12_dub_to_vid.py:60-84]()

## Subtitle Trimming for Dubbing
During the translation phase, if a translated sentence is significantly longer than its spoken duration, the LLM uses a specific "trim" prompt to shorten the text. This ensures the text-to-speech (TTS) output fits within the original timing constraints.

Sources: [core/prompts.py:253-273]()

---

