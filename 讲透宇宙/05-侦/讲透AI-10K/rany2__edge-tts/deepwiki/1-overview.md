<!-- source: DeepWiki mcp.deepwiki.com · repo rany2/edge-tts · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [src/edge_playback/util.py](src/edge_playback/util.py)
- [src/edge_playback/win32_playback.py](src/edge_playback/win32_playback.py)
- [src/edge_tts/__init__.py](src/edge_tts/__init__.py)
- [src/edge_tts/exceptions.py](src/edge_tts/exceptions.py)

</details>



## Purpose and Scope

`edge-tts` is a Python module that enables users to access Microsoft Edge's online text-to-speech service without requiring Windows or the Edge browser [src/edge_tts/__init__.py:1-2](). The package offers both command-line interfaces and a Python API, allowing developers to integrate high-quality neural text-to-speech capabilities into their applications or scripts [README.md:3-4]().

This document provides a technical overview of the `edge-tts` system, its architecture, and data flow.

Sources: [src/edge_tts/__init__.py:1-3](), [README.md:1-4]()

## System Architecture

The `edge-tts` repository is structured into two primary packages: `edge_tts` (the core engine) and `edge_playback` (a utility for immediate audio output) [setup.cfg:28-30]().

### High-Level Component Diagram
The following diagram maps the logical components to their specific code entities.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["edge_tts.__main__:main"]
        PlayCLI["edge_playback.__main__:_main"]
        API["Python API (src/edge_tts/__init__.py)"]
    end
    
    subgraph "Core Engine (edge_tts)"
        Comm["Communicate (communicate.py)"]
        VoicesMgr["VoicesManager (voices.py)"]
        SubMaker["SubMaker (submaker.py)"]
        Exceptions["exceptions.py"]
    end
    
    subgraph "Playback Utilities (edge_playback)"
        WinPlay["play_mp3_win32 (win32_playback.py)"]
        MPV["External: mpv player"]
    end
    
    subgraph "External Services"
        MSTts["Microsoft Edge TTS WebSocket"]
    end
    
    CLI --> Comm
    CLI --> VoicesMgr
    CLI --> SubMaker
    
    PlayCLI --> Comm
    PlayCLI -- "Windows" --> WinPlay
    PlayCLI -- "Unix/macOS" --> MPV
    
    API --> Comm
    API --> VoicesMgr
    
    Comm --> MSTts
    VoicesMgr --> MSTts
```

Sources: [src/edge_tts/__init__.py:4-18](), [setup.cfg:28-30](), [src/edge_playback/win32_playback.py:8-12]()

## Data Flow and Implementation

The system functions by establishing a WebSocket connection to Microsoft's service. The data flow bridges high-level user requests to low-level network packets.

### Sequence of Operation
```mermaid
sequenceDiagram
    participant App as "Caller / CLI"
    participant Comm as "edge_tts.Communicate"
    participant Net as "WSS Service"
    participant SM as "edge_tts.SubMaker"

    App->>Comm: Initialize with text, voice, rate, volume, pitch
    App->>Comm: stream() or save()
    Comm->>Net: Connect & Send SSML (Voice + Prosody)
    
    loop Message Exchange
        Net-->>Comm: Audio Data (MP3 Chunks)
        Net-->>Comm: Metadata (WordBoundary/SentenceBoundary)
        Comm-->>App: Yield TTSChunk
        Note over Comm, SM: If subtitles requested
        Comm->>SM: feed(metadata)
    end
    
    App->>SM: get_srt()
    SM-->>App: Return SRT String
```

### Key Components

#### 1. Communicate Class
The `Communicate` class is the primary entry point for generating speech [src/edge_tts/__init__.py:5](). It handles the construction of SSML (Speech Synthesis Markup Language), though it is restricted to a single `<voice>` and `<prosody>` tag as per Microsoft's current service requirements [README.md:53-56](). It manages connection retries and data streaming.

#### 2. VoicesManager
The `VoicesManager` class and the `list_voices` function are used to discover available neural voices [src/edge_tts/__init__.py:8](). Users can filter these by `Locale`, `Gender`, and `ContentCategories` [README.md:33-49]().

#### 3. SubMaker
The `SubMaker` class processes timing metadata returned by the service [src/edge_tts/__init__.py:6](). It converts 100-nanosecond ticks into SRT-compliant timestamps and handles word-level synchronization [README.md:21-22]().

#### 4. Playback Logic
The `edge-playback` tool provides a wrapper around the TTS engine. On Windows, it uses native `winmm.dll` via `ctypes` to play audio without external dependencies [src/edge_playback/win32_playback.py:38-52](). On other platforms, it requires the `mpv` command-line player [README.md:27-28]().

Sources: [src/edge_tts/__init__.py:4-18](), [src/edge_playback/win32_playback.py:1-53](), [README.md:53-64]()

## Error Handling
The package defines a hierarchy of exceptions in `edge_tts.exceptions` to handle various failure modes:
- `UnknownResponse`: Unexpected server data [src/edge_tts/exceptions.py:8-9]().
- `NoAudioReceived`: Communication succeeded but no audio was returned [src/edge_tts/exceptions.py:19-20]().
- `WebSocketError`: Network-level failures [src/edge_tts/exceptions.py:23-24]().
- `SkewAdjustmentError`: Issues with security token clock synchronization [src/edge_tts/exceptions.py:27-28]().

Sources: [src/edge_tts/exceptions.py:1-29]()

## Package Entry Points
The project defines two console scripts in its configuration:
- `edge-tts`: Maps to `edge_tts.__main__:main` [setup.cfg:29]().
- `edge-playback`: Maps to `edge_playback.__main__:_main` [setup.cfg:30]().

Sources: [setup.cfg:27-31]()

---

