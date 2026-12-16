<!-- source: DeepWiki mcp.deepwiki.com · repo rany2/edge-tts · page 3 Command-Line Interfaces · fetched 2026-11-19 -->

# Command-Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/edge_playback/__main__.py](src/edge_playback/__main__.py)
- [src/edge_playback/util.py](src/edge_playback/util.py)
- [src/edge_playback/win32_playback.py](src/edge_playback/win32_playback.py)
- [src/edge_tts/util.py](src/edge_tts/util.py)
- [src/edge_tts/version.py](src/edge_tts/version.py)

</details>



This document provides a high-level overview of the command-line interfaces (CLIs) provided by the `edge-tts` package. These tools allow users to access Microsoft Edge's text-to-speech capabilities directly from the terminal without writing Python code.

The package provides two primary entry points:
1.  **`edge-tts`**: A tool for generating audio and subtitle files.
2.  **`edge-playback`**: A wrapper for immediate audio playback with optional subtitle synchronization.

## System Architecture

The CLIs act as orchestration layers over the core library components. They handle argument parsing, file I/O, and process management.

```mermaid
flowchart TD
    subgraph "Command-Line Space"
        ETTS["edge-tts CLI"]
        EPLAY["edge-playback CLI"]
    end
    
    subgraph "Code Entity Space (Internal)"
        Util["edge_tts.util._run_tts"]
        Comm["edge_tts.Communicate"]
        SM["edge_tts.SubMaker"]
        VM["edge_tts.list_voices"]
        PMain["edge_playback.__main__._main"]
    end
    
    subgraph "External Dependencies"
        MS["Microsoft Edge TTS Service"]
        MPV["mpv Media Player"]
        W32["Win32 winmm.dll"]
    end
    
    ETTS --> Util
    EPLAY --> PMain
    PMain -- "subprocess" --> ETTS
    
    Util --> Comm
    Util --> SM
    Util --> VM
    
    Comm -- "WebSocket" --> MS
    VM -- "HTTPS" --> MS
    
    PMain --> MPV
    PMain --> W32
```
**Diagram: Mapping CLI Commands to Code Entities and External Services**

Sources: [src/edge_tts/util.py:33-87](), [src/edge_playback/__main__.py:112-126](), [README.md:3-30]()

## CLI Entry Points

The tools are implemented in specific modules and exposed via standard Python entry points.

| Command | Implementation Module | Primary Function |
| :--- | :--- | :--- |
| `edge-tts` | `edge_tts.util` | `amain()` [src/edge_tts/util.py:88-138]() |
| `edge-playback` | `edge_playback.__main__` | `_main()` [src/edge_playback/__main__.py:112-130]() |

### edge-tts CLI
The `edge-tts` command is the core utility for synthesizing speech. It supports text input via command line or files, voice selection, and adjustment of speech parameters like rate, volume, and pitch. It can output raw audio data to `stdout` or save it to a file, while simultaneously generating SRT subtitles.

For details, see [edge-tts CLI](#3.1).

**Key Code Entities:**
*   `_run_tts`: Handles the asynchronous streaming of audio and subtitle chunks [src/edge_tts/util.py:33-87]().
*   `_print_voices`: Formats and displays available voices using `tabulate` [src/edge_tts/util.py:16-30]().

### edge-playback CLI
The `edge-playback` command is designed for users who want to hear the output immediately. It functions by calling `edge-tts` as a subprocess to generate temporary files and then invoking a media player.

For details, see [edge-playback CLI](#3.2).

**Key Code Entities:**
*   `_play_media`: Determines the playback engine (native Windows API or `mpv`) [src/edge_playback/__main__.py:79-96]().
*   `play_mp3_win32`: Low-level implementation using `ctypes` to interface with `winmm.dll` on Windows [src/edge_playback/win32_playback.py:8-53]().

## Data Flow and Subprocess Integration

The following diagram illustrates how `edge-playback` leverages `edge-tts` and the filesystem to bridge the gap between the TTS service and the local audio hardware.

```mermaid
sequenceDiagram
    participant User
    participant PMain as edge_playback.__main__
    participant ETTS as edge_tts.util
    participant MS as Microsoft Service
    participant Player as mpv / win32_playback

    User->>PMain: Run edge-playback --text "..."
    PMain->>PMain: _create_temp_files()
    PMain->>ETTS: subprocess.Popen(["edge-tts", "--write-media", ...])
    ETTS->>MS: WebSocket Stream
    MS-->>ETTS: Audio/Boundary Chunks
    ETTS->>PMain: Write .mp3 and .srt to disk
    PMain->>Player: _play_media(temp_files)
    Player->>User: Audio Output
    PMain->>PMain: _cleanup() (Unlink files)
```
**Diagram: Inter-process Communication and Playback Flow**

Sources: [src/edge_playback/__main__.py:46-77](), [src/edge_playback/__main__.py:112-126](), [src/edge_tts/util.py:73-80]()

## Common Parameters
Both CLIs share a subset of arguments for controlling the TTS engine:
*   `--voice`: Selects the neural voice [src/edge_tts/util.py:96-101]().
*   `--rate`, `--volume`, `--pitch`: Adjusts the prosody of the speech [src/edge_tts/util.py:108-110]().
*   `--proxy`: Configures network settings for restricted environments [src/edge_tts/util.py:118-118]().

Sources: [src/edge_tts/util.py:90-122](), [src/edge_playback/__main__.py:14-27](), [README.md:57-64]()

---

