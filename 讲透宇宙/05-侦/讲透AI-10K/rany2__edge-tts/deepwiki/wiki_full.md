# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page documents the installation and setup process for `edge-tts`, a Python package that enables access to Microsoft Edge's text-to-speech service. It details the environment requirements, dependency tree, and configuration options.

## System Requirements

Before installing `edge-tts`, ensure your system meets the following requirements:

- **Python**: Version 3.7 or newer [setup.cfg:21-21]().
- **Operating System**: Cross-platform (Windows, macOS, Linux) [setup.cfg:15-15]().
- **Internet Connection**: Required to communicate with the Microsoft Edge TTS WebSocket endpoint.

## Installation Methods

### Using pip

The standard way to install `edge-tts` is from PyPI:

```bash
pip install edge-tts
```

This command installs the library and registers the console scripts [setup.cfg:27-30]().

### Development Installation

To install the package for development purposes, including tools for linting and type checking:

```bash
git clone https://github.com/rany2/edge-tts
cd edge-tts
pip install -e ".[dev]"
```

Sources: [setup.cfg:32-37]()

## Dependencies and Package Structure

The project separates metadata (in `setup.cfg`) from dependency declarations (in `setup.py`) to support GitHub's dependency graph [setup.cfg:22-22](), [setup.py:3-4]().

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `aiohttp` | `>=3.8.0, <4.0.0` | Asynchronous WebSocket and HTTP communication [setup.py:7-7](). |
| `certifi` | `>=2023.11.17` | SSL certificate verification [setup.py:8-8](). |
| `tabulate` | `>=0.4.4, <1.0.0` | Formatting voice lists in the CLI [setup.py:9-9](). |
| `typing-extensions` | `>=4.1.0, <5.0.0` | Type hint compatibility for Python 3.7+ [setup.py:10-10](). |

### Optional Dev Dependencies

The `dev` extra includes tools used for maintaining code quality:
- `black`: Code formatting.
- `isort`: Import sorting.
- `mypy`: Static type checking.
- `pylint`: Code linting.
- `types-tabulate`: Type stubs for the tabulate library.

Sources: [setup.cfg:32-38]()

### Code Entity Mapping: Installation to Entry Points

The following diagram maps the installation configuration to the actual Python entry points executed when running the CLI tools.

```mermaid
graph TD
    subgraph "setup.cfg [options.entry_points]"
        ETTS_ENTRY["'edge-tts'"]
        EPLAY_ENTRY["'edge-playback'"]
    end

    subgraph "Code Entity Space"
        ETTS_MAIN["edge_tts.__main__.main()"]
        EPLAY_MAIN["edge_playback.__main__._main()"]
    end

    subgraph "External Requirements"
        PY_REQ["python_requires >= 3.7"]
        AIO["aiohttp"]
        TAB["tabulate"]
    end

    ETTS_ENTRY -- "points to" --> ETTS_MAIN
    EPLAY_ENTRY -- "points to" --> EPLAY_MAIN
    ETTS_MAIN -- "uses" --> PY_REQ
    ETTS_MAIN -- "uses" --> AIO
    ETTS_MAIN -- "uses" --> TAB
```

Sources: [setup.cfg:21-30](), [setup.py:6-11]()

## Proxy Configuration

The `edge-tts` library utilizes `aiohttp` for its WebSocket connections. To configure a proxy, you must set the standard environment variables recognized by `aiohttp`:

- `HTTP_PROXY`
- `HTTPS_PROXY`

The `Communicate` class handles the underlying connection. When the CLI or API is used, `aiohttp` will automatically look for these environment variables to route traffic through your proxy server.

## Internal Component Layout

The following diagram bridges the high-level installation components to the internal file structure and their roles.

```mermaid
graph LR
    subgraph "Project Root"
        S_CFG["setup.cfg"]
        S_PY["setup.py"]
    end

    subgraph "src/ Directory"
        subgraph "edge_tts/"
            E_VER["version.py"]
            E_MAIN["__main__.py"]
        end
        subgraph "edge_playback/"
            P_MAIN["__main__.py"]
        end
    end

    S_CFG -- "Reads version from" --> E_VER
    S_CFG -- "Defines CLI for" --> E_MAIN
    S_CFG -- "Defines CLI for" --> P_MAIN
    S_PY -- "Defines deps for" --> E_MAIN
```

Sources: [setup.cfg:3-3](), [setup.cfg:19-30](), [setup.py:4-12]()

## Verification

To verify the installation was successful, check the version and ensure the entry points are reachable:

1. **Version Check**:
   ```bash
   edge-tts --version
   ```
   This invokes `edge_tts.__main__.main()` which retrieves the version from `edge_tts.version.__version__` [setup.cfg:3-3](), [setup.cfg:29-29]().

2. **Dependency Check**:
   Run the list voices command to ensure `aiohttp` and `tabulate` are working:
   ```bash
   edge-tts --list-voices
   ```

Sources: [setup.cfg:27-30](), [setup.py:6-11]()

---

# Page: Command-Line Interfaces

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

# Page: edge-tts CLI

# edge-tts CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/edge_playback/util.py](src/edge_playback/util.py)
- [src/edge_playback/win32_playback.py](src/edge_playback/win32_playback.py)
- [src/edge_tts/util.py](src/edge_tts/util.py)

</details>



## Purpose and Overview

The `edge-tts` command-line interface provides a direct terminal-based access point to Microsoft Edge's online text-to-speech service. It allows users to convert text into high-quality synthesized speech, generating both audio files (typically MP3) and synchronized subtitle files (SRT).

The CLI is implemented as a wrapper around the core `edge_tts` library components, specifically the `Communicate` and `SubMaker` classes.

Sources: [src/edge_tts/util.py:1-13](), [README.md:1-4]()

## Command Line Architecture

The CLI follows an asynchronous execution model using `asyncio`. The following diagram maps the logical flow of the command-line tool to the specific functions and classes in the codebase.

**CLI Component Map**

```mermaid
flowchart TD
    subgraph "Entry & Parsing"
        main["main()"]
        amain["amain()"]
        argparse["argparse.ArgumentParser"]
        UtilArgs["UtilArgs (Namespace)"]
    end
    
    subgraph "Execution Logic"
        run_tts["_run_tts(args: UtilArgs)"]
        print_voices["_print_voices(proxy)"]
    end
    
    subgraph "Core Library Entities"
        Communicate["Communicate class"]
        SubMaker["SubMaker class"]
        list_voices["list_voices() function"]
    end
    
    main -->|asyncio.run| amain
    amain -->|defines| argparse
    argparse -->|populates| UtilArgs
    
    amain -->|if --list-voices| print_voices
    amain -->|else| run_tts
    
    print_voices -->|calls| list_voices
    run_tts -->|instantiates| Communicate
    run_tts -->|instantiates| SubMaker
    
    Communicate -->|yields chunks| run_tts
    run_tts -->|feeds WordBoundary| SubMaker
```

Sources: [src/edge_tts/util.py:33-85](), [src/edge_tts/util.py:88-141](), [src/edge_tts/util.py:16-30]()

## CLI Options

The `edge-tts` tool uses `argparse` to handle a variety of configuration options for text input, voice characteristics, and output formatting.

| Option | Argument | Description | Default |
| :--- | :--- | :--- | :--- |
| `-t`, `--text` | `TEXT` | The string to be converted to speech. | None |
| `-f`, `--file` | `FILE` | Read text from a file. Use `-` for stdin. | None |
| `-v`, `--voice` | `VOICE` | The short name of the voice (e.g., `en-US-GuyNeural`). | `Microsoft Server Speech Text to Speech Voice (en-US, AndrewNeural)` |
| `-l`, `--list-voices` | None | Fetches and displays all available neural voices. | False |
| `--rate` | `STR` | Change speaking rate (e.g., `+10%`, `-50%`). | `+0%` |
| `--volume` | `STR` | Change volume level (e.g., `+10%`, `-50%`). | `+0%` |
| `--pitch` | `STR` | Change voice pitch (e.g., `+10Hz`, `-20Hz`). | `+0Hz` |
| `--write-media` | `PATH` | Output path for the audio file. Use `-` for stdout. | stdout |
| `--write-subtitles` | `PATH` | Output path for SRT subtitles. Use `-` for stderr. | None |
| `--proxy` | `URL` | HTTP/HTTPS proxy for service communication. | None |

Sources: [src/edge_tts/util.py:90-122](), [src/edge_tts/constants.py:11-11](), [README.md:57-64]()

## Data Flow and Implementation

### Initialization and Validation
The `amain` function initializes the `ArgumentParser` and maps the results into a `UtilArgs` dataclass [src/edge_tts/util.py:122](). If `--file` is provided, the CLI reads the content into the `args.text` variable before proceeding [src/edge_tts/util.py:128-133]().

### Voice Discovery
When `--list-voices` is invoked, `_print_voices` calls the `list_voices` function [src/edge_tts/util.py:18](). It uses the `tabulate` library to format the `ShortName`, `Gender`, `ContentCategories`, and `VoicePersonalities` into a human-readable table [src/edge_tts/util.py:20-30]().

### Synthesis Loop
The core synthesis happens in `_run_tts`. This function manages the lifecycle of the audio and subtitle streams:

1.  **Safety Check**: If the user attempts to output raw binary audio to a TTY (terminal) without `--write-media`, a warning is issued [src/edge_tts/util.py:37-45]().
2.  **Stream Processing**: It iterates over `communicate.stream()` [src/edge_tts/util.py:73]().
3.  **Chunk Handling**:
    -   `audio` chunks are written directly to the `audio_file` handle [src/edge_tts/util.py:74-75]().
    -   `WordBoundary` or `SentenceBoundary` chunks are passed to `submaker.feed(chunk)` to track timing [src/edge_tts/util.py:76-77]().
4.  **Finalization**: Once the stream ends, `submaker.get_srt()` is called to generate the final subtitle string, which is written to the `sub_file` [src/edge_tts/util.py:79-80]().

**Entity Interaction Diagram**

```mermaid
sequenceDiagram
    participant CLI as util.py:amain
    participant Runner as util.py:_run_tts
    participant Comm as Communicate
    participant SM as SubMaker
    participant Out as File/Stdout

    CLI->>Runner: Start with UtilArgs
    Runner->>Comm: Instantiate(text, voice, rate, etc.)
    Runner->>SM: Instantiate()
    
    loop async for chunk in Communicate.stream()
        Comm-->>Runner: TTSChunk (type: "audio")
        Runner->>Out: write(data)
        
        Comm-->>Runner: TTSChunk (type: "WordBoundary")
        Runner->>SM: feed(chunk)
    end
    
    Runner->>SM: get_srt()
    SM-->>Runner: SRT String
    Runner->>Out: write subtitles
```

Sources: [src/edge_tts/util.py:50-85](), [src/edge_tts/data_classes.py:12-12]()

## Usage Examples

### Standard Audio Generation
Generate an MP3 file from text:
```bash
edge-tts --text "Hello world" --write-media output.mp3
```

### Subtitles and Custom Voice
Generate audio and subtitles using a specific voice:
```bash
edge-tts --voice en-GB-SoniaNeural --text "Testing subtitles" --write-media out.mp3 --write-subtitles out.srt
```

### Piping and Redirection
The CLI supports standard Unix piping. To pipe audio to a player (like `mpv`) and subtitles to the terminal:
```bash
edge-tts --text "Streaming audio" --write-media - --write-subtitles - | mpv -
```
*Note: In this case, audio goes to stdout and subtitles go to stderr [src/edge_tts/util.py:63,71]().*

### Parameter Tuning
When using negative values for rate, volume, or pitch, use the `=` syntax to prevent `argparse` from treating the value as a flag:
```bash
edge-tts --rate=-25% --pitch=-10Hz --text "Low and slow" --write-media deep.mp3
```

Sources: [README.md:17-21](), [README.md:51-52](), [README.md:57-64](), [src/edge_tts/util.py:60-72]()

---

# Page: edge-playback CLI

# edge-playback CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/edge_playback/__main__.py](src/edge_playback/__main__.py)
- [src/edge_playback/util.py](src/edge_playback/util.py)
- [src/edge_playback/win32_playback.py](src/edge_playback/win32_playback.py)
- [src/edge_tts/version.py](src/edge_tts/version.py)

</details>



The `edge-playback` command-line interface provides a convenient way to generate and immediately play text-to-speech audio using Microsoft Edge's online TTS service. It acts as a wrapper around the `edge-tts` tool, handling temporary file management and interfacing with system audio players to provide a seamless "speak" command experience.

## Overview

`edge-playback` automates the workflow of generating speech and playing it back. Its internal logic follows a strict sequence:
1. **Argument Parsing**: Separates playback-specific flags from those intended for `edge-tts` [src/edge_playback/__main__.py:14-27]().
2. **Dependency Validation**: Ensures `edge-tts` and (if required) `mpv` are available in the system PATH [src/edge_playback/__main__.py:30-43]().
3. **Resource Allocation**: Creates temporary `.mp3` and `.srt` files [src/edge_playback/__main__.py:46-65]().
4. **Execution**: Spawns an `edge-tts` subprocess to populate the temporary files [src/edge_playback/__main__.py:68-76]().
5. **Playback**: Invokes either `mpv` or native Windows APIs to play the media [src/edge_playback/__main__.py:79-95]().
6. **Cleanup**: Removes temporary files unless configured otherwise [src/edge_playback/__main__.py:98-110]().

### Code Entity to System Component Mapping

The following diagram maps specific Python functions and modules to the logical stages of the playback pipeline.

**Playback Pipeline Architecture**
```mermaid
flowchart TD
    subgraph "CLI Entry & Logic [src/edge_playback/__main__.py]"
        Main["_main()"]
        Parse["_parse_args()"]
        Deps["_check_deps()"]
        Temp["_create_temp_files()"]
        RunTTS["_run_edge_tts()"]
        Play["_play_media()"]
        Clean["_cleanup()"]
    end

    subgraph "External Process Space"
        ETTS_BIN["edge-tts (Subprocess)"]
        MPV_BIN["mpv (Subprocess)"]
    end

    subgraph "Windows Native Space [src/edge_playback/win32_playback.py]"
        Win32["play_mp3_win32()"]
        MCI["mciSendStringW (WinMM)"]
    end

    Main --> Parse
    Main --> Deps
    Main --> Temp
    Main --> RunTTS
    RunTTS -- "subprocess.Popen" --> ETTS_BIN
    Main --> Play
    Play -- "sys.platform == 'win32'" --> Win32
    Play -- "Default / --mpv" --> MPV_BIN
    Win32 --> MCI
    Main --> Clean
```
Sources: [src/edge_playback/__main__.py:112-130](), [src/edge_playback/win32_playback.py:8-52]()

## Command-Line Usage

### Basic Usage
```bash
edge-playback --text "Hello, world!"
```
This command generates the audio and plays it immediately. On non-Windows systems, it defaults to using `mpv` [src/edge_playback/__main__.py:26]().

### Argument Passthrough
`edge-playback` uses `argparse.ArgumentParser.parse_known_args()` to extract its own options while capturing all remaining arguments in `tts_args` [src/edge_playback/__main__.py:14-27](). These captured arguments are passed directly to the `edge-tts` command [src/edge_playback/__main__.py:74]().

| Option | Description | Implementation Detail |
| :--- | :--- | :--- |
| `--mpv` | Force `mpv` playback. | Overrides Windows default [src/edge_playback/__main__.py:26](). |
| `--text` | Text to speak. | Passed to `edge-tts` [src/edge_playback/__main__.py:74](). |
| `--voice` | Voice selection. | Passed to `edge-tts` [README.md:31-33](). |
| `--rate/--volume/--pitch` | Audio prosody. | Passed to `edge-tts` [README.md:57-63](). |

**Note**: Options like `--write-media`, `--write-subtitles`, and `--list-voices` are generally not used with `edge-playback` as it manages these internally or they conflict with the playback flow [README.md:29]().

Sources: [src/edge_playback/__main__.py:14-27](), [README.md:23-29]()

## Playback Mechanisms

### MPV Integration
On Linux and macOS (and Windows if `--mpv` is specified), the tool utilizes `mpv` [src/edge_playback/__main__.py:26]().
- **Subtitles**: If a subtitle file is generated, it is attached via `--sub-file` [src/edge_playback/__main__.py:91-92]().
- **Log Level**: Suppresses verbose output using `--msg-level=all=error,statusline=status` [src/edge_playback/__main__.py:89]().

### Windows Native (MCI)
On Windows, `edge-playback` provides a zero-dependency playback path using the **Media Control Interface (MCI)** via `ctypes` [src/edge_playback/win32_playback.py:15-38]().
- **Path Handling**: Since MCI is a legacy API, `play_mp3_win32` converts long file paths to DOS 8.3 short paths using `GetShortPathNameW` from `kernel32.dll` [src/edge_playback/win32_playback.py:17-36]().
- **Command Sequence**: It sends a sequence of commands (`Open`, `Play ... Wait`, `Close`) to `winmm.dll` [src/edge_playback/win32_playback.py:49-52]().

**Windows Playback Logic**
```mermaid
sequenceDiagram
    participant M as __main__._play_media
    participant W as win32_playback.play_mp3_win32
    participant K as kernel32.GetShortPathNameW
    participant MM as winmm.mciSendStringW

    M->>W: Call with long path
    W->>K: Request short path
    K-->>W: Return C:\TEMP\AUDIO~1.MP3
    W->>MM: "Open ... Alias theMP3"
    W->>MM: "Play theMP3 Wait"
    Note over W,MM: Block until audio finishes
    W->>MM: "Close theMP3"
    W-->>M: Return
```
Sources: [src/edge_playback/__main__.py:79-85](), [src/edge_playback/win32_playback.py:8-52]()

## Environment Controls

The behavior of the tool can be modified without changing command-line arguments using environment variables, which is particularly useful for automation or debugging [src/edge_playback/__main__.py:116-119]().

| Variable | Function |
| :--- | :--- |
| `EDGE_PLAYBACK_DEBUG` | Prints the paths of temporary media and subtitle files to stdout [src/edge_playback/__main__.py:54-63](). |
| `EDGE_PLAYBACK_KEEP_TEMP` | Prevents the `_cleanup` function from unlinking (deleting) files after playback [src/edge_playback/__main__.py:99-104](). |
| `EDGE_PLAYBACK_MP3_FILE` | Forces the use of a specific filename for audio instead of a random `tempfile` [src/edge_playback/__main__.py:118](). |
| `EDGE_PLAYBACK_SRT_FILE` | Forces the use of a specific filename for subtitles [src/edge_playback/__main__.py:119](). |

Sources: [src/edge_playback/__main__.py:46-65](), [src/edge_playback/__main__.py:98-110](), [src/edge_playback/__main__.py:116-120]()

## Data Flow and Subprocess Lifecycle

The application lifecycle is managed within the `_main()` function's `try...finally` block to ensure that resources are cleaned up even if the playback is interrupted [src/edge_playback/__main__.py:121-127]().

1. **Dependency Check**: `_check_deps` uses `shutil.which` to verify that `edge-tts` and `mpv` (if needed) are in the environment [src/edge_playback/__main__.py:30-43]().
2. **File Creation**: `tempfile.NamedTemporaryFile` is used with `delete=False` because the files must persist long enough for the `edge-tts` and `mpv` subprocesses to access them [src/edge_playback/__main__.py:51-58]().
3. **TTS Generation**: `_run_edge_tts` constructs a command list starting with `["edge-tts", "--write-media=..."]` and executes it via `subprocess.Popen` [src/edge_playback/__main__.py:71-76]().
4. **Cleanup**: `os.unlink` is called on the file paths in the `finally` block [src/edge_playback/__main__.py:106-109]().

Sources: [src/edge_playback/__main__.py:30-127]()

---

# Page: Core Components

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

# Page: Communicate

# Communicate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/edge_tts/communicate.py](src/edge_tts/communicate.py)
- [src/edge_tts/constants.py](src/edge_tts/constants.py)

</details>



## Purpose and Scope

The `Communicate` class is the core component of the edge-tts system responsible for handling all communication with Microsoft's Edge TTS service. It processes text input, establishes WebSocket connections to the service, sends SSML (Speech Synthesis Markup Language) requests, and streams or saves the resulting audio data and metadata.

This document covers the structure, functionality, and usage of the `Communicate` class. For information about voice management, see [VoicesManager](4.2), and for subtitle generation from the metadata produced by `Communicate`, see [SubMaker](4.3).

## Class Overview

The `Communicate` class serves as the central interface for text-to-speech conversion in the edge-tts library. It provides both asynchronous and synchronous methods for streaming and saving TTS output.

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | (required) | The text to convert to speech. |
| `voice` | `str` | `DEFAULT_VOICE` | The voice to use for speech synthesis. |
| `rate` | `str` | `"+0%"` | The speaking rate (e.g., `"+10%"`). |
| `volume` | `str` | `"+0%"` | The volume level (e.g., `"+20%"`). |
| `pitch` | `str` | `"+0Hz"` | The pitch adjustment (e.g., `"+5Hz"`). |
| `connector` | `aiohttp.BaseConnector` | `None` | Optional custom connector for `aiohttp`. |
| `proxy` | `str` | `None` | Optional proxy server URL. |
| `connect_timeout` | `int` | `10` | WebSocket connection timeout in seconds. |
| `receive_timeout` | `int` | `60` | WebSocket receive timeout in seconds. |

Sources: [src/edge_tts/communicate.py:336-390]()

### Public Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `stream()` | Asynchronous method that yields audio data and metadata. | `AsyncGenerator[TTSChunk, None]` |
| `save(audio_fname, metadata_fname=None)` | Asynchronous method that saves audio data and metadata to files. | `None` |
| `stream_sync()` | Synchronous version of `stream()`. | `Generator[TTSChunk, None, None]` |
| `save_sync(audio_fname, metadata_fname=None)` | Synchronous version of `save()`. | `None` |

Sources: [src/edge_tts/communicate.py:558-648]()

## Text Processing Workflow

Before sending text to the TTS service, the `Communicate` class performs several preprocessing steps to ensure compatibility and reliability.

### Text Cleaning and Fragmentation
The service has specific constraints on character ranges and message sizes. The `Communicate` class handles this via:
1.  **`remove_incompatible_characters`**: Strips vertical tabs and other control characters that cause service errors [src/edge_tts/communicate.py:74-99]().
2.  **`split_text_by_byte_length`**: Divides text into chunks (defaulting to ~64KB) while respecting UTF-8 boundaries and XML entities to prevent malformed SSML [src/edge_tts/communicate.py:194-263]().

### SSML Generation
The `mkssml` function wraps the processed text into the required XML format, applying voice, rate, volume, and pitch settings [src/edge_tts/communicate.py:266-275]().

### Natural Language to Code Entity Mapping (Preprocessing)

```mermaid
flowchart LR
    Input["Input Text (Natural Language)"] --> Clean["remove_incompatible_characters()"]
    Clean --> Split["split_text_by_byte_length()"]
    Split --> Escape["xml.sax.saxutils.escape()"]
    Escape --> SSML["mkssml()"]
    SSML --> Send["WebSocket.send_str()"]
```
Sources: [src/edge_tts/communicate.py:64-275](), [src/edge_tts/communicate.py:358-359]()

## Communication Architecture

The `Communicate` class uses WebSocket connections to interact with the Microsoft Edge TTS service.

### Protocol Sequence
The following diagram illustrates the interaction between code entities and the external service:

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant Comm as "Communicate Class"
    participant DRM as "DRM Class"
    participant MS as "Microsoft Edge TTS (WSS_URL)"
    
    App->>Comm: Create instance with text and voice
    Comm->>Comm: Process and split text
    
    loop For each text chunk
        Comm->>DRM: generate_sec_ms_gec()
        DRM-->>Comm: Sec-MS-GEC Token
        
        Comm->>MS: Connect to WSS_URL with headers
        
        Comm->>MS: Send 'speech.config' (audio-24khz-48kbitrate-mono-mp3)
        
        Comm->>MS: Send 'ssml' request
        
        loop Until "turn.end" received
            MS-->>Comm: Binary Message (Path: audio)
            Comm-->>App: Yield TTSChunk (type: audio)
            
            MS-->>Comm: Text Message (Path: audio.metadata)
            Comm->>Comm: __parse_metadata()
            Comm-->>App: Yield TTSChunk (type: WordBoundary)
        end
        
        MS-->>Comm: Text Message (Path: turn.end)
        Comm->>Comm: Update offset_compensation
    end
```
Sources: [src/edge_tts/communicate.py:411-557](), [src/edge_tts/communicate.py:558-587](), [src/edge_tts/constants.py:6-38]()

## Offset Compensation and Metadata

The service returns word boundaries with offsets relative to the start of the current SSML request. When text is fragmented into multiple chunks, `Communicate` performs **Offset Compensation** to ensure continuous timing for the entire input.

### Offset Calculation Logic
1.  **`TICKS_PER_SECOND`**: 10,000,000 (Microsoft's 100-nanosecond tick format) [src/edge_tts/constants.py:44]().
2.  **`MP3_BITRATE_BPS`**: 48,000 bps [src/edge_tts/constants.py:45]().
3.  **Calculation**: At the end of each turn, the `offset_compensation` is updated based on the total audio bytes received, converted to ticks using the constant bitrate [src/edge_tts/communicate.py:549-555]().

### Data Structure: `TTSChunk`
The `stream()` method yields `TTSChunk` objects (represented as `TypedDict`):

| Key | Type | Description |
|-----|------|-------------|
| `type` | `str` | `"audio"` or `"WordBoundary"` |
| `data` | `bytes` | (Optional) Binary audio data. |
| `offset` | `int` | (Optional) Word start time in ticks. |
| `duration` | `int` | (Optional) Word duration in ticks. |
| `text` | `str` | (Optional) The word text. |

Sources: [src/edge_tts/typing.py:10-17](), [src/edge_tts/communicate.py:469-547]()

## Error Handling and Retry Mechanism

The `Communicate` class implements a retry mechanism specifically for authentication failures (HTTP 403).

### Retry Logic (403 Forbidden)
When the WebSocket connection fails with a 403 error, the `DRM` class handles the response to adjust for clock skew between the client and server.
1.  **Catch `aiohttp.ClientResponseError`**: Specifically looking for status 403 [src/edge_tts/communicate.py:580-581]().
2.  **`DRM.handle_client_response_error`**: Extracts the `Date` header from the response to sync time [src/edge_tts/drm.py:75-99]().
3.  **Retry**: The `stream()` method attempts the connection again with the corrected timestamp [src/edge_tts/communicate.py:582-587]().

### Response Validation
The class validates incoming WebSocket messages:
*   **`UnexpectedResponse`**: Raised if the service returns an unexpected path or message type [src/edge_tts/communicate.py:459-462]().
*   **`NoAudioReceived`**: Raised if a session ends without any binary data being yielded [src/edge_tts/communicate.py:575-577]().

Sources: [src/edge_tts/communicate.py:558-587](), [src/edge_tts/drm.py:75-99]()

## Class Structure and Dependencies

```mermaid
classDiagram
    class Communicate {
        -tts_config: TTSConfig
        -texts: Generator[bytes]
        -state: CommunicateState
        +stream() AsyncGenerator
        +save(audio_fname, metadata_fname) async
        +stream_sync() Generator
        +save_sync(audio_fname, metadata_fname)
        -__stream() AsyncGenerator
        -__parse_metadata(data) TTSChunk
    }
    
    class DRM {
        +clock_skew_seconds: float
        +adj_clock_skew_seconds(skew_seconds) void
        +generate_sec_ms_gec() str
    }
    
    class TTSConfig {
        +voice: str
        +rate: str
        +volume: str
        +pitch: str
    }
    
    Communicate --> DRM : Uses for Sec-MS-GEC
    Communicate --> TTSConfig : Holds configuration
    Communicate ..> TTSChunk : Yields
```
Sources: [src/edge_tts/communicate.py:331-648](), [src/edge_tts/drm.py:19-133](), [src/edge_tts/data_classes.py:10-53]()

## State Management

The `Communicate` class maintains an internal `state` (type `CommunicateState`) to track progress across multiple text chunks:

```python
self.state: CommunicateState = {
    "partial_text": b"",              # Text currently being processed
    "offset_compensation": 0,         # Global offset in ticks
    "last_duration_offset": 0,        # End of the last word
    "stream_was_called": False,       # Prevent multiple stream() calls
}
```
Sources: [src/edge_tts/communicate.py:385-390](), [src/edge_tts/typing.py:19-25]()

## Usage Examples

### Asynchronous Streaming
```python
from edge_tts import Communicate

communicate = Communicate("Hello", "en-US-AriaNeural")
async for chunk in communicate.stream():
    if chunk["type"] == "audio":
        # Process bytes
        pass
    elif chunk["type"] == "WordBoundary":
        print(f"Word: {chunk['text']} at {chunk['offset']}")
```

### Saving to File
```python
import asyncio
from edge_tts import Communicate

async def main():
    communicate = Communicate("Hello world", "en-GB-SoniaNeural")
    await communicate.save("output.mp3")

asyncio.run(main())
```
Sources: [src/edge_tts/communicate.py:558-648]()

---

# Page: VoicesManager

# VoicesManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mypy.ini](mypy.ini)
- [src/edge_tts/__init__.py](src/edge_tts/__init__.py)
- [src/edge_tts/exceptions.py](src/edge_tts/exceptions.py)
- [src/edge_tts/voices.py](src/edge_tts/voices.py)

</details>



## Purpose and Scope

The `VoicesManager` class and the `list_voices` function are the primary tools for discovering and filtering neural voices provided by the Microsoft Edge TTS service. They handle the retrieval of voice metadata, including locale, gender, and language attributes, while managing authentication and error recovery.

For information about the actual communication with the TTS service, see [Communicate (4.1)](./4.1-Communicate). For understanding how the entire system works together, see [Overview (1)](./1-Overview).

## Class Structure and Functionality

The following diagram maps the logical voice discovery components to the code entities in `src/edge_tts/voices.py`.

```mermaid
classDiagram
    class VoicesManager {
        +voices: List[VoicesManagerVoice]
        +called_create: bool
        +create(custom_voices: Optional[List[Voice]]) VoicesManager$
        +find(**kwargs: Unpack[VoicesManagerFind]) List[VoicesManagerVoice]
    }
    
    class list_voices {
        <<async function>>
        +list_voices(connector, proxy) List[Voice]
    }

    class __list_voices {
        <<async function>>
        -internal_fetch(session, ssl_ctx, proxy) List[Voice]
    }
    
    VoicesManager ..> list_voices : calls in create()
    list_voices ..> __list_voices : wraps for retry logic
    __list_voices ..> DRM : generate_sec_ms_gec()
```
Sources: [src/edge_tts/voices.py:19-21](), [src/edge_tts/voices.py:58-60](), [src/edge_tts/voices.py:86-110]()

### Core Components
*   **`list_voices`**: The entry point for fetching the raw list of voices from the Microsoft service. It manages the `aiohttp.ClientSession` and implements a retry mechanism for 403 Forbidden errors. [src/edge_tts/voices.py:58-83]()
*   **`VoicesManager`**: A stateful wrapper that allows for efficient filtering of voices. It must be initialized via the asynchronous `create()` method. [src/edge_tts/voices.py:86-123]()
*   **`__list_voices`**: A private helper that constructs the HTTP request with necessary DRM headers and URL parameters (`Sec-MS-GEC` and `Sec-MS-GEC-Version`). [src/edge_tts/voices.py:19-55]()

## Data Flow and Integration

The following sequence diagram illustrates how a client interacts with the `VoicesManager` to resolve a specific voice from the remote service.

```mermaid
sequenceDiagram
    participant Client
    participant VM as "VoicesManager (Code Entity)"
    participant LV as "list_voices (Function)"
    participant DRM as "DRM (Module)"
    participant MS as "Microsoft TTS Service (Remote)"
    
    Client->>VM: create()
    activate VM
    VM->>LV: list_voices()
    activate LV
    LV->>DRM: generate_sec_ms_gec()
    DRM-->>LV: auth_token
    LV->>MS: GET /consumer/speech/voices/list?Sec-MS-GEC=...
    
    alt 403 Forbidden (Clock Skew)
        MS-->>LV: 403 Error
        LV->>DRM: handle_client_response_error(e)
        LV->>MS: Retry GET with adjusted headers
    end
    
    MS-->>LV: JSON Voice List
    LV-->>VM: List[Voice]
    VM->>VM: Map Language from Locale (split "-")
    VM-->>Client: VoicesManager Instance
    deactivate LV
    deactivate VM
    
    Client->>VM: find(Gender="Male", Language="en")
    VM->>VM: Filter internal list
    VM-->>Client: Matching Voices
```
Sources: [src/edge_tts/voices.py:35-43](), [src/edge_tts/voices.py:74-82](), [src/edge_tts/voices.py:96-108](), [src/edge_tts/voices.py:110-122]()

## Voice Data Structure

The `VoicesManager` transforms the raw `Voice` dictionary into a `VoicesManagerVoice` by extracting the base language from the locale.

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `Name` | `str` | Full internal identifier | `"Microsoft Server Speech... (en-US, AriaNeural)"` |
| `ShortName` | `str` | The identifier used in the `--voice` argument | `"en-US-AriaNeural"` |
| `Gender` | `str` | Voice gender | `"Female"` |
| `Locale` | `str` | Full regional code | `"en-US"` |
| `Language` | `str` | Base language code (derived) | `"en"` |
| `FriendlyName`| `str` | Human-readable description | `"Microsoft Aria Online (Natural)..."` |
| `VoiceTag` | `dict`| Metadata including `ContentCategories` and `VoicePersonalities` | `{"ContentCategories": ["News"], ...}` |

Sources: [src/edge_tts/voices.py:104-106](), [src/edge_tts/typing.py:1-20]()

## Implementation Details

### Normalization and Defaults
During the fetch process in `__list_voices`, the engine ensures that the `VoiceTag` dictionary and its sub-keys (`ContentCategories`, `VoicePersonalities`) exist, defaulting to empty lists if the server response omits them. This prevents `KeyError` during filtering.
Sources: [src/edge_tts/voices.py:45-54]()

### Filtering Logic
The `find()` method uses dictionary subset comparison to filter voices. It checks if the provided keyword arguments are a subset of the voice's attributes.
```python
matching_voices = [
    voice for voice in self.voices if kwargs.items() <= voice.items()
]
```
Sources: [src/edge_tts/voices.py:119-122]()

### Error Handling
*   **Initialization Guard**: Calling `find()` before `create()` results in a `RuntimeError`. [src/edge_tts/voices.py:114-117]()
*   **Authentication**: If the voice list request returns a `403`, the system invokes `DRM.handle_client_response_error` to synchronize clocks and regenerate tokens before retrying exactly once. [src/edge_tts/voices.py:77-82]()
*   **SSL Context**: Requests use a default SSL context initialized with `certifi` to ensure cross-platform compatibility. [src/edge_tts/voices.py:16]()

## Usage Examples

### Discovering Voices Programmatically
```python
import edge_tts

async def main():
    # 1. Direct list fetch
    voices = await edge_tts.list_voices()
    
    # 2. Using the Manager for complex filtering
    manager = await edge_tts.VoicesManager.create()
    
    # Find a specific voice by ShortName
    guy = manager.find(ShortName="en-US-GuyNeural")
    
    # Find all Chinese female voices
    cn_female = manager.find(Gender="Female", Language="zh")
```
Sources: [src/edge_tts/voices.py:58-73](), [src/edge_tts/voices.py:96-122]()

---

# Page: SubMaker

# SubMaker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/edge_tts/data_classes.py](src/edge_tts/data_classes.py)
- [src/edge_tts/srt_composer.py](src/edge_tts/srt_composer.py)
- [src/edge_tts/submaker.py](src/edge_tts/submaker.py)

</details>



## Purpose and Scope

The `SubMaker` class is a dedicated component in the `edge-tts` system that generates synchronized subtitles from text-to-speech boundary data. It processes timing information received during speech synthesis—specifically `WordBoundary` and `SentenceBoundary` events—and converts them into standardized SRT (SubRip Text) format subtitles using a built-in `srt_composer`.

For information about the overall TTS process and how boundary events are triggered, see [Communicate](4.1).

Sources: [src/edge_tts/submaker.py:1-13](), [src/edge_tts/submaker.py:19-25]()

## System Integration

The `SubMaker` component acts as a consumer of metadata generated during the WebSocket communication handled by the `Communicate` class.

### Data Flow: From WebSocket to SRT
```mermaid
graph TD
    subgraph "External Service"
        MS["Microsoft Edge TTS"]
    end

    subgraph "edge_tts.communicate"
        Comm["Communicate.stream()"]
    end

    subgraph "edge_tts.submaker"
        SM["SubMaker.feed()"]
        SRT["SubMaker.get_srt()"]
    end

    subgraph "edge_tts.srt_composer"
        Comp["compose()"]
        Sub["Subtitle Object"]
    end

    MS -- "Metadata (json)" --> Comm
    Comm -- "TTSChunk (dict)" --> SM
    SM -- "Instantiates" --> Sub
    SM -- "Calls" --> Comp
    Comp -- "Returns" --> SRT
```

Sources: [src/edge_tts/submaker.py:19-48](), [src/edge_tts/submaker.py:50-57]()

## Class Structure

The `SubMaker` class manages a collection of subtitle cues and ensures that the message types processed are consistent throughout the lifecycle of the instance.

### Code Entity Space Mapping
```mermaid
classDiagram
    class SubMaker {
        +cues: List~Subtitle~
        +type: Optional~str~
        +feed(msg: TTSChunk)
        +get_srt() str
    }

    class Subtitle {
        +index: int
        +start: timedelta
        +end: timedelta
        +content: str
        +to_srt() str
    }

    class TTSChunk {
        <<TypedDict>>
        +type: str
        +offset: int
        +duration: int
        +text: str
    }

    SubMaker "1" *-- "many" Subtitle : contains
    SubMaker ..> TTSChunk : consumes
```

Sources: [src/edge_tts/submaker.py:10-17](), [src/edge_tts/srt_composer.py:42-67](), [src/edge_tts/typing.py:1-20]()

## Detailed Functionality

### Initialization
When a `SubMaker` instance is created, it initializes an empty list of `cues` and sets the initial `type` to `None`. The `type` attribute is used to lock the instance to either `WordBoundary` or `SentenceBoundary` mode upon the first call to `feed()`.

Sources: [src/edge_tts/submaker.py:15-17]()

### Processing Boundaries (`feed`)
The `feed` method accepts a `TTSChunk` and converts it into a `Subtitle` object.

1.  **Validation**: It ensures the message type is either `WordBoundary` or `SentenceBoundary` [src/edge_tts/submaker.py:29-32]().
2.  **Type Locking**: If `self.type` is unset, it adopts the type of the first message. Subsequent messages must match this type or a `ValueError` is raised [src/edge_tts/submaker.py:34-39]().
3.  **Timing Conversion**: The TTS service provides offsets and durations in **100-nanosecond ticks**. `SubMaker` converts these to Python `timedelta` objects by dividing the values by 10 to reach microseconds [src/edge_tts/submaker.py:44-45]().
4.  **Cue Creation**: A new `Subtitle` object is appended to `self.cues` with an auto-incrementing index [src/edge_tts/submaker.py:41-48]().

Sources: [src/edge_tts/submaker.py:19-48]()

### Generating SRT Output
The `get_srt()` method (and the `__str__` wrapper) utilizes the `srt_composer.compose` function to transform the list of `Subtitle` objects into a valid SRT string.

Sources: [src/edge_tts/submaker.py:50-60]()

## Internal Subtitle Composition

`SubMaker` relies on a internal module `srt_composer.py`, which is a simplified version of the `srt` library, optimized for `edge-tts` to avoid external dependency issues.

### Timing and Formatting
The `srt_composer` handles the conversion of `timedelta` objects into the specific SRT timestamp format: `HH:MM:SS,mmm`.

| Unit | Logic | Source |
| :--- | :--- | :--- |
| **Hours** | `divmod(seconds, 3600)` + `days * 24` | [src/edge_tts/srt_composer.py:164-165]() |
| **Minutes** | `divmod(remainder, 60)` | [src/edge_tts/srt_composer.py:166]() |
| **Milliseconds** | `microseconds // 1000` | [src/edge_tts/srt_composer.py:167]() |

### Content Sanitization
The `make_legal_content` function ensures that subtitle content does not contain illegal blank lines or excessive whitespace that would break SRT parsers.

Sources: [src/edge_tts/srt_composer.py:120-144]()

## Technical Considerations

*   **Tick Rate**: The system assumes a base rate where 1 tick = 100 nanoseconds. This is why `offset / 10` yields microseconds [src/edge_tts/submaker.py:44]().
*   **Boundary Selection**: Users can choose between `WordBoundary` (one entry per word) or `SentenceBoundary` (one entry per sentence) in the `TTSConfig` [src/edge_tts/data_classes.py:22](). `SubMaker` will strictly enforce that an instance only contains one of these types [src/edge_tts/submaker.py:36-39]().
*   **Licensing**: While most of the project is LGPLv3, the `srt_composer.py` logic used by `SubMaker` is licensed under the MIT License [LICENSE:1-12](), [src/edge_tts/srt_composer.py:1-14]().

Sources: [src/edge_tts/submaker.py:29-48](), [src/edge_tts/data_classes.py:22](), [src/edge_tts/srt_composer.py:163-168]()

---

# Page: DRM and Security

# DRM and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylintrc](pylintrc)
- [src/edge_tts/constants.py](src/edge_tts/constants.py)
- [src/edge_tts/drm.py](src/edge_tts/drm.py)

</details>



This page documents the Digital Rights Management (DRM) and security mechanisms used in `edge-tts` to authenticate with Microsoft's Edge TTS service. It focuses on the token generation process, clock skew correction, MUID generation, and how these security features integrate with the communication flow.

## DRM Class Overview

The DRM system is primarily implemented in the `DRM` class, which provides methods for generating security tokens and handling time synchronization issues. The class uses a static design pattern where all methods and attributes are class-level.

```mermaid
classDiagram
    class DRM {
        +clock_skew_seconds: float
        +adj_clock_skew_seconds(skew_seconds: float): None
        +get_unix_timestamp(): float
        +parse_rfc2616_date(date: str): Optional[float]
        +handle_client_response_error(e: ClientResponseError): None
        +generate_sec_ms_gec(): str
        +generate_muid(): str
        +headers_with_muid(headers: Dict): Dict
    }
```

Sources: [src/edge_tts/drm.py:20-161]()

Key components:
- `clock_skew_seconds`: Static variable tracking the time difference between the client and Microsoft's servers [src/edge_tts/drm.py:25-25]().
- `generate_sec_ms_gec()`: Generates the required `Sec-MS-GEC` security token [src/edge_tts/drm.py:103-134]().
- `generate_muid()`: Creates a random Machine Unique Identifier (MUID) [src/edge_tts/drm.py:137-144]().
- `handle_client_response_error()`: Adjusts the internal clock skew based on server response headers [src/edge_tts/drm.py:76-100]().

## Security Token Generation

The core security mechanism is the `Sec-MS-GEC` token. This token is a SHA-256 hash derived from the current time (adjusted for skew) and a hardcoded `TRUSTED_CLIENT_TOKEN`.

### Token Generation Algorithm

```mermaid
flowchart TD
    A["DRM.get_unix_timestamp()"]
    B["Add WIN_EPOCH (11644473600)"]
    C["Round down to nearest 5 mins\n(ticks -= ticks % 300)"]
    D["Convert to 100ns intervals\n(Windows File Time)"]
    E["Concatenate with\nTRUSTED_CLIENT_TOKEN"]
    F["SHA-256 Hash"]
    G["Hex Digest (Uppercase)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [src/edge_tts/drm.py:103-134](), [src/edge_tts/constants.py:4-4]()

The implementation details [src/edge_tts/drm.py:119-134]():
1. **Time Correction**: Uses `DRM.get_unix_timestamp()` which adds `clock_skew_seconds` to the local UTC time.
2. **Epoch Shift**: Converts Unix time to Windows File Time by adding `WIN_EPOCH` (11644473600).
3. **Windowing**: The timestamp is rounded down to the nearest 300 seconds (5 minutes) to ensure token stability over short periods.
4. **Hashing**: The resulting tick count is concatenated with the `TRUSTED_CLIENT_TOKEN` ("6A5AA1D4EAFF4E9FB37E23D68491D6F4") and hashed using SHA-256.

## MUID and Header Security

In addition to the GEC token, the library generates a Machine Unique Identifier (MUID) to emulate browser behavior.

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **MUID Generation** | `secrets.token_hex(16).upper()` | Generates a random 16-byte hex string [src/edge_tts/drm.py:144-144](). |
| **Cookie Injection** | `headers_with_muid()` | Injects the MUID as a `muid` cookie into the request headers [src/edge_tts/drm.py:159-159](). |
| **Version String** | `SEC_MS_GEC_VERSION` | Formatted as `1-{CHROMIUM_FULL_VERSION}` [src/edge_tts/constants.py:13-13](). |

## Clock Skew Correction

If the client system clock is out of sync with Microsoft's servers, the service returns a `403 Forbidden` error. The library automatically recovers by calculating the skew from the server's `Date` header.

```mermaid
sequenceDiagram
    participant C as "Communicate.stream()"
    participant D as "DRM Class"
    participant S as "Microsoft Server"
    
    C->>S: "Request with Token (Skewed Time)"
    S-->>C: "403 Forbidden (with Date header)"
    Note over C: "Catch ClientResponseError"
    C->>D: "handle_client_response_error(e)"
    D->>D: "parse_rfc2616_date(e.headers['Date'])"
    D->>D: "Update clock_skew_seconds"
    Note over C: "Retry Stream"
    C->>D: "generate_sec_ms_gec() (Corrected)"
    D-->>C: "New Valid Token"
    C->>S: "Successful Connection"
```

Sources: [src/edge_tts/drm.py:76-100](), [src/edge_tts/communicate.py:574-587]()

The `handle_client_response_error` function performs the following [src/edge_tts/drm.py:89-100]():
1. Verifies the existence of the `Date` header in the error response.
2. Parses the RFC 2616 date string using `strptime` [src/edge_tts/drm.py:68-68]().
3. Calculates the delta between the server's reported time and the client's current skewed time.
4. Updates `DRM.clock_skew_seconds` globally for all future requests.

## Integration in Communication Flow

The security tokens are integrated during the WebSocket handshake in the `Communicate` class.

```mermaid
flowchart TD
    Start["Communicate.stream()"]
    GenToken["DRM.generate_sec_ms_gec()"]
    Connect["session.ws_connect()"]
    ErrorCheck{"HTTP 403?"}
    HandleSkew["DRM.handle_client_response_error()"]
    Retry["Retry __stream()"]
    
    Start --> GenToken
    GenToken --> Connect
    Connect --> ErrorCheck
    ErrorCheck -- "Yes" --> HandleSkew
    HandleSkew --> Retry
    Retry --> GenToken
    ErrorCheck -- "No" --> Success["Process Audio Data"]
```

Sources: [src/edge_tts/communicate.py:448-451](), [src/edge_tts/communicate.py:574-587]()

The WebSocket URL is constructed using these security parameters [src/edge_tts/communicate.py:448-451]():
- `TrustedClientToken`: The static `TRUSTED_CLIENT_TOKEN`.
- `Sec-MS-GEC`: The dynamic token from `DRM.generate_sec_ms_gec()`.
- `Sec-MS-GEC-Version`: The version string from `constants.SEC_MS_GEC_VERSION`.

## Security Constants

| Constant | Value / Source | Description |
|----------|----------------|-------------|
| `TRUSTED_CLIENT_TOKEN` | `6A5AA1D4EAFF4E9FB37E23D68491D6F4` | Static key used for GEC hashing [src/edge_tts/constants.py:4-4](). |
| `WIN_EPOCH` | `11644473600` | Offset between Unix (1970) and Windows (1601) epochs [src/edge_tts/drm.py:16-16](). |
| `S_TO_NS` | `1e9` | Seconds to nanoseconds conversion [src/edge_tts/drm.py:17-17](). |
| `CHROMIUM_FULL_VERSION` | `143.0.3650.75` | Emulated browser version for headers [src/edge_tts/constants.py:11-11](). |

Sources: [src/edge_tts/constants.py:1-20](), [src/edge_tts/drm.py:16-17]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/edge_tts/constants.py](src/edge_tts/constants.py)
- [src/edge_tts/data_classes.py](src/edge_tts/data_classes.py)
- [src/edge_tts/srt_composer.py](src/edge_tts/srt_composer.py)
- [src/edge_tts/typing.py](src/edge_tts/typing.py)

</details>



This document provides a high-level overview of the internal architecture and design of the `edge-tts` package. It describes the core components, data flow, and the relationships between various modules.

## System Architecture Overview

The `edge-tts` package is designed to communicate with Microsoft's Edge Text-to-Speech service through a WebSocket connection. The system follows a modular architecture with clean separation of concerns between its components.

```mermaid
flowchart TD
    subgraph "Client-Facing Interfaces"
        API["Python API"]
        CLI["Command-Line Interface"]
    end
    
    subgraph "Core System Components"
        COM["Communicate Class"]
        VM["VoicesManager"]
        SM["SubMaker"]
        DRM["DRM Security"]
    end
    
    subgraph "External Services"
        WS["Microsoft Edge TTS WebSocket Service"]
    end
    
    API --> COM
    CLI --> COM
    VM --> WS
    COM --> WS
    COM --> DRM
    COM --> SM
    
    WS --> |"Audio Data"| COM
    WS --> |"Word Boundaries"| COM
    COM --> |"Audio Chunks"| API
    COM --> |"Metadata"| SM
    SM --> |"Subtitles"| API
```

Sources: [src/edge_tts/communicate.py:331-649](), [src/edge_tts/voices_manager.py:1-150]()

## Key Components and Data Models

The internal logic is driven by a set of specialized classes and data structures. While the `Communicate` class manages the lifecycle of a TTS request, it relies on shared types and constants for configuration and state management.

```mermaid
classDiagram
    class Communicate {
        -TTSConfig tts_config
        -CommunicateState state
        +stream() AsyncGenerator~TTSChunk~
        +save(audio_fname) async
    }
    
    class TTSConfig {
        +str voice
        +str rate
        +str volume
        +str pitch
        +Literal boundary
        +validate_string_param()
    }
    
    class TTSChunk {
        <<TypedDict>>
        +Literal type
        +bytes data
        +float duration
        +float offset
        +str text
    }
    
    class VoicesManager {
        +list_voices()
        +find()
    }
    
    class Subtitle {
        +int index
        +timedelta start
        +timedelta end
        +str content
        +to_srt()
    }
    
    Communicate *-- TTSConfig : uses
    Communicate ..> TTSChunk : yields
    SubMaker ..> Subtitle : creates
```

Sources: [src/edge_tts/data_classes.py:12-77](), [src/edge_tts/typing.py:10-18](), [src/edge_tts/typing.py:54-63](), [src/edge_tts/srt_composer.py:42-118]()

### Constants and Configuration
The package uses a centralized set of constants for service URLs, browser emulation headers, and audio format specifications. These values ensure that the client mimics a legitimate Microsoft Edge browser session.
For details, see [Constants and Configuration](#5.1).

Sources: [src/edge_tts/constants.py:1-46]()

### Types and Data Models
The system employs a rigorous type system using `TypedDict` and `dataclasses`. This includes `TTSConfig` for validating user input (rate, volume, pitch) and `CommunicateState` for tracking byte offsets and audio duration during a stream.
For details, see [Types and Data Models](#5.2).

Sources: [src/edge_tts/typing.py:1-63](), [src/edge_tts/data_classes.py:1-92]()

## Data Flow and Utilities

The package includes several utility modules that handle specialized tasks such as subtitle composition and voice filtering.

### Text Processing and Streaming
The `Communicate` class handles the conversion of raw text into SSML (Speech Synthesis Markup Language) and manages the asynchronous streaming of audio data. It uses the `TTSConfig` object to ensure that parameters like voice and rate are in the format expected by the Microsoft service.

Sources: [src/edge_tts/data_classes.py:43-77](), [src/edge_tts/communicate.py:331-649]()

### Subtitle Generation
Subtitles are generated by processing boundary metadata received from the TTS service. The internal `srt_composer` module provides the `Subtitle` class and formatting logic to turn these boundaries into valid SRT files.
For details, see [Utility Functions](#5.3).

Sources: [src/edge_tts/srt_composer.py:1-170]()

### Voice Management
The `VoicesManager` provides a high-level interface for discovering available neural voices. It uses internal types like `Voice` and `VoicesManagerVoice` to represent the metadata returned by the service.
For details, see [Types and Data Models](#5.2).

Sources: [src/edge_tts/typing.py:27-44](), [src/edge_tts/voices_manager.py:48-150]()

## Internal Child Pages

- [Constants and Configuration](#5.1) — Documentation of the constants and configuration values used throughout the package, including `WSS_URL`, `VOICE_LIST`, and audio format specs.
- [Types and Data Models](#5.2) — Documentation of the type system, including `TTSChunk`, `Voice`, `CommunicateState`, and the `TTSConfig` dataclass.
- [Utility Functions](#5.3) — Documentation of utility functions, including the `srt_composer` module and internal helpers.

---

# Page: Constants and Configuration

# Constants and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/edge_tts/constants.py](src/edge_tts/constants.py)

</details>



This document provides a comprehensive overview of the constants and configuration values used throughout the `edge-tts` package. These constants define the service endpoints, default parameters, browser emulation strings, and audio specification values required for communication with Microsoft's Edge TTS service.

## Overview of Constants

The `edge-tts` package relies on a set of predefined constants to establish connections, manage default behaviors, and provide consistent headers for HTTP and WebSocket requests. These constants are primarily defined in `src/edge_tts/constants.py`.

```mermaid
graph TD
    subgraph "Constants_by_Category"
        urls["Service Endpoints"]
        browser["Browser Emulation"]
        headers["HTTP Headers"]
        audio["Audio Specs"]
        defaults["Default Values"]
    end

    urls --> BASE_URL["BASE_URL"]
    urls --> WSS_URL["WSS_URL"]
    urls --> VOICE_LIST["VOICE_LIST"]
    
    browser --> CHROMIUM_FULL["CHROMIUM_FULL_VERSION"]
    browser --> CHROMIUM_MAJOR["CHROMIUM_MAJOR_VERSION"]
    browser --> SEC_MS_GEC["SEC_MS_GEC_VERSION"]
    
    headers --> BASE_HEADERS["BASE_HEADERS"]
    headers --> WSS_HEADERS["WSS_HEADERS"]
    headers --> VOICE_HEADERS["VOICE_HEADERS"]
    
    audio --> TICKS_PER_SECOND["TICKS_PER_SECOND"]
    audio --> MP3_BITRATE["MP3_BITRATE_BPS"]

    defaults --> DEFAULT_VOICE["DEFAULT_VOICE"]
```

Sources: [src/edge_tts/constants.py:1-46]()

## Service Endpoints

The package uses several endpoint URLs to communicate with Microsoft's Edge TTS service. These endpoints are constructed using a base URL and a hardcoded trusted client token.

| Constant | Value | Description |
|----------|-------|-------------|
| `BASE_URL` | `speech.platform.bing.com/consumer/speech/synthesize/readaloud` | Base domain for all TTS service endpoints [src/edge_tts/constants.py:3]() |
| `TRUSTED_CLIENT_TOKEN` | `6A5AA1D4EAFF4E9FB37E23D68491D6F4` | Token used for authenticating with the service [src/edge_tts/constants.py:4]() |
| `WSS_URL` | `wss://{BASE_URL}/edge/v1?TrustedClientToken={TRUSTED_CLIENT_TOKEN}` | WebSocket URL for real-time TTS streaming [src/edge_tts/constants.py:6]() |
| `VOICE_LIST` | `https://{BASE_URL}/voices/list?trustedclienttoken={TRUSTED_CLIENT_TOKEN}` | URL for retrieving available neural voices [src/edge_tts/constants.py:7]() |

Sources: [src/edge_tts/constants.py:3-7]()

## HTTP Headers and Browser Emulation

The package emulates a Microsoft Edge browser to maintain compatibility. Headers are structured hierarchically, starting from `BASE_HEADERS`.

### Browser Versioning
The emulation is pinned to a specific Chromium version to ensure the `Sec-MS-GEC` token generation logic (which depends on the version string) remains valid.

| Constant | Value | Description |
|----------|-------|-------------|
| `CHROMIUM_FULL_VERSION` | `143.0.3650.75` | Full version of Edge/Chrome being emulated [src/edge_tts/constants.py:11]() |
| `CHROMIUM_MAJOR_VERSION` | `143` | Major version used in User-Agent and Sec-CH-UA [src/edge_tts/constants.py:12]() |
| `SEC_MS_GEC_VERSION` | `1-143.0.3650.75` | Version string used for DRM token generation [src/edge_tts/constants.py:13]() |

### Header Dictionaries

```mermaid
flowchart TD
    subgraph "Header_Composition"
        BASE["BASE_HEADERS (User-Agent, Accept-Lang)"]
        WSS["WSS_HEADERS (Pragma, Origin)"]
        VOICE["VOICE_HEADERS (Authority, Sec-Fetch)"]
    end
    
    BASE -- "updated into" --> WSS
    BASE -- "updated into" --> VOICE
    
    subgraph "Implementation_Usage"
        Comm["Communicate Class"]
        VM["VoicesManager / list_voices"]
    end
    
    WSS --> Comm
    VOICE --> VM
```

*   **`BASE_HEADERS`**: Contains the `User-Agent` (emulating Windows 10 Edge), `Accept-Encoding` (including `zstd`), and `Accept-Language` [src/edge_tts/constants.py:14-20]().
*   **`WSS_HEADERS`**: Inherits from `BASE_HEADERS` and adds WebSocket-specific fields like `Origin: chrome-extension://jdiccldimpdaibmpdkjnbmckianbfold` [src/edge_tts/constants.py:21-27]().
*   **`VOICE_HEADERS`**: Inherits from `BASE_HEADERS` and adds Client Hints (`Sec-CH-UA`) and Fetch metadata for REST calls [src/edge_tts/constants.py:28-38]().

Sources: [src/edge_tts/constants.py:11-38]()

## Audio Specification Constants

The service defaults to the `audio-24khz-48kbitrate-mono-mp3` format. To accurately calculate time offsets and durations for subtitles, the package uses specific constants related to this Constant Bitrate (CBR) format.

| Constant | Value | Description |
|----------|-------|-------------|
| `TICKS_PER_SECOND` | `10,000,000` | Microsoft uses 100-nanosecond units (ticks) for metadata [src/edge_tts/constants.py:44]() |
| `MP3_BITRATE_BPS` | `48,000` | The bitrate of the MP3 stream in bits per second [src/edge_tts/constants.py:45]() |

These constants allow the `Communicate` class to perform offset compensation when the stream does not start at byte 0 [src/edge_tts/constants.py:40-43]().

Sources: [src/edge_tts/constants.py:40-46]()

## Default Values and Versioning

*   **`DEFAULT_VOICE`**: Set to `en-US-EmmaMultilingualNeural` [src/edge_tts/constants.py:9]().
*   **Package Version**: Defined in `src/edge_tts/version.py` as `__version__` and `__version_info__` [src/edge_tts/version.py:3-4]().

## Configuration Flow in Code

This diagram associates system configuration logic with the specific code entities that consume them.

```mermaid
flowchart LR
    subgraph "Code_Entity_Space"
        direction TB
        C_COMM["class Communicate"]
        C_VM["class VoicesManager"]
        F_LV["function list_voices"]
        M_DRM["module drm"]
    end

    subgraph "Configuration_Space"
        direction TB
        WSS_U["WSS_URL"]
        WSS_H["WSS_HEADERS"]
        V_L["VOICE_LIST"]
        V_H["VOICE_HEADERS"]
        GEC_V["SEC_MS_GEC_VERSION"]
        TICKS["TICKS_PER_SECOND"]
    end

    WSS_U --> C_COMM
    WSS_H --> C_COMM
    TICKS --> C_COMM
    
    V_L --> C_VM
    V_H --> C_VM
    
    V_L --> F_LV
    V_H --> F_LV
    
    GEC_V --> M_DRM
```

Sources: [src/edge_tts/constants.py:1-46](), [src/edge_tts/version.py:1-5]()

---

# Page: Types and Data Models

# Types and Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/edge_tts/data_classes.py](src/edge_tts/data_classes.py)
- [src/edge_tts/srt_composer.py](src/edge_tts/srt_composer.py)
- [src/edge_tts/typing.py](src/edge_tts/typing.py)

</details>



This page documents the type system and data models used throughout the `edge-tts` package. It covers the structured data representations that form the foundation of communication between the internal components and the Microsoft Edge TTS service.

## Type System Overview

The `edge-tts` package employs a comprehensive type system to enforce data structure consistency and enable static type checking. The codebase utilizes `TypedDict` for JSON-like structures received from the network and `dataclasses` for internal configuration and validation.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        AudioData["Audio & Boundary Data"]
        VoiceMeta["Voice Metadata"]
        InternalState["Session State"]
        Config["User Configuration"]
    end

    subgraph "Code Entity Space (typing.py / data_classes.py)"
        TTSChunk["TTSChunk (TypedDict)"]
        Voice["Voice (TypedDict)"]
        VoiceTag["VoiceTag (TypedDict)"]
        VMVoice["VoicesManagerVoice (TypedDict)"]
        CState["CommunicateState (TypedDict)"]
        TConfig["TTSConfig (dataclass)"]
        UArgs["UtilArgs (Namespace)"]
    end

    AudioData -.-> TTSChunk
    VoiceMeta -.-> Voice
    VoiceMeta -.-> VMVoice
    InternalState -.-> CState
    Config -.-> TConfig
    Config -.-> UArgs

    Voice *-- VoiceTag
    Voice <|-- VMVoice
```

Sources: [src/edge_tts/typing.py:1-63](), [src/edge_tts/data_classes.py:1-92]()

## TypedDict Definitions

`TypedDict` classes are used to define the shape of dictionaries, primarily for data received from the WebSocket or returned by the `VoicesManager`.

### TTSChunk
The `TTSChunk` type represents a discrete unit of data yielded by the `Communicate.stream()` generator. It encapsulates either raw audio or metadata about timing boundaries.

| Key | Type | Description |
| :--- | :--- | :--- |
| `type` | `Literal["audio", "WordBoundary", "SentenceBoundary"]` | Discriminator for the chunk content. |
| `data` | `NotRequired[bytes]` | The raw audio data (only present if `type` is "audio"). |
| `duration` | `NotRequired[float]` | Duration in seconds (only for boundaries). |
| `offset` | `NotRequired[float]` | Offset from start in seconds (only for boundaries). |
| `text` | `NotRequired[str]` | The text associated with the boundary. |

Sources: [src/edge_tts/typing.py:10-18]()

### Voice and Metadata
These types define the structure of voice information returned by the Microsoft service and filtered by the `VoicesManager`.

```mermaid
classDiagram
    class VoiceTag {
        +List~str~ ContentCategories
        +List~str~ VoicePersonalities
    }
    class Voice {
        +str Name
        +str ShortName
        +str Gender
        +str Locale
        +str SuggestedCodec
        +str FriendlyName
        +str Status
        +VoiceTag VoiceTag
    }
    class VoicesManagerVoice {
        +str Language
    }
    Voice <|-- VoicesManagerVoice
    Voice *-- VoiceTag
```

Sources: [src/edge_tts/typing.py:20-45]()

### CommunicateState
`CommunicateState` tracks the internal progress of a `Communicate` instance, specifically for byte counting and offset synchronization.

- `partial_text`: Bytes of the current text fragment being processed [src/edge_tts/typing.py:57]().
- `offset_compensation`: Adjustment for timing offsets [src/edge_tts/typing.py:58]().
- `chunk_audio_bytes`: Bytes received in the current stream chunk [src/edge_tts/typing.py:61]().
- `cumulative_audio_bytes`: Total bytes received across the session [src/edge_tts/typing.py:62]().

Sources: [src/edge_tts/typing.py:54-63]()

## Data Classes and Validation

### TTSConfig
The `TTSConfig` dataclass represents the internal validated configuration used by the `Communicate` class. It performs normalization and regex-based validation of parameters during initialization.

#### Voice Normalization
The `__post_init__` method automatically converts short-form voice names (e.g., `en-US-AriaNeural`) into the long-form format required by the Microsoft service: `Microsoft Server Speech Text to Speech Voice (en-US, AriaNeural)` [src/edge_tts/data_classes.py:53-66]().

#### Validation Patterns
The class uses `validate_string_param` to enforce strict formatting:
- **Rate/Volume**: Must match `^[+-]\d+%$` (e.g., "+10%", "-5%") [src/edge_tts/data_classes.py:74-75]().
- **Pitch**: Must match `^[+-]\d+Hz$` (e.g., "+0Hz", "-2Hz") [src/edge_tts/data_classes.py:76]().

Sources: [src/edge_tts/data_classes.py:12-77]()

### UtilArgs
`UtilArgs` inherits from `argparse.Namespace` to provide type hints for the command-line arguments parsed in the `edge-tts` CLI. It includes fields for input (`text`, `file`), voice settings (`voice`, `rate`, `pitch`), and output targets (`write_media`, `write_subtitles`) [src/edge_tts/data_classes.py:79-92]().

## Subtitle Data Model

The `srt_composer` module defines the `Subtitle` class, which manages individual caption blocks.

```mermaid
classDiagram
    class Subtitle {
        +int index
        +timedelta start
        +timedelta end
        +str content
        +to_srt(eol) str
    }
    note for Subtitle "Inherits total_ordering\nSorted by (start, end, index)"
```

### Key Functions
- `to_srt()`: Formats the subtitle into a standard SRT block, including timestamp conversion via `timedelta_to_srt_timestamp` [src/edge_tts/srt_composer.py:94-118]().
- `make_legal_content()`: Sanitizes subtitle text by removing illegal blank lines and normalizing whitespace [src/edge_tts/srt_composer.py:120-144]().
- `sort_and_reindex()`: A generator that ensures subtitles are in chronological order and correctly numbered [src/edge_tts/srt_composer.py:171-202]().

Sources: [src/edge_tts/srt_composer.py:42-118](), [src/edge_tts/srt_composer.py:171-202]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/edge_playback/__init__.py](src/edge_playback/__init__.py)
- [src/edge_playback/util.py](src/edge_playback/util.py)
- [src/edge_playback/win32_playback.py](src/edge_playback/win32_playback.py)
- [src/edge_tts/__main__.py](src/edge_tts/__main__.py)
- [src/edge_tts/data_classes.py](src/edge_tts/data_classes.py)
- [src/edge_tts/srt_composer.py](src/edge_tts/srt_composer.py)

</details>



This document provides a technical overview of the utility functions within the `edge-tts` package. These utilities include the `srt_composer` for subtitle generation, data validation models, and the internal helpers used by the `edge-tts` and `edge-playback` command-line interfaces.

## Overview of Utility Modules

The utility functions are distributed across several modules, each serving a specific role in supporting the core TTS functionality:

*   **`srt_composer`**: A specialized module for creating SRT (SubRip) subtitle files.
*   **`data_classes`**: Contains the `TTSConfig` model which validates parameters like rate, volume, and pitch.
*   **`edge_playback` utilities**: Internal helpers for audio playback and platform-specific logic.

```mermaid
graph TD
    subgraph "Utility Layer"
        SRT["srt_composer.py"]
        DC["data_classes.py"]
        PB["edge_playback/util.py"]
        WIN["edge_playback/win32_playback.py"]
    end

    subgraph "Core Entities"
        SubMaker["SubMaker Class"]
        Comm["Communicate Class"]
        CLI["CLI Entrypoints"]
    end

    SubMaker -->|Uses| SRT
    Comm -->|Validates via| DC
    CLI -->|Plays via| PB
    PB -->|Windows Native| WIN
```

Sources: [src/edge_tts/srt_composer.py:1-14](), [src/edge_tts/data_classes.py:1-10](), [src/edge_playback/util.py:1-5]()

## SRT Composition (`srt_composer`)

The `srt_composer` module is a lightweight implementation for generating SRT files, derived from the `srt` library but optimized for `edge-tts` by removing parsing and legacy Python support [src/edge_tts/srt_composer.py:1-14]().

### The Subtitle Class
The `Subtitle` class represents a single timed text block. It implements `total_ordering` to allow sorting by start time [src/edge_tts/srt_composer.py:42-68]().

Key methods include:
*   `to_srt()`: Formats the object into a standard SRT block (Index, Timestamp Range, Content) [src/edge_tts/srt_composer.py:94-118]().
*   `__lt__()`: Defines sorting logic based on `start`, `end`, and `index` [src/edge_tts/srt_composer.py:78-86]().

### Timestamp and Content Logic
SRT requires specific formatting for time and text. The module provides helpers to ensure compliance:

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `timedelta_to_srt_timestamp` | Converts Python `timedelta` to `00:00:00,000` string. | Uses `divmod` to calculate hours/mins/secs and extracts microseconds for milliseconds [src/edge_tts/srt_composer.py:147-168](). |
| `make_legal_content` | Sanitizes subtitle text. | Removes leading/trailing newlines and collapses multiple blank lines using `MULTI_WS_REGEX` [src/edge_tts/srt_composer.py:120-144](). |
| `compose` | High-level generator. | Takes a sequence of `Subtitle` objects and yields a single joined string [src/edge_tts/srt_composer.py:214-236](). |

### Subtitle Processing Flow
The `sort_and_reindex` function ensures that subtitles are valid and sequential before export.

```mermaid
flowchart TD
    Input["List of Subtitle Objects"] --> Filter["Filter via SUBTITLE_SKIP_CONDITIONS"]
    Filter -->|"Skip if"| Empty["Empty Content"]
    Filter -->|"Skip if"| Neg["Start < 0s"]
    Filter -->|"Skip if"| Order["Start >= End"]
    
    Filter --> Sort["Sort by Start Time"]
    Sort --> Reindex["Assign sequential indices (1, 2, 3...)"]
    Reindex --> Output["Cleaned Subtitle Stream"]
```

Sources: [src/edge_tts/srt_composer.py:29-33](), [src/edge_tts/srt_composer.py:171-211]()

## Data Models and Validation (`data_classes`)

The `TTSConfig` dataclass acts as a gatekeeper for parameters sent to the Microsoft Edge TTS service.

### TTSConfig Validation
During `__post_init__`, the class performs rigorous regex validation to ensure the service does not reject the request [src/edge_tts/data_classes.py:43-77]().

*   **Voice Normalization**: If a short-name voice (e.g., `en-US-GuyNeural`) is provided, it is transformed into the full service string: `Microsoft Server Speech Text to Speech Voice (en-US, GuyNeural)` [src/edge_tts/data_classes.py:53-66]().
*   **Parameter Constraints**:
    *   `rate`: Must match `^[+-]\d+%$` [src/edge_tts/data_classes.py:74]().
    *   `volume`: Must match `^[+-]\d+%$` [src/edge_tts/data_classes.py:75]().
    *   `pitch`: Must match `^[+-]\d+Hz$` [src/edge_tts/data_classes.py:76]().

### UtilArgs
The `UtilArgs` class inherits from `argparse.Namespace` to provide type hinting for CLI arguments used in `edge_tts.util` [src/edge_tts/data_classes.py:79-92]().

Sources: [src/edge_tts/data_classes.py:13-77]()

## Playback Utilities (`edge_playback`)

The `edge_playback` package uses specific utilities to handle audio output across different operating systems.

### Windows Native Playback
On Windows, `edge-playback` can play audio without external dependencies (like `mpv`) by using the `winmm` DLL via `ctypes`.

*   **`play_mp3_win32`**: The primary function for Windows audio [src/edge_playback/win32_playback.py:8-53]().
*   **MCI Commands**: It uses Media Control Interface (MCI) strings. It converts long file paths to DOS-safe short paths using `GetShortPathNameW` to avoid encoding issues in the MCI command string [src/edge_playback/win32_playback.py:25-36]().
*   **Workflow**:
    1. `Open "path" Type MPEGVideo Alias theMP3`
    2. `Play theMP3 Wait`
    3. `Close theMP3`

### Error Reporting
The `pr_err` function in `edge_playback.util` provides a standard way to write error messages to `sys.stderr` [src/edge_playback/util.py:6-8]().

Sources: [src/edge_playback/win32_playback.py:8-53](), [src/edge_playback/util.py:1-9]()

## Summary of Key Utility Entities

| Entity | Location | Role |
| :--- | :--- | :--- |
| `Subtitle` | `srt_composer.py` | Data structure for timed text blocks [src/edge_tts/srt_composer.py:42](). |
| `TTSConfig` | `data_classes.py` | Validates and formats TTS parameters [src/edge_tts/data_classes.py:13](). |
| `play_mp3_win32` | `win32_playback.py` | Native Windows audio playback via `winmm.dll` [src/edge_playback/win32_playback.py:8](). |
| `compose` | `srt_composer.py` | Final string assembly for SRT files [src/edge_tts/srt_composer.py:214](). |
| `pr_err` | `util.py` (playback) | Standardized stderr logging [src/edge_playback/util.py:6](). |

Sources: [src/edge_tts/srt_composer.py:1-236](), [src/edge_tts/data_classes.py:1-92](), [src/edge_playback/win32_playback.py:1-53]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [examples/async_audio_streaming_with_predefined_voice_and_subtitles.py](examples/async_audio_streaming_with_predefined_voice_and_subtitles.py)
- [examples/sync_audio_gen_with_predefined_voice.py](examples/sync_audio_gen_with_predefined_voice.py)
- [examples/sync_audio_streaming_with_predefined_voice_subtitles.py](examples/sync_audio_streaming_with_predefined_voice_subtitles.py)

</details>



This page provides practical examples and tutorials for using the `edge-tts` package. It covers both asynchronous and synchronous workflows, streaming, subtitle generation, and integration patterns.

## Python API Examples

### Basic Synchronous Audio Generation
While `edge-tts` is built on `asyncio`, it provides synchronous wrapper methods for simpler scripts that do not require an event loop. The `save_sync` method handles the connection and file writing internally.

```python
import edge_tts

TEXT = "Hello World!"
VOICE = "en-GB-SoniaNeural"
OUTPUT_FILE = "test.mp3"

def main() -> None:
    # Initialize the Communicate object
    communicate = edge_tts.Communicate(TEXT, VOICE)
    # Use the synchronous save method
    communicate.save_sync(OUTPUT_FILE)

if __name__ == "__main__":
    main()
```

Sources: [examples/sync_audio_gen_with_predefined_voice.py:1-20]()

### Streaming with Subtitles (Async)
Streaming allows processing audio data as it arrives from the Microsoft Edge TTS service. This is useful for reducing perceived latency or feeding data into other processes (like `SubMaker` for SRT generation).

```python
import asyncio
import edge_tts

async def amain() -> None:
    communicate = edge_tts.Communicate("Hello World!", "en-GB-SoniaNeural")
    submaker = edge_tts.SubMaker()
    
    with open("test.mp3", "wb") as file:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                file.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)

    with open("test.srt", "w", encoding="utf-8") as file:
        file.write(submaker.get_srt())
```

#### Data Flow: Async Streaming
The diagram below shows how `Communicate.stream()` yields different chunk types to be handled by the application logic.

```mermaid
graph TD
    subgraph "Application Loop"
        "StreamIter[communicate.stream()]" --> "Chunk[dict]"
        "Chunk[dict]" --> "TypeCheck{chunk['type']}"
        "TypeCheck{chunk['type']}" -- "audio" --> "WriteFile[file.write]"
        "TypeCheck{chunk['type']}" -- "WordBoundary" --> "FeedSub[submaker.feed]"
        "TypeCheck{chunk['type']}" -- "SentenceBoundary" --> "FeedSub[submaker.feed]"
    end

    subgraph "Internal Entities"
        "Communicate[edge_tts.Communicate]"
        "SubMaker[edge_tts.SubMaker]"
    end

    "Communicate[edge_tts.Communicate]" -. "yields" .-> "StreamIter[communicate.stream()]"
    "FeedSub[submaker.feed]" --> "SubMaker[edge_tts.SubMaker]"
```

Sources: [examples/async_audio_streaming_with_predefined_voice_and_subtitles.py:1-33]()

### Streaming with Subtitles (Sync)
For environments where `asyncio` is not preferred, `stream_sync()` provides a generator-based interface to the same underlying WebSocket stream.

```python
import edge_tts

def main() -> None:
    communicate = edge_tts.Communicate("Hello World!", "en-GB-SoniaNeural")
    submaker = edge_tts.SubMaker()
    
    with open("test.mp3", "wb") as file:
        for chunk in communicate.stream_sync():
            if chunk["type"] == "audio":
                file.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                submaker.feed(chunk)

    with open("test.srt", "w", encoding="utf-8") as file:
        file.write(submaker.get_srt())
```

Sources: [examples/sync_audio_streaming_with_predefined_voice_subtitles.py:1-32]()

## Advanced Tutorials

### SRT-to-MP3 Workflow
A common requirement is converting existing subtitle files into spoken audio while maintaining timing. By using the `SubMaker` and `Communicate` classes, users can align generated audio with specific timestamps.

1.  **Parse SRT**: Extract text and timing from an SRT file.
2.  **Generate TTS**: Pass the text to `Communicate`.
3.  **Align**: Use `WordBoundary` metadata from the stream to verify alignment or adjust offsets.

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant CM as "edge_tts.Communicate"
    participant SM as "edge_tts.SubMaker"
    participant WSS as "Microsoft WebSocket"

    User->>CM: "init(text, voice)"
    User->>CM: "stream()"
    activate CM
    CM->>WSS: "Send SSML"
    WSS-->>CM: "Binary Audio Data"
    CM->>User: "yield {'type': 'audio', ...}"
    WSS-->>CM: "Metadata (WordBoundary)"
    CM->>User: "yield {'type': 'WordBoundary', ...}"
    User->>SM: "feed(chunk)"
    deactivate CM
    User->>SM: "get_srt()"
    SM-->>User: "Formatted SRT String"
```

Sources: [examples/async_audio_streaming_with_predefined_voice_and_subtitles.py:16-28](), [examples/sync_audio_streaming_with_predefined_voice_subtitles.py:17-27]()

### Dynamic Voice Selection
To build a robust application, you should not hardcode voice names. Instead, use `VoicesManager` to filter voices based on the user's locale or gender requirements.

```python
import asyncio
from edge_tts import VoicesManager, Communicate

async def main():
    voices = await VoicesManager.create()
    
    # Filter for a specific language and gender
    target_voice = voices.find(Gender="Female", Locale="en-AU")
    
    if target_voice:
        communicate = Communicate("G'day mate!", target_voice[0]["Name"])
        await communicate.save("australian_greeting.mp3")
```

Sources: [README.md:32-51]()

## Development and Testing
When writing examples or contributing to the codebase, ensure that your code adheres to the project's quality standards. The repository uses `mypy`, `pylint`, `isort`, and `black` to maintain consistency.

To run checks locally as defined in the CI workflow:
```bash
# Install dev dependencies
pip install .[dev]

# Run static analysis
mypy --pretty src examples
pylint examples src
isort --check-only --diff .
black --check --diff .
```

Sources: [.github/workflows/code-quality.yml:19-27]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.isort.cfg](.isort.cfg)
- [build_and_publish.sh](build_and_publish.sh)
- [format.sh](format.sh)
- [setup.cfg](setup.cfg)

</details>



This guide provides high-level information for developers who want to contribute to or modify the `edge-tts` project. It covers the project structure, development environment, and the tools used to maintain code health.

For detailed documentation on specific development topics, see the following child pages:
- [Code Quality and Standards](#7.1) — Details on `black`, `isort`, `mypy`, and `pylint`.
- [Building and Publishing](#7.2) — Instructions for packaging and PyPI distribution.
- [Testing](#7.3) — Information on functional tests and CI workflows.

## Development Environment Setup

The project uses a standard `setuptools` structure with a `src` layout. Development dependencies are defined as an extra in `setup.cfg`.

```mermaid
flowchart TD
    node_repo["Clone Repository"] --> node_dev_install["pip install -e ."]
    node_dev_install --> node_deps["pip install -e '.[dev]'"]
    node_deps --> node_verify["Run format.sh"]
    node_verify --> node_ready["Ready for Development"]

    subgraph "Environment Configuration"
        setup_cfg["setup.cfg"]
        isort_cfg[".isort.cfg"]
    end

    node_deps -.->|uses| setup_cfg
    node_verify -.->|uses| isort_cfg
```

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/rany2/edge-tts.git
    cd edge-tts
    ```
2.  **Install in development mode**: This links the `src` directory to your site-packages [setup.cfg:17-21]().
3.  **Install development dependencies**: Installs tools like `black`, `isort`, `mypy`, and `pylint` [setup.cfg:32-39]().

Sources: [setup.cfg:17-39](), [format.sh:1-4]()

## Code Quality and Standards

The project enforces strict formatting and typing standards to ensure maintainability. All Python files in `src` and `examples` must pass linting and type checking.

| Tool | Purpose | Configuration |
| :--- | :--- | :--- |
| **Black** | Deterministic code formatting | Default (88 chars) |
| **isort** | Import sorting and grouping | [.isort.cfg:1-8]() |
| **mypy** | Static type checking | Project-wide types |
| **pylint** | Bug and quality linting | Project standards |

A helper script `format.sh` is provided to run `black` and `isort` sequentially across the codebase [format.sh:1-4]().

For details, see [Code Quality and Standards](#7.1).

Sources: [.isort.cfg:1-8](), [format.sh:1-4](), [setup.cfg:32-39]()

## Project Architecture

The following diagram maps the logical components of the development workflow to the physical files in the repository.

```mermaid
graph LR
    subgraph "Source Code (src/)"
        direction TB
        pkg_tts["edge_tts/"]
        pkg_pb["edge_playback/"]
    end

    subgraph "Build & Meta"
        cfg_setup["setup.cfg"]
        script_build["build_and_publish.sh"]
    end

    subgraph "Dev Tools"
        script_fmt["format.sh"]
        cfg_isort[".isort.cfg"]
    end

    cfg_setup -->|Defines Metadata| pkg_tts
    cfg_setup -->|Defines Entrypoints| pkg_pb
    script_fmt -->|Formats| pkg_tts
    script_fmt -->|Formats| pkg_pb
    script_build -->|Packages| pkg_tts
```

Sources: [setup.cfg:1-31](), [build_and_publish.sh:1-7](), [format.sh:1-4]()

## Building and Publishing

The project uses `setuptools` for building source distributions and wheels. The versioning is centralized in `edge_tts.version.__version__` and pulled into the build metadata via `attr:` [setup.cfg:3]().

A utility script `build_and_publish.sh` automates the cleanup, building with `sdist` and `bdist_wheel`, and uploading to PyPI using `twine` [build_and_publish.sh:1-7]().

For details, see [Building and Publishing](#7.2).

Sources: [setup.cfg:1-15](), [build_and_publish.sh:1-7]()

## Testing and CI

Testing ensures that the communication with the Microsoft Edge TTS WebSocket remains functional. The project utilizes GitHub Actions for automated quality gatekeeping.

- **CI Workflows**: Enforce that all PRs meet the formatting and typing requirements defined in the `dev` extras [setup.cfg:32-39]().
- **Security**: CodeQL analysis is integrated to scan for vulnerabilities.

For details, see [Testing](#7.3).

Sources: [setup.cfg:32-39](), [build_and_publish.sh:5]()

---

# Page: Code Quality and Standards

# Code Quality and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.isort.cfg](.isort.cfg)
- [format.sh](format.sh)
- [lint.sh](lint.sh)
- [pylintrc](pylintrc)
- [src/edge_tts/drm.py](src/edge_tts/drm.py)

</details>



This page documents the code quality tools, code style guidelines, and static analysis configurations used in the `edge-tts` project. These standards ensure code consistency, maintainability, and help prevent bugs across the codebase.

## Overview

The `edge-tts` project employs several industry-standard code quality tools to maintain a high bar for contributions:

1.  **Static Type Checking**: Using `mypy` for catching type-related errors during development.
2.  **Linting**: Using `pylint` to enforce coding standards and identify potential issues.
3.  **Code Formatting**: Using `black` for consistent code style and `isort` for import organization.
4.  **Automation**: Shell scripts and CI workflows to enforce these standards.

## Linting with Pylint

The project uses a comprehensive `pylint` configuration defined in `pylintrc` [pylintrc:1-109]() to enforce code quality standards.

### Key Pylint Configuration Settings

| Category | Setting | Value | Description |
| :--- | :--- | :--- | :--- |
| **General** | `fail-under` | 10 [pylintrc:42-42]() | Score threshold under which the program exits with an error. |
| **General** | `py-version` | 3.11 [pylintrc:91-91]() | Minimum Python version for version-dependent checks. |
| **Naming** | `argument-naming-style` | snake_case [pylintrc:113-113]() | Naming style for function arguments. |
| **Naming** | `class-naming-style` | PascalCase [pylintrc:157-157]() | Naming style for class names. |
| **Naming** | `const-naming-style` | UPPER_CASE [pylintrc:164-164]() | Naming style for constants. |
| **Variables** | `good-names` | i, j, k, ex, Run, _ [pylintrc:184-189]() | List of short variable names allowed. |

### Execution
Linting is performed via the `lint.sh` script, which targets both the library source and example files:
[lint.sh:1-3]()

```bash
#!/bin/sh
set -ux
find src examples -name '*.py' | xargs pylint
```

Sources: [pylintrc:1-202](), [lint.sh:1-3]()

## Static Type Checking

The project enforces strict type safety using `mypy`. This ensures that internal data structures, such as those used in DRM operations or communication states, are handled correctly.

### Type System Architecture

The following diagram bridges the natural language concepts of "DRM" and "Communication" to their specific code entities and type definitions.

**Code Entity Mapping: DRM and Communication Types**
```mermaid
classDiagram
    class DRM {
        <<Static>>
        +clock_skew_seconds: float
        +adj_clock_skew_seconds(skew_seconds: float)
        +get_unix_timestamp() float
        +generate_sec_ms_gec() str
        +generate_muid() str
    }

    class "aiohttp.ClientResponseError" as ClientError {
        +headers: Dict
    }

    class "TRUSTED_CLIENT_TOKEN" as Token {
        <<Constant>>
    }

    DRM ..> ClientError : "handles in handle_client_response_error"
    DRM ..> Token : "uses for Sec-MS-GEC"
    
    note for DRM "src/edge_tts/drm.py"
```

Sources: [src/edge_tts/drm.py:20-160](), [src/edge_tts/constants.py:13-13]()

## Code Formatting

### Black Code Formatter
The project uses `black` for automatic code formatting. This removes debates over code style by enforcing a deterministic format.

### isort for Import Sorting
Import sorting is handled by `isort` with specific settings in `.isort.cfg` [.isort.cfg:1-8]() to ensure compatibility with `black`.

| Setting | Value |
| :--- | :--- |
| `line_length` | 88 [.isort.cfg:7-7]() |
| `multi_line_output` | 3 (Vertical Hanging Indent) [.isort.cfg:2-2]() |
| `include_trailing_comma` | True [.isort.cfg:3-3]() |

### Formatting Workflow
A convenience script `format.sh` [format.sh:1-4]() is provided to automatically format all Python files:

```bash
set -eux
find src examples -name '*.py' | xargs black
find src examples -name '*.py' | xargs isort
```

Sources: [.isort.cfg:1-8](), [format.sh:1-4]()

## Tool Integration and CI

The project integrates these tools into a cohesive development workflow. The `lint.sh` script [lint.sh:1-5]() acts as the primary gatekeeper for code quality.

**Development Workflow and Data Flow**
```mermaid
flowchart TD
    subgraph "Local Development"
        "Developer" --> "format.sh"
        "format.sh" --> "black"
        "format.sh" --> "isort"
        "Developer" --> "lint.sh"
        "lint.sh" --> "pylint"
        "lint.sh" --> "mypy"
    end

    subgraph "CI Enforcement"
        "Git Push" --> "GitHub Actions"
        "GitHub Actions" --> "Check Formatting"
        "GitHub Actions" --> "Check Types"
        "GitHub Actions" --> "Check Linting"
    end

    "pylint" -.-> "pylintrc"
    "isort" -.-> "isort_cfg[.isort.cfg]"
```

### CI Implementation
While the specific YAML workflow is not provided in the snippets, the presence of `lint.sh` [lint.sh:1-5]() and `format.sh` [format.sh:1-4]() indicates a standardized environment for CI runners to execute:
1.  **Type Validation**: `mypy` checks [lint.sh:4-4]().
2.  **Logic Validation**: `pylint` checks [lint.sh:3-3]().
3.  **Style Validation**: `black` and `isort` checks [format.sh:2-3]().

Sources: [lint.sh:1-5](), [format.sh:1-4](), [pylintrc:1-42]()

---

# Page: Building and Publishing

# Building and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_and_publish.sh](build_and_publish.sh)
- [src/edge_playback/__main__.py](src/edge_playback/__main__.py)
- [src/edge_tts/version.py](src/edge_tts/version.py)

</details>



This page provides technical documentation for the build and release lifecycle of the `edge-tts` and `edge-playback` packages. It details the configuration files, versioning strategy, and the automated workflow for distributing the package to PyPI.

## Package Architecture and Entry Points

The project uses a `src` layout to separate source code from build configuration. It defines two distinct command-line interfaces (CLIs) that are registered as entry points during the installation process.

### Code-to-System Mapping

The following diagram maps the logical build components to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Logic Space"
        VersionControl["Version Management"]
        BuildScript["Build Automation"]
        PackageConfig["Metadata & Entry Points"]
    end

    subgraph "Code Entity Space"
        VersionFile["src/edge_tts/version.py"]
        ShellScript["build_and_publish.sh"]
        PyProject["pyproject.toml"]
        SetupCfg["setup.cfg"]
    end

    VersionControl --> VersionFile
    BuildScript --> ShellScript
    PackageConfig --> PyProject
    PackageConfig --> SetupCfg

    VersionFile -- "defines" --> V["__version__"]
    ShellScript -- "executes" --> SDIST["sdist"]
    ShellScript -- "executes" --> WHEEL["bdist_wheel"]
    SetupCfg -- "maps" --> CLI1["edge-tts CLI"]
    SetupCfg -- "maps" --> CLI2["edge-playback CLI"]
```
Sources: [src/edge_tts/version.py:1-5](), [build_and_publish.sh:1-7](), [src/edge_playback/__main__.py:112-130]()

## Versioning Strategy

The single source of truth for the package version is located in `src/edge_tts/version.py`. This file defines both a string representation and a tuple for programmatic comparisons.

| Variable | Type | Purpose |
| :--- | :--- | :--- |
| `__version__` | `str` | Canonical version string (e.g., "7.2.8") used by build tools. |
| `__version_info__` | `tuple` | Integer tuple generated by splitting `__version__` for version logic. |

```python
# src/edge_tts/version.py
__version__ = "7.2.8"
__version_info__ = tuple(int(num) for num in __version__.split("."))
```
Sources: [src/edge_tts/version.py:3-4]()

## Build and Publish Workflow

The repository includes a shell script, `build_and_publish.sh`, which encapsulates the standard Python packaging workflow. This script automates the transition from source code to a published PyPI release.

### Workflow Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as build_and_publish.sh
    participant Local as Local Filesystem
    participant PyPI as PyPI / Twine

    Dev->>Script: Execute ./build_and_publish.sh
    Note over Script: set -eux (Exit on error)
    Script->>Local: rm -rf build dist src/*.egg-info
    Script->>Local: python3 setup.py sdist bdist_wheel
    Note right of Local: Generates .tar.gz and .whl
    Script->>PyPI: twine check dist/*
    Note over PyPI: Validates README and Metadata
    Script->>PyPI: twine upload dist/* --verbose
    PyPI-->>Dev: Package Published
```
Sources: [build_and_publish.sh:1-7]()

### Implementation Details
1.  **Cleanup**: The script forcibly removes previous build artifacts (`build/`, `dist/`, and `.egg-info` directories) to ensure a clean environment [build_and_publish.sh:3]().
2.  **Building**: It utilizes `setup.py` to generate both a Source Distribution (`sdist`) and a Built Distribution (`bdist_wheel`) [build_and_publish.sh:4]().
3.  **Validation**: `twine check` is performed on the generated files in the `dist/` directory to catch rendering errors in the long description or metadata issues before uploading [build_and_publish.sh:5]().
4.  **Upload**: The final step uses `twine upload` with the `--verbose` flag to push the artifacts to PyPI [build_and_publish.sh:6]().

## Dependency Management

The project integrates with the GitHub dependency graph and package managers by defining requirements in the configuration files.

### Core Dependencies
The system relies on several key libraries to function:
- `aiohttp`: For WebSocket communication with the Microsoft Edge TTS service.
- `certifi`: To ensure valid SSL/TLS connections.
- `srt`: For subtitle generation and parsing.
- `tabulate`: For formatting voice lists in the CLI.

### Playback Dependencies
The `edge-playback` tool has specific runtime requirements depending on the host Operating System:
- **Windows**: Uses native playback via `edge_playback.win32_playback` [src/edge_playback/__main__.py:80-85]().
- **Linux/macOS**: Requires `mpv` to be installed and available in the system `PATH` [src/edge_playback/__main__.py:26-34]().

The `_check_deps` function in the playback module validates these dependencies at runtime before attempting to stream audio [src/edge_playback/__main__.py:30-44]().

Sources: [src/edge_playback/__main__.py:30-44](), [src/edge_playback/__main__.py:80-95]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.isort.cfg](.isort.cfg)
- [format.sh](format.sh)
- [tests/001-long-text.sh](tests/001-long-text.sh)
- [tests/001-long-text.txt](tests/001-long-text.txt)

</details>



This document describes the testing methodology, automated validation suites, and security analysis tools used in the `edge-tts` repository. It covers the functional shell-based tests, GitHub Actions CI integration, and static analysis procedures.

## Overview and Purpose

The `edge-tts` testing framework is designed to verify the consistency, reliability, and security of the text-to-speech conversion process. Testing focuses on three main pillars:
1.  **Functional Consistency**: Ensuring deterministic output (audio and subtitles) for identical inputs.
2.  **Code Quality**: Enforcing style and type safety through automated linting.
3.  **Security Analysis**: Utilizing GitHub CodeQL to identify potential vulnerabilities in the Python codebase.

## Functional Testing: Long Text Consistency

The primary functional test is a shell-based concurrency test that stresses the `Communicate` class and the CLI's ability to handle large payloads while maintaining output parity across multiple simultaneous requests.

### Test Implementation

The test script `tests/001-long-text.sh` performs the following logic:
1.  **Input Validation**: Checks for the existence of `tests/001-long-text.txt` [tests/001-long-text.sh:4-8]().
2.  **Parallel Execution**: Spawns 26 background processes (labeled `a` through `z`) using the `edge-tts` CLI [tests/001-long-text.sh:11-14]().
3.  **Artifact Generation**: Each process generates an MP3 media file via `--write-media` and an SRT subtitle file via `--write-subtitles` [tests/001-long-text.sh:13]().
4.  **Integrity Verification**: Uses the `cmp` utility to compare the first generated subtitle file (`_a.srt`) against all subsequent files (`_b.srt` through `_z.srt`) [tests/001-long-text.sh:21-24]().

### Data Flow: CLI Stress Test

The following diagram maps the shell script's execution to the internal Python entities.

```mermaid
graph TD
    subgraph "Shell Environment (tests/001-long-text.sh)"
        SH["tests/001-long-text.sh"]
        TXT["tests/001-long-text.txt"]
    end

    subgraph "Python Execution (src/edge_tts/)"
        CLI["__main__.py (main)"]
        Comm["Communicate class"]
        SubM["SubMaker class"]
    end

    subgraph "External & Output"
        MS["Microsoft Edge TTS Service"]
        MP3["*.mp3 files"]
        SRT["*.srt files"]
    end

    SH -- "executes x26" --> CLI
    TXT -- "--file" --> CLI
    CLI -- "instantiates" --> Comm
    Comm -- "WebSocket Stream" --> MS
    Comm -- "extracts metadata" --> SubM
    CLI -- "writes" --> MP3
    SubM -- "generates" --> SRT
    SH -- "cmp" --> SRT
```

**Sources:** [tests/001-long-text.sh:1-27](), [tests/001-long-text.txt:1-35]()

## Automated CI and Security Analysis

The project leverages GitHub Actions to ensure code integrity and security on every push to the `master` branch.

### CodeQL Security Analysis
The repository includes a dedicated workflow for **CodeQL**, an industry-standard static analysis engine. 
-   **Triggers**: Runs on every push to `master`, every pull request targeting `master`, and on a weekly schedule (Mondays at 00:31 UTC) [.github/workflows/codeql-analysis.yml:4-10]().
-   **Process**:
    1.  Initializes CodeQL tools for the `python` language [.github/workflows/codeql-analysis.yml:33-36]().
    2.  Attempts an `autobuild` to resolve dependencies [.github/workflows/codeql-analysis.yml:47-48]().
    3.  Performs the analysis to detect common vulnerabilities like injection or improper data handling [.github/workflows/codeql-analysis.yml:60-61]().

### Linting and Formatting
Before code is tested or analyzed, it must adhere to the project's formatting standards defined in `format.sh`.
-   **Black**: Used for deterministic Python code formatting [format.sh:2]().
-   **isort**: Manages import sorting according to the configuration in `.isort.cfg` [format.sh:3]().
-   **isort Configuration**: Uses a `line_length` of 88 and `multi_line_output = 3` (hanging indent) [.isort.cfg:2-7]().

```mermaid
flowchart LR
    subgraph "Code Quality Pipeline"
        F["format.sh"] --> B["black"]
        F --> I["isort"]
        I -- "reads" --> IC[".isort.cfg"]
    end

    subgraph "GitHub Actions CI"
        PUSH["Push/PR"] --> CQL["CodeQL Analysis"]
        CQL --> R["Security Report"]
    end
```

**Sources:** [.github/workflows/codeql-analysis.yml:1-62](), [format.sh:1-4](), [.isort.cfg:1-8]()

## Test Data Specification

The test suite uses a high-volume text sample to ensure the `Communicate` class handles long-running WebSocket connections without timing out or dropping chunks.

| File | Content Type | Purpose |
| :--- | :--- | :--- |
| `tests/001-long-text.txt` | Wikipedia Excerpt (Mathematics) | Stress test input for `Communicate.stream()` and `SubMaker.feed()` [tests/001-long-text.txt:1-35](). |
| `tests/001-long-text.sh` | Bash Script | Orchestrates parallel CLI calls and verifies output consistency [tests/001-long-text.sh:1-27](). |

## Running the Test Suite

To manually trigger the functional test suite, execute the shell script from the repository root:

```bash
./tests/001-long-text.sh
```

### Success Criteria
-   All 26 `edge-tts` processes must complete successfully (return code 0) [tests/001-long-text.sh:15]().
-   The generated `.srt` files must be binary-identical across all 26 runs [tests/001-long-text.sh:23]().
-   The script will exit with code `0` if all comparisons pass, or `1` if any file differs [tests/001-long-text.sh:27]().

**Sources:** [tests/001-long-text.sh:11-27]()

---

# Page: Glossary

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