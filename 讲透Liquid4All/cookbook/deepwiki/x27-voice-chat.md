<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Voice Chat · fetched 2026-11-26 -->

# Voice Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/voice-chat/Makefile](examples/voice-chat/Makefile)
- [examples/voice-chat/README.md](examples/voice-chat/README.md)
- [examples/voice-chat/src/voice_chat/audio_recorder.py](examples/voice-chat/src/voice_chat/audio_recorder.py)
- [examples/voice-chat/src/voice_chat/client.py](examples/voice-chat/src/voice_chat/client.py)

</details>



The Voice Chat application demonstrates a fully conversational loop using the **LFM2-Audio-1.5B** model. It enables users to record spoken queries, process them using serverless GPU infrastructure via Modal, and receive generated audio responses that are played back locally. This example bridges the gap between local audio I/O and cloud-based LFM inference, providing a template for low-latency voice-to-voice interaction.

Sources: [examples/voice-chat/README.md:1-23](), [examples/voice-chat/src/voice_chat/client.py:1-111]()

## Overview and Purpose

The primary goal of this application is to showcase the interleaved text-and-audio capabilities of the `liquid-audio` library [examples/voice-chat/README.md:28-28](). While the model can run locally, this implementation uses **Modal** to provide access to NVIDIA GPUs required for CUDA-accelerated inference [examples/voice-chat/README.md:5-5]().

The workflow consists of five stages:
1. **Local Recording**: Capturing microphone input with real-time silence detection [examples/voice-chat/src/voice_chat/client.py:47-51]().
2. **Cloud Upload**: Storing the recording in a Modal Volume for persistent access [examples/voice-chat/src/voice_chat/client.py:88-88]().
3. **Remote Inference**: Executing the LFM2-Audio-1.5B model on a remote GPU worker via `get_model_response` [examples/voice-chat/src/voice_chat/client.py:93-93]().
4. **Result Retrieval**: Downloading the generated `.wav` response from the session directory [examples/voice-chat/src/voice_chat/client.py:99-99]().
5. **Local Playback**: Playing the audio back to the user using `AudioPlayer` [examples/voice-chat/src/voice_chat/client.py:105-105]().

Sources: [examples/voice-chat/README.md:1-23](), [examples/voice-chat/src/voice_chat/client.py:1-111]()

## System Architecture

The application is split into a local client that handles hardware interactions (mic/speakers) and a remote server that hosts the model.

### Data Flow and Logic

The following diagram illustrates the interaction between the local `AudioRecorder`, the Modal infrastructure, and the inference logic.

**Voice Chat Sequence Diagram**
```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "AudioRecorder"
    participant FM as "AudioFileManager"
    participant M as "Modal (Remote)"
    participant L as "LFM2AudioModel"

    U->>C: "Speak into Mic"
    C->>C: "_is_silent() check"
    Note over C: "Stops after 2s silence"
    C->>FM: "save_to_file()"
    FM->>M: "upload() to Volume"
    C->>M: "get_model_response.remote(session_id)"
    M->>L: "Generate Interleaved Audio"
    L-->>M: "answer1.wav"
    M-->>FM: "download()"
    FM->>U: "AudioPlayer.play()"
```
Sources: [examples/voice-chat/src/voice_chat/client.py:73-107](), [examples/voice-chat/src/voice_chat/audio_recorder.py:108-128](), [examples/voice-chat/src/voice_chat/client.py:79-82]()

## Key Components

### 1. Audio Recording and Silence Detection
The `AudioRecorder` class manages the `pyaudio.PyAudio` stream [examples/voice-chat/src/voice_chat/audio_recorder.py:37-38](). It uses a dedicated `recording_thread` to prevent blocking the main execution loop [examples/voice-chat/src/voice_chat/audio_recorder.py:98-99]().

* **Silence Detection**: The `_is_silent` method calculates the Root Mean Square (RMS) energy of audio chunks [examples/voice-chat/src/voice_chat/audio_recorder.py:125-125](). If the energy falls below `silence_threshold` for a duration exceeding the silence limit, the recording stops automatically [examples/voice-chat/src/voice_chat/audio_recorder.py:78-80]().
* **Visual Feedback**: A `_rich_audio_bar_callback` provides real-time terminal visualization using the `rich` library, showing energy levels and speaking status [examples/voice-chat/src/voice_chat/audio_recorder.py:129-183]().

Sources: [examples/voice-chat/src/voice_chat/audio_recorder.py:11-191]()

### 2. Modal Infrastructure
The application leverages Modal for serverless GPU execution.
* **Volumes**: A Modal Volume (`voice-chat-example-volume`) is used to transfer audio files between the local machine and the remote GPU worker [examples/voice-chat/src/voice_chat/client.py:22-22]().
* **Entrypoints**: The `@app.local_entrypoint()` in `client.py` orchestrates the session, generating a unique `session_id` and calling the remote `get_model_response` function [examples/voice-chat/src/voice_chat/client.py:72-93]().

Sources: [examples/voice-chat/src/voice_chat/client.py:20-110]()

### 3. Model Inference (LFM2-Audio)
The remote function utilizes the `liquid-audio` library to load `LFM2AudioModel` [examples/voice-chat/src/voice_chat/client.py:6-6](). It processes the uploaded audio and generates a response that is saved back to the shared volume as `answer1.wav` [examples/voice-chat/src/voice_chat/client.py:93-99]().

Sources: [examples/voice-chat/src/voice_chat/client.py:1-111]()

## Implementation Detail: Audio Processing Loop

The relationship between the recording hardware and the data processing logic is detailed below, bridging natural language spaces to code entities.

**Hardware-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Hardware)"
        MIC["Microphone"]
        SPK["Speakers"]
    end

    subgraph "Code Entity Space"
        REC["AudioRecorder"]
        STR["pyaudio.Stream"]
        BUF["frames (List)"]
        PLAY["AudioPlayer"]
        AFM["AudioFileManager"]
    end

    MIC --> STR
    STR --> REC
    REC -- "chunk processing" --> BUF
    BUF -- "save_to_file()" --> WAV["user_recording.wav"]
    
    subgraph "Remote Code Space (Modal)"
        VOL["Modal Volume"]
        LFM["LFM2AudioModel"]
    end

    WAV -- "AFM.upload()" --> VOL
    VOL --> LFM
    LFM -- "Generation" --> ANS["answer1.wav"]
    ANS -- "AFM.download()" --> PLAY
    PLAY --> SPK
```

| Function / Method | File Path | Role |
| :--- | :--- | :--- |
| `AudioRecorder.start_recording` | [examples/voice-chat/src/voice_chat/audio_recorder.py:51-57]() | Initializes PyAudio stream and starts the background thread. |
| `AudioRecorder._is_silent` | [examples/voice-chat/src/voice_chat/audio_recorder.py:108-128]() | Logic for detecting silence based on RMS energy. |
| `local_entrypoint` | [examples/voice-chat/src/voice_chat/client.py:72-107]() | Main orchestrator for the local-to-cloud-to-local loop. |
| `record` | [examples/voice-chat/src/voice_chat/client.py:33-70]() | Helper function that configures the recorder with specific thresholds. |

Sources: [examples/voice-chat/src/voice_chat/client.py:33-107](), [examples/voice-chat/src/voice_chat/audio_recorder.py:51-128]()

## Deployment and Execution

The application requires two steps for execution:
1. **Server Deployment**: The model server must be deployed to Modal to establish the remote endpoint [examples/voice-chat/Makefile:5-5]().
2. **Client Execution**: The local client is run via Modal's CLI, which handles the local entrypoint and remote function invocation [examples/voice-chat/Makefile:2-2]().

```bash
# Deploy the LFM2-Audio server
uv run modal deploy -m src.voice_chat.server

# Run the voice chat client
uv run modal run -m src.voice_chat.client
```

Sources: [examples/voice-chat/README.md:53-69](), [examples/voice-chat/Makefile:1-5]()

---

