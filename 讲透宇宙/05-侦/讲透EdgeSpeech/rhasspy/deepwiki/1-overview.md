<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/img/rhasspy25-noborder.png](docs/img/rhasspy25-noborder.png)
- [docs/img/rhasspy25-noborder.svg](docs/img/rhasspy25-noborder.svg)
- [docs/img/rhasspy25.png](docs/img/rhasspy25.png)
- [docs/img/rhasspy25.svg](docs/img/rhasspy25.svg)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)

</details>



Rhasspy is an open source, fully offline voice assistant framework designed for multi-language support and integration with home automation systems. This document provides a technical overview of Rhasspy's architecture, core components, and communication protocols.

Rhasspy is optimized for:
- Working with external services via MQTT, HTTP, and WebSockets
- Pre-specified voice commands described by a grammar
- Voice commands with uncommon words or pronunciations
- Offline operation without cloud dependencies

For installation instructions, see [Installation](#3), for detailed component configuration see [Core Components](#4), and for integration with external systems see [Integration](#7).

## Architecture Overview

Rhasspy employs a service-oriented architecture where independent components communicate primarily through MQTT messages using a superset of the Hermes protocol. This design enables flexibility in deployment and component selection.

```mermaid
graph TD
    subgraph "Core Voice Processing Pipeline"
        WW["Wake Word Detection"] --> ASR["Speech-to-Text"]
        ASR --> NLU["Intent Recognition"]
        NLU --> DM["Dialogue Manager"]
        DM --> TTS["Text-to-Speech"]
        DM --> IH["Intent Handling"]
    end

    subgraph "Audio I/O"
        MIC["Microphone Input"] --> WW
        TTS --> SPK["Speaker Output"]
    end

    subgraph "Communication"
        MQTT["MQTT Broker"] --- WW & ASR & NLU & DM & TTS & IH
        HTTP["HTTP API"] --- MQTT
        WS["WebSocket API"] --- MQTT
    end
    
    subgraph "External Systems"
        MQTT --- HASS["Home Assistant"]
        MQTT --- NODE["Node-RED"]
        MQTT --- OTHER["Other Systems"]
    end
```

Sources: [README.md:5-43](). [docs/index.md:5-32](). [docs/index.md:132-136]().

## Component Structure

Rhasspy's modular design allows users to select from multiple implementations for each core function. The system is composed of several independent services coordinating over MQTT.

| Component | Primary Function | Available Implementations |
|-----------|------------------|---------------------------|
| Wake Word Detection | Detects activation phrases | Raven, Porcupine, Snowboy, Precise, Pocketsphinx |
| Speech-to-Text | Transcribes audio to text | Kaldi, Pocketsphinx, DeepSpeech, Vosk |
| Intent Recognition | Extracts meaning from text | Fsticuffs, Fuzzywuzzy, SnipsNLU |
| Dialogue Manager | Manages conversation flow | Default implementation |
| Text-to-Speech | Converts text to speech | eSpeak, Flite, PicoTTS, MaryTTS, Larynx, WaveNet, OpenTTS |
| Audio I/O | Handles audio input/output | PyAudio, CLI-based tools |

Each component can be replaced or extended through the messaging protocol, allowing for customized voice processing pipelines.

Sources: [README.md:129-133](). [docs/reference.md:10-36]().

## Voice Processing Flow

This diagram illustrates the typical flow of a voice command through Rhasspy:

```mermaid
sequenceDiagram
    participant User
    participant WW as "Wake Word Detection"
    participant ASR as "Speech Recognition"
    participant NLU as "Intent Recognition"
    participant DM as "Dialogue Manager"
    participant IH as "Intent Handler"
    participant TTS as "Text to Speech"
    
    User->>WW: "Hey Rhasspy"
    WW->>DM: hotword/detected
    DM->>ASR: asr/startListening
    User->>ASR: "turn on the light"
    ASR->>ASR: Process Audio
    ASR->>DM: asr/textCaptured
    DM->>NLU: nlu/query
    NLU->>NLU: Extract Intent
    NLU->>DM: intent/lightState
    DM->>IH: Handle Intent
    IH->>DM: Result
    DM->>TTS: tts/say
    TTS->>User: "Turning on the light"
```

Sources: [docs/reference.md:42-54](). [docs/reference.md:119-187](). [docs/reference.md:185-250](). [docs/reference.md:335-391]().

## Natural Language Processing

Rhasspy uses a template language for defining voice commands. Users specify these commands in a grammar format, which is used to generate models for speech recognition and intent parsing.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VC["Voice Commands (.ini)"] --> SC["Sentence Collection"]
        SC --> IM["Intent Model"]
        SC --> LM["Language Model"]
    end
    
    subgraph "Code Entity Space"
        IM --> FST["Fsticuffs Recognizer"]
        LM --> ASR["rhasspy-asr"]
        ASR --> KALDI["rhasspy-asr-kaldi-hermes"]
        ASR --> PS["rhasspy-asr-pocketsphinx-hermes"]
        FST --> HERMES["rhasspy-nlu-hermes"]
    end
```

A simple voice command template looks like this:

```ini
[LightState]
states = (on | off)
turn (<states>){state} [the] light
```

When processed, this template generates:
1. A speech recognition language model that recognizes phrases like "turn on the light"
2. An intent recognition model that extracts structured data:
   ```json
   {
       "text": "turn on the light",
       "intent": {
           "name": "LightState"
       },
       "slots": {
           "state": "on"
       }
   }
   ```

Sources: [README.md:13-33](). [docs/index.md:13-32]().

## Communication Protocol

Rhasspy implements a superset of the Hermes protocol for inter-service communication. Services exchange messages via MQTT topics following specific patterns.

```mermaid
graph LR
    subgraph "Protocol Topics"
        W["hermes/hotword/+/detected"] --> D["Dialogue Manager"]
        A["hermes/asr/textCaptured"] --> D
        D --> N["hermes/nlu/query"]
        N --> I["hermes/intent/+"]
        I --> D
        D --> T["hermes/tts/say"]
    end
    
    subgraph "Service Implementations"
        RP["rhasspy-wake-raven-hermes"] --> W
        KA["rhasspy-asr-kaldi-hermes"] --> A
        FST["rhasspy-nlu-hermes"] --> N
        N --> IH["rhasspy-intent-handling"]
        DM["rhasspy-dialogue-hermes"] <--> D
        TTSImpl["rhasspy-tts-cli-hermes"] --> T
    end
```

Key message types include:
- Wake word detection: `hermes/hotword/<wakewordId>/detected`
- Speech recognition: `hermes/asr/textCaptured`
- Intent recognition: `hermes/nlu/query` and `hermes/intent/<intentName>`
- Text-to-speech: `hermes/tts/say`

Each service subscribes to relevant topics and publishes its results to other topics, creating a loosely coupled system architecture.

Sources: [docs/reference.md:42-437](). [CHANGELOG:1-181]().

## Multi-Site Architecture

Rhasspy supports a distributed architecture with multiple "satellite" devices connected to a central server.

```mermaid
graph TD
    subgraph "Central Server"
        MQTT["MQTT Broker"]
        DM["Dialogue Manager"]
        ASR["Speech to Text"]
        NLU["Intent Recognition"]
        TTS["Text to Speech"]
        
        MQTT --- DM
        MQTT --- ASR
        MQTT --- NLU
        MQTT --- TTS
    end
    
    subgraph "Satellite 1"
        S1_WW["Wake Word Detection"] --> S1_MQTT["MQTT Client"]
        S1_AUDIO["Audio I/O"] --- S1_MQTT
        
        S1_MQTT <--> MQTT
    end
    
    subgraph "Satellite 2"
        S2_WW["Wake Word Detection"] --> S2_MQTT["MQTT Client"]
        S2_AUDIO["Audio I/O"] --- S2_MQTT
        
        S2_MQTT <--> MQTT
    end
```

In this configuration:
- Satellite devices handle wake word detection and audio capture/playback
- The central server performs computationally intensive tasks like speech recognition and intent parsing
- Communication occurs through the MQTT broker using site IDs to route messages correctly
- Dialogue management coordinates between sites using session IDs

Sources: [docs/reference.md:185-250](). [CHANGELOG:43-45](). [CHANGELOG:140-146]().

## Deployment Options

Rhasspy can be deployed in various configurations to accommodate different hardware capabilities and use cases.

| Deployment Method | Characteristics | Best For |
|-------------------|-----------------|----------|
| Docker | Isolated containers, easy updates | Production environments |
| Debian Package | System integration, native performance | Desktop/server installations |
| Virtual Environment | Development and testing | Contributing or customizing |
| Home Assistant Add-on | Integrated with Home Assistant | Existing HA users |

The system supports various hardware architectures:
- amd64/x86_64 (Desktop/Server)
- arm64/aarch64 (Raspberry Pi 4 64-bit)
- armv7/armhf (Raspberry Pi 3/4 32-bit)
- armv6 (Raspberry Pi Zero/1)

Sources: [README.md:61-76](). [CHANGELOG:74-78]().

## Language Support

Rhasspy supports multiple languages with varying levels of component compatibility.

| Language | Wake Word | Speech-to-Text | Intent Recognition | Text-to-Speech |
|----------|-----------|----------------|-------------------|----------------|
| English (en) | All | All | All | All |
| German (de) | All | All | All | Most |
| French (fr) | All | All | All | Most |
| Spanish (es) | All | All | All | Most |
| Italian (it) | All | All | All | Most |
| Dutch (nl) | All | Kaldi, Pocketsphinx | All | Most |
| Russian (ru) | All | Kaldi, Pocketsphinx | All | Most |
| Czech (cs) | Raven | Kaldi | All | Some |
| Polish (pl) | Raven | DeepSpeech | All | Some |

The modular architecture allows for extending language support by training new models for the various components.

Sources: [docs/reference.md:10-36](). [README.md:78-128]().

## External Integration

Rhasspy is designed to integrate with external home automation systems through various APIs.

```mermaid
graph TD
    subgraph "Rhasspy"
        MQTT["MQTT/Hermes API"]
        HTTP["HTTP API"]
        WS["WebSocket API"]
    end
    
    subgraph "Home Automation"
        MQTT --> HA["Home Assistant"]
        MQTT --> NR["Node-RED"]
        MQTT --> HA_MQTT["MQTT Devices"]
        HTTP --> EXT["External Services"]
        WS --> UI["Custom UIs"]
    end
    
    subgraph "Interface Options"
        WEB["Web Interface"] --> HTTP
        CLI["Command Line"] --> HTTP
        VOICE["Voice Commands"] --> MQTT
    end
```

Integration methods include:
- MQTT for real-time events and control
- HTTP API for programmatic access
- WebSocket API for real-time UI updates
- Direct integration with Home Assistant

Rhasspy can trigger actions in these systems based on recognized intents and receive commands to control its behavior.

Sources: [README.md:5-9](). [docs/index.md:36-43](). [docs/reference.md:42-54]().

---

