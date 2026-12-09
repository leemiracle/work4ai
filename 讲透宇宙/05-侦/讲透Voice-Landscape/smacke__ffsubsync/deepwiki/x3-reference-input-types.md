<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · extra page Reference Input Types · fetched 2026-12-09 -->

# Reference Input Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_embedded_subs.py](tests/test_embedded_subs.py)
- [tests/test_extract_audio.py](tests/test_extract_audio.py)
- [tests/test_pgs.py](tests/test_pgs.py)

</details>



This page details the various types of reference inputs that `ffsubsync` can process for speech detection. These inputs serve as the source material from which speech activity is extracted to synchronize subtitles. We will cover video/audio files, embedded text subtitles, PGS streams, Whisper transcriptions, serialized NumPy arrays, and remote URLs.

## Video and Audio Files

The primary reference input for `ffsubsync` is a video or audio file. The system uses `ffmpeg` to extract audio from video files or directly process audio files. This extracted audio is then passed through a Voice Activity Detection (VAD) pipeline to identify speech segments.

The `VideoSpeechTransformer` class [ffsubsync/speech_transformers.py:19-21]() is responsible for handling video and audio inputs. When `fit` is called on a video or audio file path, it orchestrates the audio extraction and VAD process.

```mermaid
graph TD
    A[Video/Audio File Path] --> B{Is Remote URL?};
    B -- Yes --> C[Extract Audio to Temp File];
    B -- No --> D[Use Local File Directly];
    C --> E[Audio File];
    D --> E;
    E --> F[VAD Pipeline];
    F --> G[Speech Activity Results];
```
**Figure 1: Video/Audio File Processing Flow**

Sources:
* [ffsubsync/speech_transformers.py:19-21]()
* [tests/test_extract_audio.py:12-21]()
* [tests/test_extract_audio.py:40-56]()
* [tests/test_extract_audio.py:85-101]()

### Remote URLs

`ffsubsync` can directly process video or audio files hosted at remote URLs. When a remote URL is provided as input, `ffsubsync` first downloads or streams the audio portion to a temporary local file. This temporary file is then used for speech detection, and subsequently removed.

The `_extract_audio_to_temp` method of `VideoSpeechTransformer` handles this process [tests/test_extract_audio.py:43-43](). It uses `ffmpeg` with the `-vn` (drop video) and `-acodec copy` (copy audio codec) options to efficiently extract the audio stream [tests/test_extract_audio.py:49-50]().

```mermaid
graph TD
    A[Remote URL] --> B{VideoSpeechTransformer._extract_audio_to_temp};
    B --> C[ffmpeg subprocess.call];
    C -- "-i URL -vn -acodec copy -t DURATION TEMP_FILE" --> D[Temporary Audio File];
    D --> E[VAD Pipeline];
    E --> F[Speech Activity Results];
    F --> G[Remove Temporary File];
```
**Figure 2: Remote URL Audio Extraction**

Sources:
* [tests/test_extract_audio.py:9]()
* [tests/test_extract_audio.py:43-43]()
* [tests/test_extract_audio.py:49-50]()
* [tests/test_extract_audio.py:85-101]()

## Embedded Text Subtitles

`ffsubsync` can extract speech timings directly from text-based subtitle streams embedded within a video file. This is often faster than performing VAD on the audio, as it leverages existing timing information.

The `VideoSpeechTransformer.try_fit_using_embedded_subs` method [tests/test_embedded_subs.py:131-131]() attempts to extract embedded subtitle streams. It uses `ffprobe` to enumerate available subtitle streams and `ffmpeg` to extract them as SRT format. The longest text-based subtitle stream is typically chosen [tests/test_embedded_subs.py:137-137]().

```mermaid
graph TD
    A[Video File Path] --> B{VideoSpeechTransformer.try_fit_using_embedded_subs};
    B --> C[ffprobe to list streams];
    C -- "index,codec_name" --> D{Filter for text subtitles};
    D --> E[ffmpeg to extract SRT];
    E -- "-map STREAM -f srt -" --> F[SRT Bytes];
    F --> G[SubtitleSpeechPipeline];
    G --> H[Speech Activity Results];
```
**Figure 3: Embedded Text Subtitle Extraction**

Sources:
* [tests/test_embedded_subs.py:19]()
* [tests/test_embedded_subs.py:72-75]()
* [tests/test_embedded_subs.py:89-93]()
* [tests/test_embedded_subs.py:131-131]()
* [tests/test_embedded_subs.py:137-137]()

## PGS Streams (Bitmap Subtitles)

PGS (Presentation Graphics Stream) subtitles are bitmap-based, meaning they are images rather than text. While `ffsubsync` cannot directly extract text from PGS streams, it can infer speech timings by detecting the presence of these subtitle images.

The `_get_pgs_timings_via_ffprobe` function [ffsubsync/speech_transformers.py:100-100]() uses `ffprobe` to analyze PGS streams. It looks for packets with `pts_time` (presentation timestamp) and `duration_time`, filtering out small packets (size <= 50) which are typically "clear events" rather than actual subtitle displays [tests/test_pgs.py:51-61]().

```mermaid
graph TD
    A[Video File Path] --> B{_get_pgs_timings_via_ffprobe};
    B --> C[ffprobe to list packets for PGS stream];
    C -- "pts_time, duration_time, size" --> D{Filter packets: size > 50, valid duration};
    D --> E[Calculate (start, end) timings];
    E --> F[Speech Activity Results];
```
**Figure 4: PGS Stream Timing Extraction**

Sources:
* [ffsubsync/speech_transformers.py:100-100]()
* [tests/test_pgs.py:16-27]()
* [tests/test_pgs.py:51-61]()
* [tests/test_pgs.py:65-74]()

## Whisper Transcription

`ffsubsync` can leverage transcriptions generated by OpenAI's Whisper model. If a Whisper transcription (e.g., in SRT format) is available, it can be used as a direct source of speech timings, bypassing the VAD process. This is particularly useful for languages where VAD might be less accurate or when high-quality transcriptions are already present.

The `SubtitleSpeechPipeline` [ffsubsync/speech_transformers.py:200-200]() is designed to process subtitle files (including those from Whisper) and convert them into speech activity results.

Sources:
* [ffsubsync/speech_transformers.py:200-200]()

## Serialized NumPy Arrays (`.npy`/`.npz`)

For advanced users or debugging, `ffsubsync` allows direct input of pre-computed speech activity arrays. These arrays are typically NumPy `.npy` or `.npz` files, representing the speech activity over time. This bypasses all audio extraction and VAD steps, directly feeding the alignment algorithm with speech data.

The `NumpySpeechTransformer` class [ffsubsync/speech_transformers.py:24-24]() is responsible for loading and processing these serialized NumPy arrays.

```mermaid
graph TD
    A[Numpy File Path (.npy/.npz)] --> B[NumpySpeechTransformer];
    B --> C[Load NumPy Array];
    C --> D[Speech Activity Results];
```
**Figure 5: Serialized NumPy Array Input**

Sources:
* [ffsubsync/speech_transformers.py:24-24]()

---

