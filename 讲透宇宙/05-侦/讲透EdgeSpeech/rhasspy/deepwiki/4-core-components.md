<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 4 Core Components · fetched 2026-11-25 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [RHASSPY_DIRS](RHASSPY_DIRS)
- [RHASSPY_SERVICES](RHASSPY_SERVICES)
- [bin/rhasspy-voltron](bin/rhasspy-voltron)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)

</details>



This page provides a detailed overview of the core components that make up the Rhasspy voice assistant system. It focuses on the key functional modules, their responsibilities, and how they interact with each other. For information about the overall architecture, see [Architecture](#2).

## Component Overview

Rhasspy is built using a modular, service-oriented architecture where each component focuses on a specific function in the voice processing pipeline. All components communicate using MQTT messages that follow a superset of the Hermes protocol.

```mermaid
graph TB
    User((User)) -- "Speaks" --> WW[Wake Word Detection]
    WW -- "Audio Stream" --> ASR["Speech-to-Text (ASR)"]
    ASR -- "Transcription" --> NLU["Intent Recognition (NLU)"]
    NLU -- "Intent + Slots" --> DM["Dialogue Manager"]
    DM -- "Intent" --> IH["Intent Handler"]
    DM -- "Response Text" --> TTS["Text-to-Speech"]
    TTS -- "Audio" --> Speaker["Audio Output"]
    
    MQTT["MQTT Broker"] <--> WW & ASR & NLU & DM & IH & TTS & Speaker
    
    subgraph "Audio Systems"
        WW
        Speaker
    end
    
    subgraph "Language Processing"
        ASR
        NLU
    end
    
    subgraph "Response Systems"
        DM
        IH
        TTS
    end
```

Sources: [README.md:129-137](), [docs/index.md:131-137]()

Each component implements the Hermes protocol (or a superset of it) to communicate with other components, allowing them to be distributed across different devices or replaced with alternative implementations.

## Wake Word Detection

The wake word detection component listens continuously for a specific phrase (wake word) that activates the voice assistant.

```mermaid
graph LR
    Audio[("Audio Input")] --> WakeDetection["Wake Word Detection"]
    WakeDetection -- "Wake Word Detected" --> MQTT["MQTT: hermes/hotword/{wakewordId}/detected"]
    
    subgraph "Available Implementations"
        Raven["rhasspy-wake-raven-hermes"]
        Porcupine["rhasspy-wake-porcupine-hermes"]
        Snowboy["rhasspy-wake-snowboy-hermes"]
        Precise["rhasspy-wake-precise-hermes"]
        Pocketsphinx["rhasspy-wake-pocketsphinx-hermes"]
    end
    
    WakeDetection --- Raven & Porcupine & Snowboy & Precise & Pocketsphinx
```

Sources: [.gitmodules:69-105](), [RHASSPY_DIRS:30-35](), [docs/reference.md:16-20]()

When a wake word is detected, the component sends a message to the MQTT broker, which triggers the dialogue manager to start a new session. The wake word detection system can be configured in the profile settings, and different implementations have different trade-offs in terms of accuracy, resource usage, and supported languages.

## Speech-to-Text (ASR)

The speech-to-text component converts audio input into text transcriptions, which are then processed by the intent recognition system.

```mermaid
graph LR
    Audio[("Audio Input")] --> ASR["Speech-to-Text"]
    ASR -- "Transcription" --> MQTT["MQTT: hermes/asr/textCaptured"]
    
    subgraph "Available Implementations"
        Kaldi["rhasspy-asr-kaldi-hermes"]
        Pocketsphinx["rhasspy-asr-pocketsphinx-hermes"]
        DeepSpeech["rhasspy-asr-deepspeech-hermes"]
        Vosk["rhasspy-asr-vosk-hermes"]
        RemoteHTTP["rhasspy-remote-http-hermes (ASR)"]
    end
    
    ASR --- Kaldi & Pocketsphinx & DeepSpeech & Vosk & RemoteHTTP
```

Sources: [.gitmodules:5-13](), [.gitmodules:109-120](), [RHASSPY_DIRS:1-8](), [docs/speech-to-text.md:1-373]()

Rhasspy's ASR components support both grammar-based recognition (optimized for voice commands) and open transcription. Grammar-based recognition uses the templates defined in `sentences.ini` to constrain recognition, resulting in more accurate transcriptions for expected commands.

Each ASR system has different language support and resource requirements:

| ASR System | Offline | Languages | Resource Usage |
|------------|---------|-----------|---------------|
| Kaldi | ✓ | en, de, es, fr, it, nl, ru, sv, vi, and more | Medium-High |
| Pocketsphinx | ✓ | en, de, es, fr, it, nl, pt, ru, and more | Low |
| DeepSpeech | ✓ | en, de, es, fr, it, pl | High |
| Vosk | ✓ | en, de, fr, es, it, ru, pt, vi, ar | Medium |

Sources: [docs/reference.md:21-32](), [docs/speech-to-text.md:15-32]()

## Intent Recognition (NLU)

The natural language understanding component processes the transcribed text to determine the user's intent and extract structured data (slots).

```mermaid
graph LR
    Text["Transcribed Text"] --> NLU["Intent Recognition"]
    NLU -- "Intent + Slots" --> MQTT["MQTT: hermes/intent/{intentName}"]
    
    subgraph "Available Implementations"
        Fsticuffs["rhasspy-nlu-hermes (Fsticuffs)"]
        Fuzzywuzzy["rhasspy-fuzzywuzzy-hermes"]
        RasaNLU["rhasspy-rasa-nlu-hermes"]
        SnipsNLU["rhasspy-snips-nlu-hermes"]
    end
    
    NLU --- Fsticuffs & Fuzzywuzzy & RasaNLU & SnipsNLU
```

Sources: [.gitmodules:38-43](), [.gitmodules:85-91](), [.gitmodules:105-108](), [.gitmodules:114-116](), [RHASSPY_DIRS:10-19]()

The intent recognition system uses the user-defined voice commands specified in `sentences.ini` to match incoming transcriptions to intents. It extracts structured data (slots) from the commands and formats them into a standardized JSON format that can be processed by home automation systems or other applications.

Example of a recognized intent:

```json
{
    "text": "turn on the living room light",
    "intent": {
        "name": "LightState"
    },
    "slots": {
        "state": "on",
        "room": "living room"
    }
}
```

The default and most tightly integrated intent recognizer is Fsticuffs, which uses the OpenFST library to convert the sentences into a finite state transducer for efficient intent recognition.

Sources: [README.md:25-33](), [docs/index.md:24-32]()

## Text-to-Speech (TTS)

The text-to-speech component converts text responses into spoken audio that is played back to the user.

```mermaid
graph LR
    Text["Response Text"] --> TTS["Text-to-Speech"]
    TTS -- "Audio" --> MQTT["MQTT: hermes/audioServer/{siteId}/playBytes"]
    
    subgraph "Available Implementations"
        CLI["rhasspy-tts-cli-hermes (espeak, flite, picotts, nanotts)"]
        Larynx["rhasspy-tts-larynx-hermes"]
        WaveNet["rhasspy-tts-wavenet-hermes"]
        MaryTTS["rhasspy-tts-cli-hermes (marytts)"]
        OpenTTS["rhasspy-tts-cli-hermes (opentts)"]
    end
    
    TTS --- CLI & Larynx & WaveNet & MaryTTS & OpenTTS
```

Sources: [.gitmodules:65-68](), [.gitmodules:125-139](), [RHASSPY_DIRS:27-29](), [docs/text-to-speech.md:1-439]()

Rhasspy supports multiple TTS engines with different voice quality, resource requirements, and language support. The most commonly used ones include:

| TTS System | Offline | Languages | Voice Quality |
|------------|---------|-----------|---------------|
| eSpeak | ✓ | All supported languages | Low |
| Larynx | ✓ | en, de, fr, es, nl, it, sv, ru | High |
| MaryTTS | ✓ | en, de, fr, it, ru | Medium |
| WaveNet | ✗ | Multiple | Very High |

The TTS system is responsible for converting response text into audio data, which is then sent to the audio output system for playback.

Sources: [docs/reference.md:29-36](), [docs/text-to-speech.md:8-26]()

## Dialogue Management

The dialogue manager coordinates the entire voice interaction process, maintaining the state of conversations and managing the flow between components.

```mermaid
graph TB
    WW["Wake Word Detection"] -- "Wake Word Detected" --> DM["Dialogue Manager"]
    DM -- "Start Listening" --> ASR["Speech-to-Text"]
    ASR -- "Transcription" --> DM
    DM -- "Query Intent" --> NLU["Intent Recognition"]
    NLU -- "Intent + Slots" --> DM
    DM -- "Trigger Handler" --> IH["Intent Handler"]
    IH -- "Response Text" --> DM
    DM -- "Generate Speech" --> TTS["Text-to-Speech"]
    
    subgraph "Session Management"
        DM_Start["Start Session"]
        DM_Continue["Continue Session"]
        DM_End["End Session"]
    end
    
    DM --- DM_Start & DM_Continue & DM_End
```

Sources: [.gitmodules:21-24](), [RHASSPY_DIRS:9](), [docs/reference.md:185-260]()

The dialogue manager is responsible for:

1. Starting a new session when a wake word is detected
2. Requesting speech-to-text transcription
3. Sending the transcription to the intent recognition system
4. Handling the recognized intent
5. Generating responses and managing multi-turn dialogues
6. Ending the session when the interaction is complete

It also handles error cases such as failed wake word detection, transcription errors, and unrecognized intents.

## Audio Input/Output

The audio system manages the capture and playback of audio in Rhasspy.

```mermaid
graph TB
    subgraph "Audio Input"
        Mic["Microphone"] --> PyAudio["rhasspy-microphone-pyaudio-hermes"]
        Mic --> CLI["rhasspy-microphone-cli-hermes"]
    end
    
    subgraph "Audio Output"
        Speakers["rhasspy-speakers-cli-hermes"] --> Speaker["Speakers"]
    end
    
    PyAudio -- "Audio Stream" --> MQTT["MQTT: hermes/audioServer/{siteId}/audioFrame"]
    CLI -- "Audio Stream" --> MQTT
    MQTT -- "Audio Playback" --> Speakers
```

Sources: [.gitmodules:29-36](), [.gitmodules:57-60](), [RHASSPY_DIRS:14-15](), [RHASSPY_DIRS:25](), [docs/reference.md:55-118]()

Rhasspy's audio system is divided into input and output components:

- **Audio Input**: Captures audio from microphones and provides it to the wake word detection and speech recognition systems
- **Audio Output**: Plays back synthesized speech and notification sounds

The audio components communicate via MQTT messages, with audio data encoded as WAV byte streams.

## Hermes Protocol

All core components in Rhasspy communicate using MQTT messages that follow the Hermes protocol, which defines a standard set of topics and message formats for voice assistant components.

```mermaid
graph TB
    MQTT["MQTT Broker"] --- Hotword["Hotword Detection Topics
    hermes/hotword/{wakewordId}/detected"]
    
    MQTT --- ASR["ASR Topics
    hermes/asr/startListening
    hermes/asr/stopListening
    hermes/asr/textCaptured"]
    
    MQTT --- NLU["NLU Topics
    hermes/nlu/query
    hermes/intent/{intentName}
    hermes/nlu/intentNotRecognized"]
    
    MQTT --- DM["Dialogue Topics
    hermes/dialogueManager/startSession
    hermes/dialogueManager/continueSession
    hermes/dialogueManager/endSession"]
    
    MQTT --- TTS["TTS Topics
    hermes/tts/say
    hermes/tts/sayFinished"]
    
    MQTT --- Audio["Audio Topics
    hermes/audioServer/{siteId}/audioFrame
    hermes/audioServer/{siteId}/playBytes"]
```

Sources: [docs/reference.md:42-437]()

The Hermes protocol enables:

1. **Modularity**: Components can be replaced or upgraded independently
2. **Distributed operation**: Components can run on different devices
3. **Interoperability**: Third-party components can integrate with Rhasspy
4. **Monitoring and debugging**: Messages can be inspected for troubleshooting

Rhasspy extends the original Hermes protocol with additional messages for its specific features, documented in the [MQTT API reference](#6.4).

## Component Interaction Flow

To illustrate how the core components work together, here's a typical flow for processing a voice command:

```mermaid
sequenceDiagram
    participant User
    participant WW as Wake Word Detection
    participant DM as Dialogue Manager
    participant ASR as Speech-to-Text
    participant NLU as Intent Recognition
    participant IH as Intent Handler
    participant TTS as Text-to-Speech
    participant AO as Audio Output
    
    User->>WW: "Hey Rhasspy"
    WW->>DM: hermes/hotword/hey_rhasspy/detected
    DM->>ASR: hermes/asr/startListening
    User->>ASR: "Turn on the kitchen light"
    ASR->>DM: hermes/asr/textCaptured
    DM->>NLU: hermes/nlu/query
    NLU->>DM: hermes/intent/LightState
    DM->>IH: Forward intent
    IH->>DM: Response text
    DM->>TTS: hermes/tts/say
    TTS->>AO: hermes/audioServer/default/playBytes
    AO->>User: "Turning on the kitchen light"
    TTS->>DM: hermes/tts/sayFinished
    DM->>DM: hermes/dialogueManager/sessionEnded
```

Sources: [docs/reference.md:42-437](), [README.md:129-137](), [docs/index.md:131-137]()

This flow demonstrates the complete path of a voice command through the system, from wake word detection to response playback. Each component performs its specific function and communicates with the next component through MQTT messages, creating a flexible and modular architecture.

## System Startup and Coordination

When Rhasspy starts, it uses the `rhasspy-supervisor` component to coordinate the launch and management of all the selected components based on the user's profile settings.

```mermaid
graph TD
    RhasspyVoltron["rhasspy-voltron Script"] --> RhasspySupervisor["rhasspy-supervisor"]
    RhasspySupervisor -- "Generate Config" --> SupervisordConf["supervisord.conf"]
    RhasspyVoltron --> RhasspyServerHermes["rhasspy-server-hermes"]
    RhasspyVoltron --> Supervisord["supervisord"]
    Supervisord -- "Reads" --> SupervisordConf
    Supervisord -- "Starts Components" --> Components["Selected Components"]
    
    RhasspyServerHermes -- "Provides" --> WebUI["Web Interface"]
    RhasspyServerHermes -- "Provides" --> HTTPAPI["HTTP API"]
    RhasspyServerHermes -- "Provides" --> WebSocketAPI["WebSocket API"]
    
    Components <--> MQTT["MQTT Broker"]
    RhasspyServerHermes <--> MQTT
```

Sources: [bin/rhasspy-voltron:1-160](), [.gitmodules:49-52](), [.gitmodules:61-64]()

The startup process involves:

1. The `rhasspy-voltron` script reads the user's profile settings
2. `rhasspy-supervisor` generates a `supervisord.conf` file based on the profile
3. The web server (`rhasspy-server-hermes`) is started to provide the user interface
4. Supervisord starts all the required components based on the configuration
5. Components connect to the MQTT broker and begin communicating

This design allows Rhasspy to run with only the components needed for the user's specific configuration, conserving resources while providing a complete voice assistant system.

---

