<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 2 Architecture · fetched 2026-11-25 -->

# Architecture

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



This document provides a comprehensive overview of Rhasspy's system architecture, explaining the core components, their interactions, and the design principles that govern the system. For specific information on the core voice processing pipeline, see [Core Pipeline](#2.1). For details on how services communicate, see [Service Communication](#2.2).

## Architectural Overview

Rhasspy is designed as a modular, offline-first voice assistant built around independent services that communicate through standardized protocols. As of version 2.5, Rhasspy follows a microservices architecture where each functional component operates as a separate service.

```mermaid
graph TD
    subgraph "Voice Processing Pipeline"
        Audio[Audio Input] --> WakeWord[Wake Word Detection]
        WakeWord --> ASR[Speech to Text]
        ASR --> NLU[Intent Recognition]
        NLU --> DialogueManager[Dialogue Manager]
        DialogueManager --> TTS[Text to Speech]
        TTS --> Speakers[Audio Output]
    end

    subgraph "Communication Layer"
        MQTT[MQTT Broker]
    end

    subgraph "External Interfaces"
        HTTP[HTTP API]
        WebSocket[WebSocket API]
        ExternalSystems[External Systems]
    end

    Audio <--> MQTT
    WakeWord <--> MQTT
    ASR <--> MQTT
    NLU <--> MQTT
    DialogueManager <--> MQTT
    TTS <--> MQTT
    Speakers <--> MQTT
    
    MQTT <--> HTTP
    MQTT <--> WebSocket
    MQTT <--> ExternalSystems
```

Sources: [README.md:128-136](). [docs/index.md:132-136]().

## Core Services Architecture

Rhasspy consists of several core services, each responsible for a specific aspect of voice processing. Each service can have multiple implementations that are interchangeable.

```mermaid
graph TD
    subgraph "Service Categories"
        WakeWord["Wake Word Detection
        (rhasspy-wake-*)"]
        
        ASR["Speech to Text
        (rhasspy-asr-*)"]
        
        NLU["Intent Recognition
        (rhasspy-nlu-*)"]
        
        DM["Dialogue Manager
        (rhasspy-dialogue-hermes)"]
        
        TTS["Text to Speech
        (rhasspy-tts-*)"]
        
        AudioInput["Audio Input
        (rhasspy-microphone-*)"]
        
        AudioOutput["Audio Output
        (rhasspy-speakers-*)"]
        
        RemoteAPI["Remote HTTP
        (rhasspy-remote-http-hermes)"]
        
        HAIntegration["Home Assistant
        (rhasspy-homeassistant-hermes)"]
    end
    
    subgraph "Service Communication"
        Hermes["Hermes Protocol over MQTT
        (rhasspy-hermes)"]
    end
    
    subgraph "Coordination"
        Server["Web Server
        (rhasspy-server-hermes)"]
        
        Supervisor["Service Supervisor
        (rhasspy-supervisor)"]
        
        Profile["Profile Management
        (rhasspy-profile)"]
    end
    
    WakeWord <--> Hermes
    ASR <--> Hermes
    NLU <--> Hermes
    DM <--> Hermes
    TTS <--> Hermes
    AudioInput <--> Hermes
    AudioOutput <--> Hermes
    RemoteAPI <--> Hermes
    HAIntegration <--> Hermes
    
    Server <--> Hermes
    Server <--> Profile
    Supervisor --> Profile
```

Sources: [.gitmodules:1-139](). [RHASSPY_DIRS:1-36](). [RHASSPY_SERVICES:1-25]().

## Service Component Implementations

Each core service in Rhasspy can be implemented in multiple ways, allowing users to select the best option for their language, hardware, and performance requirements.

```mermaid
graph LR
    subgraph "Wake Word Detection"
        Wake --> Raven["rhasspy-wake-raven-hermes"]
        Wake --> Porcupine["rhasspy-wake-porcupine-hermes"]
        Wake --> Snowboy["rhasspy-wake-snowboy-hermes"]
        Wake --> Precise["rhasspy-wake-precise-hermes"]
        Wake --> PocketsphinxWW["rhasspy-wake-pocketsphinx-hermes"]
    end
    
    subgraph "Speech to Text"
        ASR --> Kaldi["rhasspy-asr-kaldi-hermes"]
        ASR --> DeepSpeech["rhasspy-asr-deepspeech-hermes"]
        ASR --> PocketsphinxASR["rhasspy-asr-pocketsphinx-hermes"]
        ASR --> Vosk["rhasspy-asr-vosk-hermes"]
        ASR --> RemoteASR["rhasspy-remote-http-hermes"]
    end
    
    subgraph "Intent Recognition"
        NLU --> Fsticuffs["rhasspy-nlu-hermes (fsticuffs)"]
        NLU --> Fuzzywuzzy["rhasspy-fuzzywuzzy-hermes"]
        NLU --> SnipsNLU["rhasspy-snips-nlu-hermes"]
        NLU --> RasaNLU["rhasspy-rasa-nlu-hermes"]
        NLU --> RemoteNLU["rhasspy-remote-http-hermes"]
    end
    
    subgraph "Text to Speech"
        TTS --> CLI["rhasspy-tts-cli-hermes (espeak, flite, etc.)"]
        TTS --> WaveNet["rhasspy-tts-wavenet-hermes"]
        TTS --> Larynx["rhasspy-tts-larynx-hermes"]
        TTS --> RemoteTTS["rhasspy-remote-http-hermes"]
    end
    
    subgraph "Audio Input"
        AudioIn --> PyAudio["rhasspy-microphone-pyaudio-hermes"]
        AudioIn --> CLI_Audio["rhasspy-microphone-cli-hermes"]
    end
    
    subgraph "Audio Output"
        AudioOut --> CLI_Speaker["rhasspy-speakers-cli-hermes"]
    end
```

Sources: [docs/reference.md:14-36](). [.gitmodules:1-139]().

## Communication Architecture

Rhasspy uses a publish-subscribe architecture built on MQTT to enable communication between services. The communication follows the Hermes protocol, originally developed by Snips.AI, with extensions specific to Rhasspy.

```mermaid
sequenceDiagram
    participant User
    participant WakeWord as Wake Word Service
    participant Audio as Audio Service
    participant ASR as Speech-to-Text Service
    participant NLU as Intent Recognition Service
    participant DM as Dialogue Manager
    participant TTS as Text-to-Speech Service
    participant Speaker as Speaker Service
    participant External as External System

    User->>WakeWord: Speaks wake word
    WakeWord->>DM: hermes/hotword/detected
    DM->>Audio: hermes/asr/startListening
    User->>Audio: Speaks command
    Audio->>ASR: hermes/audioServer/audioFrame
    Note over Audio,ASR: Streaming audio chunks
    Audio->>DM: Audio ended (silence detected)
    DM->>ASR: hermes/asr/stopListening
    ASR->>DM: hermes/asr/textCaptured
    DM->>NLU: hermes/nlu/query
    NLU->>DM: hermes/intent/{intentName}
    DM->>External: hermes/intent/{intentName}
    External->>DM: hermes/dialogueManager/continueSession
    DM->>TTS: hermes/tts/say
    TTS->>Speaker: hermes/audioServer/playBytes
    Speaker->>User: Plays audio response
    Speaker->>TTS: hermes/audioServer/playFinished
    TTS->>DM: hermes/tts/sayFinished
    DM->>External: hermes/dialogueManager/sessionEnded
```

Sources: [docs/reference.md:42-439](). [README.md:128-136]().

## Multi-Site Architecture

Rhasspy supports a distributed architecture with a central server handling intensive processing and multiple satellite devices for audio capture and playback.

```mermaid
graph TD
    subgraph "Central Server (Base Station)"
        MQTT["MQTT Broker"]
        ASR["Speech-to-Text Services"]
        NLU["Intent Recognition Services"]
        DM["Dialogue Manager"]
        TTS["Text-to-Speech Services"]
    end
    
    subgraph "Satellite Site 1"
        Sat1Wake["Wake Word Detection"]
        Sat1Audio["Audio Input/Output"]
    end
    
    subgraph "Satellite Site 2"
        Sat2Wake["Wake Word Detection"]
        Sat2Audio["Audio Input/Output"]
    end
    
    Sat1Wake -->|"hermes/hotword/detected
    (wakewordId, siteId=site1)"| MQTT
    
    MQTT -->|"hermes/asr/startListening
    (sessionId, siteId=site1)"| Sat1Audio
    
    Sat1Audio -->|"hermes/audioServer/audioFrame
    (siteId=site1)"| MQTT
    
    MQTT --> ASR
    ASR -->|"hermes/asr/textCaptured"| MQTT
    MQTT --> NLU
    NLU -->|"hermes/intent/{intentName}"| MQTT
    MQTT --> DM
    DM --> MQTT
    MQTT --> TTS
    TTS -->|"hermes/audioServer/playBytes
    (siteId=site1)"| MQTT
    
    MQTT -->|"hermes/audioServer/playBytes
    (siteId=site1)"| Sat1Audio
    
    Sat2Wake -->|"hermes/hotword/detected
    (wakewordId, siteId=site2)"| MQTT
    
    MQTT -->|"hermes/asr/startListening
    (sessionId, siteId=site2)"| Sat2Audio
    
    Sat2Audio -->|"hermes/audioServer/audioFrame
    (siteId=site2)"| MQTT
    
    MQTT -->|"hermes/audioServer/playBytes
    (siteId=site2)"| Sat2Audio
```

Sources: [docs/reference.md:185-248](). [CHANGELOG:45-58]().

## System Integration Architecture

Rhasspy is designed to integrate with external home automation systems through multiple interfaces.

```mermaid
graph TD
    subgraph "Rhasspy"
        Core["Core Services"]
        MQTT["MQTT Broker"]
        HTTP["HTTP API"]
        WebSock["WebSocket API"]
        HASS["Home Assistant Integration"]
    end
    
    subgraph "External Systems"
        HomeAssistant["Home Assistant"]
        NodeRED["Node-RED"]
        Jeedom["Jeedom"]
        OpenHAB["OpenHAB"]
        CustomSystems["Custom Systems"]
    end
    
    Core <--> MQTT
    MQTT <--> HTTP
    MQTT <--> WebSock
    MQTT <--> HASS
    
    HASS <--> HomeAssistant
    HTTP <--> NodeRED
    HTTP <--> Jeedom
    HTTP <--> OpenHAB
    HTTP <--> CustomSystems
    WebSock <--> CustomSystems
    MQTT <--> CustomSystems
```

Sources: [README.md:6-11](). [docs/index.md:6-11]().

## Startup and Runtime Architecture

The `rhasspy-voltron` script is responsible for starting and coordinating all services. It generates the necessary supervisord configuration and launches the services.

```mermaid
graph TD
    Start["Start Rhasspy (rhasspy-voltron)"]
    
    subgraph "Initialization"
        LoadProfile["Load Profile Configuration"]
        GenerateConf["Generate supervisord.conf from Profile"]
        StartWeb["Start Web Server (rhasspy-server-hermes)"]
        StartSupervisor["Start Supervisor (supervisord)"]
    end
    
    subgraph "Services"
        WakeService["Wake Word Service"]
        ASRService["Speech-to-Text Service"]
        NLUService["Intent Recognition Service"]
        DialogueService["Dialogue Manager"]
        TTSService["Text-to-Speech Service"]
        AudioInService["Audio Input Service"]
        AudioOutService["Audio Output Service"]
    end
    
    Start --> LoadProfile
    LoadProfile --> GenerateConf
    GenerateConf --> StartWeb
    StartWeb --> StartSupervisor
    
    StartSupervisor --> WakeService
    StartSupervisor --> ASRService
    StartSupervisor --> NLUService
    StartSupervisor --> DialogueService
    StartSupervisor --> TTSService
    StartSupervisor --> AudioInService
    StartSupervisor --> AudioOutService
```

Sources: [bin/rhasspy-voltron:1-159]().

## Profile System Architecture

Rhasspy uses profiles to configure all aspects of the system, including language settings and service selection.

```mermaid
graph TD
    ProfileJSON["profile.json"]
    
    subgraph "Profile Structure"
        Language["language"]
        WakeSystem["wake.system"]
        ASRSystem["speech_to_text.system"]
        NLUSystem["intent.system"]
        TTSSystem["text_to_speech.system"]
        DialogueSystem["dialogue.system"]
        
        WakeSettings["wake.<system>.*"]
        ASRSettings["speech_to_text.<system>.*"]
        NLUSettings["intent.<system>.*"]
        TTSSettings["text_to_speech.<system>.*"]
        DialogueSettings["dialogue.<system>.*"]
    end
    
    subgraph "Training Data"
        Sentences["sentences.ini"]
        Slots["slots/<slotname>"]
        CustomWords["custom_words.txt"]
        CustomPronunciations["custom_words.txt"]
    end
    
    ProfileJSON --> Language
    ProfileJSON --> WakeSystem
    ProfileJSON --> ASRSystem
    ProfileJSON --> NLUSystem
    ProfileJSON --> TTSSystem
    ProfileJSON --> DialogueSystem
    
    WakeSystem --> WakeSettings
    ASRSystem --> ASRSettings
    NLUSystem --> NLUSettings
    TTSSystem --> TTSSettings
    DialogueSystem --> DialogueSettings
    
    ProfileJSON -.-> Sentences
    ProfileJSON -.-> Slots
    ProfileJSON -.-> CustomWords
    ProfileJSON -.-> CustomPronunciations
```

Sources: [docs/speech-to-text.md:114-127](). [CHANGELOG:42-44]().

## Conclusion

Rhasspy's architecture is built on the principles of modularity, offline operation, and interchangeable components. This design allows users to customize their voice assistant experience by selecting the most appropriate implementations for their language, hardware capabilities, and performance requirements. The MQTT-based communication layer with the Hermes protocol enables loose coupling between components, facilitating easy extension and integration with external systems.

The primary strengths of this architecture are:

1. Complete offline operation
2. Support for multiple languages
3. Flexibility to choose appropriate components
4. Easy integration with home automation systems
5. Support for distributed deployments

This modular design makes Rhasspy highly adaptable to different use cases while maintaining privacy through local processing.

Sources: [README.md:135-145](). [docs/index.md:135-145]().

---

