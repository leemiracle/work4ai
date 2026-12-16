<!-- source: DeepWiki mcp.deepwiki.com · repo rany2/edge-tts · page 4 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/edge_tts/__init__.py](src/edge_tts/__init__.py)
- [src/edge_tts/communicate.py](src/edge_tts/communicate.py)
- [src/edge_tts/exceptions.py](src/edge_tts/exceptions.py)

</details>



This document provides a high-level overview of the main components that make up the `edge-tts` system. These components form the backbone of the library's functionality, enabling communication with Microsoft's Edge TTS service, voice management, subtitle generation, and security token handling.

## Component Overview

The `edge-tts` package consists of four primary core components. The `Communicate` class acts as the central orchestrator, utilizing `DRM` for authentication and producing data that can be consumed by `SubMaker`.

```mermaid
classDiagram
    class "Communicate" {
        "communicate.py"
        -text: str
        -texts: List[bytes]
        -tts_config: TTSConfig
        +stream() AsyncGenerator
        +save() Coroutine
        +stream_sync() Generator
    }
    
    class "VoicesManager" {
        "voices.py"
        -voices: List[Voice]
        +create()
        +find() List[Voice]
    }
    
    class "SubMaker" {
        "submaker.py"
        -cues: List[Subtitle]
        +feed(message)
        +get_srt() str
    }
    
    class "DRM" {
        "drm.py"
        +generate_sec_ms_gec()
        +get_unix_timestamp()
    }
    
    "Communicate" ..> "DRM" : calls for tokens
    "Communicate" ..> "TTSChunk" : yields
    "SubMaker" ..> "TTSChunk" : processes metadata
```
Sources: [src/edge_tts/communicate.py:331-391](), [src/edge_tts/submaker.py:113-125](), [src/edge_tts/voices.py:73-90](), [src/edge_tts/drm.py:12-30]()

---

## Communicate
The `Communicate` class is the primary entry point for users. It handles the lifecycle of a TTS request, from text validation and SSML generation to WebSocket management and audio streaming.

*   **Functionality**: Manages `aiohttp.ClientSession` connections to `WSS_URL`, handles text fragmentation via `split_text_by_byte_length`, and parses binary WebSocket frames into `TTSChunk` objects.
*   **Key Methods**: `stream()` for asynchronous iteration and `save()` for direct file output.
*   **Details**: For a deep dive into SSML logic and the streaming engine, see [Communicate](#4.1).

Sources: [src/edge_tts/communicate.py:331-350](), [src/edge_tts/communicate.py:558-612]()

---

## VoicesManager
The `VoicesManager` provides tools to discover and filter the neural voices provided by the Microsoft service.

*   **Functionality**: Fetches the master voice list and allows filtering by attributes like `Locale`, `Gender`, and `ContentTag`.
*   **Key Methods**: `create()` (async factory) and `find()`.
*   **Details**: For information on voice metadata and filtering logic, see [VoicesManager](#4.2).

Sources: [src/edge_tts/voices.py:73-138](), [src/edge_tts/voices.py:165-180]()

---

## SubMaker
The `SubMaker` class is a utility for generating synchronized subtitles (SRT) based on the `WordBoundary` events returned by the TTS service.

*   **Functionality**: Converts 100-nanosecond "ticks" from the service into standard timestamps and aggregates individual words into readable subtitle cues.
*   **Key Methods**: `feed()` to ingest service messages and `get_srt()` to export the final string.
*   **Details**: For details on timing conversion and the `srt_composer` integration, see [SubMaker](#4.3).

Sources: [src/edge_tts/submaker.py:113-160](), [src/edge_tts/submaker.py:207-225]()

---

## DRM and Security
The `DRM` module (and associated logic in `Communicate`) handles the proprietary authentication requirements of the Microsoft Edge TTS endpoint.

*   **Functionality**: Generates the `Sec-MS-GEC` token using a base64-encoded SHA256 hash of a trusted client UUID and a synchronized timestamp. It also manages clock skew correction when the local system time differs from the server's.
*   **Details**: For an explanation of the token algorithm and `403 Forbidden` recovery, see [DRM and Security](#4.4).

Sources: [src/edge_tts/drm.py:33-78](), [src/edge_tts/communicate.py:449-480]()

---

## Exception Hierarchy
The library uses a specific set of exceptions to signal communication or protocol failures.

| Class | Purpose |
| :--- | :--- |
| `EdgeTTSException` | Base class for all library-specific errors. |
| `UnknownResponse` | Server sent a message type the client doesn't recognize. |
| `NoAudioReceived` | The connection closed or finished without any audio data. |
| `WebSocketError` | General failure in the underlying WebSocket transport. |
| `SkewAdjustmentError` | Failed to synchronize time with the server for DRM. |

Sources: [src/edge_tts/exceptions.py:1-29]()

---

