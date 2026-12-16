<!-- source: DeepWiki mcp.deepwiki.com · repo rany2/edge-tts · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pylintrc](pylintrc)
- [src/edge_playback/util.py](src/edge_playback/util.py)
- [src/edge_playback/win32_playback.py](src/edge_playback/win32_playback.py)
- [src/edge_tts/communicate.py](src/edge_tts/communicate.py)
- [src/edge_tts/constants.py](src/edge_tts/constants.py)
- [src/edge_tts/drm.py](src/edge_tts/drm.py)
- [src/edge_tts/submaker.py](src/edge_tts/submaker.py)
- [src/edge_tts/typing.py](src/edge_tts/typing.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the `edge-tts` project. It serves as a reference for onboarding engineers to understand the underlying mechanics of the Microsoft Edge TTS service integration.

## Core Concepts and Jargon

### 100-Nanosecond Ticks
The fundamental unit of time used by the Microsoft Edge TTS service for offsets and durations.
*   **Definition**: 1 second is equal to 10,000,000 ticks [src/edge_tts/constants.py:44-44]().
*   **Usage**: Used in `SubMaker` to convert service offsets into Python `timedelta` objects for SRT generation [src/edge_tts/submaker.py:44-45]().

### Offset Compensation
A mechanism to correct the timing of word/sentence boundaries when the service's reported offsets do not match the actual audio data received.
*   **Implementation**: Tracked in `CommunicateState` via `offset_compensation` and `last_duration_offset` [src/edge_tts/typing.py:58-59]().
*   **Logic**: Calculated based on the constant bitrate of the output format (48 kbps) [src/edge_tts/constants.py:45-45]().

### Sec-MS-GEC
The security token required by Microsoft's synthesis endpoint to authorize requests.
*   **Generation**: Created by hashing a combination of a truncated Windows File Time and a `TRUSTED_CLIENT_TOKEN` using SHA-256 [src/edge_tts/drm.py:103-134]().
*   **Clock Skew**: Because the token depends on precise timing, the `DRM` class implements clock skew correction if the local system clock differs from the server's [src/edge_tts/drm.py:25-25](), [src/edge_tts/drm.py:76-100]().

### Windows File Time
A 64-bit value representing the number of 100-nanosecond intervals since January 1, 1601 (UTC).
*   **Usage**: The `Sec-MS-GEC` token is derived from this format. The code converts Unix timestamps by adding the `WIN_EPOCH` offset (11,644,473,600 seconds) [src/edge_tts/drm.py:16-16](), [src/edge_tts/drm.py:122-122]().

---

## Technical Mapping: Natural Language to Code Entities

The following diagrams bridge high-level concepts to their specific implementations in the codebase.

### Audio Synthesis Flow
This diagram maps the process of sending text to receiving audio chunks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input Text/SSML"]
        Stream["Audio Streaming"]
        Events["Word/Sentence Events"]
    end

    subgraph "Code Entity Space"
        Input --> |"Validates"| TTSConfig["TTSConfig (data_classes.py)"]
        TTSConfig --> |"Used by"| Communicate["Communicate (communicate.py)"]
        Communicate --> |"yields"| TTSChunk["TTSChunk (typing.py)"]
        TTSChunk --> |"type: 'audio'"| AudioData["data (bytes)"]
        TTSChunk --> |"type: 'WordBoundary'"| Metadata["offset/duration (float)"]
    end
```
**Sources**: [src/edge_tts/communicate.py:1-2](), [src/edge_tts/typing.py:10-18](), [src/edge_tts/data_classes.py:1-20]() (implied by context).

### Security and Authentication
This diagram maps the DRM requirements to the classes and constants that handle them.

```mermaid
graph LR
    subgraph "Security Requirements"
        Auth["Authentication"]
        AntiBot["Anti-Bot/Browser Emulation"]
        ClockSync["Clock Synchronization"]
    end

    subgraph "Code Entity Space"
        Auth --> |"Generates Token"| DRM_GEC["DRM.generate_sec_ms_gec()"]
        DRM_GEC --> |"Uses"| TCT["TRUSTED_CLIENT_TOKEN (constants.py)"]
        AntiBot --> |"Headers"| WSS_HEADERS["WSS_HEADERS (constants.py)"]
        AntiBot --> |"Cookie"| DRM_MUID["DRM.generate_muid()"]
        ClockSync --> |"Adjusts"| DRM_SKEW["DRM.adj_clock_skew_seconds()"]
    end
```
**Sources**: [src/edge_tts/drm.py:103-134](), [src/edge_tts/drm.py:137-144](), [src/edge_tts/constants.py:4-26]().

---

## Terminology Table

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **MUID** | [src/edge_tts/drm.py:137-144]() | A random 16-byte hex string used as a machine identifier cookie in requests. |
| **SSML** | [src/edge_tts/communicate.py:53-55]() | Speech Synthesis Markup Language. The library wraps text in a simplified SSML template. |
| **TTSChunk** | [src/edge_tts/typing.py:10-18]() | A `TypedDict` representing a single packet of data (audio or metadata) from the service. |
| **SubMaker** | [src/edge_tts/submaker.py:10-13]() | A utility class that consumes `WordBoundary` events to produce SRT formatted subtitles. |
| **MCI** | [src/edge_playback/win32_playback.py:38-52]() | Media Control Interface. Used on Windows to play MP3 files natively without external players like `mpv`. |
| **UTF-8 Splitter** | [src/edge_tts/communicate.py:136-161]() | Logic to ensure text chunks do not break in the middle of a multi-byte UTF-8 character or XML entity. |

---

## Data Flow: Metadata to Subtitles

The `SubMaker` class acts as an accumulator for timing metadata received during the WebSocket session.

```mermaid
sequenceDiagram
    participant S as Service (WebSocket)
    participant C as Communicate.stream()
    participant SM as SubMaker
    
    S->>C: Binary (Audio Data)
    C->>User: TTSChunk(type="audio")
    
    S->>C: Text (WordBoundary Metadata)
    C->>User: TTSChunk(type="WordBoundary")
    
    Note over User, SM: User feeds metadata to SubMaker
    User->>SM: feed(chunk)
    SM->>SM: Convert ticks to timedelta [submaker.py:44]
    SM->>SM: Append to self.cues
    
    User->>SM: get_srt()
    SM->>SM: srt_composer.compose()
    SM->>User: Final SRT String
```
**Sources**: [src/edge_tts/communicate.py:1-20](), [src/edge_tts/submaker.py:19-57](), [src/edge_tts/typing.py:10-18]().