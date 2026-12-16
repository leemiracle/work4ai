# Page: Overview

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

# Page: Project History and Evolution

# Project History and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [docs/command-listener.md](docs/command-listener.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/master-plan.md](docs/master-plan.md)
- [docs/profiles.md](docs/profiles.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document outlines the historical development and evolution of Rhasspy, tracking its growth from early versions through major releases. It focuses on significant milestones, architectural changes, and feature additions that have shaped Rhasspy into its current form. For information about the current architecture, see [Architecture](#2).

## Introduction to Rhasspy

Rhasspy is an open-source, offline voice assistant framework designed to be fully customizable and focused on privacy. Unlike commercial voice assistants, Rhasspy is designed to run completely on-device without requiring an internet connection for its core functionality.

## Version Timeline and Key Features

### Timeline of Major Releases

```mermaid
flowchart LR
    subgraph "Development Timeline"
        direction LR
        v25["v2.5.0"] --> v259["v2.5.9 (Jan 2021)"]
        v259 --> v2510["v2.5.10 (Apr 2021)"]
        v2510 --> v2511["v2.5.11 (Unreleased)"]
    end
```

Sources: [CHANGELOG:1-181]()

### Rhasspy 2.5.0 - First Major Release

The initial 2.5 release established Rhasspy's core architecture featuring:

- Modular design with interchangeable components
- Wake word detection systems
- Speech recognition engines
- Intent recognition capabilities
- Text-to-speech synthesis
- Home automation integration
- MQTT/Hermes protocol for component communication

```mermaid
graph TD
    User((User)) -- "Voice Command" --> WW["Wake Word Detection"]
    WW -- "Audio Stream" --> ASR["Speech to Text"]
    ASR -- "Transcribed Text" --> NLU["Intent Recognition"]
    NLU -- "Intent + Slots" --> DM["Dialogue Manager"]
    DM -- "Response Text" --> TTS["Text to Speech"]
    TTS -- "Audio Response" --> User
    
    MQTT((MQTT)) --- WW & ASR & NLU & DM & TTS
```

Sources: [CHANGELOG:180-181]()

### Rhasspy 2.5.8 (November 2020)

This release brought significant language expansion:

- Russian, Spanish, French, and Italian Kaldi profiles
- Several Larynx TTS voices for multiple languages
- Volume control for feedback sounds and TTS
- Enhanced satellite functionality with group separators
- Swedish language support enhancements

```mermaid
graph LR
    subgraph "Language Support"
        direction TB
        Eng["English"]
        De["German"]
        Fr["French"]
        Es["Spanish"] 
        It["Italian"]
        Ru["Russian"]
        Sv["Swedish"]
    end
    
    subgraph "TTS Systems"
        Larynx["Larynx TTS"]
    end
    
    subgraph "ASR Systems"
        Kaldi["Kaldi ASR Profiles"]
    end
    
    Kaldi --- Ru & Es & Fr & It
    Larynx --- De & Fr & Es & Ru
```

Sources: [CHANGELOG:93-120]()

### Rhasspy 2.5.9 (January 2021)

This version introduced DeepSpeech v0.9 support with several improvements:

- DeepSpeech profiles for English, German, French, Spanish, Italian, and Polish
- Streaming audio support for DeepSpeech for faster transcription
- Energy-based silence detection settings
- Maximum length settings for voice commands
- New English TTS voice (Kathleen)
- Reboot/shutdown menu in web UI
- TTS testing tools in settings page

Sources: [CHANGELOG:66-92]()

### Rhasspy 2.5.10 (April 2021)

Significant voice expansion and improvements:

- Enhanced Larynx system with 35 voices across 7 languages
- Kaldi ASR model for Swedish
- Addition of confidence and word timings for Kaldi ASR
- ASR confidence threshold for dialogue manager
- AVX support detection for Larynx, DeepSpeech, and Precise
- Expanded MaryTTS effects support
- Profile inheritance through "parent" setting
- Directory-based dialogue manager sound selection

```mermaid
graph TD
    subgraph "Larynx Voice Expansion"
        En["English (20)"]
        De["German (1)"]
        Fr["French (3)"]
        Es["Spanish (2)"]
        Nl["Dutch (3)"]
        It["Italian (2)"]
        Sv["Swedish (1)"]
        Ru["Russian (3)"]
    end
    
    subgraph "ASR Improvements"
        KaldiConf["Kaldi Confidence"]
        KaldiTiming["Kaldi Word Timing"]
        KaldiSv["Kaldi Swedish Model"]
    end
    
    subgraph "System Improvements"
        AVX["AVX Support Detection"]
        ProfileParent["Profile Inheritance"]
        RandomSounds["Random Sound Selection"]
    end
```

Sources: [CHANGELOG:27-65]()

### Rhasspy 2.5.11 (Unreleased)

Latest developments include:

- Vosk ASR support for multiple languages
- New Larynx voices for German, Dutch, and English
- Multiple audio streams for wake word services
- Raven speed optimizations
- Enhanced dialogue manager sound handling
- UDP audio support for wake word systems

```mermaid
graph TD
    subgraph "ASR Systems"
        Vosk["Vosk ASR"]
    end
    
    subgraph "Languages Supported by Vosk"
        En["English"]
        De["German"]
        Fr["French"]
        Es["Spanish"]
        It["Italian"]
        Ru["Russian"]
        Pt["Portuguese"]
        Vi["Vietnamese"]
        Ar["Arabic"]
    end
    
    subgraph "Wake Word Improvements"
        MultiStream["Multiple Audio Streams"]
        UDPAudio["UDP Audio Support"]
        RavenOpt["Raven Optimizations"]
    end
    
    Vosk --- En & De & Fr & Es & It & Ru & Pt & Vi & Ar
```

Sources: [CHANGELOG:1-26]()

## Architectural Evolution

Rhasspy's architecture has evolved over time to become more modular, distributed, and language-agnostic.

### From Monolithic to Microservices

```mermaid
graph TD
    subgraph "Early Architecture"
        EarlyCore["Rhasspy Core"]
        EarlyWW["Wake Word"]
        EarlyASR["ASR"]
        EarlyNLU["NLU"]
        EarlyTTS["TTS"]
        
        EarlyCore --- EarlyWW & EarlyASR & EarlyNLU & EarlyTTS
    end
    
    subgraph "Current Microservice Architecture"
        MQTT["MQTT Broker/Hermes"]
        
        WW["rhasspy-wake-*-hermes"]
        ASR["rhasspy-asr-*-hermes"]
        NLU["rhasspy-nlu-*-hermes"]
        TTS["rhasspy-tts-*-hermes"]
        DM["rhasspy-dialogue-hermes"]
        Audio["rhasspy-speakers/microphone-*-hermes"]
        
        MQTT --- WW & ASR & NLU & TTS & DM & Audio
    end
```

Sources: [CHANGELOG:1-181](), [docs/command-listener.md:1-37]()

### Evolution of Command Processing

One significant architectural change was the transition from dedicated command listeners to integrated speech-to-text systems handling voice command boundaries.

```mermaid
graph TD
    subgraph "Before v2.5"
        WakeWord1["Wake Word Detection"]
        CommandListener["Command Listener System"]
        ASR1["Speech to Text"]
        
        WakeWord1 --> CommandListener
        CommandListener --> ASR1
    end
    
    subgraph "After v2.5"
        WakeWord2["Wake Word Detection"]
        ASR2["Speech to Text with\nSilence Detection"]
        
        WakeWord2 --> ASR2
    end
```

Sources: [docs/command-listener.md:1-37]()

## Language Support Expansion

Rhasspy has significantly expanded its language support over time, with a focus on providing high-quality models for each supported language.

### Master Plan for Language Support

```mermaid
graph TD
    subgraph "Core Components for Each Language"
        Phonemes["IPA Phoneme Inventory"]
        Lexicon["Word-to-Phoneme Lexicon"]
        G2P["Grapheme-to-Phoneme Model"]
        Tokenizer["Language-Specific Tokenizer"]
        Numbers["Number/Date Expansion"]
    end
    
    subgraph "Key Models"
        ASRModels["Speech-to-Text Models"]
        TTSVoices["Text-to-Speech Voices"]
        WakeModels["Wake Word Models"]
    end
    
    Phonemes --> Lexicon
    Lexicon --> ASRModels
    Lexicon --> TTSVoices
    Phonemes --> G2P
    G2P --> ASRModels
    Tokenizer --> ASRModels
    Numbers --> ASRModels
```

Sources: [docs/master-plan.md:1-448]()

### Language Support Timeline

```mermaid
graph LR
    subgraph "Initial Languages"
        En1["English"]
        De1["German"]
    end
    
    subgraph "Mid-2020 Additions"
        Fr["French"]
        It["Italian"]
        Nl["Dutch"]
    end
    
    subgraph "Late-2020 Additions"
        Es["Spanish"]
        Ru["Russian"]
        Sv["Swedish"]
        Cs["Czech"]
    end
    
    subgraph "2021 Additions"
        Pt["Portuguese"]
        Vi["Vietnamese"]
        Ar["Arabic"]
        Pl["Polish"]
    end
    
    En1 & De1 --> Fr & It & Nl
    Fr & It & Nl --> Es & Ru & Sv & Cs
    Es & Ru & Sv & Cs --> Pt & Vi & Ar & Pl
```

Sources: [CHANGELOG:1-181](), [docs/master-plan.md:14-41]()

## Profile System Evolution

The profile system is a critical component in Rhasspy's architecture, allowing for language-specific configurations and model selections.

```mermaid
graph TD
    subgraph "Profile System"
        DefaultProfile["defaults.json"]
        LangProfile["profile.json\n(Language-Specific)"]
        UserProfile["User Profile Directory\n(Customizations)"]
        
        DefaultProfile --> LangProfile
        LangProfile --> UserProfile
    end
    
    subgraph "Profile Components"
        WakeWordOpts["Wake Word Options"]
        ASROpts["Speech-to-Text Options"]
        NLUOpts["Intent Recognition Options"]
        TTSOpts["Text-to-Speech Options"]
        SilenceOpts["Silence Detection"]
        IntentOpts["Intent Handling"]
    end
    
    UserProfile --- WakeWordOpts & ASROpts & NLUOpts & TTSOpts & SilenceOpts & IntentOpts
```

Sources: [docs/profiles.md:1-54]()

## Component Evolution

### Wake Word Systems

Rhasspy has integrated various wake word systems over time, with Raven being a notable fully open-source addition.

```mermaid
graph TD
    subgraph "Wake Word Evolution"
        Pocketsphinx["Pocketsphinx"]
        Snowboy["Snowboy"]
        Precise["Mycroft Precise"]
        Porcupine["Porcupine"]
        Raven["Raven\n(Added v2.5.5)"]
    end
    
    subgraph "Raven Development"
        DTW["Dynamic Time Warping\nOptimizations (v2.5.11)"]
        MultiStream["Multiple Audio Streams\n(v2.5.11)"]
        UDP["UDP Audio Support\n(v2.5.11)"]
    end
    
    Raven --- DTW & MultiStream & UDP
```

Sources: [CHANGELOG:1-26](), [CHANGELOG:158-177]()

### Speech-to-Text Systems

Speech recognition capabilities have expanded significantly with support for more engines and languages.

```mermaid
graph TD
    subgraph "ASR Systems Timeline"
        Pocketsphinx["Pocketsphinx\n(Initial)"]
        Kaldi["Kaldi\n(Core)"]
        DeepSpeech09["DeepSpeech v0.9\n(v2.5.9)"]
        VoskASR["Vosk ASR\n(v2.5.11)"]
    end
    
    subgraph "Kaldi Innovations"
        KaldiConf["Confidence Scores\n(v2.5.10)"]
        KaldiTiming["Word Timings\n(v2.5.10)"]
        KaldiFST["Text FST Grammar\n(v2.5.6)"]
        KaldiUnknown["Unknown Words\n(v2.5.11)"]
    end
    
    Kaldi --- KaldiConf & KaldiTiming & KaldiFST & KaldiUnknown
```

Sources: [CHANGELOG:1-26](), [CHANGELOG:66-92](), [CHANGELOG:142-157]()

### Text-to-Speech Systems

Text-to-speech capabilities have grown substantially with the development of Larynx and support for more voices.

```mermaid
graph TD
    subgraph "TTS Systems"
        eSpeak["eSpeak\n(Initial)"]
        PicoTTS["PicoTTS"]
        MaryTTS["MaryTTS"]
        NanoTTS["nanoTTS\n(v2.5.5)"]
        GoogleWavenet["Google WaveNet\n(v2.5.5)"]
        OpenTTS["OpenTTS/MozillaTTS\n(v2.5.5)"]
        Larynx["Larynx"]
    end
    
    subgraph "Larynx Evolution"
        Larynx2510["v2.5.10: 35 voices\nacross 7 languages"]
        Larynx2511["v2.5.11: New voices for\nGerman, Dutch, and English"]
    end
    
    Larynx --- Larynx2510 --> Larynx2511
```

Sources: [CHANGELOG:1-26](), [CHANGELOG:27-65](), [CHANGELOG:158-177]()

## Communication Infrastructure Evolution

Rhasspy's communication infrastructure has evolved to better support distributed setups and multi-site deployments.

```mermaid
graph TD
    subgraph "Communication Systems"
        MQTT["MQTT/Hermes\n(Core Protocol)"]
        TLS["MQTT TLS\n(v2.5.5)"]
        WebSocket["WebSocket API"]
        HTTP["HTTP API"]
    end
    
    subgraph "Multi-Site Evolution"
        SingleSite["Single Site"]
        MultiSite["Multi-Site\n(v2.5.6)"]
        GroupSep["Site Group Separator\n(v2.5.8)"]
    end
    
    MQTT --> TLS
    SingleSite --> MultiSite --> GroupSep
```

Sources: [CHANGELOG:93-120](), [CHANGELOG:142-157](), [CHANGELOG:158-177]()

## Community and Development Model

Rhasspy follows an open-source development model with community contributions playing a significant role in its evolution.

```mermaid
graph LR
    subgraph "Development Process"
        Issues["GitHub Issues"]
        Forks["Repository Forks"]
        PRs["Pull Requests"]
        Reviews["Code Reviews"]
        Releases["Version Releases"]
    end
    
    subgraph "Contribution Areas"
        Code["Code Improvements"]
        Languages["Language Support"]
        Documentation["Documentation"]
        Testing["Testing"]
        VoiceCommands["Voice Command Examples"]
    end
    
    Issues --> Forks --> PRs --> Reviews --> Releases
```

Sources: [docs/contributing.md:1-103]()

## Future Direction and Master Plan

The project's roadmap includes further language support expansion and development of custom-trained models.

```mermaid
graph TD
    subgraph "Master Plan Components"
        IPA["IPA Phoneme Inventories"]
        Audio["Audio Corpora"]
        ASR["Speech-to-Text Models"]
        TTS["Text-to-Speech Voices"]
        Wake["Wake Word Systems"]
    end
    
    subgraph "Future Directions"
        MoreLangs["Additional Languages"]
        Accented["Accented Speech Support"]
        CrossLang["Cross-Language Features"]
        OpenWake["Improved Open Wake Word"]
    end
    
    IPA & Audio --> ASR & TTS
    IPA --> Accented & CrossLang
    Wake --> OpenWake
```

Sources: [docs/master-plan.md:1-448]()

## Key Architectural Advancements Table

| Version | Key Architectural Changes | Impact |
|---------|---------------------------|--------|
| 2.5.0   | Initial microservice architecture with MQTT/Hermes | Foundation for modular, distributed system |
| 2.5.5   | Addition of Raven wake word, MQTT TLS, new TTS systems | Enhanced security and speech synthesis options |
| 2.5.6   | Multi-site support, Text FST grammar for Kaldi | Expanded multi-room deployment capabilities |
| 2.5.8   | Site group separators for co-located satellites | Improved multi-satellite coordination |
| 2.5.9   | Streaming audio support for DeepSpeech | Faster transcription response times |
| 2.5.10  | Profile inheritance, word confidence and timing | Enhanced customization and recognition accuracy |
| 2.5.11  | Multiple audio streams, UDP audio for wake words | More flexible audio input options |

Sources: [CHANGELOG:1-181]()

## Language Support Evolution Table

| Version | New Language Support | New Speech Models | New TTS Voices |
|---------|---------------------|-------------------|----------------|
| Pre-2.5.5 | English, German | Kaldi, Pocketsphinx | eSpeak, PicoTTS, MaryTTS |
| 2.5.5   | N/A | N/A | Google WaveNet, OpenTTS, nanoTTS |
| 2.5.8   | Russian, Spanish, French, Italian, Swedish | Kaldi for new languages | Larynx for multiple languages |
| 2.5.9   | Polish | DeepSpeech v0.9 (6 languages) | Kathleen (English) |
| 2.5.10  | N/A | Kaldi for Swedish | 35 Larynx voices across 7 languages |
| 2.5.11  | Arabic | Vosk ASR (9 languages) | New voices for German, Dutch, English |

Sources: [CHANGELOG:1-181](), [docs/master-plan.md:14-41]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)

</details>



This page explains the fundamental concepts and terminology used throughout Rhasspy. Understanding these core ideas will help you effectively configure, use, and extend your Rhasspy voice assistant. For installation instructions, see [Installation](#3), and for detailed configuration options, see [Configuration and Profiles](#5).

## Voice Processing Pipeline

Rhasspy's primary function is to convert voice commands into actionable JSON events for home automation. This happens through a series of processing stages that form a complete pipeline.

### Pipeline Overview

```mermaid
graph LR
    User((User)) -- "Voice Command" --> WW["Wake Word Detection"]
    WW -- "Audio Stream" --> ASR["Speech to Text"]
    ASR -- "Transcribed Text" --> NLU["Intent Recognition"]
    NLU -- "Intent + Slots" --> DM["Dialogue Manager"]
    DM -- "Response Text" --> TTS["Text to Speech"]
    TTS -- "Audio Response" --> User
    
    subgraph "Component Options"
        WW --- Raven & Porcupine & Snowboy & Precise & PocketsphinxWW["Pocketsphinx"]
        ASR --- Kaldi & DeepSpeech & Vosk & PocketsphinxSTT["Pocketsphinx"]
        NLU --- Fsticuffs & Fuzzywuzzy & SnipsNLU
        TTS --- Larynx & MaryTTS & eSpeak & Flite & NanoTTS & WaveNet & OpenTTS
    end
```

Sources: [README.md:5-33](), [services.md:1-14]()

Each component in the pipeline performs a specific function and can be replaced with alternative implementations based on your needs, hardware capabilities, and language requirements.

## Core Components

### Wake Word Detection

The wake word system continuously listens for a specific phrase (e.g., "Hey Rhasspy") to activate voice command processing. When detected, it initiates a new dialogue session.

| System | Description | Offline? |
|--------|-------------|----------|
| Raven | Based on Snips Personal Wakeword, uses dynamic time warping | Yes |
| Pocketsphinx | Speech recognition system used for wake word detection | Yes |
| Porcupine | Commercial wake word system with free tier | Yes |
| Precise | Mycroft's wake word detection system | Yes |
| Snowboy | No longer actively maintained | Requires account |

Sources: [reference.md:10-20](), [wake-word.md]()

### Speech to Text (ASR)

The speech-to-text component converts audio into text transcriptions. Rhasspy offers several options with different tradeoffs between accuracy, speed, and resource usage.

| System | Description | Features |
|--------|-------------|----------|
| Kaldi | High-quality speech recognition | Text FST grammar mode, confidence scores |
| DeepSpeech | Mozilla's speech recognition | Streaming support, v0.9 |
| Pocketsphinx | Lightweight speech recognition | Open transcription mode |
| Vosk | Offline speech for many languages | Added in 2.5.11 |

Sources: [speech-to-text.md:1-44](), [CHANGELOG:1-13]()

### Intent Recognition (NLU)

Intent recognition extracts structured meaning from transcribed text, identifying the user's intent and extracting slot values (variables).

| System | Description | Key Features |
|--------|-------------|--------------|
| Fsticuffs | Built-in intent recognizer using FSTs | Fast, strict grammar matching |
| Fuzzywuzzy | Fuzzy string matching for intent recognition | Flexible, handles slight variations |
| SnipsNLU | Machine learning-based intent recognition | More flexible but resource-intensive |

Sources: [intent-recognition.md](), [reference.md:23-26]()

### Dialogue Management

The dialogue manager coordinates the conversation flow. It receives wake word detections, initiates ASR, handles intent recognition results, and determines responses.

Key features:
- Session management (start, continue, end)
- Audio feedback during interactions
- Multi-site coordination
- Intent filtering

Sources: [services.md:62-90](), [reference.md:187-247]()

### Text to Speech (TTS)

The text-to-speech component converts text responses into spoken audio output.

| System | Description | Offline? |
|--------|-------------|----------|
| eSpeak | Lightweight TTS with broad language support | Yes |
| Larynx | Neural TTS with natural voices | Yes |
| MaryTTS | High-quality TTS server | Requires server |
| NanoTTS | Improved fork of PicoTTS | Yes |
| WaveNet | Google's cloud-based TTS | No |
| OpenTTS | Meta-system supporting multiple backends | Depends on backend |

Sources: [text-to-speech.md:1-35](), [CHANGELOG:124-135]()

## Communication Architecture

Rhasspy services communicate via MQTT using a superset of the Hermes protocol. This messaging architecture allows components to be distributed across devices.

### Internal vs. External MQTT Modes

```mermaid
graph TD
    subgraph "Internal MQTT Mode"
        RhasspyI["Rhasspy"] --> MosquittoI["Mosquitto Broker (port 12183)"]
        MosquittoI --> RhasspyI
        ExternalI["External Systems"] --> MosquittoI
    end
    
    subgraph "External MQTT Mode"
        RhasspyE["Rhasspy"] --> MosquittoE["External MQTT Broker"]
        MosquittoE --> RhasspyE
        ExternalE["Other Systems"] --> MosquittoE
    end
```

- **Internal MQTT Mode**: Rhasspy starts its own Mosquitto broker on port 12183
- **External MQTT Mode**: Rhasspy connects to your existing MQTT broker

Sources: [services.md:30-49](), [README.md:129-133]()

### Hermes Protocol

The Hermes protocol, originally developed by Snips.AI, defines a standard way for voice assistant components to communicate. Rhasspy implements a superset of this protocol.

Key message topics include:
- `hermes/hotword/<wakewordId>/detected` - Wake word detected
- `hermes/asr/textCaptured` - Speech transcription
- `hermes/intent/<intentName>` - Recognized intent
- `hermes/dialogueManager/sessionStarted` - New session initiated
- `hermes/tts/say` - Request to speak text

Sources: [reference.md:42-54](), [services.md:129-151]()

## Voice Commands and Intent Recognition

### Sentence Template Language

Voice commands are defined in a template language that specifies how users can phrase commands and what information to extract.

```ini
[LightState]
states = (on | off)
turn (<states>){state} [the] light [in the (<rooms>){room}]
```

In this example:
- `LightState` is the intent name
- `states` is a slot with values "on" or "off"
- Words in parentheses `()` reference slots
- Curly braces `{}` name the slot value in the output
- Square brackets `[]` indicate optional words

When a user says "turn on the light in the kitchen", Rhasspy produces:

```json
{
    "text": "turn on the light in the kitchen",
    "intent": {
        "name": "LightState"
    },
    "slots": {
        "state": "on",
        "room": "kitchen"
    }
}
```

Sources: [README.md:13-33](), [index.md:13-33]()

### Training Process

```mermaid
graph LR
    UserDef["sentences.ini + slots"] --> Train["Training Process"]
    Train --> ASRModel["Speech Recognition Model"] 
    Train --> NLUModel["Intent Recognition Model"]
    CustomWords["custom_words.txt"] --> Pronunciations
    Pronunciations --> ASRModel
```

When you define your voice commands, Rhasspy must train its models to recognize them:

1. Generates a language model from your custom sentences
2. Creates a pronunciation dictionary for all words
3. Builds intent recognition models

For speech-to-text systems like Kaldi, you can choose between:
- **ARPA language model**: More flexible, allows minor deviations from templates
- **Text FST grammar**: Stricter, only recognizes exact sentences from templates

Sources: [speech-to-text.md:149-177](), [training.md]()

## Sites and Multi-Site Architecture

Rhasspy supports distributed operation across multiple devices, allowing voice control from any room in your home.

### Site Concept

A "site" represents a physical location with audio input/output capabilities. Each site has a unique ID (e.g., "kitchen", "bedroom").

### Multi-Site Architecture

```mermaid
graph TD
    subgraph "Base Station"
        MQTT["MQTT Broker"]
        DM["Dialogue Manager"]
        ASR["Speech to Text"]
        NLU["Intent Recognition"]
        TTS["Text to Speech"]
    end
    
    subgraph "Satellite 1 (kitchen)"
        S1_WW["Wake Word Detection"]
        S1_Audio["Audio Input/Output"]
    end
    
    subgraph "Satellite 2 (bedroom)"
        S2_WW["Wake Word Detection"]
        S2_Audio["Audio Input/Output"]
    end
    
    S1_WW -- "Wake Word Detected" --> MQTT
    S2_WW -- "Wake Word Detected" --> MQTT
    
    MQTT -- "Start Listening" --> S1_Audio
    MQTT -- "Start Listening" --> S2_Audio
    
    S1_Audio -- "Audio Stream" --> ASR
    S2_Audio -- "Audio Stream" --> ASR
    
    TTS -- "Audio Response" --> S1_Audio
    TTS -- "Audio Response" --> S2_Audio
```

In this architecture:
- The base station runs resource-intensive components (ASR, NLU, TTS)
- Satellites run lightweight wake word detection and audio I/O
- Each satellite has its own site ID for message routing
- UDP audio streaming can be used to reduce MQTT broker load

Sources: [CHANGELOG:143-145](), [services.md:30-49]()

## Sessions and Dialogue Flow

A session represents a single conversation interaction, from wake word detection to response.

```mermaid
sequenceDiagram
    participant User
    participant WW as Wake Word
    participant DM as Dialogue Manager
    participant ASR as Speech to Text
    participant NLU as Intent Recognition
    participant TTS as Text to Speech
    
    User->>WW: "Hey Rhasspy"
    WW->>DM: hermes/hotword/detected
    DM->>DM: Start new session
    DM->>ASR: hermes/asr/startListening
    User->>ASR: Speaks command
    ASR->>NLU: hermes/nlu/query
    NLU->>DM: hermes/intent/LightState
    DM->>TTS: hermes/tts/say
    TTS->>User: Speaks response
    DM->>DM: End session
```

Session features:
- **Session ID**: Unique identifier for tracking the conversation
- **Site ID**: Location where the interaction occurs
- **Custom Data**: User-defined data passed between messages
- **Audio Capture**: Optional recording of command audio

Sources: [reference.md:189-247](), [services.md:62-90]()

## Audio Processing

### Silence Detection

Rhasspy uses silence detection to determine when a voice command begins and ends. This can be configured through `command.webrtcvad` settings:

- `speech_sec`: Seconds of speech before command starts
- `silence_sec`: Seconds of silence to end command
- `vad_mode`: Sensitivity level (1-3, with 3 being least sensitive)

Energy-based silence detection (added in 2.5.6) provides an alternative method based on audio energy levels rather than voice activity detection.

Sources: [speech-to-text.md:34-75](), [CHANGELOG:165-166]()

### ASR Confidence

ASR systems report confidence scores for transcriptions. These can be used to reject uncertain transcriptions:

- Overall sentence confidence (0-1)
- Per-word confidence scores
- Configurable threshold via `speech_to_text.<SYSTEM>.min_confidence`

Sources: [speech-to-text.md:77-96](), [reference.md:151-158]()

## Terminology Reference

| Term | Definition |
|------|------------|
| ASR | Automatic Speech Recognition - converts speech to text |
| Dialogue Manager | Coordinates conversation flow and session management |
| Entity | Type of slot value (e.g., room names, colors, numbers) |
| FST | Finite State Transducer - used for speech recognition and intent recognition |
| Hermes | MQTT-based protocol for voice assistant component communication |
| Intent | Category of user request (e.g., LightState, GetWeather) |
| MQTT | Message Queuing Telemetry Transport - messaging protocol used by Rhasspy |
| NLU | Natural Language Understanding - extracts intents and slots from text |
| Profile | Collection of configuration settings, often language-specific |
| Satellite | Lightweight Rhasspy instance that forwards audio to a base station |
| Session | Single conversation interaction from activation to response |
| Site | Physical location with audio input/output capabilities |
| Slot | Variable in a voice command (e.g., room name, color, state) |
| TTS | Text to Speech - converts text to spoken audio |
| UDP Audio | Direct audio streaming to reduce MQTT broker load |
| Wake Word | Phrase that activates the voice assistant (e.g., "Hey Rhasspy") |

Sources: [README.md](), [reference.md](), [services.md]()

## Profile System

A profile contains all settings for Rhasspy, including:

- Component selections and configurations
- Voice command definitions (sentences.ini)
- Custom words and pronunciations
- Language-specific resources and models

Profiles can inherit settings from a parent profile (added in 2.5.10), allowing for easier management of multiple configurations.

Sources: [CHANGELOG:42-44](), [profiles.md]()

## Offline Operation

Rhasspy is designed to function completely offline, providing privacy and reliability. While some components (like Google WaveNet TTS) can use cloud services, all core functionality can run locally on your device without an internet connection.

Sources: [README.md:137-142](), [index.md:137-142]()

---

# Page: Architecture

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

# Page: Core Pipeline

# Core Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/audio-input.md](docs/audio-input.md)
- [docs/index.md](docs/index.md)
- [docs/intent-recognition.md](docs/intent-recognition.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/wake-word.md](docs/wake-word.md)

</details>



The Core Pipeline in Rhasspy represents the sequential processing stages that transform a user's voice command into an intent that can be acted upon, and optionally provide an audio response. This page describes the flow of data through the main processing components, how they interact, and the options available for each stage of the pipeline.

For information about how these components communicate with each other using MQTT and the Hermes protocol, see [Service Communication](#2.2).

## Pipeline Overview

The core Rhasspy pipeline consists of five main components that process audio and text in sequence:

```mermaid
flowchart LR
    User(["User"])
    WW["Wake Word Detection"]
    ASR["Speech to Text"]
    NLU["Intent Recognition"]
    DM["Dialogue Manager"]
    TTS["Text to Speech"]
    
    User -- "1. Voice Command" --> WW
    WW -- "2. Audio Stream" --> ASR
    ASR -- "3. Transcribed Text" --> NLU
    NLU -- "4. Intent + Slots" --> DM
    DM -- "5. Response Text" --> TTS
    TTS -- "6. Audio Response" --> User
```

Sources: [docs/index.md:129-135](). [docs/speech-to-text.md:1-34]()

## Wake Word Detection

The Wake Word Detection system continuously listens for a specific phrase (like "Hey Rhasspy") to activate the voice assistant. When detected, it triggers the recording of the following voice command.

```mermaid
flowchart TD
    subgraph "Wake Word Options"
        WW["Wake Word Detection"]
        Raven["Raven<br>Dynamic time warping"]
        Porcupine["Porcupine<br>Engine by Picovoice"]
        Snowboy["Snowboy<br>Hotword detection"]
        Precise["Mycroft Precise<br>Deep neural network"]
        Psphinx["Pocketsphinx<br>Keyphrase spotting"]
        
        WW --- Raven
        WW --- Porcupine
        WW --- Snowboy
        WW --- Precise
        WW --- Psphinx
    end
    
    AudioIn["Audio Input"] --> WW
    WW -- "hotword/detected message" --> DM["Dialogue Manager"]
```

Key capabilities:
- Multiple wake word systems with different performance and customization tradeoffs
- Support for custom wake words through training
- Optional caching of audio before wake word detection

Sources: [docs/wake-word.md:1-25](), [docs/wake-word.md:26-32]()

## Speech to Text (ASR)

After wake word detection, the Speech to Text system converts the audio of the voice command into text.

```mermaid
flowchart TD
    subgraph "Speech to Text Options"
        ASR["Speech to Text"]
        Kaldi["Kaldi<br>Fast, flexible ASR"]
        DeepSpeech["DeepSpeech<br>Mozilla's neural ASR"]
        Vosk["Vosk<br>Offline speech recognition"]
        PocketsphinxSTT["Pocketsphinx<br>Lightweight ASR"]
        
        ASR --- Kaldi
        ASR --- DeepSpeech
        ASR --- Vosk
        ASR --- PocketsphinxSTT
    end
    
    Audio["Audio Stream"] --> ASR
    ASR -- "asr/textCaptured message" --> NLU["Intent Recognition"]
```

Features:
- Silence detection to determine end of command
- Word-level confidence reporting
- Language-specific models
- Open transcription option for general dictation

Sources: [docs/speech-to-text.md:34-74](), [docs/speech-to-text.md:98-106]() 

## Intent Recognition (NLU)

The Intent Recognition system analyzes the transcribed text to determine the user's intent and extract slots (variables).

```mermaid
flowchart TD
    subgraph "Intent Recognition Options"
        NLU["Intent Recognition"]
        Fsticuffs["Fsticuffs<br>Grammar-based, very fast"]
        Fuzzywuzzy["Fuzzywuzzy<br>Fuzzy string matching"]
        SnipsNLU["SnipsNLU<br>Flexible recognition"]
        RasaNLU["RasaNLU<br>Machine learning"]
        Adapt["Mycroft Adapt<br>Intent parser"]
        
        NLU --- Fsticuffs
        NLU --- Fuzzywuzzy
        NLU --- SnipsNLU
        NLU --- RasaNLU
        NLU --- Adapt
    end
    
    Text["Transcribed Text"] --> NLU
    NLU -- "intent/<intentName> message" --> DM["Dialogue Manager"]
```

Capabilities:
- Recognition of predefined intents from training data
- Extraction of named entities (slots)
- Different systems with varying tradeoffs in accuracy, flexibility, and speed
- Support for fuzzy matching to handle minor transcription errors

Sources: [docs/intent-recognition.md:1-27](), [docs/intent-recognition.md:28-32]()

## Dialogue Manager

The Dialogue Manager orchestrates the interaction, processing recognized intents and managing the flow of the conversation.

```mermaid
flowchart LR
    subgraph "Dialogue Manager"
        DM["Dialogue Manager"]
        SessionMgmt["Session Management"]
        IntentHandling["Intent Handling"]
        ErrorHandling["Error Handling"]
        
        DM --- SessionMgmt
        DM --- IntentHandling
        DM --- ErrorHandling
    end
    
    Intent["Intent + Slots"] --> DM
    DM -- "External Action" --> System["External Systems<br>(Home Assistant, Node-RED, etc.)"]
    DM -- "Response Text" --> TTS["Text to Speech"]
```

Key functions:
- Session management (start, continue, end)
- Handling recognized and unrecognized intents
- Forwarding intents to external systems
- Managing audio feedback and text responses

Sources: [docs/reference.md:185-259]()

## Text to Speech (TTS)

The Text to Speech system converts text responses into spoken audio for playback to the user.

```mermaid
flowchart TD
    subgraph "Text to Speech Options"
        TTS["Text to Speech"]
        Larynx["Larynx<br>Neural TTS"]
        MaryTTS["MaryTTS<br>Flexible TTS server"]
        GoogleWaveNet["Google WaveNet<br>High-quality TTS"]
        OpenTTS["OpenTTS<br>TTS server"]
        NanoTTS["nanoTTS<br>Lightweight TTS"]
        eSpeak["eSpeak<br>Basic TTS"]
        
        TTS --- Larynx
        TTS --- MaryTTS
        TTS --- GoogleWaveNet
        TTS --- OpenTTS
        TTS --- NanoTTS
        TTS --- eSpeak
    end
    
    Text["Response Text"] --> TTS
    TTS -- "Audio Output" --> User["User"]
```

Features:
- Multiple TTS engines with different voice quality and resource requirements
- Support for many languages
- Voice selection within each TTS system
- Audio caching for frequently used responses

Sources: [docs/text-to-speech.md:1-27](), [docs/text-to-speech.md:28-42]()

## Detailed Data Flow

The following diagram shows the detailed flow of data through the Rhasspy pipeline, including the Hermes MQTT topics used for communication between components:

```mermaid
sequenceDiagram
    participant User
    participant WakeWord as "Wake Word Detection"
    participant ASR as "Speech to Text"
    participant NLU as "Intent Recognition"
    participant DM as "Dialogue Manager"
    participant TTS as "Text to Speech"
    participant Audio as "Audio Output"
    participant External as "External System"
    
    User->>WakeWord: Voice ("Hey Rhasspy")
    WakeWord->>DM: hermes/hotword/default/detected
    DM->>ASR: hermes/asr/startListening
    User->>ASR: Voice Command
    ASR->>NLU: hermes/asr/textCaptured
    NLU->>DM: hermes/intent/intentName
    DM->>External: Intent JSON via MQTT/HTTP/WebSocket
    External->>DM: Response Text
    DM->>TTS: hermes/tts/say
    TTS->>Audio: hermes/audioServer/default/playBytes
    Audio->>User: Audio Response
```

This sequence represents the typical flow of a complete interaction, though variations may occur depending on configuration. For example, the dialogue manager might not forward to an external system, or there might be no audio response.

Sources: [docs/reference.md:42-54](), [docs/reference.md:98-106](), [docs/reference.md:118-138](), [docs/reference.md:185-247](), [docs/reference.md:332-357](), [docs/reference.md:414-427]()

## Pipeline Configuration

Each component in the pipeline can be independently configured in the profile settings. The most common configuration is selecting which system to use for each component:

```json
{
  "wake": {
    "system": "raven"
  },
  "speech_to_text": {
    "system": "kaldi"
  },
  "intent": {
    "system": "fsticuffs"
  },
  "text_to_speech": {
    "system": "larynx"
  }
}
```

Each component then has its own configuration section with system-specific settings.

## Pipeline Customization

Rhasspy's modular design allows each component to be replaced or customized:

1. **Multiple Alternatives**: Each stage offers multiple implementation options
2. **Remote Processing**: Components can run on different devices
3. **External Systems**: Custom implementations can be integrated via HTTP or command-line interfaces
4. **Disabling Components**: Any component can be disabled using the "dummy" system option

For example, to use a remote HTTP server for speech recognition:

```json
"speech_to_text": {
  "system": "remote",
  "remote": {
    "url": "http://my-server:12101/api/speech-to-text"
  }
}
```

Sources: [docs/speech-to-text.md:273-291](), [docs/intent-recognition.md:179-207](), [docs/text-to-speech.md:384-400]()

## Multisystem Configuration

For more complex setups, Rhasspy supports configurations where processing is distributed across multiple devices:

```mermaid
flowchart TD
    subgraph "Base Station"
        BaseASR["Speech to Text"]
        BaseNLU["Intent Recognition"]
        BaseDM["Dialogue Manager"]
        BaseTTS["Text to Speech"]
        BaseMQTT["MQTT Broker"]
        
        BaseDM --- BaseMQTT
        BaseASR --- BaseMQTT
        BaseNLU --- BaseMQTT
        BaseTTS --- BaseMQTT
    end
    
    subgraph "Satellite 1"
        Sat1WW["Wake Word Detection"]
        Sat1Audio["Audio Input/Output"]
        Sat1MQTT["MQTT Client"]
        
        Sat1WW --- Sat1MQTT
        Sat1Audio --- Sat1MQTT
    end
    
    subgraph "Satellite 2"
        Sat2WW["Wake Word Detection"]
        Sat2Audio["Audio Input/Output"]
        Sat2MQTT["MQTT Client"]
        
        Sat2WW --- Sat2MQTT
        Sat2Audio --- Sat2MQTT
    end
    
    Sat1MQTT <--> BaseMQTT
    Sat2MQTT <--> BaseMQTT
```

This allows lightweight devices to handle only audio input/output and wake word detection, while more resource-intensive operations like speech recognition and intent handling are performed on a more powerful server.

Sources: [CHANGELOG:143-145]()

## Pipeline Extensions and Future Development

The Rhasspy pipeline continues to evolve with new capabilities, as seen in the changelog:

- Better handling of unknown words in Kaldi ASR
- "Cancel" word functionality for stopping recognition
- Support for additional languages
- Improved confidence reporting and acoustic models
- Multiple audio streams for wake word detection

These extensions maintain the basic pipeline structure while enhancing individual components.

Sources: [CHANGELOG:1-16](), [CHANGELOG:27-45]()

For more detailed information about specific components, refer to the following wiki pages:
- [Wake Word Detection](#4.1)
- [Speech-to-Text](#4.2)
- [Intent Recognition](#4.3)
- [Text-to-Speech](#4.4)
- [Audio Input/Output](#4.5)
- [Dialogue Management](#4.6)

---

# Page: Service Communication

# Service Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)

</details>



This page documents how services in Rhasspy communicate with each other using MQTT and the Hermes protocol. It covers the core communication architecture that enables Rhasspy's modular design, letting you mix and match different services for wake word detection, speech recognition, intent handling, and more. For information about configuring specific services themselves, see the corresponding wiki pages for [Wake Word Detection](#4.1), [Speech-to-Text](#4.2), [Intent Recognition](#4.3), etc.

## MQTT Communication Architecture

Rhasspy uses MQTT (Message Queuing Telemetry Transport) as its primary communication mechanism between services. This lightweight messaging protocol enables loose coupling between components and supports Rhasspy's distributed nature.

### Internal vs. External MQTT

Rhasspy can operate in two MQTT modes:

```mermaid
flowchart TB
    subgraph "Internal MQTT Mode"
        RMQB["Internal MQTT Broker\n(Mosquitto on port 12183)"]
        S1["Rhasspy\nService"]
        S2["Rhasspy\nService"]
        S3["Rhasspy\nService"]
        S1 <--> RMQB
        S2 <--> RMQB
        S3 <--> RMQB
    end
```

```mermaid
flowchart TB
    subgraph "External MQTT Mode"
        EMQB["External MQTT Broker\n(e.g., Home Assistant's Broker)"]
        HS1["Rhasspy\nService"]
        HS2["Rhasspy\nService"]
        HS3["Rhasspy\nService"]
        EMQB <--> HS1
        EMQB <--> HS2
        EMQB <--> HS3
        EMQB <--> EXT["External\nSystems"]
    end
```

1. **Internal MQTT Mode (Default)**:
   - A Mosquitto MQTT broker is automatically started on port 12183
   - All Rhasspy services connect to this private broker
   - Useful for standalone installations
   - When using Docker, port 12183 needs to be exposed to access the broker from outside

2. **External MQTT Mode**:
   - Rhasspy connects to your existing MQTT broker
   - Enables integration with other systems using the same broker
   - Requires configuration of broker details in Rhasspy's profile

#### Configuration

To configure external MQTT mode in Rhasspy:

```json
{
  "mqtt": {
    "enabled": true,
    "host": "external-broker-address",
    "port": 1883,
    "username": "optional-username",
    "password": "optional-password",
    "site_id": "default"
  }
}
```

Sources: 
- [docs/services.md:29-50]()
- [README.md:129-136]()

## The Hermes Protocol

Rhasspy implements a superset of the Hermes protocol, originally created for Snips.ai. The protocol defines standardized MQTT topics and message formats for voice assistant components.

### Message Structure

Hermes messages typically follow these patterns:

1. **JSON Messages**: Most control messages use JSON payloads with standardized structures
2. **Binary Audio Messages**: Audio data is transmitted as binary WAV data
3. **Topic Structure**: Topics follow patterns like `hermes/<component>/<action>` or `hermes/<component>/<siteId>/<action>`

### Key Concepts

```mermaid
classDiagram
    class "Site" {
        String siteId
        Location (physical or logical)
    }
    
    class "Session" {
        String sessionId
        Temporary interaction
        Voice command processing
    }
    
    class "Intent" {
        String intentName
        Object slots
        float confidenceScore
    }
    
    Site "1" --> "*" Session: hosts
    Session "1" --> "0..1" Intent: produces
```

1. **Site ID**: Identifies a physical or logical location (default is "default")
2. **Session ID**: Identifies a temporary dialogue session (e.g., processing a single voice command)
3. **Intent**: Represents the understood meaning of a voice command

Sources:
- [docs/reference.md:41-54]()
- [docs/services.md:16-27]()

## Service Communication Flow

The following diagram illustrates how messages flow between Rhasspy services during a typical voice interaction:

```mermaid
sequenceDiagram
    participant W as Wake Word Detection
    participant AI as Audio Input
    participant DM as Dialogue Manager
    participant ASR as Speech-to-Text
    participant NLU as Intent Recognition
    participant IH as Intent Handler
    participant TTS as Text-to-Speech
    participant AO as Audio Output
    
    AI->>W: hermes/audioServer/<siteId>/audioFrame
    W->>DM: hermes/hotword/<wakewordId>/detected
    DM->>ASR: hermes/asr/startListening
    AI->>ASR: hermes/audioServer/<siteId>/audioFrame
    ASR->>DM: hermes/asr/textCaptured
    DM->>NLU: hermes/nlu/query
    NLU->>DM: hermes/intent/<intentName>
    DM->>IH: hermes/intent/<intentName>
    IH->>TTS: hermes/tts/say
    TTS->>AO: hermes/audioServer/<siteId>/playBytes/<requestId>
    AO->>TTS: hermes/audioServer/<siteId>/playFinished
    TTS->>DM: hermes/tts/sayFinished
    DM->>DM: hermes/dialogueManager/sessionEnded
```

This sequence begins when a wake word is detected and continues through the full voice command processing pipeline.

Sources:
- [docs/services.md:52-320]()
- [docs/reference.md:41-437]()

## Core Message Types

Below are the primary message types used for service communication:

### Audio Server Messages

```mermaid
flowchart LR
    AudioInput["Audio\nInput"] -- "audioFrame" --> MQTT["MQTT\nBroker"]
    MQTT -- "audioFrame" --> WakeWord["Wake Word\nDetection"]
    MQTT -- "audioFrame" --> ASR["Speech To\nText"]
    TTS["Text To\nSpeech"] -- "playBytes" --> MQTT
    MQTT -- "playBytes" --> AudioOutput["Audio\nOutput"]
    AudioOutput -- "playFinished" --> MQTT
```

- **audioFrame**: Binary WAV audio chunks from microphone
  - Topic: `hermes/audioServer/<siteId>/audioFrame`
- **playBytes**: Binary WAV audio to play through speakers
  - Topic: `hermes/audioServer/<siteId>/playBytes/<requestId>`
- **playFinished**: Notification that audio playback completed
  - Topic: `hermes/audioServer/<siteId>/playFinished`

### Dialogue Session Messages

```mermaid
flowchart TD
    WW["Wake Word\nDetection"] -- "detected" --> DM["Dialogue\nManager"]
    DM -- "startSession" --> DM
    DM -- "sessionStarted" --> Services["Other\nServices"]
    DM -- "startListening" --> ASR["Speech\nTo Text"]
    ASR -- "textCaptured" --> DM
    DM -- "query" --> NLU["Intent\nRecognition"]
    NLU -- "intent/<name>" --> DM
    DM -- "intent/<name>" --> IH["Intent\nHandler"]
    IH -- "say" --> TTS["Text\nTo Speech"]
    DM -- "continueSession/endSession" --> DM
    DM -- "sessionEnded" --> Services
```

- **startSession**: Begin dialogue session
  - Topic: `hermes/dialogueManager/startSession`
- **sessionStarted**: Notification that session has started
  - Topic: `hermes/dialogueManager/sessionStarted`
- **continueSession**: Continue existing session after intent recognition
  - Topic: `hermes/dialogueManager/continueSession`
- **endSession**: Terminate session
  - Topic: `hermes/dialogueManager/endSession`
- **sessionEnded**: Notification that session has terminated
  - Topic: `hermes/dialogueManager/sessionEnded`

Sources:
- [docs/reference.md:55-96]()
- [docs/reference.md:185-260]()

## Component-Specific Communication

### Wake Word Detection

```mermaid
flowchart LR
    AudioIn["Audio\nInput"] -- "audioFrame" --> Wake["Wake Word\nDetection"]
    Wake -- "hotword/detected" --> Dialogue["Dialogue\nManager"]
    Other["Other\nSystems"] -- "toggleOn/toggleOff" --> Wake
```

- **toggleOn/toggleOff**: Enable or disable wake word detection
  - Topics: `hermes/hotword/toggleOn`, `hermes/hotword/toggleOff`
- **detected**: Notification that wake word was detected
  - Topic: `hermes/hotword/<wakewordId>/detected`

### Speech Recognition

```mermaid
flowchart LR
    Dialogue["Dialogue\nManager"] -- "startListening" --> ASR["Speech\nTo Text"]
    Audio["Audio\nInput"] -- "audioFrame" --> ASR
    ASR -- "textCaptured" --> Dialogue
    Dialogue -- "stopListening" --> ASR
    Other["Other\nSystems"] -- "toggleOn/toggleOff" --> ASR
```

- **startListening**: Begin recording and transcribing voice command
  - Topic: `hermes/asr/startListening`
- **stopListening**: Stop recording voice command
  - Topic: `hermes/asr/stopListening`
- **textCaptured**: Successful voice command transcription
  - Topic: `hermes/asr/textCaptured`

### Intent Recognition

```mermaid
flowchart LR
    Dialogue["Dialogue\nManager"] -- "query" --> NLU["Intent\nRecognition"]
    NLU -- "intent/<intentName>" --> Dialogue
    NLU -- "intentNotRecognized" --> Dialogue
```

- **query**: Request intent recognition from text
  - Topic: `hermes/nlu/query`
- **intent**: Successfully recognized intent
  - Topic: `hermes/intent/<intentName>`
- **intentNotRecognized**: Failed to recognize intent
  - Topic: `hermes/nlu/intentNotRecognized`

Sources:
- [docs/reference.md:294-333]()
- [docs/reference.md:119-184]()
- [docs/reference.md:345-411]()

## Site IDs and Multi-Site Configurations

Rhasspy supports multi-site configurations using site IDs. Each physical location or device in your setup can have a unique site ID to enable distributed voice assistant functionality.

```mermaid
flowchart TD
    MQTT["MQTT\nBroker"]
    
    subgraph "Site: kitchen"
        KitchenMic["Audio Input"]
        KitchenWake["Wake Word"]
        KitchenSpk["Audio Output"]
        
        KitchenMic -- "audioFrame\nsiteId=kitchen" --> MQTT
        MQTT -- "audioFrame\nsiteId=kitchen" --> KitchenWake
        MQTT -- "playBytes\nsiteId=kitchen" --> KitchenSpk
    end
    
    subgraph "Site: living_room"
        LivingMic["Audio Input"]
        LivingWake["Wake Word"]
        LivingSpk["Audio Output"]
        
        LivingMic -- "audioFrame\nsiteId=living_room" --> MQTT
        MQTT -- "audioFrame\nsiteId=living_room" --> LivingWake
        MQTT -- "playBytes\nsiteId=living_room" --> LivingSpk
    end
    
    subgraph "Core Services (central)"
        ASR["Speech To Text"]
        NLU["Intent Recognition"]
        DM["Dialogue Manager"]
        TTS["Text To Speech"]
        
        MQTT <--> ASR
        MQTT <--> NLU
        MQTT <--> DM
        MQTT <--> TTS
    end
```

### Site ID Configuration

Each service can listen for one or more site IDs:

- Each service takes one or more `--siteId <NAME>` arguments
- Without a specified site ID, services listen for **all sites**
- The default site ID is "default"

### Multi-Site Message Handling

- Messages include a `siteId` field to route them to the correct location
- The dialogue manager tracks sessions by both site ID and session ID
- Audio input/output messages are prefixed with the site ID in their topics

Sources:
- [docs/services.md:25-27]()
- [docs/reference.md:3-96]()

## Implementation Examples

### Subscribing to MQTT Topics in Services

Services typically subscribe to topics relevant to their function:

```python
# Example pattern for MQTT topic subscription in a Rhasspy service
def on_connect(client, userdata, flags, rc):
    # Subscribe to relevant topics
    client.subscribe([
        (f"hermes/intent/#", 0),
        (f"hermes/dialogueManager/#", 0),
        (f"hermes/hotword/+/detected", 0)
    ])

# Initialize MQTT client
client = mqtt.Client()
client.on_connect = on_connect
client.connect(mqtt_host, mqtt_port)
client.loop_start()
```

### Dialogue Flow Implementation

The dialogue manager coordinates the overall interaction flow:

1. Wake word detection triggers a session start
2. Audio is recorded and sent to the ASR system
3. Transcribed text is sent to the intent recognizer
4. Recognized intent is dispatched to handlers
5. Response is converted to speech and played

This implementation is primarily found in the `rhasspy-dialogue-hermes` service.

Sources:
- [docs/reference.md:185-248]()
- [docs/services.md:52-91]()

## Binary vs. JSON Messages

Rhasspy's MQTT messages are of two primary types:

1. **Binary Messages**:
   - Used for audio data
   - WAV format
   - No additional encoding/decoding needed
   - Examples: `audioFrame`, `playBytes`

2. **JSON Messages**:
   - Used for control and metadata
   - Structured format with defined fields
   - Must be encoded/decoded when publishing/subscribing
   - Examples: `startSession`, `intent`, `textCaptured`

### Sample JSON Message Structure

```json
{
  "siteId": "default",
  "sessionId": "abcd1234",
  "text": "turn on the light",
  "intent": {
    "intentName": "LightState",
    "confidenceScore": 0.92
  },
  "slots": [
    {
      "slotName": "state",
      "value": {
        "value": "on"
      },
      "confidence": 0.95
    }
  ]
}
```

Sources:
- [docs/services.md:16-25]()
- [docs/reference.md:355-383]()

## Conclusion

Rhasspy's service communication architecture, built on MQTT and the Hermes protocol, provides a flexible and extensible foundation for voice assistant functionality. By understanding how these services communicate, you can:

1. Debug issues in your Rhasspy installation
2. Extend Rhasspy with custom services
3. Integrate Rhasspy with external systems
4. Create distributed voice assistant setups

The standardized message formats and topics make it possible to replace any component with a compatible alternative, as long as it adheres to the same communication protocol.

Sources:
- [README.md:129-143]()
- [docs/services.md:1-15]()

---

# Page: Multi-Site Architecture

# Multi-Site Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [TODO.md](TODO.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/img/multiple-instances/udpmultisink.png](docs/img/multiple-instances/udpmultisink.png)
- [docs/img/multiple-instances/udpmultisink.svg](docs/img/multiple-instances/udpmultisink.svg)
- [docs/services.md](docs/services.md)
- [docs/tutorials.md](docs/tutorials.md)

</details>



This document describes Rhasspy's multi-site architecture, which allows you to set up a distributed voice assistant system with a central base station and multiple satellite devices throughout your home. This architecture is particularly useful for creating a whole-home voice assistant system while centralizing the more computationally intensive processing.

For information about single-instance Rhasspy setups, see [Core Pipeline](#2.1) and [Service Communication](#2.2). For detailed tutorial on setting up a master/satellite configuration, see [Master/Satellite Setup](#8.2).

## Overview

In a multi-site setup, Rhasspy components are distributed across multiple devices:

**Base Station:**
- A more powerful computer (like a desktop PC or Intel NUC) that runs resource-intensive services:
  - Speech-to-text (ASR)
  - Intent recognition (NLU)
  - Text-to-speech (TTS)
  - Intent handling
  - MQTT broker (optional)

**Satellites:**
- Multiple smaller devices (typically Raspberry Pis) that handle:
  - Wake word detection
  - Audio recording from microphones
  - Audio playback to speakers

This architecture allows you to place low-power satellites in multiple rooms, all connecting to a single more powerful server that handles the complex processing.

Sources: 
- [docs/tutorials.md:530-546]()
- [docs/services.md:29-49]()

## Site IDs

Every Rhasspy instance has a unique "site ID" that identifies it in the network. Almost every MQTT message contains a `site_id` property, either embedded in the JSON payload or as part of the MQTT topic itself.

By default, a Rhasspy instance uses "default" as its site ID. In a multi-site setup, each satellite should have a unique site ID (e.g., "kitchen", "living_room", "bedroom").

The site ID is crucial because it determines:
1. Where audio is recorded from
2. Where responses are played
3. Which instance should respond to commands
4. How dialogue sessions are managed

When setting up a site ID in Rhasspy settings, all services automatically whitelist this ID. For satellites to work with a base station, you must explicitly configure the base station services to listen for the satellite site IDs.

Sources: 
- [docs/tutorials.md:631-642]()
- [docs/services.md:26-27]()

## Communication Models

There are two primary ways to connect satellites to a base station:

### Shared MQTT Broker

In this model, all Rhasspy instances (base station and satellites) connect to the same MQTT broker. The base station services are configured to listen for messages from specific satellite site IDs.

Diagram of MQTT-based multi-site architecture:

```mermaid
graph TD
    subgraph "Base Station"
        MQTT["MQTT Broker"]
        DM["Dialogue Manager"]
        ASR["Speech to Text"]
        NLU["Intent Recognition"]
        TTS["Text to Speech"]
    end
    
    subgraph "Satellite 1 (site_id: kitchen)"
        S1_WW["Wake Word Detection"]
        S1_Audio["Audio Input/Output"]
        S1_WW -- "Wake Word Detected" --> MQTT
        MQTT -- "Audio Stream Request" --> S1_Audio
        S1_Audio -- "Audio Stream" --> MQTT
        MQTT -- "Audio Response" --> S1_Audio
    end
    
    subgraph "Satellite 2 (site_id: bedroom)"
        S2_WW["Wake Word Detection"]
        S2_Audio["Audio Input/Output"]
        S2_WW -- "Wake Word Detected" --> MQTT
        MQTT -- "Audio Stream Request" --> S2_Audio
        S2_Audio -- "Audio Stream" --> MQTT
        MQTT -- "Audio Response" --> S2_Audio
    end
    
    MQTT <--> DM
    MQTT <--> ASR
    MQTT <--> NLU
    MQTT <--> TTS
```

When using a shared MQTT broker:
1. You must add the satellite site IDs to each service on the base station
2. Services on the base station will ignore messages from satellites unless explicitly configured to listen for them
3. The dialogue manager on the base station coordinates sessions across all sites

Important to note: By default, Rhasspy services only process messages for their own site ID. For a multi-site setup to work, you must explicitly configure the base station services to accept messages from other site IDs by adding them to the "Satellite site IDs" field for each service.

Sources: 
- [docs/tutorials.md:627-676]()
- [docs/services.md:31-48]()

### Remote HTTP Server

In this model, satellites make HTTP requests to the base station's API endpoints for specific services. Each satellite runs its own dialogue manager and handles sessions locally.

Diagram of HTTP-based multi-site architecture:

```mermaid
graph TD
    subgraph "Base Station"
        HTTP_API["HTTP API"]
        ASR["Speech to Text"]
        NLU["Intent Recognition"]
        TTS["Text to Speech"]
        HTTP_API --> ASR
        HTTP_API --> NLU
        HTTP_API --> TTS
    end
    
    subgraph "Satellite 1 (site_id: kitchen)"
        S1_WW["Wake Word Detection"]
        S1_Audio["Audio Input/Output"]
        S1_DM["Dialogue Manager"]
        S1_WW --> S1_DM
        S1_DM -- "/api/speech-to-text" --> HTTP_API
        S1_DM -- "/api/text-to-intent" --> HTTP_API
        S1_DM -- "/api/text-to-speech" --> HTTP_API
        S1_Audio --> S1_DM
        S1_DM --> S1_Audio
    end
    
    subgraph "Satellite 2 (site_id: bedroom)"
        S2_WW["Wake Word Detection"]
        S2_Audio["Audio Input/Output"]
        S2_DM["Dialogue Manager"]
        S2_WW --> S2_DM
        S2_DM -- "/api/speech-to-text" --> HTTP_API
        S2_DM -- "/api/text-to-intent" --> HTTP_API
        S2_DM -- "/api/text-to-speech" --> HTTP_API
        S2_Audio --> S2_DM
        S2_DM --> S2_Audio
    end
```

The HTTP approach offers several advantages:
1. Satellites are configured to use "Remote HTTP" for services provided by the base station
2. Each satellite runs its own dialogue manager and handles its own sessions locally
3. The base station doesn't need to know about the satellites - it just responds to HTTP requests
4. This approach simplifies configuration since there's no need to configure satellite site IDs on the base station
5. Satellites don't need to share the same MQTT broker

Sources: 
- [docs/tutorials.md:552-565]()
- [docs/tutorials.md:582-622]()

## Message Flow

When using the MQTT communication model, the message flow in a typical interaction follows this pattern:

```mermaid
sequenceDiagram
    participant Satellite
    participant MQTT_Broker as "MQTT Broker"
    participant Base_Station as "Base Station"
    
    Satellite->>MQTT_Broker: hermes/hotword/<site_id>/detected
    MQTT_Broker->>Base_Station: hermes/hotword/<site_id>/detected
    Base_Station->>MQTT_Broker: hermes/asr/startListening (site_id)
    MQTT_Broker->>Satellite: hermes/asr/startListening
    Satellite->>MQTT_Broker: hermes/audioServer/<site_id>/audioFrame
    MQTT_Broker->>Base_Station: hermes/audioServer/<site_id>/audioFrame
    Note over Base_Station: ASR Processing
    Satellite->>MQTT_Broker: hermes/asr/stopListening
    MQTT_Broker->>Base_Station: hermes/asr/stopListening
    Base_Station->>MQTT_Broker: hermes/asr/textCaptured
    Note over Base_Station: NLU Processing
    Base_Station->>MQTT_Broker: hermes/intent/<intentName>
    Note over Base_Station: Intent Handling
    Base_Station->>MQTT_Broker: hermes/tts/say (site_id)
    Note over Base_Station: TTS Generation
    Base_Station->>MQTT_Broker: hermes/audioServer/<site_id>/playBytes
    MQTT_Broker->>Satellite: hermes/audioServer/<site_id>/playBytes
    Satellite->>MQTT_Broker: hermes/audioServer/<site_id>/playFinished
    MQTT_Broker->>Base_Station: hermes/audioServer/<site_id>/playFinished
    Base_Station->>MQTT_Broker: hermes/dialogueManager/endSession
    MQTT_Broker->>Satellite: hermes/dialogueManager/endSession
```

### Important MQTT Topics for Multi-Site

The key MQTT topics used in multi-site communication, all of which include the `site_id` parameter:

| MQTT Topic | Description |
|------------|-------------|
| hermes/hotword/`<site_id>`/detected | Wake word detected at specific site |
| hermes/asr/startListening | Start listening for command at site |
| hermes/audioServer/`<site_id>`/audioFrame | Audio data from microphone at site |
| hermes/asr/stopListening | Stop listening at site |
| hermes/asr/textCaptured | Transcribed text from site's audio |
| hermes/intent/`<intentName>` | Recognized intent (includes site_id in payload) |
| hermes/tts/say | Request to speak text at site |
| hermes/audioServer/`<site_id>`/playBytes | Audio data to play at site |
| hermes/audioServer/`<site_id>`/playFinished | Confirmation that audio playback completed |
| hermes/dialogueManager/endSession | End the dialogue session at site |

Sources: 
- [docs/services.md:64-91]()
- [docs/services.md:110-115]()
- [docs/services.md:143-151]()
- [docs/services.md:188-200]()
- [docs/services.md:226-234]()
- [docs/services.md:289-293]()
- [docs/services.md:317-321]()

## Dialogue Management in Multi-Site Setups

In Rhasspy 2.5.6 and later, the dialogue manager was enhanced to support multiple sites explicitly. The dialogue manager is responsible for:

1. Coordinating wake word detections across different sites
2. Starting/stopping audio recording sessions at the correct site
3. Ensuring responses go to the correct satellite
4. Managing multiple concurrent sessions from different sites

The dialogue manager is the central component that ties the multi-site experience together. When using the MQTT communication model, a single dialogue manager on the base station handles all sites. When using the HTTP model, each satellite runs its own dialogue manager.

### Multi-Site Sessions

When a wake word is detected at a satellite, a new session is created with that satellite's site ID. All subsequent messages related to this interaction are tagged with the same session ID and site ID.

This mechanism ensures that:
1. Audio recording is triggered at the correct satellite
2. The transcribed text is associated with the correct site
3. The response is played back at the satellite where the command originated

If multiple sites detect wake words simultaneously, the dialogue manager will create separate sessions and handle them independently, ensuring the correct responses go to the correct sites.

### Group Satellites

Rhasspy 2.5.9 introduced the concept of "group satellites" for co-located satellites. This is useful when you have multiple satellites in the same room that should act as a single logical unit.

The feature uses the `dialogue.group_separator` setting, which allows you to specify a character (like ":") that separates the group name from the site ID. All satellites with the same group prefix are considered to be in the same location.

For example, if you have two satellites with site IDs "living_room:left" and "living_room:right", they would be treated as a single logical site "living_room" when using ":" as the group separator.

Sources: 
- [CHANGELOG:139-143]()
- [docs/services.md:62-91]()

## UDP Audio Streaming

To reduce the MQTT broker load in multi-site setups, Rhasspy supports UDP audio streaming between satellites and the base station:

```mermaid
graph LR
    subgraph "Satellite"
        MIC["Microphone"]
        UDP_CLIENT["UDP Client"]
        MIC --> UDP_CLIENT
    end
    
    subgraph "Base Station"
        UDP_SERVER["UDP Server"]
        WAKE["Wake Word Service"]
        MQTT["MQTT Broker"]
        UDP_SERVER --> WAKE
        WAKE -- "Wake Word Detected" --> MQTT
    end
    
    UDP_CLIENT -- "Raw Audio UDP" --> UDP_SERVER
```

With UDP audio streaming:
1. Audio from the satellite's microphone is sent via UDP to the wake word service
2. Only after wake word detection is audio sent via MQTT
3. This reduces the continuous stream of audio messages over the MQTT broker
4. Multiple satellites can stream audio to the same wake word service

This feature is particularly useful when you have many satellites, as it can significantly reduce the load on your MQTT broker. The wake word service on the base station listens for UDP audio from satellites and only forwards wake word detections to MQTT when needed.

Rhasspy 2.5.11 added support for wake word systems to receive raw UDP audio from multiple sites and forward it to MQTT.

Sources: 
- [CHANGELOG:15]()
- [docs/services.md:47-49]()
- [docs/img/multiple-instances/udpmultisink.svg]()
- [docs/img/multiple-instances/udpmultisink.png]()

## Configuration Examples

### Base Station Configuration (MQTT)

For a base station using the MQTT communication model:

1. Set up an MQTT broker (either internal or external)
2. Enable the services needed for processing (ASR, NLU, TTS)
3. Configure each service to accept messages from satellite site IDs
4. Enable the dialogue manager to coordinate sessions

Example settings for a base station:
- MQTT: External or Internal
- Speech to Text: Enabled (Kaldi, DeepSpeech, etc.)
  - Satellite site IDs: kitchen,living_room,bedroom
- Intent Recognition: Enabled (Fsticuffs, etc.)
  - Satellite site IDs: kitchen,living_room,bedroom
- Text to Speech: Enabled (eSpeak, MaryTTS, etc.)
  - Satellite site IDs: kitchen,living_room,bedroom
- Dialogue Management: Enabled (Rhasspy)
  - Satellite site IDs: kitchen,living_room,bedroom

### Satellite Configuration (MQTT)

For a satellite using the MQTT communication model:

1. Set a unique site ID (e.g., "kitchen")
2. Configure MQTT to connect to the same broker as the base station
3. Enable only the services needed for the satellite:
   - Wake word detection
   - Audio recording
   - Audio playback
4. Disable dialogue management (handled by base station)

Example settings for a satellite:
- Site ID: kitchen
- MQTT: External (pointing to base station's broker)
- Wake Word: Enabled (Porcupine, Raven, etc.)
- Audio Recording: Enabled (PyAudio, etc.)
- Audio Playing: Enabled (aplay, etc.)
- Dialogue Management: Disabled
- Speech to Text: Disabled
- Intent Recognition: Disabled
- Text to Speech: Disabled

### Base Station Configuration (HTTP)

For a base station using the HTTP communication model:

1. Enable the services needed for processing (ASR, NLU, TTS)
2. Ensure the HTTP API is accessible to satellites (correct IP/port)
3. No need to configure satellite site IDs

Example settings for a base station:
- Speech to Text: Enabled (Kaldi, DeepSpeech, etc.)
- Intent Recognition: Enabled (Fsticuffs, etc.)
- Text to Speech: Enabled (eSpeak, MaryTTS, etc.)
- Dialogue Management: Optional (not used by satellites)

### Satellite Configuration (HTTP)

For a satellite using the HTTP communication model:

1. Set a unique site ID
2. Configure the Remote HTTP services to point to the base station's endpoints
3. Enable the local services:
   - Wake word detection
   - Audio recording
   - Audio playback
   - Dialogue management (local)

Example settings for a satellite:
- Site ID: kitchen
- Wake Word: Enabled (Porcupine, Raven, etc.)
- Audio Recording: Enabled (PyAudio, etc.)
- Audio Playing: Enabled (aplay, etc.)
- Dialogue Management: Enabled (Rhasspy)
- Speech to Text: Remote HTTP (http://base-station:12101/api/speech-to-text)
- Intent Recognition: Remote HTTP (http://base-station:12101/api/text-to-intent)
- Text to Speech: Remote HTTP (http://base-station:12101/api/text-to-speech)

Sources: 
- [docs/tutorials.md:677-731]()
- [docs/tutorials.md:552-624]()

## Common Issues and Solutions

### Satellites not receiving responses

If your base station processes commands but satellites don't receive responses:
- Verify that the base station's services have the satellite's site ID configured
- Check that MQTT messages can flow in both directions (use MQTT tools like mosquitto_sub to debug)
- Ensure the dialogue manager is properly configured with the correct satellite site IDs
- Check if site IDs match exactly (including case sensitivity)

### High CPU/network usage

If you're experiencing performance issues with many satellites:
- Consider using UDP audio streaming to reduce MQTT traffic
- Ensure your MQTT broker can handle the load
- Consider switching some satellites to HTTP communication
- Make sure satellites only have necessary services enabled

### Wake word triggers on wrong satellite

If commands get routed to the wrong satellite:
- Make sure each satellite has a unique site ID
- Verify that the dialogue manager is correctly handling site IDs
- Consider adjusting wake word sensitivity if cross-detection is occurring
- For closely located satellites, consider using the group separator feature

### Dialogue sessions not ending properly

If dialogue sessions get stuck:
- Check that playback finished messages are being sent
- Ensure the dialogue manager receives session end messages
- Verify MQTT communication is working in both directions
- Try restarting the dialogue manager service

Sources: 
- [docs/tutorials.md:552-619]()
- [CHANGELOG:54-59]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.debian](Dockerfile.debian)
- [Dockerfile.nobuildx](Dockerfile.nobuildx)
- [Makefile.in](Makefile.in)
- [README.md](README.md)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [requirements.txt](requirements.txt)
- [scripts/build-debian.sh](scripts/build-debian.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)

</details>



This page provides comprehensive documentation on installing Rhasspy, an offline voice assistant system designed to run on a variety of hardware platforms. If you're looking for configuration details after installation, see [Configuration and Profiles](#5).

## Installation Methods Overview

Rhasspy can be installed through several methods, each suitable for different use cases:

```mermaid
flowchart TD
    A["Choose Installation Method"]
    A --> B["Docker"]
    A --> C["Debian Package"]
    A --> D["Virtual Environment"]
    A --> E["Home Assistant Add-on"]
    
    B --> B1["Simplest method,<br>requires Docker"]
    C --> C1["Native installation<br>on Debian-based systems"]
    D --> D1["Direct source installation,<br>most customizable"]
    E --> E1["Integration with<br>Home Assistant"]
    
    subgraph "Architecture Support"
        F["amd64 (x86_64)"]
        G["armv7 (Raspberry Pi 2/3)"]
        H["arm64 (Raspberry Pi 3+/4)"]
        I["armv6 (Raspberry Pi Zero)"]
    end
    
    B -.-> F & G & H & I
    C -.-> F & G & H & I
    D -.-> F & G & H
    E -.-> F & G & H
```

Sources: [docs/installation.md:1-252](). [Dockerfile:1-16]().

## Docker Installation

Docker is the easiest way to install and run Rhasspy, providing a consistent environment across different platforms.

### Prerequisites

- Docker installed (run `curl -sSL https://get.docker.com | sh`)
- User added to the `docker` group (`sudo usermod -a -G docker $USER`)
- System reboot after adding user to the docker group

### Running with Docker

Run Rhasspy with the following command:

```bash
docker run -d -p 12101:12101 \
      --name rhasspy \
      --restart unless-stopped \
      -v "$HOME/.config/rhasspy/profiles:/profiles" \
      -v "/etc/localtime:/etc/localtime:ro" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
```

This command:
- Starts Rhasspy in the background (`-d`)
- Exposes the web interface on port 12101 (`-p 12101:12101`)
- Names the container "rhasspy" (`--name rhasspy`)
- Automatically restarts the container unless manually stopped (`--restart unless-stopped`)
- Stores profile data in `$HOME/.config/rhasspy/profiles` (`-v "$HOME/.config/rhasspy/profiles:/profiles"`)
- Uses the host's timezone (`-v "/etc/localtime:/etc/localtime:ro"`)
- Gives Rhasspy access to the sound devices (`--device /dev/snd:/dev/snd`)
- Specifies the English profile (`--profile en`)

After starting, access the web interface at [http://localhost:12101](http://localhost:12101).

### Docker Compose Example

If using Docker Compose, add the following to your `docker-compose.yml` file:

```yaml
rhasspy:
    image: "rhasspy/rhasspy"
    container_name: rhasspy
    restart: unless-stopped
    volumes:
        - "$HOME/.config/rhasspy/profiles:/profiles"
        - "/etc/localtime:/etc/localtime:ro"
    ports:
        - "12101:12101"
    devices:
        - "/dev/snd:/dev/snd"
    command: --user-profiles /profiles --profile en
```

### Raspberry Pi Zero Installation

Docker on Raspberry Pi Zero requires special handling:

1. Enable experimental features in Docker daemon:
   ```json
   {
     "experimental": true
   }
   ```
   (Add to `/etc/docker/daemon.json` using sudo)

2. Restart Docker: `sudo systemctl restart docker`

3. Pull the correct image:
   ```bash
   docker pull --platform linux/arm/v6 rhasspy/rhasspy
   ```

### Updating Docker Installation

To update your Rhasspy Docker installation:

1. Pull the latest image:
   ```bash
   docker pull rhasspy/rhasspy
   ```
   (For Raspberry Pi Zero: `docker pull --platform linux/arm/v6 rhasspy/rhasspy`)

2. Stop and remove the existing container:
   ```bash
   docker stop rhasspy
   docker rm rhasspy
   ```

3. Run the container again with your original `docker run` command.

With Docker Compose, simply run:
```bash
docker-compose pull
docker-compose up -d
```

```mermaid
flowchart TD
    A["Docker Installation Process"]
    A --> B["Install Docker"]
    B --> C["Pull Rhasspy Image"]
    C --> D["Run Container"]
    D --> E["Access Web UI<br>http://localhost:12101"]
    
    B1["Platform Detection"]
    B1 --> C1["amd64/x86_64"]
    B1 --> C2["armv7<br>Raspberry Pi 2/3"]
    B1 --> C3["arm64/aarch64<br>Raspberry Pi 3+/4"]
    B1 --> C4["armv6<br>Raspberry Pi Zero"]
    
    C -.-> B1
    
    subgraph "Docker Container Components"
        F["rhasspy-voltron<br>(entrypoint)"]
        G["MQTT Broker<br>(port 12183)"]
        H["Web Server<br>(port 12101)"]
        I["Audio<br>Devices"]
        J["Profile<br>Storage"]
    end
    
    D -.-> F
    F --> G & H & I & J
```

Sources: [docs/installation.md:5-113](). [Dockerfile:1-293](). [scripts/build-docker.sh:1-87]().

## Debian Package Installation

For Debian-based systems (Ubuntu, Raspberry Pi OS), you can install Rhasspy using `.deb` packages.

### Downloading the Package

Choose the appropriate package for your architecture:

| Architecture | Device Type | Download Link |
|--------------|-------------|--------------|
| amd64 | Desktops, laptops, servers | `rhasspy_<version>_amd64.deb` |
| armhf | Raspberry Pi 2/3/3+ (armv7) | `rhasspy_<version>_armhf.deb` |
| arm64 | Raspberry Pi 3+/4 | `rhasspy_<version>_arm64.deb` |
| armel | Raspberry Pi 0/1 | `rhasspy_<version>_armel.deb` |

To determine your architecture:
```bash
dpkg-architecture | grep DEB_BUILD_ARCH=
```

### Installing the Package

Install the package with:
```bash
sudo apt install /path/to/rhasspy_<version>_<arch>.deb
```

### Running Rhasspy

After installation, start Rhasspy with:
```bash
rhasspy --profile en
```

And access the web interface at [http://localhost:12101](http://localhost:12101).

### Troubleshooting

If you encounter a "can't find command 'mosquitto'" error:

1. Install mosquitto: `sudo apt install mosquitto`
2. If mosquitto is already installed but not in your PATH, run:
   ```bash
   PATH="$PATH:/usr/sbin" rhasspy --profile en
   ```

```mermaid
flowchart TD
    A["Debian Package Installation"]
    A --> B["Download .deb Package<br>for Your Architecture"]
    B --> C["Install Package<br>with apt"]
    C --> D["Run 'rhasspy' Command"]
    D --> E["Access Web UI<br>http://localhost:12101"]
    
    subgraph "Build Process"
        F["Dockerfile.debian"]
        F --> G["Build Stage"]
        G --> H["Python/Dependencies<br>Installation"]
        H --> I["Rhasspy Component<br>Installation"]
        I --> J["Create .deb Package"]
    end
    
    subgraph "Package Contents"
        K["Binary: /usr/bin/rhasspy"]
        L["Library: /usr/lib/rhasspy"]
        M["Components:<br>- Speech Recognition<br>- Intent Recognition<br>- Text to Speech<br>- Wake Word Detection"]
    end
```

Sources: [docs/installation.md:115-172](). [Dockerfile.debian:1-204](). [scripts/build-debian.sh:1-156]().

## Virtual Environment Installation

Installing Rhasspy in a Python virtual environment provides the most flexibility and customization options.

### Prerequisites

Install the required dependencies:

```bash
sudo apt-get update
sudo apt-get install \
       python3 python3-dev python3-setuptools python3-pip python3-venv \
       git build-essential libatlas-base-dev swig portaudio19-dev \
       supervisor mosquitto sox alsa-utils libgfortran4 libopenblas-dev \
       espeak flite \
       perl curl patchelf ca-certificates
```

### Building from Source

Clone the repository and build:

```bash
git clone --recursive https://github.com/rhasspy/rhasspy
cd rhasspy/
./configure --enable-in-place
make
make install
```

This installs Rhasspy in a virtual environment at `$PWD/.venv`. After installation, copy or link `rhasspy.sh` to your `PATH` as `rhasspy`.

### Customizing Installation

Customize your installation with `configure` options:

1. Language-specific installation:
   ```bash
   ./configure RHASSPY_LANGUAGE=fr --enable-in-place
   ```

2. Specific speech recognition system:
   ```bash
   ./configure RHASSPY_SPEECH_SYSTEM=deepspeech --enable-in-place
   ```

3. Specific wake word system:
   ```bash
   ./configure RHASSPY_WAKE_SYSTEM=precise --enable-in-place
   ```

4. Build from source (instead of downloading binaries):
   ```bash
   ./configure --disable-precompiled-binaries
   ```

Run `./configure --help` for more options.

### Updating

To update your Rhasspy virtual environment:

```bash
git submodule foreach git pull origin master
git pull origin master
./configure --enable-in-place
make
make install
```

```mermaid
flowchart TD
    A["Virtual Environment Installation"]
    A --> B["Install Dependencies"]
    B --> C["Clone Repository"]
    C --> D["Configure Build"]
    D --> E["Make and Install"]
    E --> F["Run Rhasspy"]
    
    subgraph "Build Configuration Options"
        G["--enable-in-place<br>Use source files directly"]
        H["RHASSPY_LANGUAGE=<lang><br>Specific language support"]
        I["RHASSPY_SPEECH_SYSTEM=<system><br>Specific speech-to-text"]
        J["RHASSPY_WAKE_SYSTEM=<system><br>Specific wake word system"]
        K["--disable-precompiled-binaries<br>Build all from source"]
    end
    
    D -.-> G & H & I & J & K
    
    subgraph "Installation Components"
        L["Virtual Environment"]
        M["Python Dependencies"]
        N["Speech Systems"]
        O["Wake Word Systems"]
        P["Text-to-Speech"]
        Q["Intent Recognition"]
    end
    
    E -.-> L --> M & N & O & P & Q
```

Sources: [docs/installation.md:176-235](). [Makefile.in:1-542]().

## Home Assistant Installation

Rhasspy can be installed as a Home Assistant add-on, providing seamless integration with your smart home setup.

### Installation Steps

1. Install the add-on using the "Add Repository" button in Home Assistant's Supervisor Add-on Store:
   [Home Assistant Add-on](https://my.home-assistant.io/redirect/supervisor_addon/?repository_url=https%3A%2F%2Fgithub.com%2Frhasspy%2Fhassio-addons&addon=47701997_rhasspy)

2. Before starting, configure audio access in the add-on settings:
   - Enable the "Audio" toggle switch
   - Select your input (microphone) and output (speaker) devices

3. Start the add-on and access Rhasspy through the Home Assistant interface.

```mermaid
flowchart TD
    A["Home Assistant Installation"]
    A --> B["Add Rhasspy Repository<br>to Home Assistant"]
    B --> C["Install Rhasspy Add-on"]
    C --> D["Configure Audio Access"]
    D --> E["Start Add-on"]
    E --> F["Access Rhasspy<br>through Home Assistant"]
    
    subgraph "Integration Points"
        G["Home Assistant<br>Event System"]
        H["Home Assistant<br>Entities"]
        I["Home Assistant<br>Services"]
        J["Home Assistant<br>Automations"]
    end
    
    F -.-> G & H & I & J
```

Sources: [docs/installation.md:238-248]().

## Windows Subsystem for Linux (WSL) Installation

While not officially supported as an end-user platform, you can run Rhasspy in WSL for development purposes.

### Installation Steps

1. Set up a WSL environment (preferably Debian or Ubuntu).
2. Follow the virtual environment installation steps described above.
3. Enable audio by installing a PulseAudio server on Windows and configuring WSL to use it.

Full details for audio setup can be found in the official documentation.

Sources: [docs/installation.md:252-358]().

## Hardware Compatibility

Rhasspy supports various hardware platforms, with some components having specific compatibility requirements:

| Architecture | Description | Compatibility Notes |
|--------------|-------------|---------------------|
| amd64 (x86_64) | Desktop/laptop/server | Full support for all components |
| armhf (armv7) | Raspberry Pi 2/3/3+ | Full support except for a few components |
| arm64 (aarch64) | Raspberry Pi 3+/4 | Limited support for some components (see below) |
| armv6 | Raspberry Pi Zero/1 | Limited support for resource-intensive components |

### Component Compatibility Matrix

This table summarizes which components work on different architectures:

| Component Group | amd64 | armhf | arm64 | armv6 |
|-----------------|-------|-------|-------|-------|
| Wake Word Detection | All systems | All systems | Limited | Basic systems |
| Speech-to-Text | All systems | All systems | Limited | Basic systems |
| Intent Recognition | All systems | All systems | All systems | All systems |
| Text-to-Speech | All systems | All systems | Limited | Basic systems |

For detailed compatibility information, see [Hardware Compatibility](#3.4).

### Recommended Hardware

For Raspberry Pi installations, you'll need:
- At least a 4GB SD card
- A good power supply (2.5A+ recommended)
- For Pi 3/4, a heatsink is recommended for sustained operation

For microphones, the following have been tested extensively:
- PlayStation Eye camera
- ReSpeaker 4 Mic Array
- ReSpeaker 2 Mics pHAT
- MATRIX Voice

```mermaid
flowchart LR
    A["Hardware Requirements"]
    A --> B["CPU Architecture"]
    A --> C["RAM"]
    A --> D["Storage"]
    A --> E["Audio Devices"]
    
    B --> B1["amd64<br>(Desktop/Server)"]
    B --> B2["armhf<br>(Raspberry Pi 2/3)"]
    B --> B3["arm64<br>(Raspberry Pi 3+/4)"]
    B --> B4["armv6<br>(Raspberry Pi Zero)"]
    
    C --> C1["1GB+ for armv6"]
    C --> C2["2GB+ for other platforms"]
    
    D --> D1["4GB+ SD card<br>for Raspberry Pi"]
    D --> D2["1GB+ free space<br>for installation"]
    
    E --> E1["Microphone<br>(Input)"]
    E --> E2["Speakers<br>(Output)"]
    
    E1 --> E11["USB Microphone"]
    E1 --> E12["ReSpeaker Arrays"]
    E1 --> E13["PlayStation Eye"]
    E1 --> E14["MATRIX Voice"]
```

Sources: [docs/hardware.md:1-56](). [docs/installation.md:1-358]().

## System Architecture

To understand how the installation fits into the larger Rhasspy ecosystem, here's an overview of the core components:

```mermaid
graph TD
    subgraph "Installation Methods"
        Docker["Docker Container"]
        Debian["Debian Package"]
        VirtualEnv["Virtual Environment"]
        HomeAssistant["Home Assistant Add-on"]
    end
    
    subgraph "Core Components"
        Server["rhasspy-server-hermes<br>Web & API Service"]
        ProfileMgr["rhasspy-profile<br>Configuration Management"]
        Supervisor["rhasspy-supervisor<br>Service Management"]
        MQTT["MQTT Broker<br>(mosquitto)"]
    end
    
    subgraph "Voice Processing Pipeline"
        WakeWord["Wake Word Detection"]
        STT["Speech-to-Text"]
        NLU["Intent Recognition"]
        TTS["Text-to-Speech"]
        Audio["Audio Input/Output"]
    end
    
    Docker --> Core
    Debian --> Core
    VirtualEnv --> Core
    HomeAssistant --> Core
    
    Core --> Server
    Core --> ProfileMgr
    Core --> Supervisor
    Core --> MQTT
    
    Server --> WakeWord
    Server --> STT
    Server --> NLU
    Server --> TTS
    Server --> Audio
    
    MQTT --- WakeWord
    MQTT --- STT
    MQTT --- NLU
    MQTT --- TTS
    MQTT --- Audio
```

Sources: [README.md:127-137](). [docs/installation.md:1-358]().

## Post-Installation Steps

After installing Rhasspy, follow these steps to get started:

1. Access the web interface at http://localhost:12101
2. Download a profile for your language from the dropdown menu
3. Configure your microphone and speakers in the Settings page
4. Train Rhasspy with your custom voice commands
5. Test the voice command recognition using the web interface
6. Connect Rhasspy to your home automation system (Home Assistant, Node-RED, etc.)

For more information on configuration and usage, see [Configuration and Profiles](#5) and [Core Components](#4).

Sources: [README.md:61-72](). [docs/index.md:64-75]().

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.debian](Dockerfile.debian)
- [Dockerfile.nobuildx](Dockerfile.nobuildx)
- [Makefile.in](Makefile.in)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/installation.md](docs/installation.md)
- [docs/training.md](docs/training.md)
- [requirements.txt](requirements.txt)
- [scripts/build-debian.sh](scripts/build-debian.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)

</details>



This page provides detailed instructions for installing and running Rhasspy using Docker. Docker is the easiest and recommended way to install Rhasspy, as it packages all required dependencies (approximately 1.5-2GB) into a ready-to-use container that works across multiple hardware platforms.

For information about other installation methods, see [Debian Package Installation](3.2) or [Virtual Environment Installation](3.3).

## Architecture Overview

Rhasspy's Docker images support multiple CPU architectures, with different base images depending on the target platform:

```mermaid
graph TD
    DockerBuild["Docker Build Process"]
    DockerBuild --> ArchitectureSupport["Architecture Support"]
    
    ArchitectureSupport --> AMD64["amd64/x86_64<br>Desktop/Server"]
    ArchitectureSupport --> ARM64["arm64/aarch64<br>Raspberry Pi 3+, 4"]
    ArchitectureSupport --> ARMV7["armv7<br>Raspberry Pi 2, 3/3B+"]
    ArchitectureSupport --> ARMV6["armv6<br>Raspberry Pi Zero/1"]
    
    ARMV6 --> BalenaBase["Balena Base Image<br>for armv6"]
    AMD64 --> DebianBase["Debian Buster<br>for amd64/armv7/arm64"]
    ARMV7 --> DebianBase
    ARM64 --> DebianBase
    
    DebianBase --> BuildStage["Build Stage"]
    BalenaBase --> BuildStage
    
    BuildStage --> RunStage["Run Stage"]
    
    RunStage --> RhasspyContainer["Rhasspy Container"]
```

Sources: [Dockerfile:1-16](), [Dockerfile:18-58](), [Dockerfile:60-77](), [Dockerfile:80-181](), [Dockerfile:239-293]()

## Prerequisites

Before installing Rhasspy with Docker, ensure you have:

1. Docker installed on your system
2. Your user added to the Docker group
3. Audio devices properly configured

### Installing Docker

To install Docker on Linux-based systems:

```bash
curl -sSL https://get.docker.com | sh
```

Add your user to the Docker group (requires reboot to take effect):

```bash
sudo usermod -a -G docker $USER
```

**Important**: You must reboot your system after adding yourself to the Docker group.

Sources: [docs/installation.md:9-19]()

## Basic Installation

To install and run Rhasspy with Docker:

```bash
docker run -d -p 12101:12101 \
      --name rhasspy \
      --restart unless-stopped \
      -v "$HOME/.config/rhasspy/profiles:/profiles" \
      -v "/etc/localtime:/etc/localtime:ro" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
```

This command does the following:

| Parameter | Purpose |
|-----------|---------|
| `-d` | Runs the container in the background (detached mode) |
| `-p 12101:12101` | Maps the container's port 12101 to the host's port 12101 |
| `--name rhasspy` | Names the container "rhasspy" |
| `--restart unless-stopped` | Automatically restarts the container unless manually stopped |
| `-v "$HOME/.config/rhasspy/profiles:/profiles"` | Maps your local profiles directory to the container |
| `-v "/etc/localtime:/etc/localtime:ro"` | Synchronizes the container's time with your host system |
| `--device /dev/snd:/dev/snd` | Gives the container access to your audio devices |
| `--user-profiles /profiles` | Tells Rhasspy where to find user profiles |
| `--profile en` | Sets the default language profile to English |

Once started, you can access the Rhasspy web interface at [http://localhost:12101](http://localhost:12101).

Sources: [docs/installation.md:23-35]()

## Docker Compose Installation

If you're using Docker Compose, add the following to your `docker-compose.yml` file:

```yaml
rhasspy:
    image: "rhasspy/rhasspy"
    container_name: rhasspy
    restart: unless-stopped
    volumes:
        - "$HOME/.config/rhasspy/profiles:/profiles"
        - "/etc/localtime:/etc/localtime:ro"
    ports:
        - "12101:12101"
    devices:
        - "/dev/snd:/dev/snd"
    command: --user-profiles /profiles --profile en
```

Start Rhasspy using:

```bash
docker-compose up -d
```

Sources: [docs/installation.md:39-53]()

## Special Instructions for Raspberry Pi Zero

Docker on the Raspberry Pi Zero requires special handling due to its ARMv6 architecture:

1. Enable Docker's experimental features by editing `/etc/docker/daemon.json`:

```json
{
  "experimental": true
}
```

2. Restart the Docker daemon:

```bash
sudo systemctl restart docker
```

3. Explicitly specify the platform when pulling the image:

```bash
docker pull --platform linux/arm/v6 rhasspy/rhasspy
```

Then run Rhasspy as shown in the basic installation section.

Sources: [docs/installation.md:58-79]()

## Docker Image Structure

The Rhasspy Docker image is built using a multi-stage process to minimize the final image size while including all necessary components:

```mermaid
graph TD
    subgraph "Build Stage"
        BuildDeps["Install Build Dependencies"]
        PythonEnv["Create Python Environment"]
        CompileTools["Compile/Download Tools"]
        InstallPython["Install Python Packages"]
        BuildDeps --> PythonEnv
        PythonEnv --> CompileTools
        CompileTools --> InstallPython
    end
    
    subgraph "Run Stage"
        RuntimeDeps["Install Runtime Dependencies"]
        CopyVenv["Copy Virtual Environment"]
        CopySource["Copy Rhasspy Source"]
        EntryPoint["Execute rhasspy-voltron"]
        RuntimeDeps --> CopyVenv
        CopyVenv --> CopySource
        CopySource --> EntryPoint
    end
    
    BuildStage["Build Stage"] --> RunStage["Run Stage"]
    CompileTools --> CopyVenv
```

The Docker image includes:

1. Base dependencies:
   - Python 3.7 with required packages
   - Audio libraries (PortAudio, ALSA)
   - MQTT broker (Mosquitto)
   - Supervisor for process management
   - Text-to-speech engines (eSpeak, Flite)
   - Audio processing tools (Sox, GStreamer)

2. Rhasspy components:
   - Web server (port 12101)
   - MQTT broker (port 12183)
   - Wake word detection engines
   - Speech recognition systems
   - Intent recognition systems
   - Text-to-speech systems
   - Audio input/output handlers

Sources: [Dockerfile:18-58](), [Dockerfile:80-181](), [Dockerfile:198-293]()

## Component Integration in Docker

The Docker container integrates all Rhasspy components, which are copied during the build process:

```mermaid
graph LR
    RhasspyVolton["rhasspy-voltron<br>entrypoint"]
    
    subgraph "Core Components"
        RhasspyServer["rhasspy-server-hermes"]
        RhasspyProfile["rhasspy-profile"]
        RhasspyHermes["rhasspy-hermes"]
        RhasspySupervisor["rhasspy-supervisor"]
    end
    
    subgraph "Speech Recognition"
        RhasspyASR["rhasspy-asr"]
        RhasspyASRDeepSpeech["rhasspy-asr-deepspeech"]
        RhasspyASRPocketsphinx["rhasspy-asr-pocketsphinx"]
        RhasspyASRKaldi["rhasspy-asr-kaldi"]
        RhasspyASRVosk["rhasspy-asr-vosk-hermes"]
    end
    
    subgraph "Wake Word Detection"
        RhasspyWakeSnowboy["rhasspy-wake-snowboy-hermes"]
        RhasspyWakePorcupine["rhasspy-wake-porcupine-hermes"]
        RhasspyWakePrecise["rhasspy-wake-precise-hermes"]
        RhasspyWakeRaven["rhasspy-wake-raven"]
    end
    
    subgraph "Intent Recognition"
        RhasspyNLU["rhasspy-nlu"]
        RhasspyFuzzywuzzy["rhasspy-fuzzywuzzy"]
    end
    
    subgraph "Text-to-Speech"
        RhasspyTTS["rhasspy-tts-cli-hermes"]
        RhasspyTTSWavenet["rhasspy-tts-wavenet-hermes"]
        RhasspyTTSLarynx["rhasspy-tts-larynx-hermes"]
    end
    
    RhasspyVolton --> RhasspyServer
    RhasspyServer --> RhasspyProfile
    RhasspyServer --> RhasspyHermes
    RhasspyServer --> RhasspySupervisor
    
    RhasspySupervisor --> RhasspyASR
    RhasspySupervisor --> RhasspyWakeSnowboy
    RhasspySupervisor --> RhasspyNLU
    RhasspySupervisor --> RhasspyTTS
```

Sources: [Dockerfile:253-289]()

## MQTT Integration

Rhasspy runs an MQTT broker inside the Docker container on port 12183 by default. You can connect to this broker to interact with Rhasspy through its MQTT API.

To expose this MQTT broker to your host network, add `-p 12183:12183` to your Docker run command.

Sources: [docs/installation.md:56]()

## Updating Rhasspy

To update your Rhasspy Docker installation:

1. Pull the latest image:

```bash
docker pull rhasspy/rhasspy
```

For Raspberry Pi Zero:

```bash
docker pull --platform linux/arm/v6 rhasspy/rhasspy
```

2. Stop and remove the current container:

```bash
docker stop rhasspy
docker rm rhasspy
```

3. Create a new container with your original run command.

If you're using Docker Compose:

```bash
docker-compose pull
docker-compose up -d
```

Sources: [docs/installation.md:84-112]()

## Building Custom Docker Images

The Rhasspy repository includes build scripts for creating Docker images:

1. `scripts/build-docker.sh` - Builds multi-architecture Docker images using Docker BuildX
2. `Dockerfile` - Main Dockerfile supporting multiple architectures
3. `Dockerfile.nobuildx` - Alternative Dockerfile for systems without BuildX support

The build process uses architecture-specific base images and sets up appropriate build environments for each platform.

Sources: [scripts/build-docker.sh:1-87](), [Dockerfile:1-16]()

## Troubleshooting

### Audio Device Issues

If you encounter problems with audio input/output:

1. Verify your audio devices are properly connected:

```bash
aplay -l  # List playback devices
arecord -l  # List recording devices
```

2. Try running the container with `--privileged` flag (use with caution as it grants extensive permissions):

```bash
docker run -d -p 12101:12101 \
      --name rhasspy \
      --restart unless-stopped \
      --privileged \
      -v "$HOME/.config/rhasspy/profiles:/profiles" \
      -v "/etc/localtime:/etc/localtime:ro" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
```

### Container Logs

To view the Rhasspy container logs:

```bash
docker logs rhasspy
```

For continuous monitoring:

```bash
docker logs -f rhasspy
```

### Web Interface Access Issues

If you can't access the web interface:

1. Verify the container is running:

```bash
docker ps | grep rhasspy
```

2. Check if the port is properly exposed:

```bash
netstat -tuln | grep 12101
```

3. Try accessing via your machine's IP address instead of localhost

### Mosquitto MQTT Broker Error

If you receive an error like `can't find command 'mosquitto'`, it may be because the mosquitto binary is in `/usr/sbin` which might not be in your `$PATH`. Try running Rhasspy with:

```bash
PATH="$PATH:/usr/sbin" docker run -d -p 12101:12101 \
      --name rhasspy \
      --restart unless-stopped \
      -v "$HOME/.config/rhasspy/profiles:/profiles" \
      -v "/etc/localtime:/etc/localtime:ro" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
```

Sources: [docs/installation.md:158-172]()

---

# Page: Debian Package Installation

# Debian Package Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.sh](architecture.sh)
- [debian/rhasspy](debian/rhasspy)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/installation.md](docs/installation.md)
- [docs/training.md](docs/training.md)
- [requirements.txt](requirements.txt)
- [rhasspy.spec.in](rhasspy.spec.in)
- [rhasspy/__main__.py](rhasspy/__main__.py)

</details>



This document provides detailed instructions for installing Rhasspy using Debian packages. Debian package installation is one of the several methods available for running Rhasspy on Debian-based Linux distributions, such as Ubuntu and Raspberry Pi OS. For Docker-based installation, see [Docker Installation](#3.1). For virtual environment installation, see [Virtual Environment Installation](#3.3).

## Overview

Rhasspy provides pre-compiled Debian packages (`.deb` files) for various CPU architectures, making it easy to install on compatible systems without building from source. This installation method integrates Rhasspy with your system's package management and provides an executable that can be run from anywhere.

```mermaid
graph TD
    start["Start Installation"] --> identify["Identify CPU Architecture"]
    identify --> download["Download .deb Package"]
    download --> install["Install Package with apt"]
    install --> run["Run Rhasspy"]
    
    subgraph "Architecture Options"
        amd64["amd64: Desktop/Laptop/Server"]
        armhf["armhf: Raspberry Pi 2/3/3+"]
        arm64["arm64: Raspberry Pi 3+/4"]
        armel["armel: Raspberry Pi 0/1"]
    end
    
    identify --- amd64
    identify --- armhf
    identify --- arm64
    identify --- armel
```

Sources: [docs/installation.md:115-126](), [architecture.sh:1-34]()

## Supported Architectures

Rhasspy Debian packages are available for the following architectures:

| Architecture | Typical Hardware | Notes |
|--------------|------------------|-------|
| `amd64` | Desktops, laptops, servers | x86_64 processors |
| `armhf` | Raspberry Pi 2, 3, 3+ | ARMv7 processors |
| `arm64` | Raspberry Pi 3+, 4 | ARM 64-bit processors |
| `armel` | Raspberry Pi 0, 1 | ARMv6 processors |

Not all Rhasspy components are available on all architectures. Refer to [Hardware Compatibility](#3.4) for component-specific information.

Sources: [docs/installation.md:119-125](), [docs/hardware.md:1-8]()

## Determining Your Architecture

Before downloading a package, you need to determine your system's architecture. You can do this using the following command:

```bash
dpkg-architecture | grep DEB_BUILD_ARCH=
```

This will output something like:

```
DEB_BUILD_ARCH=amd64
```

For Raspberry Pi Zero users, note that this command might incorrectly report `armhf` when it should be `armel`.

Alternatively, you can use Rhasspy's architecture detection script, which maps CPU architecture to the appropriate Rhasspy architecture name:

```mermaid
graph LR
    cpu["CPU Architecture<br>uname -m"] --> lookup["Architecture Lookup"]
    lookup --> rhasspy["Rhasspy Architecture"]
    
    subgraph "Lookup Table"
        map1["x86_64 → amd64"]
        map2["armv7l → armv7"]
        map3["aarch64 → arm64"]
        map4["armv6l → armv6"]
    end
```

Sources: [docs/installation.md:126-138](), [architecture.sh:1-34]()

## Downloading and Installing

Once you've determined your architecture, download the appropriate Debian package from the Rhasspy GitHub releases page:

| Architecture | Download Link |
|--------------|--------------|
| amd64 | `https://github.com/rhasspy/rhasspy/releases/latest/download/rhasspy_amd64.deb` |
| armhf | `https://github.com/rhasspy/rhasspy/releases/latest/download/rhasspy_armhf.deb` |
| arm64 | `https://github.com/rhasspy/rhasspy/releases/latest/download/rhasspy_arm64.deb` |
| armel | `https://github.com/rhasspy/rhasspy/releases/latest/download/rhasspy_armel.deb` |

After downloading, install the package using:

```bash
sudo apt install /path/to/rhasspy_<VERSION>_<ARCH>.deb
```

Replace `<VERSION>` with the Rhasspy version (typically 2.5.X) and `<ARCH>` with your architecture (amd64, armhf, arm64, or armel).

Sources: [docs/installation.md:140-147]()

## Package Structure and Execution Flow

When installing the Debian package, Rhasspy is set up in your system as follows:

```mermaid
graph TD
    package["Debian Package"] --> installFiles["Install Files"]
    installFiles --> bin["/usr/bin/rhasspy"]
    installFiles --> appDir["/usr/lib/rhasspy/"]
    
    bin --> shellScript["Shell Script<br>Sets up environment"]
    shellScript --> python["Python Execution"]
    
    subgraph "Application Directory"
        appDir --> components["Rhasspy Components"]
        appDir --> webInterface["Web Interface Files"]
        appDir --> dependencies["Dependencies"]
    end
    
    python --> server["rhasspyserver_hermes"]
    python --> supervisor["rhasspysupervisor"]
    
    server --> webUI["Web Interface<br>Port 12101"]
    supervisor --> services["Rhasspy Services<br>MQTT Communication"]
```

The Debian package installs a main executable at `/usr/bin/rhasspy` which sets up the environment and launches the Rhasspy components.

Sources: [debian/rhasspy:1-175](), [rhasspy/__main__.py:1-67]()

## Running Rhasspy

After installation, you can run Rhasspy from the command line:

```bash
rhasspy --profile en
```

This will start Rhasspy with the English profile. The web interface will be accessible at http://localhost:12101.

### Command Line Options

Rhasspy accepts several command line options:

| Option | Description |
|--------|-------------|
| `--profile` or `-p` | Path to profile (required) |
| `--user-profiles` | Directory with user profile files (default: ~/.config/rhasspy/profiles) |
| `--certfile` | SSL certificate file |
| `--keyfile` | SSL private key file (optional) |
| `--http-host` | Change host for web server (default: localhost) |
| `--http-port` | Change port for web server (default: 12101) |
| `--http-root` | Change URL root for web server (default: /) |
| `--local-mqtt-port` | Change internal MQTT port (default: 12183) |
| `--no-web-server` | Don't run the Rhasspy web server |
| `--no-generate-conf` | Don't generate supervisord conf from profile |

Example with custom port:

```bash
rhasspy --profile en --http-port 8080
```

Sources: [debian/rhasspy:38-115](), [docs/installation.md:148-154]()

## Configuration and Profile Directory

Rhasspy stores user profiles in `~/.config/rhasspy/profiles/` by default. When you run Rhasspy with a specific profile, it will:

1. Generate a supervisord configuration file in your profile directory
2. Start the web server on port 12101
3. Launch all the required services using supervisord

```mermaid
graph TD
    start["Start Rhasspy"] --> generateConf["Generate supervisord.conf"]
    generateConf --> startWeb["Start Web Server"]
    startWeb --> startServices["Start Services"]
    
    subgraph "Profile Directory ~/.config/rhasspy/profiles/en"
        profileFiles["Profile Files"]
        sentences["sentences.ini"]
        customWords["custom_words.txt"]
        supervisordConf["supervisord.conf"]
    end
    
    generateConf --> supervisordConf
    profileFiles --> sentences
    profileFiles --> customWords
```

Sources: [debian/rhasspy:128-174]()

## Troubleshooting

### Mosquitto Error

If you receive an error like `can't find command 'mosquitto'`, first make sure that the MQTT broker is properly installed:

```bash
sudo apt install mosquitto
```

If mosquitto is installed but Rhasspy still can't find it, the binary may be in `/usr/sbin` which might not be in your `$PATH`. You can either:

1. Add `/usr/sbin` to your `$PATH` in `.profile`
2. Run Rhasspy with the PATH explicitly set:

```bash
PATH="$PATH:/usr/sbin" rhasspy --profile en
```

Sources: [docs/installation.md:158-172]()

## Updating Rhasspy

To upgrade your Debian package installation of Rhasspy, first remove the old package:

```bash
sudo dpkg -r rhasspy
```

Then download and install the new package following the installation steps described earlier.

Sources: [docs/installation.md:156-156]()

## Debian Package vs. Other Installation Methods

```mermaid
graph TD
    rhasspy["Rhasspy Installation Options"]
    rhasspy --> debian["Debian Package"]
    rhasspy --> docker["Docker"]
    rhasspy --> venv["Virtual Environment"]
    rhasspy --> hass["Home Assistant Add-on"]
    
    subgraph "Debian Package Advantages"
        deb1["System-wide installation"]
        deb2["Integrates with package management"]
        deb3["Simple to run from anywhere"]
    end
    
    subgraph "Debian Package Limitations"
        limit1["Fixed component selection"]
        limit2["Tied to system Python version"]
    end
    
    debian --- deb1
    debian --- deb2
    debian --- deb3
    debian --- limit1
    debian --- limit2
```

The Debian package installation is a good choice when:

1. You want a system-wide installation that integrates with your system's package management
2. You don't need to modify the Rhasspy source code
3. You're running a supported Debian-based distribution with a compatible architecture

For development work or more customization options, consider the [Virtual Environment Installation](#3.3). For containerized deployment or situations where you need to isolate Rhasspy from your system, consider [Docker Installation](#3.1).

Sources: [docs/installation.md:3-5](), [docs/about.md:158-168]()

---

# Page: Virtual Environment Installation

# Virtual Environment Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [configure](configure)
- [configure.ac](configure.ac)
- [debian/control.in](debian/control.in)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [requirements.txt](requirements.txt)
- [setup.py.in](setup.py.in)

</details>



This page provides detailed instructions for installing Rhasspy in a Python virtual environment. This method is ideal for users who want to run Rhasspy directly from source code, need fine-grained control over which components are installed, or want to contribute to Rhasspy development. For other installation methods, see [Docker Installation](#3.1) or [Debian Package Installation](#3.2).

## Overview

Installing Rhasspy in a virtual environment involves cloning the repository, configuring your installation with specific options, and building from source. This method gives you complete control over which components are included and allows for customization of the installation.

```mermaid
flowchart TD
    subgraph "Installation Process"
        A["Install Prerequisites"] --> B["Clone Repository"]
        B --> C["Run ./configure Script"]
        C --> D["Run make"]
        D --> E["Run make install"]
        E --> F["Copy rhasspy.sh to PATH"]
    end
```

Sources: [docs/installation.md:176-198](docs/installation.md:176-198)

## Prerequisites

Before installing Rhasspy in a virtual environment, you need to install several dependencies. For Debian-based systems (including Raspberry Pi OS and Ubuntu), you can install these with:

```bash
sudo apt-get update
sudo apt-get install \
      python3 python3-dev python3-setuptools python3-pip python3-venv \
      git build-essential libatlas-base-dev swig portaudio19-dev \
      supervisor mosquitto sox alsa-utils libgfortran4 libopenblas-dev \
      espeak flite \
      perl curl patchelf ca-certificates
```

Sources: [docs/installation.md:181-187](docs/installation.md:181-187)

## Installation Process

### 1. Clone the Repository

First, clone the Rhasspy repository with all its submodules:

```bash
git clone --recursive https://github.com/rhasspy/rhasspy
cd rhasspy/
```

### 2. Configure Your Installation

Run the `configure` script to prepare your installation. By default, this will create a virtual environment at `$PWD/.venv`:

```bash
./configure --enable-in-place
```

The `--enable-in-place` option uses source files directly instead of installing them with pip, which is useful for development.

### 3. Build and Install

After configuration, build and install Rhasspy:

```bash
make
make install
```

### 4. Add to PATH

Copy `rhasspy.sh` to a location in your `PATH` and rename it to `rhasspy` for easier access:

```bash
cp rhasspy.sh /usr/local/bin/rhasspy
```

Sources: [docs/installation.md:188-200](docs/installation.md:188-200)

## Installation Architecture

The following diagram illustrates how the virtual environment installation works and how the components are organized:

```mermaid
flowchart TD
    subgraph "Rhasspy Virtual Environment"
        direction TB
        VEnv[".venv Directory"]
        BIN["bin/"]
        LIB["lib/python3.7/site-packages/"]
        VEnv --> BIN
        VEnv --> LIB
    end
    
    subgraph "Rhasspy Source Tree"
        direction TB
        Repo["Repository Root"]
        Modules["Rhasspy Modules"]
        ConfigScript["configure"]
        MakeFile["Makefile"]
        SetupPy["setup.py"]
        Repo --> Modules
        Repo --> ConfigScript
        Repo --> MakeFile
        Repo --> SetupPy
    end
    
    subgraph "System"
        Python["Python 3.7+"]
        ExternalDeps["External Dependencies"]
    end
    
    ConfigScript -- "Generates" --> SetupPy
    MakeFile -- "Uses" --> SetupPy
    ConfigScript -- "Generates" --> MakeFile
    Python -- "Used by" --> VEnv
    ExternalDeps -- "Required by" --> Modules
    
    Modules -- "Installed to (normal mode)" --> LIB
    Modules -- "Referenced by (in-place mode)" --> LIB
    
    RhasspyScript["rhasspy.sh Script"] -- "Activates" --> VEnv
```

Sources: [configure:588-589](configure:588-589), [setup.py.in:119-157](setup.py.in:119-157)

## Configuration Options

When running the `configure` script, you have several options to customize your Rhasspy installation:

### Installation Location

By default, the virtual environment is created at `$PWD/.venv`. You can change this with the `--prefix` option:

```bash
./configure --prefix=/path/to/custom/location
```

### Language-Specific Optimization

If you only plan to use Rhasspy for specific languages, you can optimize your installation:

```bash
./configure RHASSPY_LANGUAGE=fr --enable-in-place
```

This will configure the installation for French, installing only the components needed for that language.

### Speech-to-Text System Selection

To focus on a specific speech recognition system:

```bash
./configure RHASSPY_SPEECH_SYSTEM=deepspeech --enable-in-place
```

Valid options include: `pocketsphinx`, `kaldi`, `deepspeech`, or `julius`.

### Wake Word System Selection

Similarly, you can specify which wake word detection system to use:

```bash
./configure RHASSPY_WAKE_SYSTEM=precise --enable-in-place
```

Valid options include: `precise`, `porcupine`, `snowboy`, or `pocketsphinx`.

### Building Dependencies from Source

By default, pre-compiled binaries are used for certain dependencies. To build everything from source:

```bash
./configure --disable-precompiled-binaries
```

Sources: [docs/installation.md:204-222](docs/installation.md:204-222), [configure.ac:247-262](configure.ac:247-262)

## Component Architecture

The following diagram shows how the major components in Rhasspy interact when installed in a virtual environment:

```mermaid
graph TD
    subgraph "Core Rhasspy Components"
        direction LR
        ASR["Speech Recognition Systems"]
        NLU["Intent Recognition"]
        TTS["Text-to-Speech"]
        WAKE["Wake Word Detection"]
        DM["Dialogue Manager"]
        
        ASR --> DM
        WAKE --> DM
        DM --> NLU
        DM --> TTS
    end
    
    subgraph "Speech Recognition Options"
        PocketSphinx["pocketsphinx_asr"]
        Kaldi["kaldi_asr"]
        DeepSpeech["deepspeech_asr"]
        Julius["julius_asr"]
        
        ASR --- PocketSphinx
        ASR --- Kaldi
        ASR --- DeepSpeech
        ASR --- Julius
    end
    
    subgraph "Wake Word Options"
        PocketSphinxWake["pocketsphinx_wake"]
        Precise["precise"]
        Porcupine["porcupine"]
        Snowboy["snowboy"]
        Raven["raven"]
        
        WAKE --- PocketSphinxWake
        WAKE --- Precise
        WAKE --- Porcupine
        WAKE --- Snowboy
        WAKE --- Raven
    end
    
    subgraph "Intent Recognition Options"
        FST["fsticuffs"]
        Fuzzy["fuzzywuzzy"]
        
        NLU --- FST
        NLU --- Fuzzy
    end
    
    subgraph "Text-to-Speech Options"
        eSpeak["espeak"]
        Flite["flite"]
        PicoTTS["picotts"]
        NanoTTS["nanotts"]
        Larynx["larynx"]
        
        TTS --- eSpeak
        TTS --- Flite
        TTS --- PicoTTS
        TTS --- NanoTTS
        TTS --- Larynx
    end
    
    User((User)) -- "Voice Command" --> WAKE
    TTS -- "Audio Response" --> User
```

Sources: [README.md:5-72](README.md:5-72), [docs/reference.md:10-36](docs/reference.md:10-36)

## Customizing Your Installation

You can customize your installation by enabling or disabling specific components. Here are some common customization options:

### Wake Word Systems

| System | Option | Supported Architectures |
|--------|--------|-------------------------|
| Raven | `--enable-raven` | all |
| Pocketsphinx | `--enable-pocketsphinx` | all |
| Mycroft Precise | `--enable-precise` | amd64, armhf, aarch64 |
| Porcupine | `--enable-porcupine` | all |
| Snowboy | `--enable-snowboy` | amd64, armhf, armv6l |

### Speech-to-Text Systems

| System | Option | Supported Architectures |
|--------|--------|-------------------------|
| Pocketsphinx | `--enable-pocketsphinx` | all |
| Kaldi | `--enable-kaldi` | amd64, armhf, aarch64 |
| DeepSpeech | `--enable-deepspeech` | amd64, armhf, aarch64 |
| Julius | `--enable-julius` | all |

### Other Components

| Component | Option |
|-----------|--------|
| FuzzyWuzzy | `--enable-fuzzywuzzy` |
| Snips NLU | `--enable-snips` |
| Google WaveNet | `--enable-wavenet` |
| Larynx TTS | `--enable-larynx` |

Sources: [configure.ac:107-108](configure.ac:107-108), [docs/hardware.md:9-33](docs/hardware.md:9-33)

## Updating Your Installation

To update your Rhasspy virtual environment, update the code and dependencies:

```bash
git submodule foreach git pull origin master
git pull origin master
./configure --enable-in-place
make
make install
```

This will pull the latest changes for both the main repository and all submodules, then rebuild and reinstall Rhasspy.

Sources: [docs/installation.md:226-234](docs/installation.md:226-234)

## File Structure

After installation, your Rhasspy directory will have the following structure:

```
rhasspy/
├── .venv/                    # Virtual environment (default location)
│   ├── bin/                  # Executables and scripts
│   └── lib/python3.7/        # Python libraries
├── rhasspy-asr/              # Speech recognition
├── rhasspy-dialogue-hermes/  # Dialogue management
├── rhasspy-hermes/           # MQTT communication
├── rhasspy-nlu/              # Intent recognition
├── rhasspy-profile/          # Profile management
├── rhasspy-server-hermes/    # Web server
├── rhasspy-silence/          # Silence detection
├── rhasspy-supervisor/       # Service management
├── rhasspy-wake-*/           # Wake word detection modules
├── etc/                      # Configuration files
├── configure                 # Configuration script
├── Makefile                  # Build instructions
├── requirements.txt          # Python dependencies
├── rhasspy.sh                # Main executable script
└── setup.py                  # Python package info
```

Sources: [README.md:152-196](README.md:152-196)

## Running Rhasspy

After installation, you can run Rhasspy from the command line:

```bash
rhasspy --profile en
```

This will start Rhasspy with the English profile. You can access the web interface at [http://localhost:12101](http://localhost:12101).

## Troubleshooting

### Mosquitto Error

If you receive an error like `can't find command 'mosquitto'`, make sure that it's properly installed:

```bash
sudo apt install mosquitto
```

If mosquitto is installed but Rhasspy can't find it, it may be in `/usr/sbin` which might not be in your `$PATH`. You can run Rhasspy like this:

```bash
PATH="$PATH:/usr/sbin" rhasspy --profile en
```

Sources: [docs/installation.md:158-172](docs/installation.md:158-172)

### Virtual Environment Issues

If you encounter problems with the virtual environment, you can try recreating it:

```bash
rm -rf .venv
./configure --enable-in-place
make
make install
```

### Dependency Issues

If you encounter missing dependency errors, ensure you've installed all the prerequisites:

```bash
sudo apt-get install \
      python3 python3-dev python3-setuptools python3-pip python3-venv \
      git build-essential libatlas-base-dev swig portaudio19-dev \
      supervisor mosquitto sox alsa-utils libgfortran4 libopenblas-dev \
      espeak flite \
      perl curl patchelf ca-certificates
```

## Next Steps

After installing Rhasspy in a virtual environment, you may want to:

1. Set up a profile for your language ([Configuration and Profiles](#5))
2. Train Rhasspy to recognize your voice commands ([Training](#5.1))
3. Connect Rhasspy to your home automation system ([Integration](#7))
4. Create a satellite setup with multiple devices ([Multiple Instances](#8.1))

For detailed information on these topics, refer to the linked wiki pages.

---

# Page: Hardware Compatibility

# Hardware Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architecture.sh](architecture.sh)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/installation.md](docs/installation.md)
- [docs/training.md](docs/training.md)
- [etc/downloads.md5](etc/downloads.md5)
- [requirements.txt](requirements.txt)

</details>



This document provides information about the hardware platforms that Rhasspy supports and the compatibility of various components across different architectures. It covers CPU architectures, recommended hardware specifications, microphone options, and architecture-specific considerations. For installation instructions, see [Installation](#3).

## Supported Hardware Architectures

Rhasspy is designed to run on a variety of hardware platforms, with primary support for the following architectures:

| Architecture | Description | Example Hardware |
|--------------|-------------|------------------|
| `amd64` | 64-bit x86 | Desktop computers, laptops, servers |
| `armv7` | 32-bit ARM | Raspberry Pi 2, Raspberry Pi 3 |
| `arm64`/`aarch64` | 64-bit ARM | Raspberry Pi 3B+, Raspberry Pi 4 |
| `armv6` | 32-bit ARM (older) | Raspberry Pi 1, Raspberry Pi Zero, Zero W |

Rhasspy automatically detects your system's architecture using the script shown below:

```mermaid
flowchart TD
    start["Architecture Detection"] --> getArch["Get CPU Architecture"]
    getArch --> knownArch{"Is in Lookup Table?"}
    knownArch -- "Yes" --> returnKnown["Return Known Architecture"]
    knownArch -- "No" --> hasDebianCmd{"Has dpkg-architecture?"}
    hasDebianCmd -- "Yes" --> checkDpkg["Get Architecture from dpkg"]
    hasDebianCmd -- "No" --> fallback["Fallback to CPU Architecture"]
    checkDpkg --> returnArch["Return Architecture"]
    fallback --> returnArch
    returnKnown --> end["End"]
    returnArch --> end
```

Sources: [architecture.sh:10-34]()

## Component Compatibility Matrix

The table below shows which Rhasspy components are compatible with each supported architecture:

| Category | Component | amd64 | armv7 | arm64 | armv6 |
|----------|-----------|-------|-------|-------|-------|
| **Wake Word** | Raven | ✓ | ✓ | ✓ | ✓ |
| | Pocketsphinx | ✓ | ✓ | ✓ | ✓ |
| | Snowboy | ✓ | ✓ |  | ✓ |
| | Mycroft Precise | ✓ | ✓ | ✓ |  |
| | Porcupine | ✓ | ✓ | ✓ | ✓ |
| **Speech to Text** | Pocketsphinx | ✓ | ✓ | ✓ | ✓ |
| | Kaldi | ✓ | ✓ | ✓ |  |
| | DeepSpeech | ✓ | ✓ | ✓ |  |
| **Intent Recognition** | Fsticuffs | ✓ | ✓ | ✓ | ✓ |
| | Fuzzywuzzy | ✓ | ✓ | ✓ | ✓ |
| | Adapt | ✓ | ✓ | ✓ | ✓ |
| | Flair | ✓ |  |  |  |
| | RasaNLU | ✓ | ✓ | ✓ |  |
| **Text to Speech** | eSpeak | ✓ | ✓ | ✓ | ✓ |
| | Flite | ✓ | ✓ | ✓ | ✓ |
| | PicoTTS | ✓ | ✓ |  |  |
| | NanoTTS | ✓ | ✓ | ✓ | ✓ |
| | MaryTTS | ✓ | ✓ | ✓ |  |
| | OpenTTS | ✓ | ✓ | ✓ |  |
| | Google Wavenet | ✓ | ✓ | ✓ | ✓ |
| | Larynx | ✓ | ✓ | ✓ |  |

Sources: [docs/hardware.md:9-33]()

## Architecture Detection and Deployment Flow

The following diagram illustrates how Rhasspy detects your system architecture and loads the appropriate components:

```mermaid
flowchart TD
    User["User Installation Request"] --> Detection["Architecture Detection Script"]
    Detection --> ArchType{"Architecture Type"}
    
    ArchType -- "amd64" --> AMD64["AMD64 Components"]
    ArchType -- "armv7" --> ARMV7["ARMV7 Components"]
    ArchType -- "arm64/aarch64" --> ARM64["ARM64 Components"]
    ArchType -- "armv6" --> ARMV6["ARMV6 Components"]
    
    AMD64 --> DockerAMD["Docker Container (amd64)"]
    ARMV7 --> DockerARMV7["Docker Container (armv7)"]
    ARM64 --> DockerARM64["Docker Container (arm64)"]
    ARMV6 --> DockerARMV6["Docker Container (armv6)"]
    
    AMD64 --> DebAMD["Debian Package (amd64)"]
    ARMV7 --> DebARMV7["Debian Package (armhf)"]
    ARM64 --> DebARM64["Debian Package (arm64)"]
    ARMV6 --> DebARMV6["Debian Package (armel)"]
    
    subgraph "Rhasspy System"
        DockerAMD & DockerARMV7 & DockerARM64 & DockerARMV6 & DebAMD & DebARMV7 & DebARM64 & DebARMV6 --> SystemComponents["System Components"]
        SystemComponents --> WakeWord["Wake Word System"]
        SystemComponents --> ASR["Speech Recognition"]
        SystemComponents --> NLU["Intent Recognition"]
        SystemComponents --> TTS["Text to Speech"]
    end
```

Sources: [architecture.sh:1-34](), [docs/installation.md:3-144]()

## Recommended Hardware

### Raspberry Pi

For running Rhasspy on a Raspberry Pi, the following specifications are recommended:

- Minimum 4 GB SD card (32 GB recommended)
- Reliable power supply (2.5A+ recommended for Pi 3/4)
- Raspberry Pi 3 or newer for best performance

Note that some components may not work on Raspberry Pi running 64-bit operating systems (`aarch64`):

- DeepSpeech (speech to text)
- Snowboy (wake word)
- PicoTTS (text to speech)

Sources: [docs/hardware.md:35-44]()

### RAM and CPU Requirements

While specific RAM and CPU requirements will vary based on which components you use, here are general guidelines:

| Component Type | Lightweight Options | Resource-Intensive Options |
|----------------|---------------------|----------------------------|
| Wake Word | Porcupine, Raven, Pocketsphinx | Mycroft Precise |
| Speech to Text | Pocketsphinx | Kaldi, DeepSpeech |
| Intent Recognition | Fuzzywuzzy, Fsticuffs | RasaNLU, Flair |
| Text to Speech | eSpeak, Flite, NanoTTS | MaryTTS, Larynx, Wavenet |

For Raspberry Pi Zero and other resource-constrained devices, stick with the lightweight options.

## Audio Input Hardware

Rhasspy can accept audio input from:

1. Local microphones connected directly to the device
2. Remote audio streams via MQTT

### Tested Microphones

The following microphones have been extensively tested with Rhasspy:

- PlayStation Eye camera
- ReSpeaker 4 Mic Array
- ReSpeaker 2 Mics pHAT
- MATRIX Voice (with MQTT audio streaming)

```mermaid
flowchart TD
    subgraph "Audio Input Options"
        direction LR
        Local["Local Audio Input"] --> LocalMic["Local Microphone"]
        LocalMic --> PyAudio["PyAudio Interface"]
        
        Remote["Remote Audio Input"] --> MQTT["MQTT Audio Streamer"]
        MQTT --> HermesAudio["Hermes Audio Protocol"]
    end
    
    PyAudio --> AudioProcessor["Audio Processor"]
    HermesAudio --> AudioProcessor
    
    AudioProcessor --> VAD["Voice Activity Detection"]
    VAD --> WakeWordSystem["Wake Word Detection"]
    WakeWordSystem --> SpeechRecognition["Speech-to-Text"]
    
    subgraph "Tested Microphone Hardware"
        direction LR
        PS["PlayStation Eye"] --> LocalMic
        RS4["ReSpeaker 4 Mic Array"] --> LocalMic
        RS2["ReSpeaker 2 Mic pHAT"] --> LocalMic
        Matrix["MATRIX Voice"] --> MQTT
    end
```

Sources: [docs/hardware.md:46-55](), [requirements.txt:18-18](), [requirements.txt:28-29]()

## Hardware-Specific Considerations

### Raspberry Pi Zero

The Raspberry Pi Zero requires special handling for Docker installations:

1. Enable "experimental" features in Docker daemon by editing `/etc/docker/daemon.json`:
   ```json
   {
     "experimental": true
   }
   ```

2. Restart Docker: `sudo systemctl restart docker`

3. Explicitly specify the platform when pulling the Docker image:
   ```bash
   docker pull --platform linux/arm/v6 rhasspy/rhasspy
   ```

Sources: [docs/installation.md:58-94]()

### Pre-compiled Binaries

Rhasspy uses pre-compiled binaries for many supporting tools, which are packaged for different architectures. The following table shows some of the key pre-compiled components:

| Component | amd64 | arm64 | armv7 | armv6 |
|-----------|-------|-------|-------|-------|
| Julius | ✓ | ✓ | ✓ | ✓ |
| Kaldi | ✓ | ✓ | ✓ | |
| KenLM | ✓ | ✓ | ✓ | ✓ |
| NanoTTS | ✓ | ✓ | ✓ | ✓ |
| DeepSpeech | ✓ | ✓ | ✓ | |
| OpenGrm | ✓ | ✓ | ✓ | ✓ |
| Phonetisaurus | ✓ | ✓ | ✓ | ✓ |
| Precise | ✓ | ✓ | ✓ | |
| Snowboy | ✓ | | | ✓ |

Sources: [etc/downloads.md5:1-32]()

## Performance Considerations

### Component Selection Based on Hardware

```mermaid
flowchart LR
    Hardware["Hardware Platform"] --> Evaluation["Performance Evaluation"]
    
    Evaluation --> ResourceLevel{"Resource Level"}
    
    ResourceLevel -- "High (Desktop/Server)" --> HighPerf["High Performance Components"]
    ResourceLevel -- "Medium (Pi 3/4)" --> MediumPerf["Medium Performance Components"]
    ResourceLevel -- "Low (Pi Zero/1)" --> LowPerf["Low Performance Components"]
    
    HighPerf --> HighWake["Wake: Any"]
    HighPerf --> HighSTT["STT: Kaldi/DeepSpeech"]
    HighPerf --> HighNLU["NLU: Any"]
    HighPerf --> HighTTS["TTS: Any"]
    
    MediumPerf --> MedWake["Wake: Any except Precise"]
    MediumPerf --> MedSTT["STT: Kaldi/Pocketsphinx"]
    MediumPerf --> MedNLU["NLU: Fsticuffs/Fuzzywuzzy"]
    MediumPerf --> MedTTS["TTS: eSpeak/Flite/NanoTTS"]
    
    LowPerf --> LowWake["Wake: Pocketsphinx/Raven"]
    LowPerf --> LowSTT["STT: Pocketsphinx"]
    LowPerf --> LowNLU["NLU: Fuzzywuzzy"]
    LowPerf --> LowTTS["TTS: eSpeak/Flite"]
```

Sources: [docs/hardware.md:9-33]()

### Memory Requirements

When selecting components for your Rhasspy installation, consider these approximate memory requirements:

| Component | Minimum RAM | Recommended RAM |
|-----------|-------------|-----------------|
| Kaldi (ASR) | 500 MB | 1 GB |
| DeepSpeech | 1 GB | 2 GB |
| Pocketsphinx | 50 MB | 100 MB |
| Larynx TTS | 500 MB | 1 GB |
| Mycroft Precise | 250 MB | 500 MB |
| Full Rhasspy (high-end) | 2 GB | 4 GB |
| Full Rhasspy (lightweight) | 250 MB | 500 MB |

## Troubleshooting Hardware Compatibility Issues

### Architecture Identification

If you're unsure about your system architecture, you can determine it using:

```bash
# Using the Rhasspy architecture script
./architecture.sh

# Or manually with these commands
uname -m                   # Shows CPU architecture
dpkg-architecture          # On Debian-based systems
```

Sources: [architecture.sh:1-34]()

### Missing Commands on Debian

If you receive an error like `can't find command 'mosquitto'` on Debian-based systems, make sure it's installed:

```bash
sudo apt install mosquitto
```

If mosquitto is installed but not found, it may be in a directory not in your PATH (like `/usr/sbin`). Run Rhasspy with:

```bash
PATH="$PATH:/usr/sbin" rhasspy --profile en
```

Sources: [docs/installation.md:157-172]()

### Audio Device Issues

If you're experiencing problems with audio input or output devices, ensure your system recognizes them:

```bash
# List audio input devices
arecord -L

# List audio output devices
aplay -L
```

For WSL (Windows Subsystem for Linux) users, special configuration is needed to enable audio. See [Installation](#3) for details.

Sources: [docs/installation.md:252-358]()

---

# Page: Core Components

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

# Page: Wake Word Detection

# Wake Word Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/audio-input.md](docs/audio-input.md)
- [docs/index.md](docs/index.md)
- [docs/intent-recognition.md](docs/intent-recognition.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/wake-word.md](docs/wake-word.md)

</details>



Wake word detection is the first component in Rhasspy's voice processing pipeline. It continuously monitors audio input for specific trigger phrases ("wake words") that signal the system to begin processing a voice command. This document covers the available wake word detection systems in Rhasspy, their configuration options, integration methods, and technical implementation details. For information about speech recognition after wake word detection, see [Speech-to-Text](#4.2).

## Wake Word Detection in the Processing Pipeline

Wake word detection serves as the entry point for voice interaction, triggering the subsequent components in the pipeline when activated.

```mermaid
flowchart LR
    Audio(("Audio Input")) --> WW["Wake Word Detection"]
    WW --> |"Wake Detected"| DM["Dialogue Manager"]
    DM --> |"Start Listening"| ASR["Speech to Text"]
    ASR --> |"Text"| NLU["Intent Recognition"]
    NLU --> |"Intent"| IH["Intent Handling"]
    
    subgraph "Wake Word Systems"
        WW --- Raven["Raven"]
        WW --- Porcupine["Porcupine"]
        WW --- Snowboy["Snowboy"]
        WW --- Precise["Mycroft Precise"]
        WW --- PocketsphinxWW["Pocketsphinx"]
    end
```

Sources: [README.md:5-33](), [docs/index.md:1-30]()

## Wake Word Systems Comparison

Rhasspy supports multiple wake word detection systems, each with different characteristics:

| System | Performance | Training to Customize | Online Sign Up Required | Implementation |
|--------|-------------|----------------------|-------------------------|----------------|
| Raven | Moderate | Yes, offline | No | rhasspy-wake-raven-hermes |
| Porcupine | Excellent | Yes, offline | No | rhasspy-wake-porcupine-hermes |
| Snowboy | Good | Yes, offline | No | rhasspy-wake-snowboy-hermes |
| Mycroft Precise | Moderate | Yes, offline | No | rhasspy-wake-precise-hermes |
| Pocketsphinx | Poor | No | No | rhasspy-wake-pocketsphinx-hermes |
| Command | Variable | N/A | N/A | rhasspy-remote-http-hermes |

Sources: [docs/wake-word.md:17-25](), [README.md:174-195]()

## MQTT/Hermes Protocol Integration

Wake word detection in Rhasspy uses the Hermes protocol over MQTT. This standardized communication format allows the wake word system to communicate with other Rhasspy components.

```mermaid
sequenceDiagram
    participant WW as "Wake Word System"
    participant DM as "Dialogue Manager"
    participant ASR as "Speech to Text"
    
    WW->>DM: hermes/hotword/<wakewordId>/detected
    Note over WW,DM: {siteId, modelId, modelVersion, currentSensitivity}
    DM->>ASR: hermes/asr/startListening
    Note over DM,ASR: {siteId, sessionId}
    DM->>WW: hermes/hotword/toggleOff
    Note over DM,WW: Disables wake word detection during command processing
```

Sources: [docs/wake-word.md:26-29](), [docs/reference.md:294-333]()

## Wake Word System Implementation Details

### Raven

Raven is Rhasspy's built-in wake word system based on the Snips Personal Wakeword Detector. It compares incoming audio with pre-recorded templates using dynamic time warping.

```mermaid
flowchart TD
    Audio("Audio Input") --> MFCC["MFCC Feature Extraction"]
    MFCC --> DTW["Dynamic Time Warping"]
    Templates["Template Recordings"] --> DTW
    DTW --> Threshold["Threshold Comparison"]
    Threshold --> Detection{"Wake Word Detected?"}
    Detection -->|"Yes"| MQTT["Publish Detection Message"]
    Detection -->|"No"| Audio
```

#### Configuration

```json
"wake": {
  "system": "raven",
  "raven": {
    "probability_threshold": 0.5,
    "minimum_matches": 1,
    "average_templates": true
  }
}
```

Key parameters:
- `probability_threshold`: Sets detection sensitivity (0-1)
- `minimum_matches`: Number of template matches required
- `average_templates`: Whether to combine templates to reduce CPU usage

#### Template Management

Raven requires at least 3 WAV templates of the wake word, stored in `raven/default/` within your profile directory. Templates must be 16-bit 16kHz mono WAV files with silence trimmed.

#### Multiple Wake Words

Raven supports multiple wake words via the `keywords` configuration:

```json
"wake": {
  "system": "raven",
  "raven": {
    "keywords": {
      "default": { "probability_threshold": 0.4 },
      "other-keyword": { 
        "average_templates": false,
        "minimum_matches": 2
      }
    }
  }
}
```

Each keyword can have its own settings and template directory (`raven/NAME/`).

Sources: [docs/wake-word.md:30-105](), [CHANGELOG:4-15]()

### Porcupine

Porcupine is a high-performance wake word system developed by Picovoice, offering excellent accuracy and low resource usage.

#### Configuration

```json
"wake": {
  "system": "porcupine",
  "porcupine": {
    "sensitivity": 0.5
  }
}
```

Key parameters:
- `sensitivity`: Detection sensitivity (0-1)
- `keyword_path`: Path to the `.ppn` keyword file (optional)

#### Custom Wake Words

To create custom wake words, you must use the Picovoice Console. The generated `.ppn` file should be placed in the `porcupine` directory in your profile. Note that custom keyword files expire after 30 days.

Sources: [docs/wake-word.md:111-133](), [README.md:192]()

### Snowboy

Snowboy is a neural network-based wake word detection system with good performance. It requires an online service to train custom models.

#### Configuration

```json
"wake": {
  "system": "snowboy",
  "hermes": {
    "wakeword_id": "default"
  },
  "snowboy": {
    "model": "snowboy/snowboy.umdl",
    "audio_gain": 1,
    "sensitivity": "0.5",
    "apply_frontend": false
  }
}
```

#### Multiple Wake Words

Snowboy supports multiple wake word models:

```json
"wake": {
  "system": "snowboy",
  "snowboy": {
    "model": "snowboy/snowboy.umdl,snowboy/jarvis.umdl",
    "model_settings": {
      "snowboy/snowboy.umdl": { "sensitivity": "0.5" },
      "snowboy/jarvis.umdl": { "sensitivity": "0.5,0.5" }
    }
  }
}
```

Sources: [docs/wake-word.md:135-195](), [README.md:193]()

### Mycroft Precise

Mycroft Precise is an open-source wake word system using recurrent neural networks. It requires training for custom wake words but can be done completely offline.

#### Configuration

```json
"wake": {
  "system": "precise",
  "precise": {
    "model": "model-name.pb",
    "sensitivity": 0.5,
    "trigger_level": 3,
    "chunk_size": 2048
  }
}
```

Key parameters:
- `model`: Path to the `.pb` model file
- `sensitivity`: Detection sensitivity (0-1)
- `trigger_level`: Number of consecutive detections needed

#### Training

Training requires following the Mycroft AI instructions. Both `.pb` and `.pb.params` files must be placed in the `precise` directory of your profile.

Sources: [docs/wake-word.md:197-222](), [README.md:193]()

### Pocketsphinx

Pocketsphinx uses the CMU Sphinx speech recognition system for keyphrase detection. It's the most flexible system but has the poorest performance.

#### Configuration

```json
"wake": {
  "system": "pocketsphinx",
  "pocketsphinx": {
    "keyphrase": "okay rhasspy",
    "threshold": 1e-30,
    "chunk_size": 960
  }
}
```

Key parameters:
- `keyphrase`: The phrase to listen for (3-4 syllables recommended)
- `threshold`: Detection threshold (1e-50 to 1e-5)

Sources: [docs/wake-word.md:224-249](), [README.md:191]()

### External Command

The external command system allows using custom programs for wake word detection.

#### Configuration

```json
"wake": {
  "system": "command",
  "command": {
    "program": "/path/to/program",
    "arguments": [],
    "sample_rate": 16000,
    "sample_width": 2,
    "channels": 1
  }
}
```

The specified program receives audio on standard input and should print a `wakewordId` to standard output when a wake word is detected.

Sources: [docs/wake-word.md:251-280](), [README.md:188-190]()

## Wake Word System Integration Architecture

The wake word detection system integrates with Rhasspy's modular architecture through standardized message passing:

```mermaid
flowchart TB
    subgraph "Audio Input Systems"
        PyAudio["PyAudio"]
        ALSA["ALSA/arecord"]
        Command["Command"]
    end

    subgraph "Wake Word Systems"
        Raven["rhasspy-wake-raven-hermes"]
        Porcupine["rhasspy-wake-porcupine-hermes"]
        Snowboy["rhasspy-wake-snowboy-hermes"]
        Precise["rhasspy-wake-precise-hermes"]
        Pocketsphinx["rhasspy-wake-pocketsphinx-hermes"]
        ExternalCmd["rhasspy-remote-http-hermes"]
    end

    subgraph "Communication"
        MQTT["MQTT Broker"]
        UDP["UDP Audio Stream"]
    end

    subgraph "Downstream Systems"
        DialogueManager["rhasspy-dialogue-hermes"]
        ASR["Speech-to-Text System"]
    end

    PyAudio -->|"WAV Chunks"| MQTT
    ALSA -->|"WAV Chunks"| MQTT
    Command -->|"WAV Chunks"| MQTT
    
    PyAudio -->|"Raw Audio"| UDP
    ALSA -->|"Raw Audio"| UDP
    
    UDP -->|"Raw Audio"| Raven
    UDP -->|"Raw Audio"| Porcupine
    UDP -->|"Raw Audio"| Snowboy
    UDP -->|"Raw Audio"| Precise
    UDP -->|"Raw Audio"| Pocketsphinx
    
    MQTT -->|"audioFrame"| Raven
    MQTT -->|"audioFrame"| Porcupine
    MQTT -->|"audioFrame"| Snowboy
    MQTT -->|"audioFrame"| Precise
    MQTT -->|"audioFrame"| Pocketsphinx
    MQTT -->|"audioFrame"| ExternalCmd
    
    Raven -->|"hotword/detected"| MQTT
    Porcupine -->|"hotword/detected"| MQTT
    Snowboy -->|"hotword/detected"| MQTT
    Precise -->|"hotword/detected"| MQTT
    Pocketsphinx -->|"hotword/detected"| MQTT
    ExternalCmd -->|"hotword/detected"| MQTT
    
    MQTT -->|"hotword/detected"| DialogueManager
    DialogueManager -->|"asr/startListening"| MQTT
    MQTT -->|"asr/startListening"| ASR
```

Sources: [docs/wake-word.md:1-15](), [README.md:129-136](), [docs/reference.md:294-333]()

## Advanced Features

### UDP Audio Streaming

By default, Rhasspy streams microphone audio over MQTT in WAV chunks. In a master/satellite setup, you can reduce network traffic by setting the same UDP port for both the microphone and wake word system:

```json
"microphone": {
  "system": "pyaudio",
  "pyaudio": {
    "udp_audio": 12345
  }
},
"wake": {
  "system": "raven",
  "raven": {
    "udp_audio": 12345
  }
}
```

This causes the microphone service to stream over UDP until an `asr/startListening` message is received, then switch to MQTT for the actual voice command.

Sources: [docs/wake-word.md:106-107](), [docs/wake-word.md:132-133](), [docs/wake-word.md:194-195](), [docs/wake-word.md:219-220](), [docs/wake-word.md:246-247]()

### Saving Positive Examples

Some systems (like Raven) can save audio clips of positive wake word detections:

```json
"wake": {
  "system": "raven",
  "raven": {
    "examples_dir": "raven"
  }
}
```

These examples can be used to train more sophisticated wake word models.

Sources: [docs/wake-word.md:87-102]()

## HTTP API Integration

In addition to wake word detection, Rhasspy can be activated through the HTTP API by issuing a POST request to `/api/listen-for-command`. This bypasses the wake word detection and immediately starts listening for a voice command.

Sources: [docs/wake-word.md:14]()

## Recent Improvements

Based on the changelog, recent improvements to wake word systems include:

- Multiple audio streams support for Precise/Porcupine/Snowboy/Pocketsphinx wake word services
- Raven speed optimizations for dynamic time warping code
- Wake word systems can receive raw UDP audio from multiple sites
- Upgrade to porcupine wake word system to version 1.9

Sources: [CHANGELOG:4-15](), [CHANGELOG:87-90]()

---

# Page: Speech-to-Text

# Speech-to-Text

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [etc/downloads.md5](etc/downloads.md5)

</details>



Speech-to-Text (STT) is a critical component in Rhasspy's voice processing pipeline, responsible for converting audio input into text that can then be processed by the intent recognition system. This page documents the various speech recognition engines available in Rhasspy, their configuration options, and how they integrate with the rest of the system. For information about training custom voice commands, see [Training](#5.1).

## Core Architecture

The Speech-to-Text system in Rhasspy bridges the gap between audio input and text processing by implementing several distinct phases:

```mermaid
graph TD
    AudioInput["Audio Input"] --> SilenceDetector["Silence Detection"]
    SilenceDetector -- "Speech Detected" --> STTEngine["STT Engine"]
    STTEngine --> Transcription["Transcription with Confidence"]
    Transcription --> IntentRecognition["Intent Recognition"]
    
    subgraph "Engine Selection Based on Profile"
        Config["profile.json"] --> SystemSelector["speech_to_text.system"]
        SystemSelector --> PS["Pocketsphinx"]
        SystemSelector --> KL["Kaldi"]
        SystemSelector --> DS["DeepSpeech"]
        SystemSelector --> RH["Remote HTTP"]
        SystemSelector --> CMD["Command"]
    end
    
    PS --> STTEngine
    KL --> STTEngine
    DS --> STTEngine
    RH --> STTEngine
    CMD --> STTEngine
```

Sources: [docs/speech-to-text.md](), [docs/reference.md]()

## Supported Systems

Rhasspy offers multiple speech recognition engines with different strengths, language support, and resource requirements:

| System | Offline | Implementation | Language Support |
|--------|---------|----------------|-----------------|
| Pocketsphinx | ✓ | `rhasspy-asr-pocketsphinx-hermes` | ca, de, el, en, es, fr, hi, it, nl, pt, ru, zh |
| Kaldi | ✓ | `rhasspy-asr-kaldi-hermes` | cs, de, en, es, fr, it, nl, pl, ru, sv, vi |
| DeepSpeech | ✓ | `rhasspy-asr-deepspeech-hermes` | de, en, es, fr, it, pl, pt |
| Remote HTTP | Depends | `rhasspy-remote-http-hermes` | Any |
| Command | Depends | `rhasspy-remote-http-hermes` | Any |

Sources: [docs/speech-to-text.md](), [docs/reference.md](), [README.md]()

### System Architecture Diagram

```mermaid
graph TD
    subgraph "rhasspy-asr"
        CoreASR["ASR Base Classes"]
    end
    
    subgraph "rhasspy-silence"
        SilenceDetector["VAD/Silence Detection"]
        EnergyDetection["Energy-based Detection"]
        WebRTCVAD["WebRTC VAD"]
    end
    
    subgraph "rhasspy-asr-pocketsphinx-hermes"
        PsHermes["PocketsphinxHermesMqtt"]
        PsDecoder["PocketsphinxDecoder"]
        PsTrainer["PocketsphinxTrainer"]
    end
    
    subgraph "rhasspy-asr-kaldi-hermes"
        KaldiHermes["KaldiHermesMqtt"]
        KaldiDecoder["KaldiDecoder"]
        KaldiTrainer["KaldiTrainer"]
    end
    
    subgraph "rhasspy-asr-deepspeech-hermes"
        DsHermes["DeepSpeechHermesMqtt"]
        DsDecoder["DeepSpeechDecoder"]
        DsTrainer["DeepSpeechTrainer"]
    end
    
    subgraph "rhasspy-remote-http-hermes"
        RemoteHermes["RemoteHermesMqtt"]
        HttpClient["HttpClient"]
        CommandRunner["CommandRunner"]
    end
    
    CoreASR --> PsDecoder
    CoreASR --> KaldiDecoder
    CoreASR --> DsDecoder
    
    SilenceDetector --> PsHermes
    SilenceDetector --> KaldiHermes
    SilenceDetector --> DsHermes
    SilenceDetector --> RemoteHermes
```

Sources: [README.md]()

## MQTT/Hermes Communication Flow

The Speech-to-Text component follows the Hermes protocol for MQTT communication:

```mermaid
sequenceDiagram
    participant Client
    participant MQTT as "MQTT Broker"
    participant ASR as "ASR Service"
    
    Client->>MQTT: hermes/asr/startListening
    Note over Client, MQTT: Contains sessionId, stopOnSilence, sendAudioCaptured
    
    loop Audio Streaming
        Client->>MQTT: hermes/audioServer/{siteId}/audioFrame
        MQTT->>ASR: Audio frame
        Note over ASR: Silence detection with rhasspy-silence
    end
    
    alt Silence Detected
        ASR->>MQTT: hermes/asr/textCaptured
        Note over ASR, MQTT: Contains text, likelihood, seconds, asrTokens
    else Manual Stop
        Client->>MQTT: hermes/asr/stopListening
        ASR->>MQTT: hermes/asr/textCaptured
    end
    
    opt If sendAudioCaptured=true
        ASR->>MQTT: rhasspy/asr/{siteId}/{sessionId}/audioCaptured
    end
```

Sources: [docs/speech-to-text.md:98-107](), [docs/reference.md:99-184]()

## Silence Detection

Rhasspy uses the `rhasspy-silence` module to detect when speech begins and ends:

```mermaid
graph LR
    Audio["Audio Stream"] --> VAD["WebRTC VAD"]
    VAD -- "Speech Detected" --> Record["Start Recording"]
    Record --> Monitor["Monitor Energy/Silence"]
    Monitor -- "Silence Detected" --> Stop["Stop Recording"]
    Stop --> Process["Process Audio"]
    
    subgraph "Configuration Parameters"
        Config["command.webrtcvad"]
        Config --> skip_sec["skip_sec: Ignore initial audio"]
        Config --> min_sec["min_sec: Minimum command duration"]
        Config --> speech_sec["speech_sec: Speech before command starts"]
        Config --> silence_sec["silence_sec: Silence to end command"]
        Config --> before_sec["before_sec: Audio to keep before command"]
        Config --> silence_method["silence_method: Detection method"]
        Config --> vad_mode["vad_mode: VAD sensitivity (1-3)"]
    end
```

Sources: [docs/speech-to-text.md:34-75]()

## System-Specific Features

### Pocketsphinx

PocketSphinx is CMU's lightweight speech recognition engine:

```mermaid
graph TD
    Audio["Audio Input"] --> PS["PocketsphinxDecoder"]
    PS --> Text["Transcribed Text"]
    
    subgraph "PocketSphinx Components"
        AM["acoustic_model directory"]
        Dict["dictionary.txt"]
        LM["language_model.txt"]
    end
    
    AM -- "hmm parameter" --> PS
    Dict -- "dict parameter" --> PS
    LM -- "lm parameter" --> PS
    
    subgraph "Configuration"
        PSConfig["speech_to_text.pocketsphinx"]
        PSConfig --> am["acoustic_model"]
        PSConfig --> dict["dictionary"]
        PSConfig --> lm["language_model"]
        PSConfig --> open["open_transcription"]
    end
```

Sources: [docs/speech-to-text.md:109-141]()

### Kaldi

Kaldi is a high-performance speech recognition toolkit:

```mermaid
graph TD
    Audio["Audio Input"] --> KL["KaldiDecoder"]
    KL --> Text["Transcribed Text"]
    
    subgraph "Kaldi Components"
        AM["model_dir"]
        HCLG["graph/HCLG.fst"]
        Dict["dictionary.txt"]
    end
    
    AM --> KL
    HCLG --> KL
    Dict --> KL
    
    subgraph "Language Model Types"
        LMType["language_model_type"]
        LMType --> ARPA["arpa: Flexible language model"]
        LMType --> TextFST["text_fst: Strict grammar"]
    end
    
    subgraph "Advanced Features"
        UW["allow_unknown_words: Enable <unk> words"]
        CW["cancel_word: Word to terminate command"]
        MinConf["min_confidence: Confidence threshold"]
    end
```

Sources: [docs/speech-to-text.md:143-238]()

### DeepSpeech

DeepSpeech uses Mozilla's neural network-based approach:

```mermaid
graph TD
    Audio["Audio Input"] --> DS["DeepSpeechDecoder"]
    DS --> Text["Transcribed Text"]
    
    subgraph "DeepSpeech Components"
        Model["acoustic_model (.pbmm)"]
        Scorer["language_model (.scorer)"]
        Alpha["alphabet.txt"]
    end
    
    Model --> DS
    Scorer --> DS
    Alpha --> DS
    
    subgraph "Configuration"
        DSConfig["speech_to_text.deepspeech"]
        DSConfig --> model["acoustic_model"]
        DSConfig --> lm["language_model"]
        DSConfig --> trie["trie"]
        DSConfig --> alphabet["alphabet"]
        DSConfig --> open["open_transcription"]
    end
```

Sources: [docs/speech-to-text.md:242-271]()

## ASR Confidence

ASR systems provide confidence scores for transcriptions:

```mermaid
graph TD
    ASRSystem["ASR System"] --> ConfidenceScore["Confidence Score"]
    ConfidenceScore --> ThresholdCheck["Min Confidence Check"]
    ThresholdCheck -- "Above Threshold" --> Accept["Accept Transcription"]
    ThresholdCheck -- "Below Threshold" --> Reject["Reject Transcription"]
    
    subgraph "System-Specific Confidence Calculation"
        PS["Pocketsphinx"] --> PS_calc["exp(hypothesis_probability)"]
        KL["Kaldi"] --> KL_calc["MinimumBayesRisk.GetBayesRisk"]
        DS["DeepSpeech"] --> DS_calc["exp(metadata_confidence)"]
    end
    
    PS_calc --> ConfidenceScore
    KL_calc --> ConfidenceScore
    DS_calc --> ConfidenceScore
```

Sources: [docs/speech-to-text.md:77-92]()

## Configuration Examples

### Basic Pocketsphinx Configuration

```json
"speech_to_text": {
  "system": "pocketsphinx",
  "pocketsphinx": {
    "acoustic_model": "acoustic_model",
    "base_dictionary": "base_dictionary.txt",
    "custom_words": "custom_words.txt",
    "dictionary": "dictionary.txt",
    "language_model": "language_model.txt"
  }
}
```

### Kaldi with Text FST Grammar

```json
"speech_to_text": {
  "system": "kaldi",
  "kaldi": {
    "base_dictionary": "base_dictionary.txt",
    "custom_words": "custom_words.txt",
    "dictionary": "dictionary.txt",
    "graph": "graph",
    "model_dir": "model",
    "language_model_type": "text_fst",
    "allow_unknown_words": true,
    "cancel_word": "cancel",
    "min_confidence": 0.5
  }
}
```

### DeepSpeech Configuration

```json
"speech_to_text": {
  "system": "deepspeech",
  "deepspeech": {
    "alphabet": "deepspeech/model/alphabet.txt",
    "acoustic_model": "deepspeech/model/output_graph.pbmm",
    "language_model": "deepspeech/lm.binary",
    "trie": "deepspeech/trie",
    "open_transcription": false
  }
}
```

Sources: [docs/speech-to-text.md:116-126](), [docs/speech-to-text.md:148-166](), [docs/speech-to-text.md:247-262]()

## Integration with Rhasspy

The Speech-to-Text component is part of Rhasspy's modular architecture:

```mermaid
graph TD
    WW["Wake Word Detection"] -- "hermes/hotword/detected" --> DM["Dialogue Manager"]
    DM -- "hermes/asr/startListening" --> ASR["Speech-to-Text"]
    ASR -- "hermes/asr/textCaptured" --> NLU["Intent Recognition"]
    NLU -- "hermes/intent/{intentName}" --> DM
    
    subgraph "Speech-to-Text Implementation"
        ASRCore["rhasspy-asr"]
        
        ASRCore --> PSImpl["rhasspy-asr-pocketsphinx-hermes"]
        ASRCore --> KLImpl["rhasspy-asr-kaldi-hermes"]
        ASRCore --> DSImpl["rhasspy-asr-deepspeech-hermes"]
        ASRCore --> RHImpl["rhasspy-remote-http-hermes"]
        
        SilenceDetector["rhasspy-silence"] --> PSImpl
        SilenceDetector --> KLImpl
        SilenceDetector --> DSImpl
        SilenceDetector --> RHImpl
    end
    
    ASR --- ASRCore
```

Sources: [docs/reference.md](), [README.md]()

## Recent Changes

As of the most recent versions, Rhasspy has added several enhancements to the Speech-to-Text systems:

- Support for Vosk ASR for multiple languages
- Option to allow "unknown" words to be recognized with Kaldi (Text FST grammar)
- Changeable "cancel" word that can be spoken at any time to trigger recognition failure
- Confidence and word timings for Kaldi ASR
- Minimum ASR confidence threshold for dialogue manager

Sources: [CHANGELOG:1-14](), [CHANGELOG:29-41]()

## Training Process

The Speech-to-Text systems are trained during the profile training process using information from your voice commands defined in `sentences.ini`. For more details on how this works, see [Training](#5.1).

---

# Page: Intent Recognition

# Intent Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/audio-output.md](docs/audio-output.md)
- [docs/index.md](docs/index.md)
- [docs/intent-handling.md](docs/intent-handling.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)

</details>



Intent Recognition is the Rhasspy subsystem that analyzes transcribed text to determine the user's intention, identifying both the request type (intent) and variable components (slots). It serves as the bridge between unstructured speech-to-text output and structured, actionable commands that can be processed by downstream systems.

For information about the speech-to-text system that provides input to the intent recognizer, see [Speech-to-Text](#4.2). For details on handling recognized intents, see [Dialogue Management](#4.6) and [Intent Handling](#7).

## System Architecture

The intent recognition system occupies a central position in Rhasspy's voice processing pipeline:

```mermaid
flowchart LR
    ASR["Speech-to-Text"] --> NLU["Intent Recognition"]
    NLU --> DM["Dialogue Manager"]
    
    subgraph "Intent Recognition Systems"
        NLU --- Fsticuffs["fsticuffs
        (Grammar-based FST)"]
        NLU --- Fuzzywuzzy["fuzzywuzzy
        (Fuzzy Matching)"]
        NLU --- SnipsNLU["SnipsNLU
        (Machine Learning)"]
    end
```

Sources: `docs/reference.md:24-26`

## Supported Intent Recognition Systems

Rhasspy offers multiple implementation options for intent recognition:

| System | Offline? | Description |
|--------|----------|-------------|
| fsticuffs | ✓ | Grammar-based recognition using finite state transducers (default) |
| fuzzywuzzy | ✓ | Fuzzy string matching for flexibility |
| adapt | ✓ | Mycroft's intent parser using keyword matching |
| flair | ✓ | NLP framework with word embeddings |
| rasaNLU | Requires extra software | Advanced NLU framework |

All languages supported by Rhasspy can use fsticuffs and fuzzywuzzy intent recognition systems, making them the most versatile options.

Sources: `docs/reference.md:24-28`

## Intent Recognition Process

The recognition process involves several steps that transform sentences defined in a template language into a structured intent:

```mermaid
flowchart TD
    SentencesFile["sentences.ini
    (Template Definitions)"] --> IntentParser["rhasspy-nlu Parser
    (IntentParser class)"]
    IntentParser --> IntentGraph["Intent Graph
    (NetworkX graph object)"]
    IntentGraph --> Serializer["Graph Serializer
    (pickle+gzip)"]
    Serializer --> TrainedModel["intent.pickle.gz
    (FST/Graph model)"]
    
    TranscribedText["Transcribed Text
    (from ASR)"] --> Preprocessor["Text Preprocessor
    (NluHermesMqtt.handle_query)"]
    Preprocessor --> Matcher["Intent Matcher
    (recognize_intent method)"]
    TrainedModel --> Matcher
    Matcher --> SlotExtractor["Slot Extractor
    (extract_slots method)"]
    SlotExtractor --> IntentJSON["Intent JSON
    (Hermes format)"]
```

Sources: `CHANGELOG:19-21`

## fsticuffs System

The default intent recognition system, fsticuffs, uses finite state transducers for efficient grammar-based matching:

```mermaid
graph TD
    Templates["sentences.ini Templates"] --> Parser["fsticuffs Parser"]
    Parser --> FST["Finite State Transducer"]
    FST --> Minimize["Minimized FST"]
    Minimize --> Serialized["Serialized Graph"]
    
    Input["Input Text"] --> TextPreprocessor["TextPreprocessor"]
    TextPreprocessor --> RecognizeIntent["recognize_intent() method"]
    Serialized --> RecognizeIntent
    RecognizeIntent --> MatchResult["Match Result"]
    MatchResult --> ExtractSlots["extract_slots() method"]
    ExtractSlots --> ConvertSlots["convert_slots() method"]
    ConvertSlots --> FinalIntent["Final Intent JSON"]
```

Fsticuffs handles pattern matching precisely, which is ideal for command-based voice assistants. Recent fixes in the system include addressing issues with multiple word alternatives and zero value handling.

Sources: `CHANGELOG:19-21`, `docs/reference.md:24`

## fuzzywuzzy System

The fuzzywuzzy system provides more flexible matching using fuzzy string comparison:

```mermaid
graph TD
    Templates["sentences.ini Templates"] --> ExampleGenerator["Examples Generator"]
    ExampleGenerator --> Examples["Intent Examples"]
    Examples --> SqliteDB["SQLite Database
    (fuzzywuzzy_examples.db)"]
    
    Input["Input Text"] --> Preprocessor["Text Preprocessor"]
    Preprocessor --> FuzzyMatcher["FuzzyIntentRecognizer"]
    SqliteDB --> FuzzyMatcher
    FuzzyMatcher --> BestMatch["Best Match Selection"]
    BestMatch --> SlotExtraction["Slot Extraction"]
    SlotExtraction --> FinalIntent["Final Intent JSON"]
```

Performance improvements in fuzzywuzzy include using an SQLite database for storing and querying examples, resulting in faster intent matching, especially for larger command sets.

Sources: `CHANGELOG:149`, `docs/reference.md:25`

## Communication Protocol

The intent recognition system communicates with other Rhasspy components via MQTT using the Hermes protocol:

| Topic | Direction | Purpose |
|-------|-----------|---------|
| `hermes/nlu/query` | Incoming | Request to recognize intent from text |
| `hermes/intent/<intentName>` | Outgoing | Response with recognized intent |
| `hermes/nlu/intentNotRecognized` | Outgoing | Response when no intent is recognized |
| `rhasspy/nlu/<siteId>/train` | Incoming | Request to train the NLU system |
| `rhasspy/nlu/<siteId>/trainSuccess` | Outgoing | Response indicating successful training |

Example query message:
```json
{
    "input": "turn on the light",
    "intentFilter": ["LightState", "GetStatus"],
    "id": "request-1",
    "siteId": "default"
}
```

Example response message:
```json
{
    "input": "turn on the light",
    "intent": {
        "intentName": "LightState",
        "confidenceScore": 1.0
    },
    "slots": [
        {
            "entity": "state",
            "slotName": "state",
            "confidence": 1.0,
            "rawValue": "on",
            "value": {"value": "on"},
            "range": {"start": 5, "end": 7}
        }
    ],
    "id": "request-1",
    "siteId": "default"
}
```

Sources: `docs/reference.md:344-411`

## Configuration

### Basic Configuration

Select an intent recognition system in your profile.json:

```json
"intent": {
  "system": "fsticuffs",
  "fsticuffs": {
    "intent_graph": "intent.pickle.gz",
    "ignore_unknown_slots": false,
    "ignore_nonexistent_slots": false,
    "replace_numbers": true
  }
}
```

### System-Specific Configuration

#### fsticuffs Options

| Option | Description | Default |
|--------|-------------|---------|
| `intent_graph` | Path to serialized intent graph | `intent.pickle.gz` |
| `ignore_unknown_slots` | Ignore slots not in the input | `false` |
| `ignore_nonexistent_slots` | Ignore slots not in the template | `false` |
| `replace_numbers` | Replace number words with digits | `true` |
| `confidence_threshold` | Minimum confidence to accept | `0.0` |

#### fuzzywuzzy Options

| Option | Description | Default |
|--------|-------------|---------|
| `examples_json` | Path to intent examples | `intent_examples.json` |
| `min_confidence` | Minimum confidence to accept | `0.0` |

Sources: `docs/reference.md:24-28`, `CHANGELOG:149-156`

## Defining Intents

Intents are defined in a template language within a `sentences.ini` file:

```ini
[IntentName]
slot_lists = (value1 | value2)
sentence pattern with (<slot_lists>){slot_name}
another [optional] pattern
```

Key elements:
- `[IntentName]` - The intent identifier
- `slot_lists = (...)` - Defines reusable lists of values
- `(<slot_list>){slot_name}` - Inserts slot values and names the slot
- `[optional]` - Marks words as optional

Example:
```ini
[LightState]
states = (on | off)
turn (<states>){state} [the] (light | lights)
```

This defines a `LightState` intent that can match phrases like "turn on the light", "turn off lights", etc.

Sources: `README.md:13-19`

## JSON Intent Structure

A recognized intent produces a structured JSON response:

```json
{
    "input": "turn on the light",
    "intent": {
        "intentName": "LightState",
        "confidenceScore": 1.0
    },
    "slots": [
        {
            "entity": "state",
            "slotName": "state",
            "confidence": 1.0,
            "rawValue": "on",
            "value": {"value": "on"},
            "range": {"start": 5, "end": 7}
        }
    ],
    "id": "request-1",
    "siteId": "default",
    "sessionId": "session-1",
    "customData": null,
    "asrTokens": [[
        {"value": "turn", "confidence": 0.9},
        {"value": "on", "confidence": 0.95},
        {"value": "the", "confidence": 0.8},
        {"value": "light", "confidence": 0.9}
    ]],
    "asrConfidence": 0.9
}
```

This structure contains:
- The original input text
- The recognized intent name and confidence score
- Detailed information about each extracted slot
- Site and session identifiers
- Speech recognition details (optional)

Sources: `docs/reference.md:358-384`

## Advanced Features

### Custom Converters

Custom converters transform slot values using specialized functions:

```ini
[SetTimer]
set a timer for (one minute | ten minutes){duration!int}
```

The `!int` converter converts "one minute" to `1` and "ten minutes" to `10`.

### Slot Programs

Dynamic slot values can be generated using external programs:

```ini
[GetWeather]
cities = $cities
get weather for (<cities>){city}
```

A script named `cities` in the profile directory would provide the list of cities.

### Intent Filtering

You can limit which intents can be recognized in a dialogue session:

```json
{
  "intentFilter": ["LightState", "GetTemperature"],
  "sendIntentNotRecognized": true
}
```

This configuration restricts recognition to only the specified intents and returns an "intent not recognized" message for non-matching inputs.

Sources: `docs/reference.md:150-154`, `README.md:33-43`

## Troubleshooting

Common issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Intent not recognized | Missing patterns in sentences.ini | Add more sentence patterns or use fuzzywuzzy |
| Wrong slots extracted | Ambiguous patterns | Refine sentence patterns to be more specific |
| Low confidence scores | Similar intents causing confusion | Add more distinguishing patterns or adjust thresholds |
| System skipping values in fsticuffs | Bug in FST processing | Update to latest version (fixed in 2.5.10) |

Sources: `CHANGELOG:19-21`, `docs/reference.md:24-28`

## Integration with Dialogue Management

The intent recognition system integrates with the dialogue manager, which controls the flow of conversation:

```mermaid
sequenceDiagram
    participant ASR as Speech-to-Text
    participant NLU as Intent Recognition
    participant DM as Dialogue Manager
    participant Handler as Intent Handler
    
    ASR->>NLU: hermes/nlu/query
    NLU->>DM: hermes/intent/IntentName
    DM->>Handler: Forward Intent
    Handler->>DM: Response
    DM->>NLU: Continue/End Session
```

The dialogue manager can filter intents and decide whether to continue a session or end it based on the recognized intent.

Sources: `docs/reference.md:185-248`

By understanding these components and their interactions, you can effectively configure and use Rhasspy's intent recognition system to create voice-controlled applications.

---

# Page: Text-to-Speech

# Text-to-Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [etc/downloads.md5](etc/downloads.md5)

</details>



This document describes the Text-to-Speech (TTS) system in Rhasspy, which converts text responses into spoken audio. It's the final component in the voice processing pipeline, transforming text from the Dialogue Manager into audio that is played back to the user through the configured audio output system.

For information about audio output options for playing the synthesized speech, see [Audio Input/Output](#4.5).

## Architecture

The TTS system in Rhasspy uses a modular design that allows you to select from multiple backend implementations based on requirements for voice quality, language support, offline capability, and resource usage.

```mermaid
graph TD
    DM["DialogueManager"] -->|"hermes/tts/say"| TTS["TTS Service"]
    TTS -->|"hermes/audioServer/{siteId}/playBytes"| AudioOut["Audio Output Service"]
    AudioOut -->|"hermes/audioServer/{siteId}/playFinished"| TTS
    TTS -->|"hermes/tts/sayFinished"| DM
    
    subgraph "TTS Implementations"
        TTS --- ESpeakTTS["espeak: ESpeakTTS"]
        TTS --- FliteTTS["flite: FliteTTS"]
        TTS --- PicoTTS["picotts: PicoTTS"]
        TTS --- NanoTTS["nanotts: NanoTTS"]
        TTS --- MaryTTS["marytts: MaryTTS"]
        TTS --- OpenTTS["opentts: OpenTTS"]
        TTS --- WaveNetTTS["wavenet: WaveNetTTS"]
        TTS --- LarynxTTS["larynx: LarynxTTS"]
        TTS --- RemoteTTS["remote: RemoteTTS"]
        TTS --- CommandTTS["command: CommandTTS"]
    end
```

Sources: [docs/text-to-speech.md:1-27]()

## Data Flow

When the Dialogue Manager needs to speak a response, it triggers the TTS system via the Hermes protocol:

```mermaid
sequenceDiagram
    participant DM as "DialogueManager"
    participant TTS as "TTSService"
    participant AO as "AudioOutput"
    
    DM->>TTS: hermes/tts/say
    Note over TTS: Generate speech from text
    TTS->>AO: hermes/audioServer/{siteId}/playBytes
    Note over AO: Play audio to user
    AO->>TTS: hermes/audioServer/{siteId}/playFinished
    TTS->>DM: hermes/tts/sayFinished
```

Sources: [docs/reference.md:413-437]()

## Supported TTS Systems

Rhasspy supports multiple TTS systems, each with different characteristics:

| System | Offline? | Voice Quality | Resource Usage | Config Key |
|--------|----------|---------------|----------------|------------|
| eSpeak | Yes | Basic | Very Low | "espeak" |
| Flite | Yes | Good | Low | "flite" |
| PicoTTS | Yes | Good | Low | "picotts" |
| NanoTTS | Yes | Good | Low | "nanotts" |
| MaryTTS | Server-based | Very Good | Medium | "marytts" |
| OpenTTS | Server-based | Excellent | Varies | "opentts" |
| Google WaveNet | Online | Excellent | Low (cloud-based) | "wavenet" |
| Larynx | Yes | Excellent | High | "larynx" |
| Remote | Depends | Depends | Depends | "remote" |
| Command | Depends | Depends | Depends | "command" |

Sources: [docs/text-to-speech.md:6-27]()

### Language Support

This table shows language support across TTS systems:

| Language | eSpeak | Flite | PicoTTS | NanoTTS | MaryTTS | OpenTTS | WaveNet | Larynx |
|----------|--------|-------|---------|---------|---------|---------|---------|--------|
| English (en) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| German (de) | ✓ |  | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| French (fr) | ✓ |  | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Spanish (es) | ✓ |  | ✓ | ✓ |  | ✓ | ✓ | ✓ |
| Italian (it) | ✓ |  | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Dutch (nl) | ✓ |  |  |  |  | ✓ | ✓ | ✓ |
| Russian (ru) | ✓ |  |  |  | ✓ | ✓ | ✓ | ✓ |
| Swedish (sv) | ✓ |  |  |  |  | ✓ | ✓ | ✓ |
| Czech (cs) | ✓ |  |  |  |  | ✓ | ✓ |  |
| Polish (pl) | ✓ |  |  |  |  | ✓ | ✓ |  |
| Portuguese (pt) | ✓ |  |  |  |  | ✓ | ✓ |  |
| Chinese (zh) | ✓ |  |  |  |  | ✓ | ✓ |  |

Sources: [docs/text-to-speech.md:6-27]()

## TTS System Details

### eSpeak

eSpeak is the default TTS system due to its extensive language support and minimal resource requirements, though its voice quality is robotic.

Configuration example:
```json
"text_to_speech": {
  "system": "espeak",
  "espeak": {
    "voice": "en",
    "arguments": ["-s", "80"]
  }
}
```

The `voice` parameter specifies the language/voice, while `arguments` allows passing additional command-line options to eSpeak.

Sources: [docs/text-to-speech.md:30-60]()

### Flite

Flite provides better voice quality than eSpeak but with limited language support.

Configuration example:
```json
"text_to_speech": {
  "system": "flite",
  "flite": {
    "voice": "kal16"
  }
}
```

Available voices include `kal16` (male), `rms` (male), `slt` (female), and `awb` (male).

Sources: [docs/text-to-speech.md:62-79]()

### PicoTTS

PicoTTS offers good quality for supported languages with low resource usage.

Configuration example:
```json
"text_to_speech": {
  "system": "picotts",
  "picotts": {
    "language": "en-US"
  }
}
```

Supported languages: `en-US`, `en-GB`, `de-DE`, `es-ES`, `fr-FR`, `it-IT`.

Sources: [docs/text-to-speech.md:81-98]()

### NanoTTS

NanoTTS is an improved fork of PicoTTS with similar language support.

Configuration example:
```json
"text_to_speech": {
  "system": "nanotts",
  "nanotts": {
    "language": "en-GB"
  }
}
```

Sources: [docs/text-to-speech.md:100-116]()

### MaryTTS

MaryTTS is a server-based TTS system that offers higher quality voices.

Configuration example:
```json
"text_to_speech": {
  "system": "marytts",
  "marytts": {
    "url": "http://localhost:59125/process",
    "voice": "cmu-slt",
    "locale": "en-US",
    "effects": {
      "effect_Volume_selected": "on",
      "effect_Volume_parameters": "amount=0.9;"
    }
  }
}
```

MaryTTS supports audio effects for voice modification, which can be configured in the `effects` object.

Sources: [docs/text-to-speech.md:118-187]()

### OpenTTS

OpenTTS is a server-based system that can utilize multiple TTS backends.

Configuration example:
```json
"text_to_speech": {
  "system": "opentts",
  "opentts": {
    "url": "http://localhost:5500",
    "voice": "nanotts:en-GB"
  }
}
```

Voices in OpenTTS have the format `<system>:<voice>` where `<system>` is the TTS system and `<voice>` is the specific voice ID.

Sources: [docs/text-to-speech.md:189-246]()

### Google WaveNet

Google's WaveNet provides high-quality voices but requires internet connectivity and Google credentials.

Configuration example:
```json
"text_to_speech": {
  "system": "wavenet",
  "wavenet": {
    "cache_dir": "tts/googlewavenet/cache",
    "credentials_json": "tts/googlewavenet/credentials.json",
    "gender": "FEMALE",
    "language_code": "en-US",
    "voice": "Wavenet-C"
  }
}
```

WaveNet caches generated speech in `cache_dir` to reduce API calls and costs.

Sources: [docs/text-to-speech.md:248-276]()

### Larynx

Larynx is Rhasspy's neural network-based TTS system, offering high-quality voices that run completely offline.

Configuration example:
```json
"text_to_speech": {
  "system": "larynx",
  "larynx": {
    "cache_dir": "tts/larynx/cache",
    "default_voice": "ljspeech",
    "vocoder": "universal_large"
  }
}
```

Larynx uses two components:
1. Voice model (e.g., "ljspeech") - Converts text to mel spectrograms
2. Vocoder (e.g., "universal_large") - Converts mel spectrograms to audio

Sources: [docs/text-to-speech.md:278-363](), [CHANGELOG:31-32]()

#### Larynx Voices

Larynx offers multiple voices across languages:
- English: 20 voices including male/female with various accents
- German: thorsten (male)
- French: 3 voices
- Spanish: 2 voices
- Dutch: 3 voices
- Italian: 2 voices
- Swedish: 1 voice
- Russian: 3 voices

Sources: [docs/text-to-speech.md:302-349](), [CHANGELOG:31-32]()

#### Larynx Vocoders

Three vocoder options balance quality vs. performance:
- universal_large: Highest quality, slowest
- vctk_medium: Medium quality/performance
- vctk_small: Lower quality, fastest (best for Raspberry Pi)

Sources: [docs/text-to-speech.md:350-360]()

### Remote HTTP

The Remote TTS system sends requests to an external HTTP server for speech synthesis.

Configuration example:
```json
"text_to_speech": {
  "system": "remote",
  "remote": {
    "url": "http://tts-server/endpoint"
  }
}
```

Sources: [docs/text-to-speech.md:384-400]()

### Command

The Command TTS system allows users to implement custom TTS by calling an external program.

Configuration example:
```json
"text_to_speech": {
  "system": "command",
  "command": {
    "say_program": "/path/to/say/program",
    "say_arguments": [],
    "voices_program": "/path/to/voices/program",
    "voices_arguments": [],
    "language": ""
  }
}
```

When a TTS request is received, Rhasspy executes `say_program` with the text to speak as the first argument. The program should return WAV audio on standard output.

Sources: [docs/text-to-speech.md:402-427]()

## Implementation and Code Organization

```mermaid
graph LR
    MQTT["MQTT Broker"] --- TTS_Hermes["TTS Hermes Services"]
    
    subgraph "TTS Implementations"
        TTS_Hermes --- CLI_Hermes["rhasspy-tts-cli-hermes"]
        TTS_Hermes --- Wavenet_Hermes["rhasspy-tts-wavenet-hermes"]
        TTS_Hermes --- Larynx_Hermes["rhasspy-tts-larynx-hermes"]
        TTS_Hermes --- Remote_Hermes["rhasspy-remote-http-hermes"]
    end
    
    CLI_Hermes --- ESpeakTTS["ESpeakTTS"]
    CLI_Hermes --- FliteTTS["FliteTTS"]
    CLI_Hermes --- PicoTTS["PicoTTS"]
    CLI_Hermes --- NanoTTS["NanoTTS"]
    CLI_Hermes --- MaryTTS["MaryTTS"]
    CLI_Hermes --- OpenTTS["OpenTTS"]
    CLI_Hermes --- CommandTTS["CommandTTS"]
    
    Wavenet_Hermes --- WaveNetTTS["WaveNetTTS"]
    Larynx_Hermes --- LarynxTTS["LarynxTTS"]
    Remote_Hermes --- RemoteTTS["RemoteTTS"]
```

Each TTS implementation is housed in its own repository:

1. `rhasspy-tts-cli-hermes`: Implements command-line based TTS systems
   - eSpeak, Flite, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Command

2. `rhasspy-tts-wavenet-hermes`: Implements Google WaveNet TTS

3. `rhasspy-tts-larynx-hermes`: Implements Larynx neural TTS

4. `rhasspy-remote-http-hermes`: Implements remote HTTP-based TTS

Sources: [docs/text-to-speech.md:60-61](), [docs/text-to-speech.md:79](), [docs/text-to-speech.md:98](), [docs/text-to-speech.md:116](), [docs/text-to-speech.md:187](), [docs/text-to-speech.md:246](), [docs/text-to-speech.md:276](), [docs/text-to-speech.md:363](), [docs/text-to-speech.md:400](), [docs/text-to-speech.md:427]()

## MQTT/Hermes Protocol

Rhasspy's TTS system communicates using a superset of the Hermes protocol over MQTT. Key topics include:

### TTS Request

Topic: `hermes/tts/say`
Format: JSON
Parameters:
- `text`: (string, required) Text to synthesize
- `lang`: (string, optional) Override language for TTS
- `id`: (string, optional) Unique request ID
- `volume`: (float, optional) Volume level (0-1)
- `siteId`: (string, default: "default") Site ID
- `sessionId`: (string, optional) Session ID

### TTS Complete

Topic: `hermes/tts/sayFinished`
Format: JSON
Parameters:
- `id`: (string) Request ID from say message
- `siteId`: (string) Site ID

### TTS Error

Topic: `hermes/error/tts`
Format: JSON
Parameters:
- `error`: (string) Error description
- `context`: (string, optional) Error context
- `siteId`: (string) Site ID
- `sessionId`: (string, optional) Session ID

### Get Available Voices

Topic: `rhasspy/tts/getVoices`
Format: JSON
Parameters:
- `id`: (string, optional) Request ID
- `siteId`: (string) Site ID

### Available Voices Response

Topic: `rhasspy/tts/voices`
Format: JSON
Parameters:
- `voices`: (array) List of available voices
- `id`: (string) Original request ID
- `siteId`: (string) Site ID

Sources: [docs/reference.md:413-443]()

## Recent Improvements

Recent updates to the TTS systems in Rhasspy include:

- New Larynx voices for German, Dutch, and English (v2.5.11)
- Volume scale (0-1) for TTS (v2.5.8)
- Support for Google WaveNet TTS (v2.5.5)
- Support for OpenTTS/MozillaTTS (v2.5.5)
- Support for nanoTTS (v2.5.5)
- SSML support in Google Wavenet TTS (v2.5.6)
- Audio effects in MaryTTS (v2.5.10)

Sources: [CHANGELOG:11-13](), [CHANGELOG:31-35](), [CHANGELOG:102-103](), [CHANGELOG:161-166](), [CHANGELOG:175-176]()

## Conclusion

Rhasspy's Text-to-Speech system provides multiple options for converting text to speech, catering to different requirements in terms of voice quality, language support, offline capability, and resource usage. The modular design makes it easy to switch between TTS systems or integrate new ones.

For optimal quality with offline capability, Larynx is recommended for supported languages. For maximum language support with minimal resources, eSpeak is the default option, while server-based solutions like MaryTTS and OpenTTS offer good quality with medium resource requirements.

---

# Page: Audio Input/Output

# Audio Input/Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/audio-input.md](docs/audio-input.md)
- [docs/audio-output.md](docs/audio-output.md)
- [docs/intent-handling.md](docs/intent-handling.md)
- [docs/intent-recognition.md](docs/intent-recognition.md)
- [docs/wake-word.md](docs/wake-word.md)
- [etc/downloads.md5](etc/downloads.md5)

</details>



This document covers the audio input and output systems in Rhasspy, which handle capturing voice commands from users and playing back responses. These components form a critical part of the voice assistant pipeline, bridging the gap between users and the speech processing components. For information about wake word detection specifically, see [Wake Word Detection](#4.1), and for text-to-speech functionality, see [Text-to-Speech](#4.4).

## Audio System Architecture

The audio input/output components in Rhasspy are responsible for interfacing with audio hardware and delivering audio streams to and from other components via the MQTT message broker.

```mermaid
graph TD
    User(("User")) <--> AudioIO["Audio Input/Output"]
    AudioIO <--> MQTT["MQTT Broker"]
    MQTT <--> WW["Wake Word Detection"]
    MQTT <--> ASR["Speech to Text"]
    MQTT <--> TTS["Text to Speech"]
    
    subgraph "Audio Input Systems"
        PyAudio["PyAudio (default)"]
        ALSA_in["ALSA (arecord)"]
        Command_in["Command"]
        GStreamer["GStreamer"]
        Dummy_in["Dummy"]
    end
    
    subgraph "Audio Output Systems"
        ALSA_out["ALSA (aplay)"]
        Remote["Remote HTTP"]
        Command_out["Command"]
        Dummy_out["Dummy"]
    end
    
    AudioIO --- PyAudio
    AudioIO --- ALSA_in
    AudioIO --- Command_in
    AudioIO --- GStreamer
    AudioIO --- Dummy_in
    
    AudioIO --- ALSA_out
    AudioIO --- Remote
    AudioIO --- Command_out
    AudioIO --- Dummy_out
```

Sources:
- [docs/audio-input.md:1-22]()
- [docs/audio-output.md:1-9]()

## Audio Data Flow

The following diagram illustrates how audio data flows through Rhasspy during a typical voice interaction:

```mermaid
sequenceDiagram
    participant User
    participant Microphone as "Audio Input"
    participant WakeWord as "Wake Word Detection"
    participant MQTT as "MQTT Broker"
    participant ASR as "Speech Recognition"
    participant TTS as "Text to Speech"
    participant Speaker as "Audio Output"
    
    User->>Microphone: Speaks "Wake Word"
    Microphone->>WakeWord: Audio Stream
    WakeWord->>MQTT: hermes/hotword/detected
    MQTT->>Microphone: hermes/asr/startListening
    
    User->>Microphone: Speaks Command
    Microphone->>MQTT: hermes/audioServer/audioFrame
    MQTT->>ASR: Audio Frames
    ASR->>MQTT: hermes/asr/textCaptured
    
    Note over MQTT: Intent processing happens here
    
    MQTT->>TTS: hermes/tts/say
    TTS->>MQTT: hermes/audioServer/playBytes
    MQTT->>Speaker: Audio Data
    Speaker->>User: Plays Audio Response
    MQTT->>MQTT: hermes/audioServer/playFinished
```

Sources:
- [docs/audio-input.md:8-12]()
- [docs/audio-output.md:5-8]()
- [docs/wake-word.md:26-28]()

## Communication Protocol (MQTT/Hermes)

Rhasspy's audio components communicate using the Hermes protocol over MQTT:

| Message Topic | Direction | Purpose |
|---------------|-----------|---------|
| `hermes/audioServer/<siteId>/audioFrame` | Input→MQTT | Streams microphone audio as WAV chunks |
| `hermes/hotword/<wakewordId>/detected` | MQTT→Components | Signals wake word detection |
| `hermes/asr/startListening` | MQTT→Input | Commands microphone to start sending audio |
| `hermes/asr/stopListening` | MQTT→Input | Commands microphone to stop sending audio |
| `hermes/audioServer/<siteId>/playBytes/<requestId>` | MQTT→Output | Sends WAV audio data for playback |
| `hermes/audioServer/playFinished` | Output→MQTT | Signals completion of audio playback |
| `rhasspy/audioServer/setVolume` | MQTT→Output | Adjusts output volume |

The recommended audio format for all systems is 16-bit, 16kHz mono WAV to minimize conversion overhead.

Sources:
- [docs/audio-input.md:8-12]()
- [docs/audio-output.md:5-8]()
- [docs/wake-word.md:26-28]()

## Audio Input Systems

Rhasspy supports multiple audio input systems to accommodate different hardware setups and requirements.

### PyAudio

PyAudio is the default audio input system that works with both ALSA and PulseAudio backends.

```json
"microphone": {
  "system": "pyaudio",
  "pyaudio": {
    "device": ""
  }
}
```

- Set `device` to a PyAudio device number or leave blank for the default device
- Streams 2048 byte chunks of 16-bit, 16 kHz mono audio by default
- Supports UDP audio streaming for satellite setups

Implemented by `rhasspy-microphone-pyaudio-hermes`.

Sources:
- [docs/audio-input.md:20-43]()

### ALSA

The ALSA system invokes the `arecord` command-line tool for audio recording.

```json
"microphone": {
  "system": "arecord",
  "arecord": {
    "device": ""
  }
}
```

- Set `device` to the ALSA device name or leave blank for the default
- By default, runs `arecord -t raw -r 16000 -f S16_LE -c 1` and reads 2048-byte chunks
- Supports UDP audio streaming for satellite setups

Implemented by `rhasspy-microphone-cli-hermes`.

Sources:
- [docs/audio-input.md:45-69]()

### Command

The Command system delegates audio recording to an external program.

```json
"microphone": {
  "system": "command",
  "command": {
    "record_program": "/path/to/record/program",
    "record_arguments": [],
    "sample_rate": 16000,
    "sample_width": 2,
    "channels": 1,
    "list_program": "/path/to/list/program",
    "list_arguments": [],
    "test_program": "/path/to/test/program",
    "test_arguments": []
  }
}
```

- `record_program` is executed when Rhasspy starts, outputting raw PCM audio
- `sample_rate`, `sample_width`, and `channels` specify the audio format
- Optional `list_program` and `test_program` help with device discovery

Implemented by `rhasspy-microphone-cli-hermes`.

Sources:
- [docs/audio-input.md:71-102]()

### GStreamer

Rhasspy 2.5 supports GStreamer through the Command system, enabling sophisticated audio processing pipelines.

```json
"microphone": {
  "system": "command",
  "command": {
    "record_program": "gst-launch-1.0",
    "record_arguments": "udpsrc port=12333 ! rawaudioparse use-sink-caps=false format=pcm pcm-format=s16le sample-rate=16000 num-channels=1 ! queue ! audioconvert ! audioresample ! filesink location=/dev/stdout",
    "sample_rate": 16000,
    "sample_width": 2,
    "channels": 1
  }
}
```

This example receives raw audio via UDP port 12333, allowing audio to be streamed from another device.

Sources:
- [docs/audio-input.md:104-139]()

### Dummy

The Dummy system disables microphone recording entirely.

```json
"microphone": {
  "system": "dummy"
}
```

Sources:
- [docs/audio-input.md:141-152]()

## Audio Output Systems

Rhasspy provides multiple systems for audio output to accommodate different playback requirements.

### ALSA

The ALSA output system uses the `aplay` command to play WAV files.

```json
"sounds": {
  "system": "aplay",
  "aplay": {
    "device": "",
    "volume": 1.0
  }
}
```

- Set `device` to the ALSA device name or leave blank for the default
- `volume` can be set between 0 (off) and 1 (full volume)
- Volume can be adjusted at runtime through MQTT or HTTP API
- Supports reading volume from WAV INFO chunks

Implemented by `rhasspy-speakers-cli-hermes`.

Sources:
- [docs/audio-output.md:9-31]()

### Remote

The Remote system sends audio data to an HTTP endpoint.

```json
"sounds": {
  "system": "remote",
  "remote": {
    "url": "http://<address>:<port>/path/to/endpoint"
  }
}
```

- Audio data is sent as WAV with `Content-Type: audio/wav`
- Can be used with another Rhasspy instance's `/api/play-wav` endpoint

Implemented by `rhasspy-speakers-cli-hermes`.

Sources:
- [docs/audio-output.md:33-50]()

### Command

The Command output system delegates audio playback to an external program.

```json
"sounds": {
  "system": "command",
  "command": {
    "play_program": "/path/to/play/program",
    "play_arguments": [],
    "list_program": "/path/to/list/program",
    "list_arguments": []
  }
}
```

- `play_program` is executed with WAV audio sent to its standard input
- Optional `list_program` helps with device discovery

Implemented by `rhasspy-speakers-cli-hermes`.

Sources:
- [docs/audio-output.md:52-75]()

### Dummy

The Dummy system disables audio output entirely.

```json
"sounds": {
  "system": "dummy"
}
```

Sources:
- [docs/audio-output.md:77-87]()

## PulseAudio Integration

Rhasspy can work with PulseAudio through the ALSA interface. This is particularly useful in Docker environments where audio access requires special configuration.

For Docker installations, an example configuration is available in the repository at `/examples/docker-compose-pulseaudio`.

To use PulseAudio, set your audio input system to ALSA which will pass through to PulseAudio.

Sources:
- [docs/audio-input.md:14-18]()

## UDP Audio Streaming for Satellites

In a master/satellite setup, UDP audio streaming reduces network traffic by keeping audio on the satellite until wake word detection. This feature is supported by several audio input and wake word systems.

```mermaid
graph TD
    subgraph "Satellite Device"
        Mic["microphone.pyaudio.udp_audio: 12333"]
        Wake["wake.raven.udp_audio: 12333"]
        
        Mic -- "UDP Stream" --> Wake
        Wake -- "Wake Detected" --> MQTT["Switch to MQTT"]
    end
    
    subgraph "Central Server"
        MQTT -- "Audio Frames" --> ASR["Speech Recognition"]
        ASR --> Intent["Intent Recognition"]
        Intent --> TTS["Text to Speech"]
        TTS --> MQTT
    end
    
    MQTT -- "Audio Response" --> Satellite["Satellite Speaker"]
```

To enable UDP streaming:
1. Set the same UDP port in both the microphone and wake word configurations
2. The microphone streams over UDP until a wake word is detected
3. After detection, audio switches to MQTT for processing
4. When processing completes, it returns to UDP streaming

Example configuration:
```json
"microphone": {
  "system": "pyaudio",
  "pyaudio": {
    "udp_audio": 12333
  }
},
"wake": {
  "system": "raven",
  "raven": {
    "udp_audio": 12333
  }
}
```

Sources:
- [docs/audio-input.md:39-42]()
- [docs/audio-input.md:65-68]()
- [docs/wake-word.md:105-108]()
- [docs/wake-word.md:130-134]()
- [docs/wake-word.md:158-162]()
- [docs/wake-word.md:195-198]()
- [docs/wake-word.md:219-222]()
- [docs/wake-word.md:245-248]()

## Implementation Details

The audio systems in Rhasspy are implemented by several microservices:

| System | Implementation |
|--------|---------------|
| Audio Input (PyAudio) | `rhasspy-microphone-pyaudio-hermes` |
| Audio Input (ALSA/Command) | `rhasspy-microphone-cli-hermes` |
| Audio Output | `rhasspy-speakers-cli-hermes` |

These microservices implement the Hermes protocol for communicating with other parts of Rhasspy, enabling a modular architecture where components can be swapped or distributed across devices.

Sources:
- [docs/audio-input.md:43]()
- [docs/audio-input.md:69]()
- [docs/audio-input.md:102]()
- [docs/audio-output.md:31]()
- [docs/audio-output.md:50]()
- [docs/audio-output.md:75]()

---

# Page: Dialogue Management

# Dialogue Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)

</details>



The Dialogue Manager is a core component of Rhasspy that orchestrates the interactions between users and the voice assistant. It manages complete dialogue sessions from wake word detection through to response generation, coordinating the flow of data between various components like speech recognition, intent understanding, and text-to-speech. This page documents the dialogue management system's functionality, configuration options, and communication protocols.

For information about how audio input and wake word detection trigger the dialogue process, see [Wake Word Detection](4.1) and [Audio Input](4.5).

## Core Concepts

The Dialogue Manager serves as the central coordinator for voice interactions, handling:

1. Session lifecycle (start, continue, end)
2. Audio recording coordination
3. Intent processing
4. Response generation
5. Multi-site support
6. Feedback sounds

```mermaid
flowchart TD
    A["Wake Word Detection"] -->|"detects wake word"| B
    B["Dialogue Manager"] -->|"starts listening"| C
    C["Speech to Text"] -->|"transcribes speech"| B
    B -->|"requests intent recognition"| D
    D["Intent Recognition"] -->|"returns intent"| B
    B -->|"requests text-to-speech"| E
    E["Text to Speech"] -->|"generates audio"| F
    F["Audio Output"] -->|"plays response"| G["User"]
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: `docs/services.md`, `docs/reference.md`

## Session Management

A dialogue session represents a complete interaction cycle with the user. The Dialogue Manager maintains session state including:

- **Session ID**: Unique identifier for the interaction
- **Site ID**: Location identifier for multi-site setups
- **Custom data**: User-defined data that persists throughout the session
- **Session state**: Current state in the lifecycle

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Starting: "Wake word detected or\nstartSession message"
    Starting --> Started: "sessionStarted"
    Starting --> Queued: "sessionQueued\n(if another session active)"
    Queued --> Started: "Previous session ends"
    Started --> Listening: "asr/startListening"
    Listening --> Processing: "asr/textCaptured"
    Processing --> Responding: "intent recognized"
    Processing --> NotRecognized: "intent not recognized"
    NotRecognized --> Ending: "No retry"
    NotRecognized --> Listening: "Retry"
    Responding --> Continuing: "continueSession"
    Responding --> Ending: "endSession"
    Continuing --> Listening: "Continue dialogue"
    Ending --> Ended: "sessionEnded"
    Ended --> Idle
```

Sources: `docs/reference.md`

## MQTT Communication Protocol

The Dialogue Manager communicates with other components using MQTT messages following the Hermes protocol.

### Input Messages

| Message | Description |
|---------|-------------|
| `hermes/dialogueManager/startSession` | Begins a new dialogue session |
| `hermes/dialogueManager/continueSession` | Continues an existing session after intent handling |
| `hermes/dialogueManager/endSession` | Terminates a session |
| `hermes/dialogueManager/configure` | Sets default intent filters |
| `hermes/hotword/detected` | Wake word detected (triggers session start) |
| `hermes/intent/<intentName>` | Intent recognized from NLU |
| `hermes/asr/textCaptured` | Transcription from speech recognition |
| `hermes/audioServer/playFinished` | Audio response finished playing |

### Output Messages

| Message | Description |
|---------|-------------|
| `hermes/dialogueManager/sessionStarted` | Session has been started |
| `hermes/dialogueManager/sessionQueued` | Session has been queued |
| `hermes/dialogueManager/sessionEnded` | Session has terminated |
| `hermes/dialogueManager/intentNotRecognized` | Failed to recognize intent |
| `hermes/asr/startListening` | Command to begin listening for speech |
| `hermes/asr/stopListening` | Command to stop listening |
| `hermes/nlu/query` | Request to recognize intent from text |
| `hermes/tts/say` | Request to speak text |

Sources: `docs/reference.md`

## Dialogue Session Workflow

This diagram illustrates the typical flow of a complete dialogue session:

```mermaid
sequenceDiagram
    participant User
    participant Wake as "Wake Word Detection"
    participant DM as "DialogueManager"
    participant ASR as "Speech-to-Text"
    participant NLU as "Intent Recognition"
    participant TTS as "Text-to-Speech"
    participant Speaker as "Audio Output"

    User->>Wake: Says wake word
    Wake->>DM: hermes/hotword/<wakewordId>/detected
    Note over DM: Session starts
    DM->>ASR: hermes/asr/startListening
    Note over DM: Plays start listening sound
    User->>ASR: Says command
    ASR->>DM: hermes/asr/textCaptured
    Note over DM: Plays stop listening sound
    DM->>NLU: hermes/nlu/query
    NLU->>DM: hermes/intent/<intentName>
    DM->>TTS: hermes/tts/say
    TTS->>Speaker: hermes/audioServer/playBytes
    Speaker->>User: Plays response
    Speaker->>DM: hermes/audioServer/playFinished
    DM->>DM: hermes/dialogueManager/sessionEnded
    Note over DM: Plays end session sound
```

Sources: `docs/reference.md`, `docs/services.md`

## Configuration Options

### Sound Feedback

The Dialogue Manager can play sounds at key moments in the dialogue:

```json
{
  "dialogue": {
    "sounds": {
      "wake": "path/to/wake.wav",
      "wake_volume": 1.0,
      "recorded": "path/to/recorded.wav",
      "recorded_volume": 1.0,
      "start_recording": "path/to/start_recording.wav",
      "start_recording_volume": 1.0,
      "stop_recording": "path/to/stop_recording.wav",
      "stop_recording_volume": 1.0,
      "error": "path/to/error.wav",
      "error_volume": 1.0
    },
    "sound_suffixes": [".wav", ".mp3", ".ogg"]
  }
}
```

As of version 2.5.7, sound paths can be directories, from which a random WAV file will be chosen each time. The `dialogue.sound_suffixes` controls which file extensions are searched for when a dialogue feedback sound path is a directory.

Sources: `CHANGELOG`

### Confidence Thresholds

The Dialogue Manager can reject transcriptions that fall below a confidence threshold:

```json
{
  "speech_to_text": {
    "pocketsphinx": {
      "min_confidence": 0.5
    },
    "kaldi": {
      "min_confidence": 0.5
    },
    "deepspeech": {
      "min_confidence": 0.5
    }
  }
}
```

Sources: `docs/speech-to-text.md`

### Multi-Site Support

For systems with multiple microphones/speakers ("sites"), the Dialogue Manager supports:

```json
{
  "dialogue": {
    "group_separator": "."
  }
}
```

The `dialogue.group_separator` setting is used to identify grouped satellites. For example, sites "kitchen.left" and "kitchen.right" would be considered co-located and prevented from starting concurrent sessions.

Sources: `CHANGELOG`

### TTS Timeouts

TTS timeouts are computed using text length:

```json
{
  "dialogue": {
    "say_chars_per_second": 20
  }
}
```

Sources: `CHANGELOG`

## Implementation Details

The Dialogue Manager is implemented in the [rhasspy-dialogue-hermes](https://github.com/rhasspy/rhasspy-dialogue-hermes) repository. The main class is `DialogueHermesMqtt`, which:

1. Subscribes to the necessary MQTT topics
2. Manages session state
3. Coordinates between components
4. Handles timing and sequencing of operations

```mermaid
classDiagram
    class DialogueHermesMqtt {
        -mqtt_client
        -site_ids
        -site_info
        -session_info
        -sound_paths
        +handle_start_session()
        +handle_continue_session()
        +handle_end_session()
        +handle_intent()
        +handle_text_captured()
        +handle_hotword_detected()
        +play_sound()
        +on_connect()
        +on_message()
    }
    
    class SessionInfo {
        +session_id
        +site_id
        +start_time
        +custom_data
        +intent_filter
    }
    
    class SiteInfo {
        +site_id
        +enabled
        +locked
        +session_queue
    }
    
    DialogueHermesMqtt "1" --> "*" SessionInfo: manages
    DialogueHermesMqtt "1" --> "*" SiteInfo: manages
```

Sources: `docs/services.md`, `docs/reference.md`

## Advanced Features

### Session Queuing

When a session is requested while another is active, the new session can be queued if the `canBeEnqueued` flag is set in the start session message:

```json
{
  "init": {
    "type": "action",
    "canBeEnqueued": true
  }
}
```

### Intent Filtering

Sessions can specify which intents are valid for that interaction:

```json
{
  "init": {
    "type": "action",
    "intentFilter": ["LightOn", "LightOff"]
  }
}
```

### Notification Mode

Sessions can be started in "notification" mode, which simply speaks text without expecting a response:

```json
{
  "init": {
    "type": "notification",
    "text": "Your timer has finished"
  }
}
```

Sources: `docs/reference.md`

## Common Use Cases

### Basic Wake Word Interaction

1. User says wake word
2. Dialogue Manager starts session and activates ASR
3. User speaks command
4. Intent is recognized and handled
5. Response is spoken
6. Session ends

### Chained Dialogue

1. Initial session starts with wake word
2. After handling first intent, session continues with follow-up prompt
3. User responds to follow-up without needing wake word
4. Second intent is recognized within same session
5. Process can repeat for multi-turn dialogue

### Notification

1. System needs to notify user (e.g., timer complete)
2. Dialogue Manager starts notification-type session
3. Notification text is spoken
4. No user response is expected
5. Session ends automatically

Sources: `docs/reference.md`, `docs/services.md`

## Troubleshooting

Common issues with the Dialogue Manager include:

1. **Multiple sessions conflicting**: Check if you have proper site IDs configured or group co-located satellites.
2. **Sessions ending unexpectedly**: Check if ASR confidence thresholds are set too high.
3. **Audio feedback issues**: Ensure proper timing of audio playback and recording.
4. **Missing session IDs**: All messages in a dialogue sequence need consistent session IDs.

The Dialogue Manager will emit `hermes/error/dialogueManager` messages when errors occur.

Sources: `docs/reference.md`

---

# Page: Configuration and Profiles

# Configuration and Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/about.md](docs/about.md)
- [docs/command-listener.md](docs/command-listener.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/master-plan.md](docs/master-plan.md)
- [docs/profiles.md](docs/profiles.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [mkdocs.yml](mkdocs.yml)
- [requirements.txt](requirements.txt)

</details>



Rhasspy utilizes a profile-based configuration system that allows users to customize various aspects of the voice assistant. This document explains how profiles work, how they're structured, and how to configure Rhasspy for different languages and use cases. For information about training custom voice commands within a profile, see [Training](#5.1).

## What Is a Profile?

A profile in Rhasspy is a collection of settings and files required for all aspects of voice assistant functionality, including:

- Wake word detection
- Speech transcription (speech-to-text)
- Intent recognition
- Text-to-speech synthesis
- Audio input/output configuration
- Custom voice commands

Each profile corresponds to a specific language (like English, German, or French) and contains optimized settings for that language.

```mermaid
graph TD
    Profile["Rhasspy Profile"] --> WakeWord["Wake Word Detection"]
    Profile --> STT["Speech to Text"]
    Profile --> NLU["Intent Recognition"]
    Profile --> TTS["Text to Speech"]
    Profile --> AudioIO["Audio Input/Output"]
    Profile --> Training["Training Data"]
    
    Training --> Sentences["sentences.ini"]
    Training --> Slots["Slot Lists"]
    Training --> CustomWords["custom_words.txt"]
    
    WakeWord --> WakeSettings["Wake Word Settings"]
    STT --> SpeechSettings["Speech Recognition Settings"]
    NLU --> IntentSettings["Intent Recognition Settings"]
    TTS --> SpeechSynthSettings["Text-to-Speech Settings"]
    AudioIO --> AudioSettings["Audio Device Settings"]
    
    class Profile,WakeWord,STT,NLU,TTS,AudioIO,Training emphasis
```

Sources: 
- [docs/profiles.md:1-9]()
- [README.md:67-72]()

## Profile Directory Structure

Rhasspy maintains two separate profile directories:

1. **System profile directory** (read-only) - Contains default profile files
2. **User profile directory** (read/write) - Contains user modifications and overrides

When a configuration setting is requested, Rhasspy first checks the user profile directory. If not found, it falls back to the system profile directory.

```mermaid
graph TD
    subgraph "Configuration Lookup"
        Start["Request Setting\n(e.g., wake word model)"] --> CheckUser["Check User Profile"]
        CheckUser -- "Found" --> UseUser["Use User Setting"]
        CheckUser -- "Not Found" --> CheckSystem["Check System Profile"]
        CheckSystem -- "Found" --> UseSystem["Use System Setting"]
        CheckSystem -- "Not Found" --> UseDefault["Use Default Setting"]
    end
```

Sources:
- [docs/profiles.md:9-36]()

### Default Profile Locations

The default locations for profile directories depend on how Rhasspy is installed:

| Installation Method | System Profile Location | User Profile Location |
|---------------------|-------------------------|----------------------|
| Virtual Environment | `rhasspy-profile/rhasspyprofile/profiles` | `$HOME/.config/rhasspy/profiles` |
| Docker | `/usr/lib/rhasspy-voltron/rhasspy-profile/rhasspyprofile/profiles` | Must be explicitly mapped with `-v /path/to/profiles:/profiles` |

Sources:
- [docs/profiles.md:20-28]()
- [docs/installation.md:27-35]()

## Profile Selection and Startup

When starting Rhasspy, you must specify a profile name with the `--profile` flag. This indicates which language and configuration set to use:

```
rhasspy --profile en   # Use English profile
```

In Docker, this is specified in the command line:

```
docker run -d -p 12101:12101 \
      --name rhasspy \
      --restart unless-stopped \
      -v "$HOME/.config/rhasspy/profiles:/profiles" \
      -v "/etc/localtime:/etc/localtime:ro" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
```

When Rhasspy starts with a specific profile, it:

1. Loads the global `defaults.json` configuration
2. Overlays the profile-specific `profile.json` on top
3. Overlays user-specific profile settings (if any)
4. Downloads required profile files if they don't exist locally

```mermaid
graph TD
    Start["Start Rhasspy\n--profile en"] --> LoadDefaults["Load defaults.json"]
    LoadDefaults --> LoadProfile["Load profile.json\n(e.g., en/profile.json)"]
    LoadProfile --> LoadUserProfile["Load User Profile\n(if exists)"]
    LoadUserProfile --> CheckFiles["Check Required Files"]
    CheckFiles -- "Missing" --> Download["Download Required Files"]
    CheckFiles -- "Present" --> Ready["Rhasspy Ready"]
    Download --> Ready
```

Sources:
- [docs/profiles.md:7-9]()
- [docs/installation.md:21-37]()
- [docs/profiles.md:34-49]()

## Profile Configuration Structure

A profile's configuration is stored in JSON format. The `profiles/defaults.json` contains default settings for all profiles, while each profile's `profile.json` (e.g., `profiles/en/profile.json`) contains language-specific overrides.

The profile configuration structure is organized by service area:

```mermaid
graph TD
    ProfileJson["profile.json"] --> WakeWord["wake.system"]
    ProfileJson --> STT["speech_to_text.system"]
    ProfileJson --> Intent["intent.system"]
    ProfileJson --> TTS["text_to_speech.system"]
    ProfileJson --> Dialog["dialogue.system"]
    ProfileJson --> Audio["microphone/sounds"]
    
    WakeWord --> WakeSettings["wake.*\n(wake word settings)"]
    STT --> STTSettings["speech_to_text.*\n(speech recognition settings)"]
    Intent --> IntentSettings["intent.*\n(intent recognition settings)"]
    TTS --> TTSSettings["text_to_speech.*\n(text-to-speech settings)"]
    Dialog --> DialogSettings["dialogue.*\n(dialogue management settings)"]
    Audio --> AudioSettings["Audio settings"]
    
    class ProfileJson emphasis
```

Sources:
- [docs/profiles.md:6-7]()
- [docs/reference.md:7-8]()

## Downloading Profile Artifacts

The first time Rhasspy loads a profile, it needs to download binary artifacts such as:

- Acoustic models for speech recognition
- Base dictionaries for pronunciation
- Pre-trained wake word models
- Text-to-speech voice models

These downloads are specified in each profile's `profile.json` file in the `download` section. After initial download, Rhasspy can operate completely offline.

Some files are compressed or split into multiple parts for GitHub hosting:

- Gzipped files need to be unzipped (`unzip = true`)
- Split files need to be recombined (`split` command)

Sources:
- [docs/profiles.md:35-50]()

## Main Profile Components

Each profile can configure different systems for each part of the voice assistant pipeline:

### Wake Word Detection

Available systems:
- Raven (all platforms)
- Pocketsphinx (most languages)
- Mycroft Precise (English)
- Porcupine (English)
- Snowboy (requires account)

```json
"wake": {
  "system": "raven",
  "raven": {
    "probability_threshold": 0.5
  }
}
```

### Speech to Text

Available systems:
- Pocketsphinx (most languages)
- Kaldi (selected languages)
- DeepSpeech (selected languages)
- Remote HTTP Server

```json
"speech_to_text": {
  "system": "pocketsphinx",
  "pocketsphinx": {
    "acoustic_model": "acoustic_model",
    "base_dictionary": "base_dictionary.txt",
    "custom_words": "custom_words.txt",
    "dictionary": "dictionary.txt",
    "language_model": "language_model.txt"
  }
}
```

### Intent Recognition

Available systems:
- Fsticuffs (all languages)
- Fuzzywuzzy (all languages)
- Adapt (all languages)
- Flair (selected languages)
- Rasa NLU (requires extra software)

```json
"intent": {
  "system": "fsticuffs",
  "fsticuffs": {
    "intent_graph": "intent.pickle.gz"
  }
}
```

### Text to Speech

Available systems:
- eSpeak (all languages)
- Flite (English, Hindi)
- PicoTTS (selected languages)
- NanoTTS (selected languages)
- MaryTTS (requires server)
- OpenTTS (requires server)
- Google WaveNet (requires internet)
- Larynx (selected languages)

```json
"text_to_speech": {
  "system": "espeak",
  "espeak": {
    "voice": "en"
  }
}
```

Sources:
- [docs/reference.md:10-36]()
- [docs/speech-to-text.md:5-11]()
- [docs/wake-word.md:16-20]()
- [docs/text-to-speech.md:5-25]()

## Modifying a Profile

There are two main ways to modify a profile:

1. **Web Interface**: Settings can be adjusted through Rhasspy's web UI
2. **Manual Editing**: Edit the profile's JSON file directly

When you modify settings through the web UI, Rhasspy saves them to the user profile directory. For example, adding custom sentences through the web interface saves them to `$HOME/.config/rhasspy/profiles/<language>/sentences.ini`.

```mermaid
graph TD
    subgraph "Profile Modification Flow"
        UI["Web Interface Settings\n(e.g., Wake Word Sensitivity)"] --> SaveSettings["Save Settings"]
        SaveSettings --> CheckUserDir["Check User Profile Directory"]
        CheckUserDir -- "Exists" --> WriteFile["Write profile.json"]
        CheckUserDir -- "Doesn't Exist" --> CreateDir["Create User Profile Directory"]
        CreateDir --> WriteFile
        
        Manual["Manual File Editing"] --> UserProfileFiles["Edit Files in User Profile Directory"]
    end
```

Sources:
- [docs/profiles.md:29-33]()
- [docs/installation.md:35-37]()

## Profiles and Multi-Site Architecture

Rhasspy supports a multi-site architecture where one central server handles the heavy processing while satellite devices handle audio input/output and wake word detection. Profiles play a key role in this setup:

```mermaid
graph TD
    subgraph "Central Server"
        ServerProfile["Server Profile\n--profile en"] --> STT["Speech Recognition"]
        ServerProfile --> Intent["Intent Recognition"]
        ServerProfile --> TTS["Text to Speech"]
    end
    
    subgraph "Satellite Site 1"
        SatProfile1["Satellite Profile\n--profile en"] --> Wake1["Wake Word Detection"]
        SatProfile1 --> Audio1["Audio Input/Output"]
    end
    
    subgraph "Satellite Site 2"
        SatProfile2["Satellite Profile\n--profile de"] --> Wake2["Wake Word Detection"]
        SatProfile2 --> Audio2["Audio Input/Output"]
    end
    
    Wake1 -- "Wake Word Detected\nMQTT" --> ServerProfile
    Audio1 -- "Audio Stream\nMQTT" --> STT
    TTS -- "Audio Response\nMQTT" --> Audio1
    
    Wake2 -- "Wake Word Detected\nMQTT" --> ServerProfile
    Audio2 -- "Audio Stream\nMQTT" --> STT
    TTS -- "Audio Response\nMQTT" --> Audio2
    
    class ServerProfile,SatProfile1,SatProfile2 emphasis
```

In this architecture, both the server and satellites use profiles, but they can be configured differently:

- Server: Full profile with speech recognition, intent recognition, and TTS
- Satellites: Minimal profile with just wake word and audio I/O settings

Sources:
- [README.md:133-136]()

## Common Profile Settings

These are some of the most frequently adjusted profile settings:

| Setting | Description | Example |
|---------|-------------|---------|
| `wake.system` | Wake word detection system | `"porcupine"` |
| `speech_to_text.system` | Speech recognition system | `"kaldi"` |
| `intent.system` | Intent recognition system | `"fsticuffs"` |
| `text_to_speech.system` | Text-to-speech system | `"nanotts"` |
| `microphone.system` | Microphone system | `"pyaudio"` |
| `sounds.system` | Sound output system | `"aplay"` |
| `dialogue.system` | Dialogue management system | `"rhasspy"` |

For a complete list of available settings, refer to the [Reference](#5) documentation.

Sources:
- [docs/reference.md:7-440]()

## Core Profile Files

Every profile contains several key files:

| File | Purpose |
|------|---------|
| `profile.json` | Profile-specific settings |
| `sentences.ini` | Voice command templates |
| `slots/` | Directory containing slot list files |
| `slot_programs/` | Directory containing slot generator programs |
| `converters/` | Directory containing custom converters |
| `custom_words.txt` | Custom word pronunciations |
| `dictionary.txt` | Full pronunciation dictionary |
| `intent.json` | Intent examples for some systems |

Custom voice commands are defined in `sentences.ini` using a template language. For more details on creating voice commands, see [Training](#5.1).

Sources:
- [docs/training.md:1-4]()
- [docs/profiles.md:39-40]()

## Profile Implementation

Under the hood, Rhasspy's profile system is implemented primarily in the `rhasspy-profile` component. The profile management code handles loading, merging, and saving profile settings.

```mermaid
graph TD
    subgraph "Code Architecture"
        Profile["RhasspyProfile Class"] --> LoadDefaults["Load defaults.json"]
        Profile --> LoadProfiles["Load profile.json"]
        Profile --> MergeSettings["Merge Settings"]
        Profile --> GetSetting["Get Setting Value"]
        Profile --> SetSetting["Set Setting Value"]
        Profile --> SaveProfile["Save Profile"]
        Profile --> DownloadFiles["Download Profile Files"]
        
        GetSetting --> SiteID["Get Site ID"]
        GetSetting --> ProfileVar["Get Profile-Specific Variable"]
        
        SetSetting --> WriteVar["Write Profile-Specific Variable"]
        SetSetting --> TriggerReload["Trigger System Reload"]
    end
```

Sources:
- [docs/profiles.md:35-50]()
- [README.md:177-178]()

## Language-Specific Considerations

Rhasspy supports many languages, each with varying levels of component support. When configuring a profile for a specific language, keep in mind:

1. Not all speech-to-text systems support all languages
2. Wake word systems have different language capabilities
3. Text-to-speech voices vary in quality across languages
4. Some languages require special handling for text processing

The table below shows component support for different languages:

| Language | Supported Wake Word Systems | Supported STT Systems | Supported TTS Systems |
|----------|----------------------------|----------------------|----------------------|
| English  | All                        | All                  | All                  |
| German   | Most                       | All                  | Most                 |
| French   | Most                       | All                  | Most                 |
| Italian  | Most                       | All                  | Several              |
| Spanish  | Most                       | All                  | Several              |
| Dutch    | Most                       | Pocketsphinx, Kaldi  | Several              |
| Russian  | Most                       | Pocketsphinx, Kaldi  | Several              |
| ... (other languages) | Varies       | Varies               | Varies               |

Sources:
- [docs/reference.md:10-36]()
- [README.md:78-128]()

## Conclusion

Rhasspy's profile system is fundamental to its flexibility across different languages and hardware platforms. By understanding how profiles work, you can customize Rhasspy to your specific needs, whether you're setting up a single device or a multi-site voice assistant network.

For more detailed information about specific components that are configured through profiles, see:
- [Wake Word Detection](#4.1)
- [Speech-to-Text](#4.2)
- [Intent Recognition](#4.3)
- [Text-to-Speech](#4.4)
- [Audio Input](#4.5)

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [configure](configure)
- [configure.ac](configure.ac)
- [debian/control.in](debian/control.in)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [requirements.txt](requirements.txt)
- [setup.py.in](setup.py.in)

</details>



This page documents the training process in Rhasspy, which is the mechanism for teaching the system to recognize your custom voice commands. Training bridges the gap between human-readable sentence templates and the machine-readable models required for speech recognition and intent understanding.

Training in Rhasspy involves three main components:
1. Processing voice command templates (`sentences.ini`)
2. Building speech recognition models (for ASR systems like Pocketsphinx, Kaldi, or DeepSpeech)
3. Creating intent recognition models (for NLU systems like fsticuffs or fuzzywuzzy)

For information about how to define voice commands, see the Sentences and Slots page [5.2](#5.2). For adding custom words and pronunciations, see Custom Words [5.3](#5.3).

## Training Process Overview

The training process in Rhasspy follows a consistent flow from human-defined sentence templates to machine-readable models:

```mermaid
graph TD
    User["User"] -- "Initiates training" --> Training["Training Process"]
    
    SI["sentences.ini"] --> Parser["Sentence Parser"]
    CW["custom_words.txt"] --> G2P["Grapheme-to-Phoneme"]
    Slots["Slot Files/Programs"] --> Parser
    
    Parser --> IntentGraph["Intent Graph"]
    Parser --> Sentences["Expanded Voice Commands"]
    
    Sentences --> LangModel["Language Model Generator"]
    G2P --> Pronunciations["Word Pronunciations"]
    
    IntentGraph --> NLU["NLU Training"]
    LangModel --> ASR["ASR Training"]
    Pronunciations --> ASR
    
    ASR --> ASRModel["Trained ASR Model"]
    NLU --> NLUModel["Trained NLU Model"]
    
    Training --> Parser
    Training --> G2P
    Training --> LangModel
    Training --> ASR
    Training --> NLU
```

Sources: [docs/training.md:1-427](), [docs/reference.md:166-178](), [docs/reference.md:399-411]()

## Sentence Processing

Rhasspy begins by parsing your `sentences.ini` file, which contains templates for all the voice commands you want to recognize. These templates are processed to create two key components:

1. An intent graph representing the semantic structure of your commands
2. A list of all possible sentences that could be spoken

```mermaid
graph TD
    SentencesIni["sentences.ini"] --> Parser["Sentence Parser"]
    
    subgraph "Sentence Template Example"
        Template["[LightState]\nstates = (on | off)\nturn (<states>){state} [the] light"]
    end
    
    Parser --> IntentGraph["Intent Graph\n(NLU Model Input)"]
    Parser --> Expansions["Sentence Expansions\n(ASR Model Input)"]
    
    Expansions --> Sentence1["turn on the light"]
    Expansions --> Sentence2["turn on light"] 
    Expansions --> Sentence3["turn off the light"]
    Expansions --> Sentence4["turn off light"]
    
    IntentGraph --> Intent["Intent: LightState\nSlot: state"]
```

Sources: [docs/training.md:17-32](), [docs/training.md:38-103]()

## Custom Words Processing

For words not found in the base dictionary, Rhasspy uses a grapheme-to-phoneme (G2P) system to guess pronunciations. You can also specify custom pronunciations in the `custom_words.txt` file.

```mermaid
graph TD
    CW["custom_words.txt"] --> G2P["Grapheme-to-Phoneme"]
    BaseDictionary["Base Dictionary"] --> Lookup["Pronunciation Lookup"]
    
    G2P --> Guessed["Guessed Pronunciations"]
    Lookup --> Known["Known Pronunciations"]
    
    Guessed --> Merged["Merged Dictionary"]
    Known --> Merged
    CW --> Merged
    
    Merged --> Dictionary["dictionary.txt"]
    
    subgraph "G2P Process"
        Word["Unknown Word"] --> G2PModel["G2P Model\n(Phonetisaurus)"]
        G2PModel --> Phonemes["Phonetic Pronunciation"]
    end
```

Sources: [docs/training.md:264-286](), [docs/reference.md:262-291](), [docs/speech-to-text.md:129-130]()

## Speech Recognition Training

Rhasspy trains the selected speech recognition system using the expanded sentences from the sentence templates and the pronunciation dictionary. The specific training process depends on the ASR system selected:

### Pocketsphinx

For Pocketsphinx, Rhasspy generates:
- A pronunciation dictionary (`dictionary.txt`)
- A statistical language model (`language_model.txt`)

```json
"speech_to_text": {
  "system": "pocketsphinx",
  "pocketsphinx": {
    "acoustic_model": "acoustic_model",
    "base_dictionary": "base_dictionary.txt",
    "custom_words": "custom_words.txt",
    "dictionary": "dictionary.txt",
    "language_model": "language_model.txt"
  }
}
```

Sources: [docs/speech-to-text.md:109-136]()

### Kaldi

For Kaldi, Rhasspy can generate either:
- An ARPA format language model (more flexible)
- A grammar-based FST (more strict, only matches defined templates)

```json
{
  "speech_to_text": {
    "system": "kaldi",
    "kaldi": {
      "language_model_type": "arpa",  // or "text_fst"
      "dictionary": "dictionary.txt",
      "language_model": "language_model.txt",
      "graph": "graph"
    }
  }
}
```

Sources: [docs/speech-to-text.md:148-176]()

### DeepSpeech

For DeepSpeech, Rhasspy generates:
- A language model (`language_model.scorer`)
- A scorer file incorporating custom words and their pronunciations

Sources: [docs/speech-to-text.md:257-262]()

## Intent Recognition Training

In parallel with ASR training, Rhasspy trains the selected intent recognition system. The primary input is the intent graph generated from the sentence templates.

### Fsticuffs

For fsticuffs (the default intent recognizer), Rhasspy:
1. Converts the intent graph to a finite state transducer (FST)
2. Compiles this into an optimized form for fast recognition

### Fuzzywuzzy

For fuzzywuzzy intent recognition, Rhasspy:
1. Generates all possible sentences from the intent graph
2. Creates a lookup table for fuzzy string matching

Sources: [docs/intent-recognition.md:1-57]()

## Training Initiation

Training can be initiated through several interfaces:

### Web Interface

From the Rhasspy web UI, clicking the "Train" button initiates the training process.

### HTTP API

Training can be triggered through HTTP POST requests:

```
POST /api/train
```

Sources: [docs/reference.md:166-178](), [docs/reference.md:399-411]()

### MQTT API

Training can be triggered via MQTT messages:

For ASR training:
```
rhasspy/asr/<siteId>/train
```

For NLU training:
```
rhasspy/nlu/<siteId>/train
```

Both messages use a similar JSON structure:
```json
{
  "graph_path": "/path/to/intent_graph.pickle.gz",
  "id": "unique_request_id"
}
```

Successful training produces these responses:
```
rhasspy/asr/<siteId>/trainSuccess
rhasspy/nlu/<siteId>/trainSuccess
```

Sources: [docs/reference.md:166-178](), [docs/reference.md:399-411]()

## Advanced Training Features

### Language Model Mixing

To improve speech recognition for specialized commands, Rhasspy can mix your custom language model with a larger, general language model:

```json
"speech_to_text": {
  "pocketsphinx": {
    "mix_weight": 0.05,
    "mix_sentences": false,
    "base_language_model": "base_language_model.txt"
  }
}
```

This helps balance recognition between your specific commands and more general speech.

Sources: [docs/training.md:394-419]()

### Custom Words

Adding unusual words or correcting pronunciations can be done through the `custom_words.txt` file:

```
word pronunciation
another w ərd p r ə n uh n s ey sh ən
```

Rhasspy will use these pronunciations instead of trying to guess them.

Sources: [docs/training.md:420-427]()

## Training Architecture

The training process in Rhasspy involves several key components working together:

```mermaid
graph TD
    WebUI["Web UI"] --> REST["REST API\n/api/train"]
    REST --> SB["Sentence Builder\nrhasspy-nlu"]
    MQTT["MQTT API\nrhasspy/*/train"] --> SB
    
    SB --> IG["Intent Graph Generator\nrhasspynlu.parse_ini"]
    
    IG --> IG_Pickle["Serialized Intent Graph\n.pickle.gz"]
    
    IG_Pickle --> ASR_Train["ASR Training\nrhasspy-asr-*-hermes"]
    IG_Pickle --> NLU_Train["NLU Training\nrhasspy-nlu-hermes"]
    
    ASR_Train --> ASR_Models["ASR Models\ndictionary.txt\nlanguage_model.*"]
    NLU_Train --> NLU_Models["NLU Models\nintent_graph.pickle.gz"]
    
    Config["Profile Settings\n*.json"] --> ASR_Train
    Config --> NLU_Train
```

Sources: [docs/reference.md:166-178](), [docs/reference.md:399-411](), [docs/speech-to-text.md:129-136]()

## Conclusion

The training process in Rhasspy transforms your sentence templates into the specialized models needed for speech recognition and intent understanding. This unified approach ensures that both systems work together seamlessly to interpret your voice commands correctly.

When you modify your `sentences.ini` file, add custom words, or change slots, remember to retrain Rhasspy for the changes to take effect. Training creates the necessary bridge between your natural language commands and the system's ability to understand and respond to them.

---

# Page: Sentences and Slots

# Sentences and Slots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [examples/homeassistant/config/automations.yaml](examples/homeassistant/config/automations.yaml)
- [examples/homeassistant/config/configuration.yaml](examples/homeassistant/config/configuration.yaml)
- [examples/homeassistant/config/groups.yaml](examples/homeassistant/config/groups.yaml)
- [examples/homeassistant/config/scenes.yaml](examples/homeassistant/config/scenes.yaml)
- [examples/homeassistant/config/scripts.yaml](examples/homeassistant/config/scripts.yaml)
- [examples/homeassistant/config/secrets.yaml](examples/homeassistant/config/secrets.yaml)
- [examples/homeassistant/docker-compose.yml](examples/homeassistant/docker-compose.yml)
- [examples/homeassistant/profile/sentences.ini](examples/homeassistant/profile/sentences.ini)
- [examples/homeassistant/profile/slot_programs/hass/entities](examples/homeassistant/profile/slot_programs/hass/entities)
- [examples/homeassistant/profile/slots/hass/colors](examples/homeassistant/profile/slots/hass/colors)
- [requirements.txt](requirements.txt)

</details>



Sentences and slots form the foundation of Rhasspy's voice command recognition system. This page explains how to define voice commands using Rhasspy's template language, how slots are used to capture variable parts of commands, and how these elements integrate into Rhasspy's speech recognition and intent handling pipeline. For information about training the system based on these definitions, see [Training](#5.1).

## Overview

In Rhasspy, voice commands are defined using a template language in a file called `sentences.ini`. These templates describe the structure of commands that Rhasspy can recognize, while slots define variable parts within those commands (like names, numbers, or states).

```mermaid
graph TD
    subgraph "Voice Command Definition"
        SI["sentences.ini"] --> |"defines"| SI_INTENTS["Intents"]
        SI_INTENTS --> |"contain"| TEMPLATES["Sentence Templates"]
        TEMPLATES --> |"may include"| SLOTS["Slots"]
        SLOTS --> |"defined in"| SLOT_FILES["Slot Files"]
        SLOTS --> |"or generated by"| SLOT_PROGRAMS["Slot Programs"]
    end
    
    subgraph "Training Process"
        SI --> PARSER["Template Parser"]
        SLOT_FILES --> PARSER
        SLOT_PROGRAMS --> PARSER
        PARSER --> |"generates"| SENTENCES["All Possible Sentences"]
        SENTENCES --> |"trains"| ASR["Speech Recognition Model"]
        SENTENCES --> |"trains"| NLU["Intent Recognition Model"]
    end
    
    subgraph "Recognition Process"
        AUDIO["Audio Input"] --> |"processed by"| ASR
        ASR --> |"text"| NLU
        NLU --> |"intent + slots"| JSON["JSON Intent"]
    end
```

Sources: [docs/training.md:1-43](docs/training.md:1-43), [README.md:13-33](README.md:13-33)

## Sentence Templates Syntax

### Basic Syntax

Voice commands are organized in an INI file where sections (in square brackets) define intents, and the lines beneath each section define the possible ways to trigger that intent:

```
[LightState]
turn on the light
turn off the light

[GetWeather]
what's the weather like
how's the weather today
```

Sources: [docs/training.md:18-34](docs/training.md:18-34)

### Optional Words

Words that may be omitted are surrounded by square brackets:

```
turn [on] the [living room] light
```

This matches phrases like "turn on the living room light", "turn the living room light", "turn on the light", and "turn the light".

Sources: [docs/training.md:46-60](docs/training.md:46-60)

### Alternatives

When a part of a command has multiple possible values, use parentheses with vertical bars:

```
set the light to (red | green | blue)
```

This matches "set the light to red", "set the light to green", and "set the light to blue".

Sources: [docs/training.md:62-74](docs/training.md:62-74)

### Groups

You can group multiple words together using parentheses:

```
turn on the (living room lamp)
```

Groups can be tagged and substituted like single words.

Sources: [docs/training.md:36-44](docs/training.md:36-44)

### Named Entities (Tags)

Tags mark parts of a command that should be extracted as variables:

```
set the light to (red | green | blue){color}
```

When this intent is recognized, it produces a JSON event with a "color" property:

```json
{
  "intent": {
    "name": "SetColor"
  },
  "slots": {
    "color": "red"
  }
}
```

Sources: [docs/training.md:76-90](docs/training.md:76-90), [README.md:23-33](README.md:23-33)

### Substitutions

You can substitute what's spoken with a different value in the recognized intent:

```
turn on the (living room lamp):light_1
```

With this template, saying "turn on the living room lamp" will produce an intent with "light_1" instead of "living room lamp".

You can also use substitutions with tags:

```
turn on the (living room lamp){name:light_1}
```

Sources: [docs/training.md:102-140](docs/training.md:102-140)

### Rules

Rules allow you to reuse parts of your templates:

```
[SetColor]
colors = (red | green | blue)
set the light to <colors>{color}
```

This is equivalent to `set the light to (red | green | blue){color}`.

You can also share rules across intents using `<IntentName.rule_name>`:

```
[GetColor]
what color is the light [set to] <SetColor.colors>
```

Sources: [docs/training.md:150-174](docs/training.md:150-174)

## Slots

Slots provide a way to define lists of values that can be used in sentence templates.

### Slots Lists

For large sets of alternatives, you can put them in a file in the `slots` directory and reference them with `$name`:

```
[PlayMovie]
play ($movies){movie_name}
```

With a file at `slots/movies` containing:
```
Inception
The Matrix
Interstellar
```

Sources: [docs/training.md:194-224](docs/training.md:194-224)

### Slot Directories

Slot files can be organized in subdirectories. A file at `slots/home/devices` would be referenced as `$home/devices`.

Sources: [docs/training.md:226-230](docs/training.md:226-230)

### Slot Synonyms

Slot values can use the sentence template syntax for synonyms:

```
# In slots/rooms
[the:] (living room | family room):living_room
```

This allows "the living room", "living room", or "family room" to be recognized as "living_room".

Sources: [docs/training.md:232-244](docs/training.md:232-244)

### Slot Programs

For dynamically generated slot values, you can create executable programs in the `slot_programs` directory:

```
[GetWeather]
what's the weather in ($weather/cities){city}
```

When training, Rhasspy will execute the program at `slot_programs/weather/cities` and use its output (one value per line) as slot values.

Here's an example slot program that fetches entity names from Home Assistant:

```bash
#!/usr/bin/env bash

# Downloads available entities from Home Assistant
# and prints their friendly names as slot values

profile="${RHASSPY_PROFILE_DIR}/profile.json"
url="$(jq --raw-output .home_assistant.url < "${profile}")"
token="$(jq --raw-output .home_assistant.access_token < "${profile}")"

# Use REST API to get entity states
curl -X GET \
     -H "Authorization: Bearer ${token}" \
     -H 'Content-Type: application/json' \
     "${url}/api/states" | \
    jq --raw-output '.[] | "\(.entity_id) \(.attributes.friendly_name)"' | \
    # Filter by domain arguments
    while read -r entity_id friendly_name; do
        if [[ ! -z "$1" ]]; then
            for domain in "$@"; do
                domain_regex="^${domain}\."
                if [[ "${entity_id}" =~ $domain_regex ]]; then
                    echo "${friendly_name}"
                    break
                fi
            done
        else
            # All entities
            echo "${friendly_name}"
        fi
    done
```

You can pass arguments to slot programs using `$name,arg1,arg2,...` in your templates.

Sources: [docs/training.md:246-277](docs/training.md:246-277), [examples/homeassistant/profile/slot_programs/hass/entities:1-66](examples/homeassistant/profile/slot_programs/hass/entities:1-66)

### Built-in Slots

Rhasspy includes built-in slots for common values:

- `$rhasspy/days` - day names of the week
- `$rhasspy/months` - month names of the year

Sources: [docs/training.md:279-284](docs/training.md:279-284)

## Advanced Features

### Number Ranges

You can use number ranges directly in templates:

```
[SetBrightness]
set brightness to (0..100){brightness!int}
```

This recognizes any number from 0 to 100 and extracts it as an integer. You can also specify a step: `(0..100,2)` for even numbers.

Sources: [docs/training.md:176-193](docs/training.md:176-193)

### Converters

Converters transform entity values to different types:

```
[SetVolume]
set volume to (low:0 | medium:0.5 | high:1){volume!float}
```

Built-in converters:
- `int` - convert to integer
- `float` - convert to float
- `bool` - convert to boolean
- `lower` - convert to lowercase
- `upper` - convert to uppercase

You can create custom converters by placing executable files in the `converters` directory.

Sources: [docs/training.md:286-318](docs/training.md:286-318)

### Special Cases

If a sentence starts with an optional word, you need to escape the opening bracket:

```
[WeatherIntent]
\[the] weather is nice today
```

Sources: [docs/training.md:322-334](docs/training.md:322-334)

## Integration with Rhasspy Pipeline

The following diagram illustrates how sentences and slots integrate with Rhasspy's speech-to-intent pipeline:

```mermaid
graph TD
    subgraph "Definition Phase"
        SINI["sentences.ini"] --> PARSER["Parser"]
        SLOTS["Slot Files"] --> PARSER
        SLOT_PROGS["Slot Programs"] --> PARSER
        PARSER --> TEMPLATES["Processed Templates"]
        TEMPLATES --> FST["Grammar FST"]
    end

    subgraph "Training Phase"
        FST --> |"Generates"| LM["Language Model"]
        FST --> |"Generates"| IM["Intent Model"]
        LM --> |"Used by"| ASR["Speech Recognition"]
        IM --> |"Used by"| NLU["Intent Recognition"]
    end

    subgraph "Recognition Phase"
        AUDIO["Audio Input"] --> ASR
        ASR --> |"Text"| NLU
        NLU --> |"JSON Intent"| HANDLER["Intent Handler"]
    end
```

During training:
1. Sentences and slots are parsed from `sentences.ini` and the slots directory
2. A finite-state transducer (FST) grammar is created
3. This grammar generates a language model for speech recognition and an intent model

During recognition:
1. Audio is transcribed using the language model
2. The transcription is processed by the intent recognizer using the intent model
3. The recognized intent and slots are returned as a JSON object

Sources: [docs/speech-to-text.md:72-76](docs/speech-to-text.md:72-76), [docs/reference.md:358-384](docs/reference.md:358-384)

## Slot Resolution Process

```mermaid
graph TD
    subgraph "Slot Definition Methods"
        INLINE["Inline Definition"] --> |"e.g., (red|green|blue){color}"| SLOT["Slot Value"]
        LIST["Slot List File"] --> |"e.g., $colors"| SLOT
        PROGRAM["Slot Program"] --> |"e.g., $home/entities,light"| SLOT
    end

    subgraph "Resolution Process"
        COMMAND["Voice Command"] --> |"Recognition"| TRANSCRIPT["Transcribed Text"]
        TRANSCRIPT --> |"Matching"| INTENT["Intent"]
        INTENT --> |"Extraction"| SLOTS["Slot Values"]
        SLOTS --> |"Conversion"| CONVERTER["Type Conversion"]
        CONVERTER --> |"Result"| JSON["JSON Intent"]
    end
```

When a slot is referenced in a template:
1. If it's an inline definition, the values are used directly
2. If it's a file reference (`$name`), values are read from the file
3. If it's a program reference, the program is executed to generate values

During recognition:
1. The spoken command is transcribed
2. The intent recognizer matches the transcription to a template
3. Slot values are extracted based on the matched parts
4. Converters are applied if specified
5. The result is returned as a JSON object with intent and slot values

Sources: [docs/training.md:194-318](docs/training.md:194-318)

## Examples

### Smart Home Control Example

```
[LightState]
states = (on | off)
turn (<states>){state} [the] light [in the ($rooms){room}]
```

With a `slots/rooms` file containing room names, this can handle:
- "turn on the light"
- "turn off the light in the kitchen"

From the examples directory, here's a more complex example for Home Assistant integration:

```
[HassTurnOn]
lights = $hass/entities,light
switches = $hass/entities,switch
entities = <lights> | <switches>
turn on [the] (<entities>){name}

[HassTurnOff]
turn off [the] (<HassTurnOn.entities>){name}

[HassLightSet]
set [the] (<HassTurnOn.lights>){name} [color] to ($hass/colors){color}
set [the] (<HassTurnOn.lights>){name} brightness to (0..100){brightness}
```

This example uses a slot program (`$hass/entities`) to dynamically fetch entities from Home Assistant, with arguments to filter by domain (light, switch).

Sources: [examples/homeassistant/profile/sentences.ini:1-23](examples/homeassistant/profile/sentences.ini:1-23), [examples/homeassistant/profile/slot_programs/hass/entities:1-66](examples/homeassistant/profile/slot_programs/hass/entities:1-66)

## Syntax Reference

| Syntax | Description | Example |
|--------|-------------|---------|
| `[word]` | Optional word | `turn [on] the light` |
| `(a\|b\|c)` | Alternatives | `(red\|green\|blue)` |
| `(words)` | Group | `(living room)` |
| `word{tag}` | Named entity | `(red){color}` |
| `word:value` | Substitution | `red:ff0000` |
| `{tag:value}` | Tag with substitution | `{color:ff0000}` |
| `rule = ...` | Rule definition | `colors = (red\|green\|blue)` |
| `<rule>` | Rule reference | `<colors>` |
| `<Intent.rule>` | Cross-intent rule | `<SetColor.colors>` |
| `$slotname` | Slot reference | `$colors` |
| `$dir/slot` | Slot in directory | `$home/devices` |
| `$slot,arg1,arg2` | Slot with arguments | `$entities,light` |
| `1..10` | Number range | `(1..10){volume}` |
| `value!converter` | Converter | `{volume!int}` |
| `\[word]` | Escaped bracket | `\[the] weather` |

Sources: [docs/training.md:18-334](docs/training.md:18-334)

## Best Practices

1. **Organize related slots in directories**: Keep your slots organized by putting them in meaningful directories (e.g., `$home/devices`, `$weather/locations`).

2. **Use rule sharing**: Define common patterns once and reuse them across intents to maintain consistency.

3. **Use converters for typed data**: Apply appropriate converters (`!int`, `!float`, etc.) to ensure slot values have the correct data type.

4. **Leverage slot programs for dynamic data**: Use slot programs to fetch data from external systems rather than maintaining static lists.

5. **Consider synonyms for natural language**: Define synonyms in slot files to handle different ways users might refer to the same entity.

6. **Test your sentences**: Use Rhasspy's web interface to test your sentences and ensure they're recognized as expected.

Sources: [docs/training.md:335-359](docs/training.md:335-359)

Sentences and slots are the foundation of Rhasspy's voice command system. With a good understanding of the template syntax and slot mechanisms, you can create powerful and flexible voice interfaces for your projects.

---

# Page: Custom Words

# Custom Words

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [etc/downloads.md5](etc/downloads.md5)
- [requirements.txt](requirements.txt)

</details>



This document explains how to add and manage custom words with their phonetic pronunciations in Rhasspy. Custom words are essential when your voice commands include uncommon terms, proper nouns, technical vocabulary, or words with non-standard pronunciations that aren't in Rhasspy's base dictionary. For information about creating voice commands, see [Sentences and Slots](#5.2).

## Purpose and Overview

Custom words in Rhasspy allow you to:

1. Define pronunciations for words not in the base dictionary
2. Override pronunciations for existing words
3. Ensure the speech recognition system correctly understands your voice commands

When Rhasspy trains its speech recognition models, it combines your custom words with the base dictionary to create a complete pronunciation dictionary that covers all the words in your voice commands.

## Custom Words Format

Rhasspy uses the CMU (Carnegie Mellon University) phonetic dictionary format for representing word pronunciations. Each entry consists of a word followed by its phonetic transcription using a series of phonemes separated by spaces:

```
hello H EH L OW
world W ER L D
raspberry R AE S P B EH R IY
```

The phonemes are based on the [CMU Pronouncing Dictionary](http://www.speech.cs.cmu.edu/cgi-bin/cmudict), which uses a set of 39 phonemes for American English. Different languages may use different phoneme sets.

Sources: [docs/training.md:359-367]()

## How Custom Words Work in Rhasspy

Here's a diagram showing how custom words are processed in Rhasspy:

```mermaid
graph TD
    User["User"] -->|"Adds words via web UI or edits file"| CustomWords["custom_words.txt"]
    BaseDictionary["base_dictionary.txt"] -->|"Used during training"| MergeProcess["Dictionary Merger"]
    CustomWords -->|"Used during training"| MergeProcess
    MergeProcess -->|"Creates"| Dictionary["dictionary.txt"]
    Dictionary -->|"Used by"| STT["Speech-to-Text System"]
    G2P["Grapheme-to-Phoneme"] -->|"Automatically generates pronunciations"| CustomWords
    STT -->|"Recognizes"| VoiceCommands["Voice Commands"]
```

During the training process:

1. Rhasspy reads words from your `custom_words.txt` file
2. These custom words are merged with words from the base dictionary (`base_dictionary.txt`)
3. The combined dictionary is saved as `dictionary.txt`
4. The speech-to-text system uses this combined dictionary for transcription

Sources: [docs/training.md:359-367](), [docs/reference.md:261-291]()

## Adding Custom Words

You can add custom words to Rhasspy in two ways:

### 1. Using the Web Interface

The Words tab in Rhasspy's web interface provides an interactive way to add and manage custom words:

1. Navigate to the Words tab in Rhasspy's web interface
2. Enter a word in the "New Word" field
3. Click "Add Word" to have Rhasspy guess the pronunciation
4. Edit the pronunciation if needed
5. Click "Save" to add the word to your custom words

The web interface uses Rhasspy's Grapheme-to-Phoneme system to automatically guess pronunciations, which you can then verify and adjust if necessary.

### 2. Manually Editing the File

You can directly edit the `custom_words.txt` file in your profile directory:

1. Locate the `custom_words.txt` file in your profile directory (typically `~/.config/rhasspy/profiles/<language>/custom_words.txt`)
2. Add words and their pronunciations, one per line
3. Save the file
4. Retrain Rhasspy for the changes to take effect

Sources: [docs/training.md:359-367](), [README.md:41-42]()

## Grapheme-to-Phoneme Conversion

Rhasspy uses a system called Grapheme-to-Phoneme (G2P) conversion to automatically generate pronunciations for words:

```mermaid
graph LR
    Word["Word (Graphemes)"] -->|"G2P Model"| Phonemes["Phonetic Pronunciation (Phonemes)"]
    Phonetisaurus["Phonetisaurus"] -->|"Powers"| G2P
    Dictionary["Existing Dictionary"] -->|"Trains"| Phonetisaurus
    G2P -->|"Multiple guesses"| Ranked["Ranked Pronunciation Candidates"]
    User["User"] -->|"Selects best pronunciation"| Final["Final Pronunciation"]
```

The G2P system:

1. Takes a word (sequence of letters or graphemes)
2. Applies a statistical model (typically using Phonetisaurus)
3. Produces a likely phonetic pronunciation
4. Can generate multiple pronunciation candidates ranked by probability

This feature allows Rhasspy to make educated guesses about how to pronounce words it hasn't seen before.

Sources: [docs/reference.md:261-291](), [README.md:41-42]()

## Accessing G2P Functionality via API

Rhasspy exposes its Grapheme-to-Phoneme functionality through two APIs:

### MQTT API

The MQTT API allows you to request pronunciations for words:

```
Topic: rhasspy/g2p/pronounce
Payload: {
  "words": ["example", "raspberry"],
  "numGuesses": 5,
  "id": "request-1"
}
```

Response:

```
Topic: rhasspy/g2p/phonemes
Payload: {
  "wordPhonemes": {
    "example": {
      "phonemes": ["EH G Z AE M P AH L"],
      "guessed": true
    },
    "raspberry": {
      "phonemes": ["R AE S P B EH R IY"],
      "guessed": false
    }
  },
  "id": "request-1"
}
```

### HTTP API

You can also use the HTTP API to look up pronunciations:

```
Endpoint: /api/lookup
Method: POST
Body: {"words": ["example"]}
```

Sources: [docs/reference.md:261-291]()

## Best Practices

When working with custom words in Rhasspy:

1. **Verify pronunciations**: The G2P system may not always generate perfect pronunciations, especially for unusual words or proper nouns. Always verify and adjust them if needed.

2. **Be consistent**: Use the same phoneme set throughout your custom words.

3. **Retrain after changes**: Always retrain Rhasspy after adding or modifying custom words.

4. **Test pronunciations**: Test the recognition of words with unusual pronunciations to ensure they're recognized correctly.

5. **Consider alternative pronunciations**: For words with multiple valid pronunciations, you may want to include different versions on separate lines.

## Troubleshooting

If Rhasspy is not recognizing your custom words correctly:

1. Check that the word is actually in your `custom_words.txt` file
2. Verify the pronunciation using phonemes appropriate for your language
3. Make sure you've retrained Rhasspy after adding the word
4. Try exaggerating the pronunciation slightly if a particular phoneme isn't being recognized
5. For compound words, try adding both the compound form and individual words

Sources: [docs/training.md:359-367](), [docs/reference.md:261-291]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/img/web-advanced.png](docs/img/web-advanced.png)
- [docs/img/web-sentences.png](docs/img/web-sentences.png)
- [docs/img/web-settings.png](docs/img/web-settings.png)
- [docs/img/web-slots.png](docs/img/web-slots.png)
- [docs/img/web-speech.png](docs/img/web-speech.png)
- [docs/img/web-top.png](docs/img/web-top.png)
- [docs/img/web-words.png](docs/img/web-words.png)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/usage.md](docs/usage.md)

</details>



This page documents the various interfaces available for interacting with Rhasspy. Rhasspy provides multiple ways to interact with the system, including a web interface, HTTP API, WebSocket API, and MQTT API. This document explains how each interface works, their technical implementation, and how they connect to the rest of the system.

For information about the communication between Rhasspy services, see [Service Communication](#2.2). For a deeper look at integration with external systems, see [Integration](#7).

## Overview of User Interfaces

Rhasspy provides four main interfaces for interaction:

```mermaid
graph TD
    User(["User"]) --- WebUI["Web Interface"]
    User --- HTTPAPI["HTTP API"]
    User --- WebSocketAPI["WebSocket API"]
    User --- MQTTAPI["MQTT API"]
    
    WebUI --- RhasspyServerHermes["rhasspy-server-hermes"]
    HTTPAPI --- RhasspyServerHermes
    WebSocketAPI --- RhasspyServerHermes
    
    RhasspyServerHermes --- MQTT["MQTT Broker"]
    MQTTAPI --- MQTT
    
    MQTT --- Services["Rhasspy Services"]
```

Each interface serves different use cases:
- **Web Interface**: Browser-based UI for direct human interaction (port 12101)
- **HTTP API**: RESTful API for programmatic access by external applications
- **WebSocket API**: Real-time event streams for dynamic applications
- **MQTT API**: Inter-service communication using the Hermes protocol

The `rhasspy-server-hermes` component implements the web, HTTP, and WebSocket interfaces, while the MQTT API is utilized by various Rhasspy service components for communication.

Sources: [README.md:55-57](). [docs/index.md:58-61]().

## Web Interface

Rhasspy's web interface is built with Alpine.js and accessible at `http://YOUR_SERVER:12101` by default. It provides an intuitive way to configure, test, and manage your voice assistant.

```mermaid
graph TD
    subgraph "Web Interface Structure"
        TopBar["Top Bar"] --> Logo["Rhasspy Logo"]
        TopBar --> Version["Version Number"]
        TopBar --> NavMenu["Navigation Menu"]
        TopBar --> LogButton["Log Button"]
        TopBar --> TrainButton["Train Button"]
        TopBar --> RestartButton["Restart Button"]
        
        WebUI["Main Content"] --> HomePage["Home Page"]
        WebUI --> SentencesPage["Sentences Page"]
        WebUI --> SlotsPage["Slots Page"]
        WebUI --> WordsPage["Words Page"]
        WebUI --> SettingsPage["Settings Page"]
        WebUI --> AdvancedPage["Advanced Page"]
    end
```

### Top Bar

The top bar appears on all pages and provides several global actions:

- **Rhasspy Logo**: Reloads the page
- **Version Number**: Links to the HTTP API test page
- **Navigation Menu**: Dropdown to change pages or access documentation
- **Log Button**: Opens a dialog with log messages
- **Train Button**: Re-trains your profile
- **Restart Button**: Forces Rhasspy to restart

Sources: [docs/usage.md:17-28](), [docs/img/web-top.png]().

### Home Page

The Home page is where you can test voice and text commands:

- **Wake/Listen Button**: Activates the microphone to listen for a voice command
- **Upload Button**: Upload a WAV file containing a voice command
- **Text Input**: Enter a text command for intent recognition
- **Speak Button**: Speak a sentence using text-to-speech

Sources: [docs/usage.md:29-39](), [docs/img/web-speech.png]().

### Sentences Page

The Sentences page lets you add new voice commands using the template syntax:

- Edit the default `sentences.ini` file
- Create additional template files (prefixed by `sentences_dir` in your profile)
- Switch between different template files using a dropdown menu

Sources: [docs/usage.md:40-49]().

### Slots Page

The Slots page allows you to edit your slots lists:

- Edit values for existing slots
- Create new slots (files in your `slots` directory)
- Delete slots by removing all values and saving

Sources: [docs/usage.md:50-59](), [docs/img/web-slots.png]().

### Words Page

The Words page helps you teach Rhasspy how to pronounce new words:

- Look up pronunciations for known words (in your profile's `base_dictionary.txt`)
- Have Rhasspy guess how to pronounce new (unknown) words
- Add new words to your `custom_words.txt` file

Sources: [docs/usage.md:60-70](), [docs/img/web-words.png]().

### Settings Page

The Settings page provides a simplified interface for editing your profile. Rhasspy automatically restarts after saving changes.

Sources: [docs/usage.md:71-76]().

### Advanced Page

The Advanced page offers direct JSON editing of your profile. This gives you complete control but requires more technical knowledge.

Sources: [docs/usage.md:77-83](), [docs/img/web-advanced.png]().

## HTTP API

Rhasspy provides a comprehensive HTTP API for programmatic access to all functionality. The API is documented with OpenAPI 3 (Swagger) and available at `/openapi/` on your Rhasspy server.

```mermaid
graph TD
    subgraph "HTTP API Architecture"
        Client["Client Application"] -- "HTTP Request" --> ServerEndpoints["HTTP Endpoints"]
        ServerEndpoints -- "HTTP Response" --> Client
        
        ServerEndpoints --> ListenEndpoint["/api/listen-for-command"]
        ServerEndpoints --> STTEndpoint["/api/speech-to-text"]
        ServerEndpoints --> TTSEndpoint["/api/text-to-speech"]
        ServerEndpoints --> IntentEndpoint["/api/text-to-intent"]
        ServerEndpoints --> TrainEndpoint["/api/train"]
        ServerEndpoints --> ProfileEndpoint["/api/profile"]
        
        ServerEndpoints -- "MQTT Messages" --> MQTTBroker["MQTT Broker"]
        MQTTBroker -- "MQTT Messages" --> Services["Rhasspy Services"]
    end
```

### Key Endpoints

Here's a table of the most important HTTP API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/listen-for-command` | POST | Start listening for a voice command |
| `/api/speech-to-text` | POST | Convert WAV audio to text |
| `/api/text-to-speech` | POST | Convert text to WAV audio |
| `/api/text-to-intent` | POST | Recognize intent from text |
| `/api/handle-intent` | POST | Handle an intent |
| `/api/train` | POST | Train Rhasspy on your profile |
| `/api/restart` | POST | Restart Rhasspy |
| `/api/sentences` | GET/POST | Get or set sentences |
| `/api/slots` | GET/POST | Get or set slots |
| `/api/custom-words` | GET/POST | Get or set custom word pronunciations |
| `/api/lookup` | POST | Look up word pronunciations |

Sources: [docs/reference.md:450-456](), [docs/usage.md:304-307]().

### Secure HTTPS Access

To access Rhasspy's web interface/API through HTTPS, provide a certificate and key file via command-line parameters:

```bash
<RHASSPY COMMAND> --certfile cert.pem --keyfile key.pem
```

The web interface will then be available at `https://localhost:12101` and WebSocket events at `wss://localhost:12101/api/events/intent`.

Sources: [docs/usage.md:308-321]().

## WebSocket API

Rhasspy provides several WebSocket endpoints for real-time communication, which is particularly useful for creating dynamic integrations with services like Node-RED.

```mermaid
graph TD
    subgraph "WebSocket API Architecture"
        Client["Client Application"] --- WebSocketEndpoints["WebSocket Endpoints"]
        
        WebSocketEndpoints --- IntentWS["/api/events/intent"]
        WebSocketEndpoints --- WakeWS["/api/events/wake"]
        WebSocketEndpoints --- TextWS["/api/events/text"]
        WebSocketEndpoints --- MQTTWS["/api/mqtt"]
        
        IntentWS --- EventSystem["Event System"]
        WakeWS --- EventSystem
        TextWS --- EventSystem
        MQTTWS --- MQTTBroker["MQTT Broker"]
        
        EventSystem --- MQTTBroker
        MQTTBroker --- Services["Rhasspy Services"]
    end
```

### Intent Events

The `/api/events/intent` WebSocket endpoint emits JSON events whenever a voice command is recognized:

```json
{
  "text": "set the bedroom light to red",
  "intent": {
    "name": "ChangeLightColor",
    "confidence": 1
  },
  "entities": [
    {
      "entity": "name",
      "value": "bedroom"
    },
    {
      "entity": "color",
      "value": "red"
    }
  ],
  "slots": {
    "name": "bedroom",
    "color": "red"
  }
}
```

Sources: [docs/usage.md:167-173](), [docs/usage.md:188-216]().

### Wake Events

The `/api/events/wake` WebSocket endpoint emits events when the wake word is detected:

```json
{
    "wakewordId": "default",
    "siteId": "default"
}
```

Sources: [docs/usage.md:219-231]().

### Text Events

The `/api/events/text` WebSocket endpoint emits transcription events:

```json
{
    "text": "text from voice command",
    "wakewordId": "default",
    "siteId": "default"
}
```

Sources: [docs/usage.md:232-244]().

### MQTT WebSocket

The `/api/mqtt` WebSocket endpoint allows you to send and receive MQTT messages:

#### Subscribing to Topics

Send a JSON message to subscribe to MQTT topics:

```json
{
  "type": "subscribe",
  "topic": "the/mqtt/topic"
}
```

#### Receiving Messages

When a message on a subscribed topic is received, you will get a JSON message:

```json
{
  "topic": "/the/mqtt/topic",
  "payload": ...
}
```

#### Publishing Messages

To send a message to all of Rhasspy's services:

```json
{
  "type": "publish",
  "topic": "/the/mqtt/topic",
  "payload": ...
}
```

#### Single Topic

You can connect to `ws://YOUR_SERVER:12101/api/mqtt/<TOPIC>` to receive messages from a single MQTT topic.

Sources: [docs/usage.md:245-296]().

## MQTT API

Rhasspy implements a superset of the Hermes protocol over MQTT for inter-service communication. This API allows both internal components and external systems to communicate with Rhasspy services.

```mermaid
graph TD
    subgraph "MQTT API Architecture"
        MQTTBroker["MQTT Broker"] --- AudioServer["Audio Server Topics"]
        MQTTBroker --- ASR["ASR Topics"]
        MQTTBroker --- NLU["NLU Topics"]
        MQTTBroker --- DialogueManager["Dialogue Manager Topics"]
        MQTTBroker --- TTS["TTS Topics"]
        MQTTBroker --- WakeWord["Wake Word Topics"]
        
        AudioServer --- AudioTopics["hermes/audioServer/..."]
        ASR --- ASRTopics["hermes/asr/..."]
        NLU --- NLUTopics["hermes/nlu/..."]
        DialogueManager --- DialogueTopics["hermes/dialogueManager/..."]
        TTS --- TTSTopics["hermes/tts/..."]
        WakeWord --- WakeTopics["hermes/hotword/..."]
        
        ExternalSystem["External Systems"] --- MQTTBroker
        RhasspyServices["Rhasspy Services"] --- MQTTBroker
    end
```

The MQTT API is organized into several topic groups:

### Audio Server

Messages for audio input and output:

- `hermes/audioServer/<siteId>/audioFrame` - WAV audio chunk from microphone
- `hermes/audioServer/<siteId>/playBytes/<requestId>` - WAV audio to play through speakers
- `hermes/audioServer/<siteId>/playFinished` - Audio playback finished notification

Sources: [docs/reference.md:55-97]().

### Automated Speech Recognition (ASR)

Messages for speech-to-text processing:

- `hermes/asr/toggleOn` - Enable ASR system
- `hermes/asr/toggleOff` - Disable ASR system
- `hermes/asr/startListening` - Start recording voice command
- `hermes/asr/stopListening` - Stop recording
- `hermes/asr/textCaptured` - Transcription result

Sources: [docs/reference.md:119-184]().

### Dialogue Manager

Messages for managing conversation sessions:

- `hermes/dialogueManager/startSession` - Start a new dialogue session
- `hermes/dialogueManager/continueSession` - Continue existing session
- `hermes/dialogueManager/endSession` - End a session
- `hermes/dialogueManager/sessionStarted` - Session has started notification
- `hermes/dialogueManager/sessionEnded` - Session has ended notification
- `hermes/dialogueManager/intentNotRecognized` - Intent recognition failure

Sources: [docs/reference.md:185-260]().

### Natural Language Understanding (NLU)

Messages for intent recognition:

- `hermes/nlu/query` - Recognize intent from text
- `hermes/intent/<intentName>` - Intent recognition result
- `hermes/nlu/intentNotRecognized` - Intent recognition failure

Sources: [docs/reference.md:345-412]().

### Text to Speech (TTS)

Messages for text-to-speech synthesis:

- `hermes/tts/say` - Generate spoken audio for text
- `hermes/tts/sayFinished` - Audio generation complete
- `rhasspy/tts/getVoices` - Request available voices
- `rhasspy/tts/voices` - List of available voices

Sources: [docs/reference.md:414-448]().

### Wake Word Detection

Messages for wake word/hotword detection:

- `hermes/hotword/toggleOn` - Enable hotword detection
- `hermes/hotword/toggleOff` - Disable hotword detection
- `hermes/hotword/<wakewordId>/detected` - Wake word detected
- `rhasspy/hotword/getHotwords` - Request available hotwords
- `rhasspy/hotword/hotwords` - List of available hotwords

Sources: [docs/reference.md:292-333]().

## Command Line Client

A command-line client for the Rhasspy HTTP API is available in the `rhasspy-client` library:

```bash
pip install rhasspy-client
rhasspy-client --help
```

This provides programmatic access to Rhasspy functionality from shell scripts or other command-line environments.

Sources: [docs/usage.md:330-343]().

## Internal vs. External MQTT

Understanding MQTT modes is important when integrating with Rhasspy's interfaces:

### Internal MQTT Mode

When Rhasspy uses internal MQTT (default), a `mosquitto` broker runs on port 12183:

```mermaid
graph TD
    subgraph "Rhasspy Container/Process"
        RhasspyServices["Rhasspy Services"]
        InternalBroker["Internal MQTT Broker (port 12183)"]
        RhasspyServices --- InternalBroker
    end
    
    ExternalTools["External Tools (Node-RED, etc.)"] -- "Connect to port 12183" --> InternalBroker
```

### External MQTT Mode

When configured for external MQTT, Rhasspy connects to your existing broker:

```mermaid
graph TD
    RhasspyServices["Rhasspy Services"] --- ExternalBroker["Your MQTT Broker"]
    OtherDevices["Other Smart Home Devices"] --- ExternalBroker
    HomeAutomation["Home Automation Software"] --- ExternalBroker
```

Sources: [docs/services.md:30-50](), [docs/img/mqtt-internal.svg](), [docs/img/mqtt-external.svg]().

## Authentication and Security

If you need to secure your Rhasspy instance, use HTTPS by providing certificate and key files:

```bash
<RHASSPY COMMAND> --certfile cert.pem --keyfile key.pem
```

For HTTPS, the web interface will be at `https://localhost:12101` and WebSocket endpoints will use the `wss://` protocol prefix.

Sources: [docs/usage.md:308-321]().

Sources: [README.md:55-73](), [docs/index.md:58-75](), [docs/reference.md:41-448](), [docs/usage.md:12-343](), [docs/services.md:1-344]().

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/img/web-advanced.png](docs/img/web-advanced.png)
- [docs/img/web-sentences.png](docs/img/web-sentences.png)
- [docs/img/web-settings.png](docs/img/web-settings.png)
- [docs/img/web-slots.png](docs/img/web-slots.png)
- [docs/img/web-speech.png](docs/img/web-speech.png)
- [docs/img/web-top.png](docs/img/web-top.png)
- [docs/img/web-words.png](docs/img/web-words.png)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/usage.md](docs/usage.md)

</details>



The Rhasspy Web Interface provides a browser-based control panel for configuring, programming, and testing your Rhasspy voice assistant. It allows you to manage all aspects of Rhasspy remotely without needing to directly access configuration files on the device. This page documents the web interface components and functionality. For information about programmatic access to Rhasspy, see [HTTP API](#6.2) and [WebSocket API](#6.3).

## Accessing the Web Interface

The web interface is available by default on port 12101. If running Rhasspy locally, you can access it at:

```
http://localhost:12101
```

If running on a remote device (like a Raspberry Pi), use that device's hostname or IP address:

```
http://raspberrypi.local:12101
```

```mermaid
graph TD
    User(["User with Web Browser"])
    WebUI["Rhasspy Web Interface"]
    Server["rhasspy-server-hermes"]
    MQTT["MQTT Broker"]
    
    User -->|"Access http://host:12101"| WebUI
    WebUI -->|"Renders interface using alpine.js"| User
    WebUI <-->|"API requests"| Server
    Server <-->|"Communicates via MQTT"| MQTT
    
    subgraph "Rhasspy Services"
        MQTT <-->|"Messages"| Services["Rhasspy Components\n(ASR, NLU, TTS, etc.)"]
    end
```

Sources: [README.md:55-59](), [docs/index.md:58-62](), [docs/services.md:52-61]()

## Interface Layout and Components

The web interface consists of several specialized pages accessed through a top navigation bar.

```mermaid
flowchart TB
    subgraph "Rhasspy Web Interface"
        TopBar["Top Bar (Navigation)"]
        
        HomePage["Home Page\n(Test voice commands)"]
        SentencesPage["Sentences Page\n(Define voice commands)"]
        SlotsPage["Slots Page\n(Define slot values)"]
        WordsPage["Words Page\n(Manage pronunciations)"]
        SettingsPage["Settings Page\n(Simplified configuration)"]
        AdvancedPage["Advanced Page\n(JSON configuration)"]
        
        TopBar --> HomePage
        TopBar --> SentencesPage
        TopBar --> SlotsPage
        TopBar --> WordsPage
        TopBar --> SettingsPage
        TopBar --> AdvancedPage
    end
```

Sources: [docs/usage.md:12-84]()

### Top Bar

The top bar provides global controls available on all pages:

| Element | Function |
|---------|----------|
| Rhasspy logo | Reload the current page |
| Version number | Access HTTP API documentation |
| Dropdown menu | Change pages or open documentation |
| Log button (gray) | Open a dialog with log messages |
| Train button (green) | Re-train your profile |
| Restart button (red) | Force Rhasspy to restart |

Sources: [docs/usage.md:15-28](), [docs/img/web-top.png]()

### Home Page

The Home page allows you to test voice commands and text-to-speech functionality:

- **Wake/Listen button**: Activate Rhasspy to listen for a voice command
- **Upload button**: Upload a WAV file containing a voice command
- **Text command field**: Enter a text command for Rhasspy to process
- **Speak button**: Enter text for Rhasspy to speak using text-to-speech

This page is useful for testing your configuration and verifying that voice commands are properly recognized.

Sources: [docs/usage.md:29-38](), [docs/img/web-speech.png]()

### Sentences Page

The Sentences page enables you to add new voice commands using Rhasspy's template syntax:

- Edit `sentences.ini` by default
- Create additional template files (prefixed by `sentences_dir` in your profile)
- Use the dropdown to switch between different template files

Example template syntax:

```
[LightState]
states = (on | off)
turn (<states>){state} [the] light
```

Sources: [docs/usage.md:39-50]()

### Slots Page

The Slots page allows you to manage slot lists, which are used in voice command templates:

- Edit existing slot values (overwrite previous values)
- Create new slots (saved as files in your `slots` directory)
- Delete slots by removing all values and saving

Slots are essential for defining variable parts of voice commands, such as device names, colors, or numbers.

Sources: [docs/usage.md:51-60](), [docs/img/web-slots.png]()

### Words Page

The Words page helps you manage pronunciations for words in your voice commands:

- Look up pronunciations for known words (from your profile's `base_dictionary.txt`)
- Generate guesses for how to pronounce unknown words
- Add new words to your `custom_words.txt` file

This is particularly useful for proper nouns, technical terms, or words with unusual pronunciations.

Sources: [docs/usage.md:61-70](), [docs/img/web-words.png]()

### Settings Page

The Settings page provides a simplified interface for editing your profile configuration:

- Organized interface with categorized settings
- Automatically restarts Rhasspy after saving changes

This page is the recommended way to adjust Rhasspy's configuration for most users.

Sources: [docs/usage.md:71-76]()

### Advanced Page

The Advanced page offers direct editing of your profile's JSON configuration:

- Complete access to all configuration parameters
- Direct JSON editing capability

**Warning**: Entering invalid settings here can prevent Rhasspy from starting properly.

Sources: [docs/usage.md:77-84](), [docs/img/web-advanced.png]()

## Technical Implementation

The web interface is implemented by the [rhasspy-server-hermes](https://github.com/rhasspy/rhasspy-server-hermes) component, which uses:

- [alpine.js](https://github.com/alpinejs/alpine/) for the frontend
- HTTP endpoints for API access
- WebSocket connections for real-time updates

```mermaid
flowchart LR
    subgraph "Web Interface Architecture"
        Browser["Web Browser"]
        AlpineJS["alpine.js Frontend"]
        ServerHermes["rhasspy-server-hermes"]
        HTTPAPI["HTTP API Endpoints"]
        WebSocketAPI["WebSocket API"]
        MQTTClient["MQTT Client"]
        
        Browser <-->|"HTTP/WebSocket"| ServerHermes
        ServerHermes -->|"Serves"| AlpineJS
        ServerHermes -->|"Implements"| HTTPAPI
        ServerHermes -->|"Implements"| WebSocketAPI
        ServerHermes <-->|"Communicates via"| MQTTClient
    end
    
    MQTTClient <-->|"Publishes/Subscribes"| MQTTBroker["MQTT Broker"]
    MQTTBroker <-->|"Messages"| Services["Rhasspy Services"]
```

Sources: [docs/services.md:52-61]()

## Data Flow

The web interface interacts with various Rhasspy components through a combination of HTTP requests, WebSocket connections, and MQTT messages:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Web Interface"
    participant Server as "rhasspy-server-hermes"
    participant MQTT as "MQTT Broker"
    participant ASR as "Speech Recognition"
    participant NLU as "Intent Recognition"
    participant TTS as "Text-to-Speech"
    
    User->>UI: Access web interface
    UI->>Server: Request configuration
    Server->>UI: Return configuration
    
    User->>UI: Press "Wake/Listen" button
    UI->>Server: Send listen command
    Server->>MQTT: Publish hotword detected
    MQTT->>ASR: Start listening message
    
    User->>UI: Speak command
    ASR->>MQTT: Publish transcription
    MQTT->>NLU: Query intent
    NLU->>MQTT: Publish recognized intent
    MQTT->>Server: Intent recognized
    Server->>UI: Update with recognized intent
    UI->>User: Display result
    
    User->>UI: Enter text to speak
    UI->>Server: Send TTS request
    Server->>MQTT: Publish TTS request
    MQTT->>TTS: Generate audio
    TTS->>MQTT: Audio generated
    MQTT->>Server: Play audio
    Server->>UI: Confirm audio played
    UI->>User: Audio playback
```

Sources: [docs/services.md:67-91](), [docs/usage.md:29-38]()

## Common Use Cases

The web interface supports several common user workflows:

1. **Voice Assistant Setup**:
   - Configure audio input/output devices in Settings
   - Train speech recognition and intent models
   - Test wake word detection and voice commands

2. **Voice Command Creation**:
   - Add intent templates in Sentences page
   - Define slot values in Slots page
   - Train the system with the Train button
   - Test commands on the Home page

3. **Pronunciation Management**:
   - Look up word pronunciations on Words page
   - Add custom pronunciations for unusual words
   - Train the system to incorporate new words

4. **System Maintenance**:
   - View logs for troubleshooting
   - Back up/restore configuration
   - Update settings as needed

## Conclusion

The Rhasspy Web Interface provides a comprehensive, user-friendly way to configure and interact with all aspects of your voice assistant. It's designed to make setup and maintenance accessible to users without requiring command-line interaction or direct file editing on the device.

Sources: [README.md:55-59](), [docs/index.md:58-62](), [docs/usage.md:12-84]()

---

# Page: HTTP API

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/img/web-advanced.png](docs/img/web-advanced.png)
- [docs/img/web-sentences.png](docs/img/web-sentences.png)
- [docs/img/web-settings.png](docs/img/web-settings.png)
- [docs/img/web-slots.png](docs/img/web-slots.png)
- [docs/img/web-speech.png](docs/img/web-speech.png)
- [docs/img/web-top.png](docs/img/web-top.png)
- [docs/img/web-words.png](docs/img/web-words.png)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/usage.md](docs/usage.md)

</details>



Rhasspy's HTTP API provides a comprehensive set of endpoints to programmatically interact with the voice assistant. It enables external applications to control Rhasspy, train models, process speech, handle intents, and manage configuration. This document covers the complete HTTP API interface, endpoint functionality, and usage examples.

For information about the WebSocket API, see [Websocket API](#6.3). For MQTT-based integration, see [MQTT API](#6.4).

## Overview

The HTTP API exposes all the functionality available in Rhasspy's web interface through a RESTful interface. This enables automation and integration with external systems without using the graphical interface. The API allows you to:

- Process audio for speech recognition
- Trigger voice command recording
- Manage wake word detection
- Convert text to intents
- Handle recognized intents
- Perform text-to-speech conversion
- Manage profiles and configuration
- Train speech and intent recognition models

```mermaid
graph TD
    subgraph "Rhasspy Architecture"
        WebUI["Web Interface"] --> |"uses"| HTTP_API["HTTP API"]
        HTTP_API --> |"communicates with"| Internal_Services["Rhasspy Services"]
        Internal_Services --> |"uses"| MQTT["MQTT Broker"]
        HTTP_API --> |"publishes/subscribes"| MQTT
    end
    
    subgraph "External Systems"
        Home_Assistant["Home Assistant"] --> |"calls"| HTTP_API
        NodeRED["Node-RED"] --> |"calls"| HTTP_API
        External_Scripts["Custom Scripts"] --> |"calls"| HTTP_API
        Custom_App["Custom Applications"] --> |"calls"| HTTP_API
    end
```

Sources: [README.md:37-38, 55-57, 69-72], [docs/reference.md:450-456]

## Accessing the API

You can access the HTTP API at `http://YOUR_SERVER:12101/api/` (replace with your Rhasspy server address). Visiting `/api/` (note the trailing slash) in your browser provides an interactive documentation page where you can test each endpoint directly.

For programmatic access, you can use any HTTP client library in your preferred programming language. The Rhasspy project also provides the [rhasspy-client](https://pypi.org/project/rhasspy-client/) Python library, which offers a high-level interface to the API.

### HTTPS Support

For secure communication, Rhasspy supports HTTPS. When enabled, access the API at `https://YOUR_SERVER:12101/api/` instead. See [Secure Hosting with HTTPS](#usage-secure-hosting) for configuration details.

Sources: [docs/reference.md:452-456], [docs/usage.md:306-328]

## API Endpoints Structure

The HTTP API is organized into functional groups:

```mermaid
graph TD
    API["HTTP API"] --> Speech["Speech Processing"]
    API --> Intent["Intent Handling"]
    API --> Training["Training"]
    API --> Profile["Profile Management"]
    API --> System["System Management"]
    API --> Words["Custom Words"]
    API --> Events["Events"]
    
    Speech --> S2T["Speech to Text"]
    Speech --> T2S["Text to Speech"]
    Speech --> Listen["Listen Commands"]
    
    Intent --> T2I["Text to Intent"]
    Intent --> HI["Handle Intent"]
    
    subgraph "Endpoints Examples"
        S2T --> |"/api/speech-to-text"| S2T_EP["Convert audio to text"]
        T2S --> |"/api/text-to-speech"| T2S_EP["Convert text to audio"]
        Listen --> |"/api/listen-for-command"| Listen_EP["Trigger voice recording"]
        T2I --> |"/api/text-to-intent"| T2I_EP["Parse intent from text"]
        HI --> |"/api/handle-intent"| HI_EP["Process recognized intent"]
        Training --> |"/api/train"| Train_EP["Train models"]
        Profile --> |"/api/profile"| Profile_EP["Manage settings"]
        System --> |"/api/restart"| System_EP["Control Rhasspy"]
        Words --> |"/api/custom-words"| Words_EP["Manage pronunciations"]
        Events --> |"/api/events/*"| Events_EP["WebSocket endpoints"]
    end
```

Sources: [docs/reference.md:457-490]

## Speech Processing Endpoints

### Speech to Text

- **Endpoint**: `/api/speech-to-text`
- **Method**: POST
- **Description**: Converts audio to text using Rhasspy's speech-to-text system
- **Input**: WAV audio data (16-bit 16kHz mono)
- **Output**: JSON with recognized text
- **Example response**:
  ```json
  {
    "text": "turn on the living room light"
  }
  ```

### Text to Speech

- **Endpoint**: `/api/text-to-speech`
- **Method**: POST
- **Description**: Converts text to speech using the configured text-to-speech system
- **Input**: JSON with text to speak
- **Output**: WAV audio data
- **Example request**:
  ```json
  {
    "text": "The lights have been turned on"
  }
  ```

### Listen for Command

- **Endpoint**: `/api/listen-for-command`
- **Method**: POST
- **Description**: Records audio from the microphone until silence is detected
- **Input**: Optional JSON parameters
- **Output**: JSON with recognition result
- **Example response**:
  ```json
  {
    "text": "turn on the kitchen light",
    "intent": {
      "name": "LightState"
    },
    "slots": {
      "state": "on",
      "location": "kitchen"
    }
  }
  ```

### Listen for Wake Word

- **Endpoint**: `/api/listen-for-wake`
- **Method**: POST
- **Description**: Listens for the wake word and starts recording a voice command when detected
- **Output**: Same as `/api/listen-for-command`

### Play WAV

- **Endpoint**: `/api/play-wav`
- **Method**: POST
- **Description**: Plays WAV data through the configured audio output system
- **Input**: WAV audio data

Sources: [docs/reference.md:457-490], [docs/speech-to-text.md:273-291]

## Intent Handling Endpoints

### Text to Intent

- **Endpoint**: `/api/text-to-intent`
- **Method**: POST
- **Description**: Recognizes an intent from text using the intent recognition system
- **Input**: JSON with text
- **Output**: JSON with recognized intent and slots
- **Example request**:
  ```json
  {
    "text": "turn on the living room light"
  }
  ```
- **Example response**:
  ```json
  {
    "text": "turn on the living room light",
    "intent": {
      "name": "LightState",
      "confidence": 1.0
    },
    "slots": {
      "state": "on",
      "location": "living room"
    }
  }
  ```

### Handle Intent

- **Endpoint**: `/api/handle-intent`
- **Method**: POST
- **Description**: Sends an intent to the intent handling system
- **Input**: JSON with intent data
- **Output**: Optional JSON response
- **Example request**:
  ```json
  {
    "intent": {
      "name": "LightState"
    },
    "slots": {
      "state": "on",
      "location": "kitchen"
    }
  }
  ```

Sources: [docs/reference.md:457-490], [docs/usage.md:87-153]

## Training Endpoints

### Train

- **Endpoint**: `/api/train`
- **Method**: POST
- **Description**: Trains the speech and intent recognition systems with the current profile
- **Output**: JSON with training result
- **Example response**:
  ```json
  {
    "success": true,
    "message": "Training completed successfully"
  }
  ```

Sources: [docs/reference.md:457-490]

## Profile Management Endpoints

### Get/Set Profile

- **Endpoint**: `/api/profile`
- **Method**: GET, POST
- **Description**: Gets or sets profile settings
- **GET Output**: JSON of current profile settings
- **POST Input**: JSON with profile settings to update
- **Example GET response**:
  ```json
  {
    "speech_to_text": {
      "system": "pocketsphinx",
      "pocketsphinx": {
        "acoustic_model": "acoustic_model",
        "dictionary": "dictionary.txt"
      }
    }
  }
  ```

### Download Profile

- **Endpoint**: `/api/download-profile`
- **Method**: GET
- **Description**: Downloads a profile by name
- **Parameters**: `?profile=<profile_name>`
- **Output**: Profile files as a tar.gz file

### Backup Profile

- **Endpoint**: `/api/backup-profile`
- **Method**: GET
- **Description**: Creates a backup of the current profile
- **Output**: Backup as a zip file

Sources: [docs/reference.md:457-490]

## System Management Endpoints

### Reload

- **Endpoint**: `/api/reload`
- **Method**: POST
- **Description**: Reloads the current profile

### Restart

- **Endpoint**: `/api/restart`
- **Method**: POST
- **Description**: Restarts Rhasspy

### Version

- **Endpoint**: `/api/version`
- **Method**: GET
- **Description**: Gets the Rhasspy version
- **Output**: JSON with version information
- **Example response**:
  ```json
  {
    "version": "2.5.0"
  }
  ```

Sources: [docs/reference.md:457-490]

## Custom Words Endpoints

### Custom Words

- **Endpoint**: `/api/custom-words`
- **Method**: GET, POST
- **Description**: Gets or sets custom word pronunciations
- **GET Output**: Text content of custom_words.txt
- **POST Input**: Text content for custom_words.txt

### Lookup

- **Endpoint**: `/api/lookup`
- **Method**: POST
- **Description**: Looks up word pronunciations from the pronunciation dictionary
- **Input**: JSON with words to look up
- **Output**: JSON with pronunciations
- **Example request**:
  ```json
  {
    "words": ["hello", "world"]
  }
  ```
- **Example response**:
  ```json
  {
    "hello": ["HH EH L OW"],
    "world": ["W ER L D"]
  }
  ```

### Pronounce

- **Endpoint**: `/api/pronounce`
- **Method**: POST
- **Description**: Guesses pronunciations for unknown words
- **Input**: JSON with words to pronounce
- **Output**: JSON with pronunciations
- **Example request**:
  ```json
  {
    "words": ["rhasspy"]
  }
  ```
- **Example response**:
  ```json
  {
    "rhasspy": ["R AE S P IY"]
  }
  ```

Sources: [docs/reference.md:457-490]

## Data Flow Through the HTTP API

The following diagram illustrates how data flows through the Rhasspy HTTP API during a typical voice command processing scenario:

```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant API as "HTTP API"
    participant ASR as "Speech Recognition"
    participant NLU as "Intent Recognition"
    participant DM as "Dialogue Manager"
    participant TTS as "Text to Speech"
    
    Client->>API: POST /api/listen-for-command
    API->>ASR: Process audio
    ASR->>API: Return transcription
    API->>NLU: Process text
    NLU->>API: Return intent + slots
    API->>DM: Handle intent
    DM->>TTS: Generate response (if needed)
    TTS->>API: Return audio
    API->>Client: Return complete result
    
    Note over Client,API: Alternative: Text-based Flow
    Client->>API: POST /api/text-to-intent
    API->>NLU: Process text
    NLU->>API: Return intent + slots
    API->>Client: Return result
    Client->>API: POST /api/handle-intent
    API->>DM: Handle intent
    DM->>TTS: Generate response (if needed)
    TTS->>API: Return audio
    API->>Client: Return result
```

Sources: [docs/reference.md:450-490], [docs/services.md:1-14]

## HTTP API Implementation

The HTTP API is implemented by the `rhasspy-server-hermes` component, which handles the routing of requests to the appropriate Rhasspy services:

```mermaid
graph TD
    subgraph "HTTP API Implementation"
        Server["rhasspy-server-hermes"] --> Routes["API Routes"]
        Routes --> |"forwards to"| Services["Rhasspy Services"]
        
        Routes --> Speech_Routes["Speech Processing Routes"]
        Routes --> Intent_Routes["Intent Routes"]
        Routes --> Training_Routes["Training Routes"]
        Routes --> Profile_Routes["Profile Routes"]
        
        Speech_Routes --> |"/api/speech-to-text"| ASR["Speech Recognition Service"]
        Speech_Routes --> |"/api/text-to-speech"| TTS["Text-to-Speech Service"]
        Intent_Routes --> |"/api/text-to-intent"| NLU["Intent Recognition Service"]
        Intent_Routes --> |"/api/handle-intent"| IntentHandler["Intent Handler Service"]
        Training_Routes --> |"/api/train"| Trainer["Training Service"]
    end
    
    subgraph "Communication"
        Services --> |"publishes/subscribes"| MQTT["MQTT Broker"]
        MQTT --> |"messages"| Hermes["Hermes Protocol Messages"]
    end
```

Sources: [docs/services.md:52-61], [README.md:129-134]

## Example API Usage

### Using curl to Control Rhasspy

Here are some examples of how to use the HTTP API with curl:

1. **Get version information**:
   ```bash
   curl -X GET "http://localhost:12101/api/version"
   ```

2. **Convert text to intent**:
   ```bash
   curl -X POST "http://localhost:12101/api/text-to-intent" \
     -H "Content-Type: application/json" \
     -d '{"text": "turn on the kitchen light"}'
   ```

3. **Trigger voice command recording**:
   ```bash
   curl -X POST "http://localhost:12101/api/listen-for-command"
   ```

4. **Convert text to speech**:
   ```bash
   curl -X POST "http://localhost:12101/api/text-to-speech" \
     -H "Content-Type: application/json" \
     -d '{"text": "The lights have been turned on"}' \
     --output speech.wav
   ```

5. **Train Rhasspy**:
   ```bash
   curl -X POST "http://localhost:12101/api/train"
   ```

Sources: [docs/reference.md:450-490], [docs/usage.md:303-306]

## Integrating with Home Automation Systems

### Home Assistant Integration

Rhasspy can communicate with Home Assistant through the HTTP API, specifically for intent handling:

1. **Direct Intent Handling**: Home Assistant processes intents sent to its `/api/intents/handle` endpoint.

2. **Event-Based Integration**: Rhasspy can send events to Home Assistant using the `/api/events` endpoint.

Example Home Assistant configuration:

```yaml
# configuration.yaml
intent:  # Required to enable intent handling
intent_script:
  GetTemperature:  # Intent type
    speech:
      text: "It's currently {{ states.sensor.temperature }} degrees"
```

Sources: [docs/usage.md:85-153]

### Node-RED Integration

While Node-RED often uses WebSockets for real-time communication with Rhasspy, it can also use the HTTP API for various operations:

1. **Process voice commands**: Call `/api/listen-for-command`
2. **Handle text input**: Call `/api/text-to-intent`
3. **Generate speech**: Call `/api/text-to-speech`

Sources: [docs/usage.md:167-175]

## Complete Endpoints Reference

The following table provides a comprehensive reference of all available HTTP API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/custom-words` | GET, POST | Get or set custom word dictionary |
| `/api/backup-profile` | GET | Download profile backup as zip |
| `/api/evaluate` | POST | Test batch recognition with WAV/JSON archive |
| `/api/lookup` | POST | Look up word pronunciations |
| `/api/lookup-ipa` | POST | Look up IPA pronunciations |
| `/api/lookup-phonemes` | POST | Look up phoneme pronunciations |
| `/api/phonemes` | GET | Get phoneme examples |
| `/api/pronounce` | POST | Guess pronunciations for unknown words |
| `/api/profile` | GET, POST | Get or set profile settings |
| `/api/download-profile` | GET | Download a profile by name |
| `/api/reload` | POST | Reload profile settings |
| `/api/restart` | POST | Restart Rhasspy |
| `/api/train` | POST | Train speech/intent recognizers |
| `/api/speech-to-text` | POST | Convert WAV audio to text |
| `/api/text-to-intent` | POST | Recognize intent from text |
| `/api/handle-intent` | POST | Handle a recognized intent |
| `/api/text-to-speech` | POST | Convert text to WAV audio |
| `/api/play-wav` | POST | Play WAV audio |
| `/api/listen-for-command` | POST | Record and process a voice command |
| `/api/listen-for-wake` | POST | Listen for wake word, then command |
| `/api/mqtt` | POST | Publish MQTT message |
| `/api/wait` | GET | Wait for wake word and intent recognition |
| `/api/version` | GET | Get Rhasspy version |

Sources: [docs/reference.md:450-490]

## Security Considerations

### HTTPS Configuration

For secure access to the HTTP API, Rhasspy supports HTTPS:

1. Generate a self-signed certificate:
   ```bash
   openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365
   ```

2. Run Rhasspy with HTTPS enabled:
   ```bash
   <RHASSPY COMMAND> --certfile cert.pem --keyfile key.pem
   ```

3. Access the API at `https://localhost:12101/api/`

For Hass.io, set these options in your configuration:
```json
{
  "ssl": true,
  "certfile": "cert.pem",
  "keyfile": "key.pem"
}
```

Sources: [docs/usage.md:306-328]

## Troubleshooting

If you encounter issues with the HTTP API:

1. **HTTP 400 Errors**: Check request format and parameters.
2. **HTTP 500 Errors**: Check Rhasspy logs for detailed error information.
3. **Connection Errors**: Ensure Rhasspy is running and accessible at the expected address.
4. **CORS Issues**: If accessing from a web application, ensure CORS headers are properly set.

For additional assistance, visit the [Rhasspy community site](https://community.rhasspy.org) or open a GitHub issue.

Sources: [README.md:74-76]

---

# Page: WebSocket API

# WebSocket API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/img/web-advanced.png](docs/img/web-advanced.png)
- [docs/img/web-sentences.png](docs/img/web-sentences.png)
- [docs/img/web-settings.png](docs/img/web-settings.png)
- [docs/img/web-slots.png](docs/img/web-slots.png)
- [docs/img/web-speech.png](docs/img/web-speech.png)
- [docs/img/web-top.png](docs/img/web-top.png)
- [docs/img/web-words.png](docs/img/web-words.png)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/usage.md](docs/usage.md)

</details>



The WebSocket API provides real-time communication channels between Rhasspy and external systems. It enables streaming of events such as intent recognition, wake word detection, and speech transcription, allowing developers to create interactive applications that respond to voice commands. For details about other communication methods, see [HTTP API](#6.2) and [MQTT API](#6.4).

## Overview

Rhasspy's WebSocket API enables real-time, bidirectional communication between Rhasspy and external applications. Unlike the HTTP API which uses request-response patterns, the WebSocket API allows Rhasspy to push events to connected clients as they occur, making it ideal for building responsive voice-controlled applications.

```mermaid
graph TD
    subgraph "Rhasspy System"
        WS["WebSocket Server"]
        IM["Intent Manager"]
        WW["Wake Word Service"]
        ASR["Speech Recognition"]
        MQTT["MQTT Broker"]
    end
    
    subgraph "External Applications"
        NR["Node-RED"]
        HA["Home Assistant"]
        CA["Custom Applications"]
    end
    
    MQTT -->|"Events"| WS
    WS -->|"Intent Events"| NR & HA & CA
    WS -->|"Wake Word Events"| NR & HA & CA
    WS -->|"Transcription Events"| NR & HA & CA
    WS -->|"Raw MQTT Messages"| CA
    
    IM -->|"Intent Recognition"| MQTT
    WW -->|"Wake Word Detection"| MQTT
    ASR -->|"Speech Transcription"| MQTT
```

Sources: [docs/usage.md:175-196](), [docs/index.md:73-75](), [docs/reference.md:6-8]()

## WebSocket Endpoints

Rhasspy provides several WebSocket endpoints, each serving a specific purpose in the voice assistant pipeline:

| Endpoint | Description | Event Format |
|----------|-------------|--------------|
| `/api/events/intent` | Intent recognition events | JSON |
| `/api/events/wake` | Wake word detection events | JSON |
| `/api/events/text` | Speech transcription events | JSON |
| `/api/mqtt` | Raw MQTT message interface | JSON |

Sources: [docs/usage.md:177-185]()

### Connecting to WebSocket Endpoints

WebSocket connections are made to `ws://YOUR_SERVER:12101/<endpoint>` where `<endpoint>` is one of the paths listed above. If you're using HTTPS, replace `ws://` with `wss://`.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant WS as "Rhasspy WebSocket Server"
    participant Services as "Rhasspy Services"
    
    Client->>WS: Connect to ws://server:12101/api/events/intent
    WS-->>Client: Connection Established
    
    Services->>WS: Intent Recognition Event
    WS->>Client: JSON Intent Payload
    
    Services->>WS: Another Intent Event
    WS->>Client: JSON Intent Payload
    
    Note over Client,WS: Connection remains open for future events
```

Sources: [docs/usage.md:187-190](), [docs/usage.md:320-321]()

## Event Types and Payloads

### Intent Events

The intent event WebSocket (`/api/events/intent`) emits JSON events whenever a voice command is recognized. This endpoint is particularly useful for building reactive applications that respond to user commands.

Example payload:

```json
{
  "text": "set the bedroom light to red",
  "intent": {
    "name": "ChangeLightColor",
    "confidence": 1
  },
  "entities": [
    {
      "entity": "name",
      "value": "bedroom"
    },
    {
      "entity": "color",
      "value": "red"
    }
  ],
  "slots": {
    "name": "bedroom",
    "color": "red"
  }
}
```

The payload includes:
- `text`: The transcribed voice command
- `intent`: Information about the recognized intent
- `entities`: List of entity values extracted from the command
- `slots`: The same entity values in a more accessible format

Sources: [docs/usage.md:192-216]()

### Wake Word Events

The wake word event WebSocket (`/api/events/wake`) emits events when the wake word is detected or when Rhasspy is activated via the HTTP API.

Example payload:

```json
{
    "wakewordId": "default",
    "siteId": "default"
}
```

The payload includes:
- `wakewordId`: Identifier for the detected wake word (e.g., "porcupine" for porcupine.ppn)
- `siteId`: The site ID from your MQTT settings

Sources: [docs/usage.md:219-231]()

### Transcription Events

The transcription event WebSocket (`/api/events/text`) provides real-time access to speech-to-text results.

Example payload:

```json
{
    "text": "text from voice command",
    "wakewordId": "default",
    "siteId": "default"
}
```

The payload includes:
- `text`: The transcribed text from the voice command
- `wakewordId`: ID of the wake word that initiated the command
- `siteId`: The site ID from your MQTT settings

Sources: [docs/usage.md:233-241]()

### MQTT Messages

The MQTT WebSocket endpoint (`/api/mqtt`) allows clients to subscribe to and publish MQTT messages, which is the internal communication protocol used by Rhasspy's services.

```mermaid
graph TD
    subgraph "WebSocket API"
        MQTT["MQTT WebSocket Endpoint (/api/mqtt)"]
    end
    
    subgraph "Client Operations"
        SUBSCRIBE["Subscribe Operation"]
        RECEIVE["Receive Messages"]
        PUBLISH["Publish Operation"]
    end
    
    subgraph "Rhasspy Internal"
        BROKER["MQTT Broker"]
        SERVICES["Rhasspy Services"]
    end
    
    SUBSCRIBE -->|"JSON Subscribe Message"| MQTT
    MQTT -->|"Subscribe to Topic"| BROKER
    SERVICES -->|"Send Messages"| BROKER
    BROKER -->|"Forward Messages"| MQTT
    MQTT -->|"JSON Message Payload"| RECEIVE
    PUBLISH -->|"JSON Publish Message"| MQTT
    MQTT -->|"Publish to Topic"| BROKER
    BROKER -->|"Forward to Services"| SERVICES
```

#### Subscribing to Topics

To subscribe to MQTT topics, send a JSON message:

```json
{
  "type": "subscribe",
  "topic": "the/mqtt/topic"
}
```

#### Receiving Messages

When a message on a subscribed topic is received:

```json
{
  "topic": "/the/mqtt/topic",
  "payload": "message content"
}
```

#### Publishing Messages

To publish a message to an MQTT topic:

```json
{
  "type": "publish",
  "topic": "/the/mqtt/topic",
  "payload": "message content"
}
```

#### Single Topic Subscription

For simpler use cases, you can connect directly to `ws://YOUR_SERVER:12101/api/mqtt/<TOPIC>` to subscribe to a single topic.

Sources: [docs/usage.md:243-297]()

## Integration with Node-RED

Rhasspy can integrate seamlessly with Node-RED, a popular flow-based programming tool, through the WebSocket API. This allows for creating sophisticated automation flows triggered by voice commands.

To connect Rhasspy to Node-RED:

1. Add a WebSocket input node in Node-RED
2. Set the path to `ws://<rhasspy>:12101/api/events/intent`
3. Configure the node to receive "entire message"

```mermaid
graph LR
    subgraph "Rhasspy"
        WS["WebSocket Server"]
    end
    
    subgraph "Node-RED"
        WSI["WebSocket In Node"]
        JSON["JSON Node"]
        FUNC["Function Node"]
        OUT["Output Nodes"]
    end
    
    WS -->|"Intent Events"| WSI
    WSI --> JSON
    JSON --> FUNC
    FUNC --> OUT
```

You can then process the received intent events using JSON and function nodes to create responsive automation flows.

Sources: [docs/usage.md:166-173]()

## Security Considerations

When deploying Rhasspy in environments that require secure communications, you can enable HTTPS/WSS (WebSocket Secure) by providing a certificate and key file.

For Docker or virtual environment installations:
```
<RHASSPY COMMAND> --certfile cert.pem --keyfile key.pem
```

This will make the WebSocket endpoints available at `wss://localhost:12101/api/<endpoint>` instead of the non-secure `ws://` variant.

You can generate a self-signed certificate with:
```
openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365
```

Sources: [docs/usage.md:307-327]()

## Practical Applications

The WebSocket API enables various real-time applications:

1. **Voice-controlled home automation** - React immediately to commands like "turn on the lights"
2. **Interactive assistants** - Create applications that provide immediate feedback to user queries
3. **Custom speech interfaces** - Build specialized interfaces for specific domains
4. **Diagnostics and monitoring** - Track wake word detections and transcription quality in real-time
5. **Multi-device coordination** - Synchronize actions across multiple devices based on voice commands

The event-driven nature of WebSockets makes these applications more responsive compared to polling-based HTTP solutions.

Sources: [docs/index.md:35-42](), [docs/usage.md:166-173]()

---

# Page: MQTT API

# MQTT API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)

</details>



This document describes the MQTT API used by Rhasspy for inter-service communication and external system integration. The MQTT API implements a superset of the Hermes protocol (originally developed by Snips.AI) and forms the backbone of Rhasspy's distributed architecture. For information about the HTTP API and WebSocket API, see [HTTP API](#6.2) and [WebSocket API](#6.3) respectively.

## MQTT Configuration Modes

Rhasspy operates in one of two MQTT modes: internal or external.

```mermaid
graph TB
    subgraph "Internal MQTT (Default)"
        RS["Rhasspy Services"]
        MB["Mosquitto Broker<br>(port 12183)"]
        RS <--> MB
    end

    subgraph "External MQTT"
        RS2["Rhasspy Services"]
        EMB["External MQTT Broker<br>(e.g., port 1883)"]
        HA["Home Assistant"]
        NR["Node-RED"]
        OD["Other Devices"]
        
        RS2 <--> EMB
        HA <--> EMB
        NR <--> EMB
        OD <--> EMB
    end
```

### Internal MQTT

In internal mode (the default), Rhasspy starts its own Mosquitto MQTT broker on port 12183. All Rhasspy services connect to this private broker. This mode is suitable for standalone installations.

If you're running Rhasspy in Docker, you need to expose port 12183 with `-p 12183:12183` for external tools to connect to the broker.

### External MQTT

In external mode, Rhasspy connects to an existing MQTT broker on your network. This is useful for integrating with home automation systems like Home Assistant, Node-RED, or other MQTT-enabled services.

Configure external MQTT in your profile:

```json
{
  "mqtt": {
    "enabled": true,
    "host": "external-broker-address",
    "port": 1883,
    "username": "your-username",
    "password": "your-password",
    "site_id": "default"
  }
}
```

Sources: [docs/services.md:29-49](), [docs/reference.md:42-54]()

## MQTT Message Structure

Most MQTT messages in Rhasspy follow a consistent format defined by the Hermes protocol, with Rhasspy-specific extensions.

```mermaid
graph TD
    subgraph "MQTT Message"
        subgraph "Topic"
            P1["Protocol Prefix<br>(hermes/ or rhasspy/)"]
            C["Component<br>(e.g., asr, tts, hotword)"]
            SI["Site ID<br>(e.g., default)"]
            A["Action<br>(e.g., toggleOn, say)"]
            
            P1 --- C
            C --- SI
            SI --- A
        end
        
        subgraph "Payload"
            JSON["JSON Object<br>(most messages)"]
            WAV["Binary WAV Data<br>(audio messages)"]
        end
    end
```

### Topic Structure

Topics generally follow these patterns:
- `hermes/<component>/<action>` - Global actions
- `hermes/<component>/<siteId>/<action>` - Site-specific actions
- `rhasspy/<component>/<action>` - Rhasspy-specific extensions

The `siteId` is typically "default" unless you're running multiple Rhasspy instances.

### Payload Format

Most message payloads are JSON objects, except for these audio-related messages which use binary WAV data:

- `hermes/audioServer/<siteId>/audioFrame` - WAV chunks from microphone
- `hermes/audioServer/<siteId>/playBytes/<requestId>` - WAV audio to play
- `rhasspy/asr/<siteId>/<sessionId>/audioCaptured` - Recorded WAV audio

Sources: [docs/reference.md:42-54](), [docs/services.md:16-25]()

## Core Components and Their MQTT Interfaces

Rhasspy's modular architecture consists of the following services, each with its own MQTT interface:

```mermaid
graph TB
    MQTT["MQTT Broker"]
    
    AS["Audio Server<br>(audio input/output)"]
    WW["Wake Word Detection<br>(hotword detection)"]
    ASR["Speech to Text<br>(ASR)"]
    NLU["Intent Recognition<br>(NLU)"]
    DM["Dialogue Manager<br>(conversation flow)"]
    TTS["Text to Speech<br>(TTS)"]
    
    AS <--> MQTT
    WW <--> MQTT
    ASR <--> MQTT
    NLU <--> MQTT
    DM <--> MQTT
    TTS <--> MQTT
    
    AS -- "audio frames" --> WW
    WW -- "hotword detected" --> DM
    DM -- "start listening" --> ASR
    ASR -- "text captured" --> NLU
    NLU -- "intent recognized" --> DM
    DM -- "say text" --> TTS
    TTS -- "play audio" --> AS
```

Sources: [docs/services.md:1-14](), [docs/reference.md:42-54]()

## Audio Server

The Audio Server handles recording from microphones and playing audio through speakers.

| Topic | Direction | Description |
|-------|-----------|-------------|
| `hermes/audioServer/<siteId>/audioFrame` | Output | Microphone audio chunk (WAV binary) |
| `hermes/audioServer/<siteId>/playBytes/<requestId>` | Input | Play audio data (WAV binary) |
| `hermes/audioServer/<siteId>/playFinished` | Output | Audio finished playing |
| `hermes/audioServer/toggleOn` | Input | Enable audio output |
| `hermes/audioServer/toggleOff` | Input | Disable audio output |
| `rhasspy/audioServer/getDevices` | Input | Request available audio devices |
| `rhasspy/audioServer/devices` | Output | List of available audio devices |
| `rhasspy/audioServer/setVolume` | Input | Set volume level |

Sources: [docs/reference.md:55-118](), [docs/services.md:92-116]()

## Wake Word Detection

Wake Word Detection listens for specific trigger phrases (e.g., "Hey Rhasspy") to activate the voice assistant.

| Topic | Direction | Description |
|-------|-----------|-------------|
| `hermes/hotword/toggleOn` | Input | Enable wake word detection |
| `hermes/hotword/toggleOff` | Input | Disable wake word detection |
| `hermes/hotword/<wakewordId>/detected` | Output | Wake word detected event |
| `rhasspy/hotword/getHotwords` | Input | Request available wake words |
| `rhasspy/hotword/hotwords` | Output | List of available wake words |
| `hermes/error/hotword` | Output | Error in wake word system |

### Wake Word Detection Flow

```mermaid
sequenceDiagram
    participant AS as Audio Server
    participant WW as Wake Word Detection
    participant DM as Dialogue Manager
    
    AS->>WW: hermes/audioServer/<siteId>/audioFrame
    Note over WW: Processes audio frames<br>looking for wake word
    WW->>DM: hermes/hotword/<wakewordId>/detected
    Note over DM: Starts a new dialogue session
```

Sources: [docs/reference.md:292-333](), [docs/services.md:117-151]()

## Speech to Text

Speech to Text (ASR) converts spoken audio into text transcriptions.

| Topic | Direction | Description |
|-------|-----------|-------------|
| `hermes/asr/toggleOn` | Input | Enable ASR system |
| `hermes/asr/toggleOff` | Input | Disable ASR system |
| `hermes/asr/startListening` | Input | Start recording/transcribing |
| `hermes/asr/stopListening` | Input | Stop recording |
| `hermes/asr/textCaptured` | Output | Transcription result |
| `hermes/error/asr` | Output | Error in ASR system |
| `rhasspy/asr/<siteId>/train` | Input | Train ASR system |
| `rhasspy/asr/<siteId>/trainSuccess` | Output | ASR training succeeded |
| `rhasspy/asr/<siteId>/<sessionId>/audioCaptured` | Output | Audio from voice command |
| `rhasspy/g2p/pronounce` | Input | Get word pronunciations |
| `rhasspy/g2p/phonemes` | Output | Word pronunciation results |

### Speech to Text Flow

```mermaid
sequenceDiagram
    participant DM as Dialogue Manager
    participant AS as Audio Server
    participant ASR as Speech to Text
    participant NLU as Intent Recognition
    
    DM->>ASR: hermes/asr/startListening
    AS->>ASR: hermes/audioServer/<siteId>/audioFrame
    Note over ASR: Records and processes audio
    Note over ASR: Detects silence at end of command
    ASR->>NLU: hermes/asr/textCaptured
    ASR->>DM: rhasspy/asr/<siteId>/<sessionId>/audioCaptured
```

Sources: [docs/reference.md:119-186](), [docs/services.md:152-200]()

## Intent Recognition

Intent Recognition (NLU) converts text to structured intents with slots.

| Topic | Direction | Description |
|-------|-----------|-------------|
| `hermes/nlu/query` | Input | Request intent recognition |
| `hermes/intent/<intentName>` | Output | Intent recognized |
| `hermes/nlu/intentNotRecognized` | Output | Intent not recognized |
| `hermes/error/nlu` | Output | Error in NLU system |
| `rhasspy/nlu/<siteId>/train` | Input | Train NLU system |
| `rhasspy/nlu/<siteId>/trainSuccess` | Output | NLU training succeeded |

### Intent Recognition Flow

```mermaid
sequenceDiagram
    participant ASR as Speech to Text
    participant NLU as Intent Recognition
    participant DM as Dialogue Manager
    
    ASR->>NLU: hermes/asr/textCaptured
    NLU->>NLU: hermes/nlu/query (internal)
    Note over NLU: Processes text to identify intent
    alt Intent Recognized
        NLU->>DM: hermes/intent/<intentName>
    else Intent Not Recognized
        NLU->>DM: hermes/nlu/intentNotRecognized
    end
```

Sources: [docs/reference.md:345-411](), [docs/services.md:201-234]()

## Dialogue Manager

The Dialogue Manager coordinates the conversation flow between the user and Rhasspy.

| Topic | Direction | Description |
|-------|-----------|-------------|
| `hermes/dialogueManager/startSession` | Input | Start a new session |
| `hermes/dialogueManager/continueSession` | Input | Continue an existing session |
| `hermes/dialogueManager/endSession` | Input | End an existing session |
| `hermes/dialogueManager/sessionStarted` | Output | New session has started |
| `hermes/dialogueManager/sessionQueued` | Output | Session has been queued |
| `hermes/dialogueManager/sessionEnded` | Output | Session has terminated |
| `hermes/dialogueManager/intentNotRecognized` | Output | Voice command not recognized |
| `hermes/dialogueManager/configure` | Input | Set default intent filter |
| `hermes/error/dialogueManager` | Output | Error in dialogue manager |

### Dialogue Session Flow

```mermaid
sequenceDiagram
    participant WW as Wake Word Detection
    participant DM as Dialogue Manager
    participant ASR as Speech to Text
    participant NLU as Intent Recognition
    participant TTS as Text to Speech
    
    WW->>DM: hermes/hotword/<wakewordId>/detected
    DM->>DM: hermes/dialogueManager/startSession (internal)
    DM->>ASR: hermes/asr/startListening
    DM->>DM: hermes/dialogueManager/sessionStarted (internal)
    ASR->>NLU: hermes/asr/textCaptured
    NLU->>DM: hermes/intent/<intentName>
    DM->>DM: hermes/dialogueManager/endSession (internal)
    DM->>DM: hermes/dialogueManager/sessionEnded (internal)
    DM->>TTS: hermes/tts/say
```

Sources: [docs/reference.md:185-260](), [docs/services.md:62-91]()

## Text to Speech

Text to Speech converts text to spoken audio output.

| Topic | Direction | Description |
|-------|-----------|-------------|
| `hermes/tts/say` | Input | Generate spoken audio for text |
| `hermes/tts/sayFinished` | Output | TTS has finished speaking |
| `hermes/error/tts` | Output | Error in TTS system |
| `rhasspy/tts/getVoices` | Input | Request available TTS voices |
| `rhasspy/tts/voices` | Output | List of available TTS voices |

Sources: [docs/reference.md:413-443](), [docs/services.md:261-293]()

## Complete Voice Interaction Flow

Here's a complete flow of MQTT messages during a typical voice interaction with Rhasspy:

```mermaid
sequenceDiagram
    participant AS as Audio Server
    participant WW as Wake Word
    participant DM as Dialogue Manager
    participant ASR as Speech to Text
    participant NLU as Intent Recognition
    participant IH as Intent Handler
    participant TTS as Text to Speech
    
    AS->>WW: hermes/audioServer/<siteId>/audioFrame
    WW->>DM: hermes/hotword/<wakewordId>/detected
    DM->>DM: hermes/dialogueManager/startSession
    DM->>DM: hermes/dialogueManager/sessionStarted
    DM->>ASR: hermes/asr/startListening
    AS->>ASR: hermes/audioServer/<siteId>/audioFrame
    Note over ASR: User speaks command
    Note over ASR: Silence detected
    ASR->>DM: hermes/asr/textCaptured
    DM->>NLU: hermes/nlu/query
    NLU->>DM: hermes/intent/<intentName>
    DM->>IH: hermes/intent/<intentName>
    IH->>TTS: hermes/tts/say
    TTS->>AS: hermes/audioServer/<siteId>/playBytes/<requestId>
    TTS->>DM: hermes/tts/sayFinished
    AS->>DM: hermes/audioServer/<siteId>/playFinished
    DM->>DM: hermes/dialogueManager/sessionEnded
```

Sources: [docs/reference.md:42-440](), [docs/services.md:1-321]()

## Debugging MQTT Communication

To debug MQTT communication in Rhasspy:

1. Subscribe to all messages using the Mosquitto client tools:

```bash
# For internal MQTT broker (port 12183)
mosquitto_sub -h localhost -p 12183 -t 'hermes/#' -v

# For external MQTT broker
mosquitto_sub -h your-broker -p 1883 -t 'hermes/#' -v
```

2. Check for connection problems in the Rhasspy web interface under the "Settings" tab

3. Look for error messages published to these topics:
   - `hermes/error/asr`
   - `hermes/error/hotword`
   - `hermes/error/nlu`
   - `hermes/error/dialogueManager`
   - `hermes/error/tts`
   - `hermes/error/audioServer/play`
   - `hermes/error/audioServer/record`

Sources: [docs/reference.md:42-54](), [docs/services.md:29-49]()

---

# Page: Integration

# Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [examples/homeassistant/config/automations.yaml](examples/homeassistant/config/automations.yaml)
- [examples/homeassistant/config/configuration.yaml](examples/homeassistant/config/configuration.yaml)
- [examples/homeassistant/config/groups.yaml](examples/homeassistant/config/groups.yaml)
- [examples/homeassistant/config/scenes.yaml](examples/homeassistant/config/scenes.yaml)
- [examples/homeassistant/config/scripts.yaml](examples/homeassistant/config/scripts.yaml)
- [examples/homeassistant/config/secrets.yaml](examples/homeassistant/config/secrets.yaml)
- [examples/homeassistant/docker-compose.yml](examples/homeassistant/docker-compose.yml)
- [examples/homeassistant/profile/sentences.ini](examples/homeassistant/profile/sentences.ini)
- [examples/homeassistant/profile/slot_programs/hass/entities](examples/homeassistant/profile/slot_programs/hass/entities)
- [examples/homeassistant/profile/slots/hass/colors](examples/homeassistant/profile/slots/hass/colors)

</details>



This page documents the methods and configurations for integrating Rhasspy with external home automation systems and services. Integration refers to the process of sending recognized intents from Rhasspy to external systems that can perform actions based on voice commands, and potentially receiving responses back.

For information on adding new voice commands in Rhasspy, see the [Training page](#5.1). For details on setting up Rhasspy in a distributed environment, see the [Multiple Instances](#8.1) and [Master/Satellite Setup](#8.2) pages.

## Integration Methods

Rhasspy offers multiple ways to connect with external systems:

| Method | Description | Best For |
|--------|-------------|----------|
| MQTT | Primary method using Hermes protocol messages | Home Assistant, Node-RED, multi-site setups |
| HTTP API | RESTful endpoints for various operations | Custom applications, web services |
| WebSocket API | Real-time event streaming | Interactive UIs, real-time dashboards |

### MQTT Integration

MQTT is the primary communication protocol used by Rhasspy, both internally between its components and externally with other systems. Rhasspy implements a superset of the Hermes protocol originally developed for Snips.AI.

#### MQTT Modes

Rhasspy can operate in two MQTT modes:

```mermaid
graph TD
    subgraph "Internal MQTT Mode"
        RI["Rhasspy Internal Services"] <--> IB["Internal MQTT Broker (port 12183)"]
        EC["External Clients"] --> IB
    end
    
    subgraph "External MQTT Mode"
        RE["Rhasspy Services"] <--> EB["External MQTT Broker"]
        HA["Home Assistant"] <--> EB
        NR["Node-RED"] <--> EB
        OS["Other Systems"] <--> EB
    end
```

In **Internal MQTT Mode** (default), Rhasspy starts its own MQTT broker on port 12183. In **External MQTT Mode**, Rhasspy connects to your existing MQTT broker.

Sources: [docs/services.md:30-48]()

#### Key MQTT Topics for Integration

| Topic Pattern | Description | Payload |
|---------------|-------------|---------|
| `hermes/intent/<intentName>` | Published when an intent is recognized | JSON with intent data and slots |
| `hermes/tts/say` | Request Rhasspy to speak text | JSON with text to speak |
| `hermes/dialogueManager/startSession` | Start a new dialogue session | JSON with session initialization |
| `hermes/audioServer/<siteId>/playBytes/<requestId>` | Play audio | Binary WAV data |

Sources: [docs/reference.md:358-378](), [docs/reference.md:415-431]()

### HTTP API

For systems that don't support MQTT, Rhasspy provides a comprehensive HTTP API.

Key endpoints include:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/text-to-intent` | POST | Convert text to an intent |
| `/api/speech-to-intent` | POST | Convert speech to an intent |
| `/api/handle-intent` | POST | Handle an intent externally |
| `/api/text-to-speech` | POST | Generate speech from text |
| `/api/play-wav` | POST | Play WAV audio |

Sources: [docs/reference.md:452-455]()

### WebSocket API

For real-time communication, Rhasspy provides WebSocket endpoints:

| Endpoint | Description |
|----------|-------------|
| `/api/events/intent` | Receive recognized intents |
| `/api/events/wake` | Receive wake word detections |
| `/api/events/text` | Receive transcribed text |

Sources: [docs/reference.md:455-456]()

## Voice Command to System Action Flow

The following diagram shows the complete flow from a voice command to an action in an external system, with the actual Rhasspy components and message formats:

```mermaid
graph TD
    User["User"] -- "Voice Command" --> Wake["Wake Word Detection\n(rhasspy-wake-*-hermes)"]
    Wake -- "hermes/hotword/{wakewordId}/detected" --> Dialog["Dialogue Manager\n(rhasspy-dialogue-hermes)"]
    Dialog -- "hermes/asr/startListening" --> ASR["Speech Recognition\n(rhasspy-asr-*-hermes)"]
    ASR -- "hermes/asr/textCaptured" --> Dialog
    Dialog -- "hermes/nlu/query" --> NLU["Intent Recognition\n(rhasspy-nlu-hermes)"]
    NLU -- "hermes/intent/{intentName}" --> IntentHandler["Intent Handler\n(Multiple options)"]
    
    subgraph "Intent Handling Options"
        HA["Home Assistant Handler\n(rhasspy-homeassistant-hermes)"]
        RemoteHTTP["Remote HTTP Handler\n(rhasspy-remote-http-hermes)"]
        MQTTClient["External MQTT Client\n(e.g., Node-RED)"]
    end
    
    IntentHandler --> HA
    IntentHandler --> RemoteHTTP
    IntentHandler --> MQTTClient
    
    HA -- "HTTP API Call" --> HomeAssistant["Home Assistant API"]
    RemoteHTTP -- "HTTP POST" --> ExternalServer["External Web Server"]
    MQTTClient -- "Custom Actions" --> Devices["Smart Devices/Services"]
    
    HomeAssistant -- "Response" --> HA
    ExternalServer -- "Response" --> RemoteHTTP
    
    HA -- "hermes/tts/say" --> TTS["Text-to-Speech\n(rhasspy-tts-*-hermes)"]
    RemoteHTTP -- "hermes/tts/say" --> TTS
    MQTTClient -- "hermes/tts/say" --> TTS
    
    TTS -- "hermes/audioServer/{siteId}/playBytes/{requestId}" --> Audio["Audio Output\n(rhasspy-speakers-cli-hermes)"]
    Audio -- "Audio Response" --> User
```

Sources: [docs/services.md:1-321](), [docs/reference.md:43-437]()

## Home Assistant Integration

Rhasspy has specialized integration with Home Assistant, a popular open-source home automation platform.

### Configuration

1. In Rhasspy's settings, go to the "Home Assistant" section and configure:
   - URL: The URL of your Home Assistant server
   - Access Token: A long-lived access token
   - Event Type: The event type to be used (default: `rhasspy_intent`)

2. In Home Assistant's `configuration.yaml`, enable the intent component:
   ```yaml
   intent:
   ```

Sources: [examples/homeassistant/config/configuration.yaml:9-10]()

### Entity Discovery

Rhasspy can discover Home Assistant entities using slot programs:

```ini
[HassTurnOn]
lights = $hass/entities,light
switches = $hass/entities,switch
entities = <lights> | <switches>
turn on [the] (<entities>){name}
```

The script `$hass/entities,light` extracts light entities from Home Assistant:

1. Reads the Home Assistant URL and access token from Rhasspy's profile
2. Makes an HTTP request to `<hass_url>/api/states`
3. Filters entities by domain (e.g., "light")
4. Returns the friendly names of matching entities

Sources: [examples/homeassistant/profile/sentences.ini:1-6](), [examples/homeassistant/profile/slot_programs/hass/entities:1-65]()

### Intent Handling Flow

When a voice command is recognized:

```mermaid
graph TD
    RhasspyNLU["NLU Module\n(rhasspy-nlu-hermes)"] -- "hermes/intent/HassTurnOn\n(JSON with intent data)" --> HAIntentHandler["Home Assistant Intent Handler\n(rhasspy-homeassistant-hermes)"]
    
    HassTurnOn["JSON Payload:\n{\n  'input': 'turn on kitchen light',\n  'intent': {\n    'intentName': 'HassTurnOn',\n    'confidenceScore': 1.0\n  },\n  'slots': [\n    {\n      'entity': 'name',\n      'slotName': 'name',\n      'value': {'value': 'kitchen light'}\n    }\n  ]\n}"] -- "Parsed by" --> HAIntentHandler
    
    HAIntentHandler -- "HTTP POST\n/api/services/light/turn_on\n{'entity_id': 'light.kitchen'}" --> HomeAssistant["Home Assistant API"]
    
    HomeAssistant -- "Response" --> HAIntentHandler
    
    HAIntentHandler -- "hermes/tts/say\n{'text': 'Turned on kitchen light'}" --> TTS["Text-to-Speech Module\n(rhasspy-tts-*-hermes)"]
    
    TTS -- "hermes/audioServer/default/playBytes/{id}\n(WAV audio data)" --> AudioOutput["Audio Output\n(rhasspy-speakers-cli-hermes)"]
```

Sources: [docs/reference.md:358-383](), [docs/services.md:242-246]()

## Node-RED Integration

Node-RED is a flow-based programming tool that can integrate with Rhasspy through MQTT.

### Setting Up Node-RED with Rhasspy

1. Install the MQTT nodes in Node-RED
2. Configure an MQTT in node to subscribe to `hermes/intent/#`
3. Process the JSON payload in a function node
4. Take actions based on the intent and slots
5. Optionally send a response with an MQTT out node to `hermes/tts/say`

```mermaid
graph TD
    subgraph "Rhasspy MQTT Topics"
        Intent["hermes/intent/{intentName}\n(JSON intent data)"]
        TTSSay["hermes/tts/say\n(JSON with text to speak)"]
    end
    
    subgraph "Node-RED Flow Components"
        MQTTIn["MQTT In Node\nTopic: hermes/intent/#"]
        Function["Function Node\nParse intent and extract slots"]
        Control["Service/Function Nodes\nPerform actions"]
        Response["Function Node\nCreate response text"]
        MQTTOut["MQTT Out Node\nTopic: hermes/tts/say"]
    end
    
    Intent --> MQTTIn
    MQTTIn --> Function
    Function --> Control
    Control --> Response
    Response --> MQTTOut
    MQTTOut --> TTSSay
```

Sources: [docs/reference.md:5-12](), [README.md:9-10](), [README.md:21-33]()

### Example Node-RED Flow for Light Control

```javascript
// Function Node: Parse Intent
const intent = msg.payload;
// Extract slots
const entityName = intent.slots.find(s => s.slotName === "name").value.value;
const state = intent.intent.intentName === "HassTurnOn" ? "on" : "off";
// Pass to next node
return {
    payload: {
        entity_id: `light.${entityName.replace(" ", "_").toLowerCase()}`,
        state: state
    }
};

// Function Node: Create Response
return {
    topic: "hermes/tts/say",
    payload: {
        text: `I've turned ${state} the ${entityName}`,
        siteId: "default"
    }
};
```

Sources: [README.md:21-33]()

## Multi-Site Architecture

Rhasspy supports a distributed setup with a base station and satellites.

```mermaid
graph TD
    subgraph "Base Station"
        BaseASR["Speech Recognition\n(rhasspy-asr-*-hermes)"] <--> BaseMQTT["MQTT Broker"]
        BaseNLU["Intent Recognition\n(rhasspy-nlu-hermes)"] <--> BaseMQTT
        BaseIntent["Intent Handler\n(rhasspy-homeassistant-hermes)"] <--> BaseMQTT
        BaseTTS["Text-to-Speech\n(rhasspy-tts-*-hermes)"] <--> BaseMQTT
    end
    
    subgraph "Satellite 1 (siteId: satellite1)"
        Sat1Wake["Wake Word Detection\n(rhasspy-wake-*-hermes)"] <--> Sat1Audio["Audio I/O\n(rhasspy-microphone/speakers-*-hermes)"]
        Sat1Audio -- "hermes/audioServer/satellite1/audioFrame" --> BaseMQTT
        Sat1Wake -- "hermes/hotword/{wakewordId}/detected" --> BaseMQTT
        BaseMQTT -- "hermes/audioServer/satellite1/playBytes/{id}" --> Sat1Audio
    end
    
    BaseMQTT <--> ExternalSystems["Home Automation Systems\n(Home Assistant, Node-RED, etc.)"]
```

Sources: [docs/services.md:293-321]()

## HTTP and WebSocket Integration

If you prefer HTTP or WebSocket integration:

### HTTP Example

```bash
# Converting text to intent
curl -X POST "http://localhost:12101/api/text-to-intent" \
     -H "Content-Type: application/json" \
     -d '{"text": "turn on the kitchen light"}'

# Response:
# {
#   "intent": {
#     "name": "HassTurnOn",
#     "confidence": 1.0
#   },
#   "slots": [
#     {
#       "entity": "name",
#       "value": "kitchen light"
#     }
#   ]
# }
```

### WebSocket Example

```javascript
// Connect to the intent events WebSocket
const ws = new WebSocket('ws://localhost:12101/api/events/intent');

// Handle incoming intents
ws.onmessage = function(event) {
    const intent = JSON.parse(event.data);
    console.log('Received intent:', intent.name);
    
    // Process slots
    intent.slots.forEach(slot => {
        console.log(`Slot ${slot.name}: ${slot.value}`);
    });
    
    // Take action based on the intent
    if (intent.name === 'HassTurnOn') {
        const deviceName = intent.slots.find(s => s.name === 'name').value;
        // Control device here...
    }
};
```

Sources: [docs/reference.md:452-456]()

## Other Integration Systems

Rhasspy can also integrate with:

- **Jeedom**: Through MQTT or HTTP
- **OpenHAB**: Through MQTT or HTTP
- **Custom systems**: Using any of the integration methods

Sources: [README.md:8-11]()

## Advanced Integration Topics

### Custom Intent Handling

You can implement your own intent handler by:
1. Subscribing to `hermes/intent/#` MQTT topics
2. Processing the intent JSON
3. Taking appropriate actions
4. Optionally sending responses via `hermes/tts/say`

### Dialogue Management

For multi-turn dialogues:
1. Handle an intent with `hermes/dialogueManager/continueSession` instead of ending it
2. Set `intentFilter` to specify which intents to listen for next
3. Process the follow-up intent when received

Sources: [docs/reference.md:218-230]()

## Troubleshooting

Common integration issues and solutions:

1. **MQTT Connection Problems**:
   - Check broker address and port
   - Verify credentials if authentication is enabled
   - Ensure firewall allows MQTT traffic

2. **Intent Recognized But No Action**:
   - Check MQTT subscriptions in your integration
   - Verify the payload format matches what your system expects

3. **Response Not Spoken**:
   - Check TTS configuration
   - Verify audio output settings

Sources: [docs/services.md:30-48]()

---

# Page: Home Assistant Integration

# Home Assistant Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/audio-output.md](docs/audio-output.md)
- [docs/index.md](docs/index.md)
- [docs/intent-handling.md](docs/intent-handling.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [examples/homeassistant/config/automations.yaml](examples/homeassistant/config/automations.yaml)
- [examples/homeassistant/config/configuration.yaml](examples/homeassistant/config/configuration.yaml)
- [examples/homeassistant/config/groups.yaml](examples/homeassistant/config/groups.yaml)
- [examples/homeassistant/config/scenes.yaml](examples/homeassistant/config/scenes.yaml)
- [examples/homeassistant/config/scripts.yaml](examples/homeassistant/config/scripts.yaml)
- [examples/homeassistant/config/secrets.yaml](examples/homeassistant/config/secrets.yaml)
- [examples/homeassistant/docker-compose.yml](examples/homeassistant/docker-compose.yml)
- [examples/homeassistant/profile/sentences.ini](examples/homeassistant/profile/sentences.ini)
- [examples/homeassistant/profile/slot_programs/hass/entities](examples/homeassistant/profile/slot_programs/hass/entities)
- [examples/homeassistant/profile/slots/hass/colors](examples/homeassistant/profile/slots/hass/colors)

</details>



This document details how Rhasspy integrates with Home Assistant to handle voice commands and trigger actions in a smart home environment. The integration enables users to control Home Assistant entities (like lights, switches, covers) using voice commands processed by Rhasspy. For information about general intent handling, see [Intent Handling](#4.6). For detailed information on MQTT communication used by this integration, see [MQTT API](#6.4).

## Integration Architecture

Rhasspy integrates with Home Assistant through multiple methods, providing flexibility for different setups and use cases.

### Communication Flow Diagram

```mermaid
graph TB
    User(["User"]) -- "Voice Command" --> WW["Wake Word Detection"]
    WW --> ASR["Speech to Text"]
    ASR --> NLU["Intent Recognition"]
    NLU --> Handler["Intent Handler (rhasspy-homeassistant-hermes)"]
    
    subgraph "Home Assistant"
        IntentAPI["Intent API"]
        EventAPI["Event API"]
        MQTT["MQTT/Snips Integration"]
        
        IntentAPI --> Actions["Home Assistant Actions"]
        EventAPI --> Automations["Automations"]
        MQTT --> Scripts["Intent Scripts"]
    end
    
    Handler -- "HTTP Intent" --> IntentAPI
    Handler -- "HTTP Event" --> EventAPI
    Handler -- "MQTT Message" --> MQTT
    
    Actions --> Devices["Smart Home Devices"]
    Automations --> Devices
    Scripts --> Devices
```

Sources: [docs/intent-handling.md:16-36](), [README.md:7-8]()

## Configuration

### Basic Configuration

To enable Home Assistant integration in Rhasspy, modify your profile configuration:

```json
"handle": {
  "system": "hass"
},

"home_assistant": {
  "access_token": "",
  "api_password": "",
  "event_type_format": "rhasspy_{0}",
  "url": "http://hassio/homeassistant/"
}
```

Key settings:
- `handle.system`: Set to "hass" to use Home Assistant for intent handling
- `home_assistant.url`: URL of your Home Assistant instance
- `home_assistant.access_token`: Long-lived access token for authentication
- `home_assistant.event_type_format`: Format string for event names

Sources: [docs/intent-handling.md:18-36]()

### Authentication

Authentication depends on your deployment method:

1. **Hass.io Add-on**: Access token is automatically provided
2. **Standalone Rhasspy**: Generate a long-lived access token in Home Assistant and add it to your profile

### Self-Signed Certificates

If your Home Assistant instance uses a self-signed certificate, add these settings:

```json
"home_assistant": {
  ...
  "pem_file": "/path/to/certfile",
  "key_file": "/path/to/keyfile"
}
```

Sources: [docs/intent-handling.md:117-135]()

## Intent Handling Methods

Rhasspy can communicate with Home Assistant in three different ways:

### 1. Home Assistant Intent API

Direct integration with Home Assistant's intent system.

**Home Assistant Configuration**:
```yaml
intent:

intent_script:
  ChangeLightColor:
    action:
      service: light.turn_on
      data:
        entity_id: "light.{{ name }}"
        color_name: "{{ color }}"
```

This method allows Home Assistant to directly process intents from Rhasspy and execute appropriate actions.

Sources: [docs/intent-handling.md:40-57](), [examples/homeassistant/config/configuration.yaml:9-10]()

### 2. Home Assistant Events

Rhasspy sends events that trigger Home Assistant automations.

When an intent named `ChangeLightColor` is recognized, Rhasspy sends an event named `rhasspy_ChangeLightColor` to Home Assistant with slot data as payload:

```json
{
  "name": "bedroom light",
  "color": "blue",
  "_text": "set the bedroom light to blue",
  "_raw_text": "set the bedroom light to blue",
  "_intent": {
    "name": "ChangeLightColor",
    "confidence": 1.0
  }
}
```

**Home Assistant Automation**:
```yaml
- alias: "Change light color"
  trigger:
    platform: event
    event_type: rhasspy_ChangeLightColor
  action:
    service: light.turn_on
    data_template:
      entity_id: "light.{{ trigger.event.data.name }}"
      color_name: "{{ trigger.event.data.color }}"
```

Sources: [docs/intent-handling.md:58-96]()

### 3. MQTT with Snips Integration

Rhasspy publishes intents over MQTT using the Hermes protocol, compatible with Home Assistant's Snips integration.

**Home Assistant Configuration**:
```yaml
snips:

intent_script:
  ChangeLightColor:
    action:
      service: light.turn_on
      data_template:
        entity_id: "light.{{ name }}"
        color_name: "{{ color }}"
```

Sources: [docs/intent-handling.md:101-114]()

## Voice Command to Home Assistant Flow

```mermaid
sequenceDiagram
    participant User
    participant Rhasspy
    participant HAHandler as "rhasspy-homeassistant-hermes"
    participant HA as "Home Assistant"
    participant Device
    
    User->>Rhasspy: "Turn on the living room light"
    Rhasspy->>Rhasspy: Process voice command
    Rhasspy->>HAHandler: Intent: HassTurnOn{name="living room light"}
    
    alt Intent API Method
        HAHandler->>HA: POST /api/intent/process
        HA->>HA: Execute intent_script
    else Event API Method
        HAHandler->>HA: POST /api/events/rhasspy_HassTurnOn
        HA->>HA: Trigger automation
    else MQTT Method
        HAHandler->>HA: Publish hermes/intent/HassTurnOn
        HA->>HA: Process via Snips integration
    end
    
    HA->>Device: Execute service command
    HA->>HAHandler: Optional response
    HAHandler->>Rhasspy: Text for TTS (if provided)
    Rhasspy->>User: Spoken response (if provided)
```

Sources: [docs/intent-handling.md:16-114]()

## Entity Discovery

Rhasspy can dynamically discover Home Assistant entities to use in voice commands using a slot program.

### Slot Program

The `$hass/entities` slot program retrieves entity names from Home Assistant:

```bash
#!/usr/bin/env bash
# Gets entity list from Home Assistant
profile="${RHASSPY_PROFILE_DIR}/profile.json"
url="$(jq --raw-output .home_assistant.url < "${profile}")"
token="$(jq --raw-output .home_assistant.access_token < "${profile}")"

curl -X GET \
     -H "Authorization: Bearer ${token}" \
     -H 'Content-Type: application/json' \
     "${url}/api/states" | \
    jq --raw-output '.[] as $e | "\($e.entity_id) \($e.attributes.friendly_name)"'
```

This script:
1. Gets Home Assistant URL and token from the Rhasspy profile
2. Retrieves all entity states via the Home Assistant API
3. Extracts entity IDs and friendly names
4. Optionally filters by domain (e.g., light, switch)

Sources: [examples/homeassistant/profile/slot_programs/hass/entities:1-65]()

### Using Entity Names in Voice Commands

In your `sentences.ini` file, reference the slot program:

```
[HassTurnOn]
lights = $hass/entities,light
switches = $hass/entities,switch
entities = <lights> | <switches>
turn on [the] (<entities>){name}
```

This fetches all light and switch entities from Home Assistant and makes them available for voice commands.

Sources: [examples/homeassistant/profile/sentences.ini:1-7]()

## Example Voice Commands

The following table shows example voice commands and their corresponding intent handling:

| Voice Command | Intent | Slots | Home Assistant Action |
|--------------|--------|-------|----------------------|
| "Turn on the kitchen light" | HassTurnOn | name: "kitchen light" | `light.turn_on` service with entity_id matching "kitchen light" |
| "Turn off the living room lamp" | HassTurnOff | name: "living room lamp" | `light.turn_off` service with entity_id matching "living room lamp" |
| "Set the bedroom light to blue" | HassLightSet | name: "bedroom light", color: "blue" | `light.turn_on` service with color_name: "blue" |
| "Open the garage door" | HassOpenCover | name: "garage door" | `cover.open_cover` service |

Sources: [examples/homeassistant/profile/sentences.ini:1-24]()

## Docker Setup

For a complete setup with both Rhasspy and Home Assistant running in Docker:

```yaml
version: '2'
services:
  rhasspy:
    image: rhasspy/rhasspy
    ports:
      - 12101:12101
    volumes:
      - ${HOME}/.config/rhasspy/profiles:/profiles
    command: --user-profiles /profiles --profile en
  
  homeassistant:
    image: homeassistant/home-assistant
    ports:
      - 8123:8123
    volumes:
      - ./config:/config
```

This docker-compose configuration:
1. Starts Rhasspy and Home Assistant containers
2. Maps their respective web interfaces to host ports
3. Persists configuration in volumes

Sources: [examples/homeassistant/docker-compose.yml:1-22]()

## Implementation Details

The Home Assistant integration is implemented by the `rhasspy-homeassistant-hermes` component, which:

1. Receives intents from the Rhasspy NLU system
2. Formats the intent data for Home Assistant
3. Communicates with Home Assistant using the configured method
4. Handles any responses from Home Assistant
5. Forwards text responses to the TTS system when appropriate

Sources: [docs/intent-handling.md:98](), [README.md:173]()

---

# Page: Node-RED Integration

# Node-RED Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/img/web-advanced.png](docs/img/web-advanced.png)
- [docs/img/web-sentences.png](docs/img/web-sentences.png)
- [docs/img/web-settings.png](docs/img/web-settings.png)
- [docs/img/web-slots.png](docs/img/web-slots.png)
- [docs/img/web-speech.png](docs/img/web-speech.png)
- [docs/img/web-top.png](docs/img/web-top.png)
- [docs/img/web-words.png](docs/img/web-words.png)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/usage.md](docs/usage.md)

</details>



This page documents how to integrate Rhasspy with Node-RED, allowing you to build visual automation flows triggered by voice commands. Node-RED provides a browser-based flow editor for wiring together hardware devices, APIs, and online services to create powerful automations based on voice recognition events from Rhasspy.

For information about integrating with Home Assistant, see [Home Assistant Integration](#7.1). For other system integrations, see [Other Systems Integration](#7.3).

## Integration Overview

Rhasspy can interact with Node-RED through multiple channels, with WebSockets being the most direct method. This integration allows you to:

1. Receive recognized intents from voice commands
2. Detect wake word activations
3. Process raw speech transcriptions
4. Send and receive MQTT messages
5. Request text-to-speech synthesis

```mermaid
flowchart LR
    subgraph "Rhasspy"
        ASR["Speech Recognition"]
        NLU["Intent Recognition"]
        MQTT["MQTT Broker"]
        WSAPI["WebSocket APIs"]
        HTTPAPI["HTTP API"]
    end
    
    subgraph "Node-RED"
        WSNode["WebSocket Nodes"]
        MQTTNode["MQTT Nodes"]
        HTTPNode["HTTP Request Nodes"]
        Function["Function Nodes"]
        Output["Output Nodes"]
    end
    
    ASR --> NLU
    NLU --> MQTT
    MQTT --> WSAPI
    MQTT --> HTTPAPI
    
    WSAPI --> WSNode
    MQTT --> MQTTNode
    HTTPAPI --> HTTPNode
    
    WSNode --> Function
    MQTTNode --> Function
    HTTPNode --> Function
    Function --> Output
```

Sources: [docs/usage.md:165-173](), [README.md:9-11](), [README.md:21-33](), [README.md:65-72]()

## WebSocket Integration

The simplest way to integrate Rhasspy with Node-RED is through WebSockets. Rhasspy provides several WebSocket endpoints that emit JSON events which can be consumed by Node-RED flows.

### WebSocket Event Endpoints

Rhasspy supports four primary WebSocket event endpoints:

| Endpoint | Description | Data Format |
|----------|-------------|-------------|
| `/api/events/intent` | Emits events when intents are recognized | JSON intent object |
| `/api/events/wake` | Emits events when wake words are detected | Wake word event data |
| `/api/events/text` | Emits events when speech is transcribed | Transcription text |
| `/api/mqtt` | Allows sending/receiving MQTT messages | MQTT message data |

### Connecting to Intent Events

To receive intent recognition events in Node-RED:

1. Add a WebSocket input node to your flow
2. Set the URL to `ws://<rhasspy>:12101/api/events/intent` (replace `<rhasspy>` with your Rhasspy server's hostname or IP address)
3. Configure the node to use "entire message" mode

```mermaid
flowchart LR
    subgraph "Rhasspy Server"
        WakeWord["Wake Word Detection"]
        Speech["Speech-to-Text"]
        Intent["Intent Recognition"]
        WS["WebSocket Server"]
    end
    
    subgraph "Node-RED Flow"
        WSInput["WebSocket Input\nws://rhasspy:12101/api/events/intent"]
        Debug["Debug Node"]
        Process["Function Node\nProcess Intent"]
        Action["Trigger Actions"]
    end
    
    WakeWord --> Speech
    Speech --> Intent
    Intent --> WS
    WS --> WSInput
    WSInput --> Debug
    WSInput --> Process
    Process --> Action
```

Sources: [docs/usage.md:165-173](), [docs/usage.md:186-217]()

### Intent Event Format

When a voice command is recognized, Rhasspy will emit a JSON event with the following structure:

```json
{
  "text": "set the bedroom light to red",
  "intent": {
    "name": "ChangeLightColor",
    "confidence": 1
  },
  "entities": [
    {
      "entity": "name",
      "value": "bedroom"
    },
    {
      "entity": "color",
      "value": "red"
    }
  ],
  "slots": {
    "name": "bedroom",
    "color": "red"
  }
}
```

You can use this data in a Node-RED function node to trigger different actions based on the intent name and slot values.

Sources: [docs/usage.md:194-217]()

### Wake Word Events

To detect when the wake word is recognized:

1. Add a WebSocket input node
2. Set the URL to `ws://<rhasspy>:12101/api/events/wake`
3. Use a function node to process the wake word event

Wake word events have this format:

```json
{
  "wakewordId": "default",
  "siteId": "default"
}
```

Sources: [docs/usage.md:219-231]()

### Speech Transcription Events

To receive raw transcription events:

1. Add a WebSocket input node
2. Set the URL to `ws://<rhasspy>:12101/api/events/text`
3. Process the transcription text

Transcription events have this format:

```json
{
  "text": "text from voice command",
  "wakewordId": "default",
  "siteId": "default"
}
```

Sources: [docs/usage.md:232-245]()

## MQTT Integration

Rhasspy uses MQTT with the Hermes protocol to communicate between its internal services. You can also use MQTT to integrate Node-RED with Rhasspy.

### WebSocket MQTT Bridge

For WebSocket-based MQTT integration, use the `/api/mqtt` endpoint:

1. Add a WebSocket input/output node in Node-RED
2. Set the URL to `ws://<rhasspy>:12101/api/mqtt`
3. Send and receive MQTT messages through this WebSocket connection

#### Subscribing to Topics

To subscribe to MQTT topics, send a JSON message from Node-RED:

```json
{
  "type": "subscribe",
  "topic": "hermes/intent/#"
}
```

#### Publishing Messages

To publish an MQTT message from Node-RED:

```json
{
  "type": "publish",
  "topic": "hermes/tts/say",
  "payload": {
    "text": "Hello from Node-RED",
    "siteId": "default"
  }
}
```

```mermaid
flowchart LR
    subgraph "Rhasspy"
        MQTT["MQTT Broker"]
        WSBridge["WebSocket MQTT Bridge"]
        TTS["Text to Speech"]
        ASR["Speech Recognition"]
        NLU["Intent Recognition"]
    end
    
    subgraph "Node-RED"
        WSIn["WebSocket In\nws://rhasspy:12101/api/mqtt"]
        WSOut["WebSocket Out"]
        F1["Function\nSubscribe to Topics"]
        F2["Function\nProcess Messages"]
        F3["Function\nPublish Messages"]
        Trigger["UI Button/Trigger"]
    end
    
    MQTT <--> WSBridge
    WSBridge <--> WSIn
    WSOut --> WSBridge
    
    MQTT <--> TTS
    MQTT <--> ASR
    MQTT <--> NLU
    
    F1 --> WSOut
    WSIn --> F2
    Trigger --> F3 --> WSOut
```

Sources: [docs/usage.md:247-287](), [docs/services.md:43-50]()

### Direct MQTT Connection

You can also connect Node-RED directly to Rhasspy's MQTT broker:

1. If using Rhasspy's internal MQTT broker (default), configure Node-RED's MQTT nodes to connect to `<rhasspy>:12183`
2. If using an external MQTT broker with Rhasspy, connect to that broker using its address and port

```mermaid
flowchart LR
    subgraph "Rhasspy Internal/External MQTT"
        MQTT["MQTT Broker"]
        Intent["Intent Recognition Service"]
        TTS["Text to Speech Service"]
    end
    
    subgraph "Node-RED"
        MQTTIn["MQTT In\nTopics: hermes/intent/#"]
        MQTTOut["MQTT Out\nTopic: hermes/tts/say"]
        Function["Process Intent"]
        Trigger["UI Button/Trigger"]
    end
    
    Intent --> MQTT
    MQTT --> TTS
    
    MQTT --> MQTTIn
    MQTTOut --> MQTT
    
    MQTTIn --> Function
    Trigger --> MQTTOut
```

Sources: [docs/services.md:30-49]()

## Important MQTT Topics for Integration

When integrating with Rhasspy via MQTT, these topics are particularly useful:

| MQTT Topic | Description | Direction |
|------------|-------------|-----------|
| `hermes/intent/<intentName>` | Recognized intent with slot values | Rhasspy → Node-RED |
| `hermes/nlu/intentNotRecognized` | Failed intent recognition | Rhasspy → Node-RED |
| `hermes/hotword/<wakewordId>/detected` | Wake word detection | Rhasspy → Node-RED |
| `hermes/asr/textCaptured` | Speech transcription | Rhasspy → Node-RED |
| `hermes/tts/say` | Request text-to-speech | Node-RED → Rhasspy |
| `hermes/dialogueManager/startSession` | Start a new dialogue session | Node-RED → Rhasspy |
| `hermes/dialogueManager/endSession` | End a dialogue session | Node-RED → Rhasspy |

Sources: [docs/reference.md:359-397](), [docs/reference.md:414-430](), [docs/reference.md:304-313]()

## HTTP API Integration

For simpler interactions or when WebSockets or MQTT aren't suitable, you can use Rhasspy's HTTP API from Node-RED:

1. Use Node-RED's HTTP request nodes to interact with Rhasspy's API endpoints
2. Common endpoints include:
   - `/api/text-to-intent`: Convert text to intent without audio
   - `/api/text-to-speech`: Generate spoken audio from text
   - `/api/start-recording`: Start recording a voice command
   - `/api/listen-for-command`: Wait for a complete voice command

```mermaid
flowchart LR
    subgraph "Node-RED Flow"
        Trigger["UI Button/Trigger"]
        HTTP["HTTP Request\nPOST /api/text-to-intent"]
        Process["Process Response"]
        Actions["Execute Actions"]
    end
    
    subgraph "Rhasspy Server"
        API["HTTP API"]
        NLU["Intent Recognition"]
    end
    
    Trigger --> HTTP
    HTTP --> API
    API --> NLU
    API --> HTTP
    HTTP --> Process
    Process --> Actions
```

Sources: [docs/usage.md:448-459]()

## Example Node-RED Flow

Here's a simple Node-RED flow that listens for a "LightState" intent and toggles a light:

1. WebSocket input node configured to `ws://<rhasspy>:12101/api/events/intent`
2. Function node to process the intent
3. Switch node to route based on intent name and slot values
4. Output nodes to perform actions (e.g., HTTP request to control devices)

The function node code might look like:

```javascript
if (msg.payload.intent && msg.payload.intent.name === "LightState") {
    return {
        payload: {
            device: msg.payload.slots.name,
            state: msg.payload.slots.state
        }
    };
}
return null;
```

Sources: [docs/usage.md:165-173](), [README.md:21-33]()

## Troubleshooting

Common issues when integrating Rhasspy with Node-RED:

1. **Connection Errors**: Ensure your Rhasspy server is accessible from Node-RED at the specified address and port
2. **MQTT Connectivity**: Check if you're using internal or external MQTT and configure Node-RED accordingly
3. **WebSocket Format**: Make sure WebSocket nodes are configured to use "entire message" mode
4. **JSON Parsing**: Verify that your function nodes correctly parse and process the JSON events from Rhasspy
5. **Intent Training**: If intents aren't being recognized, check if Rhasspy has been properly trained with your voice commands

Sources: [docs/usage.md:165-173](), [docs/services.md:30-49]()

## Advanced: Multi-Site Integration

For multi-site Rhasspy setups with multiple satellites, Node-RED can help manage and coordinate between sites:

```mermaid
flowchart TD
    subgraph "Central Server"
        MQTT["MQTT Broker"]
        Dialog["Dialogue Manager"]
        NLU["Intent Recognition"]
    end
    
    subgraph "Satellite 1"
        Wake1["Wake Word Detection"]
        Audio1["Audio Input/Output"]
    end
    
    subgraph "Satellite 2"
        Wake2["Wake Word Detection"]
        Audio2["Audio Input/Output"]
    end
    
    subgraph "Node-RED"
        MQTTIn["MQTT In\nhermes/#"]
        Process["Process Events"]
        Route["Route Actions"]
        MQTTOut["MQTT Out"]
    end
    
    Wake1 --> MQTT
    Wake2 --> MQTT
    MQTT <--> Audio1
    MQTT <--> Audio2
    MQTT <--> Dialog
    MQTT <--> NLU
    
    MQTT --> MQTTIn
    MQTTIn --> Process
    Process --> Route
    Route --> MQTTOut
    MQTTOut --> MQTT
```

The `siteId` field in MQTT messages identifies which satellite generated the event or should receive an action, allowing Node-RED to orchestrate complex multi-site scenarios.

Sources: [docs/reference.md:305-307](), [docs/services.md:30-49]()

## Related Resources

For more information and examples, visit the Rhasspy GitHub repository, which contains additional Node-RED flow examples at [GitHub examples/nodered](https://github.com/synesthesiam/rhasspy/tree/master/examples/nodered).

Sources: [docs/usage.md:172-173]()

---

# Page: Other Systems Integration

# Other Systems Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/audio-output.md](docs/audio-output.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/index.md](docs/index.md)
- [docs/intent-handling.md](docs/intent-handling.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)

</details>



This page documents how to integrate Rhasspy with external systems other than Home Assistant and Node-RED, which have their own dedicated pages ([Home Assistant Integration](7.1) and [Node-RED Integration](7.2)). Rhasspy provides multiple integration methods to connect with platforms like OpenHAB, Jeedom, custom applications, and other smart home systems.

## Integration Methods Overview

Rhasspy provides several ways to communicate with external systems:

```mermaid
graph TD
    subgraph "Rhasspy"
        Intent["Intent Recognition"]
        TTS["Text to Speech"]
        STT["Speech to Text"]
        DM["Dialogue Manager"]
    end
    
    subgraph "Integration Methods"
        MQTT["MQTT/Hermes Protocol"]
        HTTP["HTTP API"]
        WebSocket["WebSocket API"]
        Command["External Commands"]
    end
    
    subgraph "External Systems"
        OpenHAB["OpenHAB"]
        Jeedom["Jeedom"]
        Custom["Custom Applications"]
        Other["Other Platforms"]
    end
    
    Intent --> MQTT
    Intent --> HTTP
    Intent --> WebSocket
    Intent --> Command
    
    MQTT --> OpenHAB
    MQTT --> Jeedom
    MQTT --> Custom
    MQTT --> Other
    
    HTTP --> OpenHAB
    HTTP --> Jeedom
    HTTP --> Custom
    HTTP --> Other
    
    WebSocket --> Custom
    WebSocket --> Other
    
    Command --> Custom
```

Sources: [README.md:37-38](), [docs/reference.md:42-56]()

## MQTT/Hermes Protocol Integration

The primary and recommended method for integrating Rhasspy with external systems is through MQTT using the Hermes protocol, which was originally developed by Snips.AI and extended by Rhasspy.

### Internal vs External MQTT

Rhasspy operates in one of two MQTT modes:

```mermaid
graph TD
    subgraph "Internal MQTT Mode"
        Rhasspy1["Rhasspy"]
        InternalMQTT["Internal MQTT Broker<br>port 12183"]
        ExternalSystem1["External System"]
        
        Rhasspy1 --- InternalMQTT
        InternalMQTT --- ExternalSystem1
    end
    
    subgraph "External MQTT Mode"
        Rhasspy2["Rhasspy"]
        ExistingMQTT["Existing MQTT Broker"]
        ExternalSystem2["External System"]
        
        Rhasspy2 --- ExistingMQTT
        ExistingMQTT --- ExternalSystem2
    end
```

- **Internal MQTT**: Rhasspy starts its own Mosquitto broker on port 12183 (default)
- **External MQTT**: Rhasspy connects to an existing MQTT broker

To configure Rhasspy to use an external MQTT broker, add to your profile:

```json
"mqtt": {
  "enabled": true,
  "host": "mqtt.example.com",
  "port": 1883,
  "username": "user",
  "password": "pass"
}
```

Sources: [docs/services.md:30-49]()

### Key MQTT Message Types

The most important MQTT topics for system integration are:

| Topic Pattern | Description | Message Type |
|---------------|-------------|--------------|
| `hermes/intent/<intentName>` | Published when an intent is recognized | JSON |
| `hermes/dialogueManager/startSession` | Start a new dialogue session | JSON |
| `hermes/tts/say` | Request Rhasspy to speak text | JSON |
| `hermes/audioServer/<siteId>/playBytes/<requestId>` | Play audio through Rhasspy's speakers | WAV binary |

### Intent Message Flow

When a user speaks a voice command to Rhasspy, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant Rhasspy
    participant MQTT as "MQTT Broker"
    participant External as "External System"
    
    User->>Rhasspy: Voice Command
    Rhasspy->>Rhasspy: Speech Recognition
    Rhasspy->>Rhasspy: Intent Recognition
    Rhasspy->>MQTT: Publish Intent (hermes/intent/<intentName>)
    MQTT->>External: Forward Intent Message
    External->>MQTT: Publish Response (e.g., hermes/tts/say)
    MQTT->>Rhasspy: Forward Response
    Rhasspy->>User: Audio Response
```

Sources: [docs/reference.md:42-434](), [docs/services.md:130-136]()

### Example: Basic MQTT Integration

Here's an example Python script to subscribe to Rhasspy intents and respond:

```python
import json
import paho.mqtt.client as mqtt

# Callback when connected
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker")
    # Subscribe to all intents
    client.subscribe("hermes/intent/#")

# Callback when an intent is received
def on_message(client, userdata, msg):
    try:
        # Parse intent JSON
        intent = json.loads(msg.payload.decode())
        intent_name = intent['intent']['intentName']
        site_id = intent.get('siteId', 'default')
        
        print(f"Received intent: {intent_name}")
        print(f"Slots: {json.dumps(intent.get('slots', []))}")
        
        # Respond with TTS
        if intent_name == "LightState":
            # Extract slot values
            state = None
            for slot in intent.get('slots', []):
                if slot['slotName'] == 'state':
                    state = slot['value']['value']
            
            # Create response
            response_text = f"I'll turn the light {state}"
            client.publish("hermes/tts/say", 
                           json.dumps({
                               "text": response_text,
                               "siteId": site_id
                           }))
            
    except Exception as e:
        print(f"Error processing message: {e}")

# Connect to MQTT broker
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

# For internal MQTT
client.connect("localhost", 12183)
# For external MQTT
# client.connect("mqtt.example.com", 1883)
# client.username_pw_set("username", "password")

# Start processing messages
client.loop_forever()
```

Sources: [docs/reference.md:358-384](), [docs/services.md:130-136]()

## HTTP API Integration

Rhasspy provides a comprehensive HTTP API for integrating with systems that can't use MQTT or for specific operations.

### Key HTTP Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/text-to-intent` | POST | Convert text to an intent |
| `/api/speech-to-intent` | POST | Convert speech to an intent |
| `/api/text-to-speech` | POST | Convert text to audio |
| `/api/play-wav` | POST | Play audio through Rhasspy's speakers |
| `/api/listen-for-command` | POST | Start listening for a command |
| `/api/train` | POST | Re-train Rhasspy's speech and intent models |

### HTTP API Integration Flow

```mermaid
sequenceDiagram
    participant ExternalSystem as "External System"
    participant RhasspyAPI as "Rhasspy HTTP API"
    participant IntentRecognition as "Intent Recognition"
    participant TTS as "Text to Speech"
    
    ExternalSystem->>RhasspyAPI: POST /api/text-to-intent
    RhasspyAPI->>IntentRecognition: Process Text
    IntentRecognition-->>RhasspyAPI: Return Intent JSON
    RhasspyAPI-->>ExternalSystem: Intent JSON Response
    
    ExternalSystem->>RhasspyAPI: POST /api/text-to-speech
    RhasspyAPI->>TTS: Generate Speech
    TTS-->>RhasspyAPI: Return WAV Audio
    RhasspyAPI-->>ExternalSystem: WAV Audio Response
```

Sources: [docs/reference.md:450-639]()

### Example: Text-to-Intent Request

Here's an example of using the HTTP API to convert text to an intent:

```bash
curl -X POST -H "Content-Type: application/json" \
     -d '{"text": "turn on the kitchen light"}' \
     http://localhost:12101/api/text-to-intent
```

Response:

```json
{
    "intent": {
        "name": "LightState",
        "confidence": 1.0
    },
    "slots": {
        "state": "on",
        "room": "kitchen"
    },
    "text": "turn on the kitchen light",
    "raw_text": "turn on the kitchen light"
}
```

Sources: [docs/reference.md:458-466]()

## WebSocket API Integration

Rhasspy provides WebSocket endpoints for real-time, event-driven integration:

### WebSocket Endpoints

| Endpoint | Description |
|----------|-------------|
| `/api/events/intent` | Listen for recognized intents |
| `/api/events/wake` | Listen for wake word detections |
| `/api/events/text` | Listen for transcribed text |
| `/api/events/tts` | Listen for text-to-speech events |

### WebSocket Integration Flow

```mermaid
graph TD
    subgraph "Rhasspy"
        WakeWord["Wake Word Detection"]
        STT["Speech to Text"]
        Intent["Intent Recognition"]
        WSServer["WebSocket Server"]
    end
    
    subgraph "External System"
        WSClient["WebSocket Client"]
        Handler["Event Handler"]
        Logic["Business Logic"]
    end
    
    WakeWord -->|"wake event"| WSServer
    STT -->|"text event"| WSServer
    Intent -->|"intent event"| WSServer
    
    WSServer -->|"event messages"| WSClient
    WSClient -->|"parsed events"| Handler
    Handler -->|"trigger actions"| Logic
```

Sources: [docs/reference.md:639-710]()

### Example: Listening for Intents

Here's a JavaScript example for connecting to the WebSocket API to receive intent events:

```javascript
// Connect to Rhasspy WebSocket API for intents
const socket = new WebSocket("ws://localhost:12101/api/events/intent");

// Handle connection open
socket.onopen = function(event) {
    console.log("Connected to Rhasspy WebSocket");
};

// Handle intent events
socket.onmessage = function(event) {
    const intent = JSON.parse(event.data);
    console.log(`Received intent: ${intent.intent.name}`);
    
    // Extract slot values
    const slots = {};
    if (intent.slots) {
        intent.slots.forEach(slot => {
            slots[slot.slotName] = slot.value.value;
        });
    }
    console.log(`Slots: ${JSON.stringify(slots)}`);
    
    // Handle specific intents
    if (intent.intent.name === "LightState" && slots.state) {
        handleLightControl(slots.state, slots.room);
    }
};

function handleLightControl(state, room) {
    // Implement your custom logic here
    console.log(`Controlling light in ${room}: ${state}`);
    // Call your system's API to control the light
}
```

Sources: [docs/reference.md:639-710](), [docs/intent-handling.md:8]()

## Integration with OpenHAB

[OpenHAB](https://www.openhab.org/) is a flexible smart home platform that can be integrated with Rhasspy primarily through MQTT.

### OpenHAB Integration Architecture

```mermaid
graph TD
    subgraph "Rhasspy"
        RhasspyCore["Core Services"]
        RhasspyMQTT["MQTT Client"]
    end
    
    subgraph "MQTT Broker"
        MQTTBroker["mosquitto"]
    end
    
    subgraph "OpenHAB"
        MQTTBinding["MQTT Binding"]
        Items["Items"]
        Rules["Rules Engine"]
        Things["Things"]
    end
    
    RhasspyCore -->|"recognize intent"| RhasspyMQTT
    RhasspyMQTT -->|"publish intent"| MQTTBroker
    MQTTBroker -->|"subscribe to intents"| MQTTBinding
    MQTTBinding -->|"trigger"| Rules
    Rules -->|"control"| Items
    Items -->|"interface with"| Things
    Rules -->|"publish response"| MQTTBinding
    MQTTBinding -->|"send TTS request"| MQTTBroker
    MQTTBroker -->|"forward TTS request"| RhasspyMQTT
    RhasspyMQTT -->|"speak response"| RhasspyCore
```

Sources: [README.md:10](), [docs/index.md:11]()

### Setting Up OpenHAB for Rhasspy

1. **Install the MQTT Binding** in OpenHAB
2. **Configure MQTT Connection**:
   - Point to the same MQTT broker used by Rhasspy
   - Use authentication if needed
3. **Create MQTT Things**:
   - Define a broker Thing
   - Create a generic MQTT Thing for Rhasspy communication
4. **Define MQTT Channels**:
   - Create channels for intent topics (`hermes/intent/#`)
   - Create channels for TTS responses
5. **Create OpenHAB Items**:
   - Link items to the MQTT channels
6. **Create Rules**:
   - Process incoming intent messages
   - Control devices based on intents
   - Send responses back to Rhasspy

### Example OpenHAB Configuration

MQTT Thing configuration (things/mqtt.things):

```
Bridge mqtt:broker:mosquitto "MQTT Broker" [
    host="localhost",
    port=1883,
    clientID="openhab"
] {
    Thing topic rhasspy "Rhasspy" {
        Channels:
            Type string : lightStateIntent "Light State Intent" [
                stateTopic="hermes/intent/LightState"
            ]
            Type string : ttsSay "TTS Say" [
                commandTopic="hermes/tts/say"
            ]
    }
}
```

Item configuration (items/rhasspy.items):

```
String RhasspyLightStateIntent "Light State Intent" {channel="mqtt:topic:mosquitto:rhasspy:lightStateIntent"}
String RhasspyTTS "Rhasspy TTS" {channel="mqtt:topic:mosquitto:rhasspy:ttsSay"}
```

Rule example (rules/rhasspy.rules):

```
rule "Handle Rhasspy Light State Intent"
when
    Item RhasspyLightStateIntent received update
then
    val intentJson = JSON.parse(RhasspyLightStateIntent.state.toString)
    
    // Extract slot values
    val slots = intentJson.slots
    var state = ""
    var room = ""
    
    for (var i = 0; i < slots.length; i++) {
        val slot = slots.get(i)
        if (slot.slotName == "state") {
            state = slot.value.value
        } else if (slot.slotName == "room") {
            room = slot.value.value
        }
    }
    
    // Control lights based on intent
    if (room == "kitchen" && state == "on") {
        KitchenLight.sendCommand(ON)
    } else if (room == "kitchen" && state == "off") {
        KitchenLight.sendCommand(OFF)
    }
    
    // Send response back to Rhasspy
    val siteId = intentJson.siteId ?: "default"
    val response = '{"text": "I turned ' + state + ' the ' + room + ' light", "siteId": "' + siteId + '"}'
    RhasspyTTS.sendCommand(response)
end
```

Sources: [README.md:10](), [docs/index.md:11]()

## Integration with Jeedom

[Jeedom](https://www.jeedom.com) is a French home automation platform that can be integrated with Rhasspy using either MQTT or HTTP.

### Jeedom Integration Architecture

```mermaid
graph TD
    subgraph "Rhasspy"
        RhasspyCore["Core Services"]
        RhasspyMQTT["MQTT Client"]
    end
    
    subgraph "MQTT Broker"
        MQTTBroker["mosquitto"]
    end
    
    subgraph "Jeedom"
        MQTTPlugin["MQTT Plugin"]
        Scenarios["Scenarios"]
        Commands["Commands"]
        Devices["Virtual Devices"]
    end
    
    RhasspyCore -->|"recognize intent"| RhasspyMQTT
    RhasspyMQTT -->|"publish intent"| MQTTBroker
    MQTTBroker -->|"forward message"| MQTTPlugin
    MQTTPlugin -->|"trigger"| Scenarios
    Scenarios -->|"execute"| Commands
    Commands -->|"control"| Devices
    Scenarios -->|"send response"| MQTTPlugin
    MQTTPlugin -->|"publish TTS request"| MQTTBroker
    MQTTBroker -->|"forward TTS request"| RhasspyMQTT
    RhasspyMQTT -->|"speak response"| RhasspyCore
```

Sources: [README.md:10](), [docs/index.md:10]()

### Setting Up Jeedom for Rhasspy

1. **Install the MQTT Plugin** in Jeedom
2. **Configure MQTT Connection**:
   - Point to the same MQTT broker used by Rhasspy
   - Set up authentication if needed
3. **Create MQTT Equipment**:
   - Configure it to subscribe to `hermes/intent/#`
4. **Create Commands**:
   - Define info commands that receive intent data
   - Define action commands that send responses
5. **Create Scenarios**:
   - Trigger on intent messages
   - Parse the intent JSON
   - Control devices based on intent data
   - Send responses back through MQTT

### HTTP Integration Alternative

If you prefer using HTTP for Jeedom integration:

1. **Create Virtual Equipment** in Jeedom
2. **Define HTTP Commands**:
   - Create action commands that call Rhasspy's HTTP API
3. **Create Scenarios**:
   - Use HTTP requests to query Rhasspy
   - Process responses and control devices

Sources: [README.md:10](), [docs/index.md:10]()

## External Command Integration

Rhasspy can call an external script or program when an intent is recognized:

```json
"handle": {
  "system": "command",
  "command": {
    "program": "/path/to/handle_intent.sh",
    "arguments": []
  }
}
```

The script receives the intent JSON on standard input and can return a response JSON with optional speech:

```bash
#!/bin/bash

# Read intent JSON from stdin
read -r INTENT_JSON

# Log the intent for debugging
echo "$INTENT_JSON" >> /var/log/rhasspy_intents.log

# Extract intent name (requires jq)
INTENT_NAME=$(echo "$INTENT_JSON" | jq -r '.intent.name')

if [[ "$INTENT_NAME" == "LightState" ]]; then
    # Extract slot values
    STATE=$(echo "$INTENT_JSON" | jq -r '.slots[] | select(.slotName=="state") | .value.value')
    ROOM=$(echo "$INTENT_JSON" | jq -r '.slots[] | select(.slotName=="room") | .value.value')
    
    # Control your system (implementation depends on your setup)
    if [[ "$STATE" == "on" && "$ROOM" == "kitchen" ]]; then
        # Turn on kitchen light
        /usr/local/bin/light_control.py on kitchen
    elif [[ "$STATE" == "off" && "$ROOM" == "kitchen" ]]; then
        # Turn off kitchen light
        /usr/local/bin/light_control.py off kitchen
    fi
    
    # Return speech response
    echo "{\"speech\": {\"text\": \"I turned $STATE the $ROOM light\"}}"
fi
```

Sources: [docs/intent-handling.md:170-210]()

## Multi-Site Setup

For distributed setups where Rhasspy runs on multiple devices:

```mermaid
graph TD
    subgraph "Central Server"
        MainRhasspy["Main Rhasspy Instance"]
        MQTTBroker["MQTT Broker"]
        Integration["External System<br>Integration"]
    end
    
    subgraph "Satellite 1"
        Sat1["Satellite Rhasspy"]
    end
    
    subgraph "Satellite 2"
        Sat2["Satellite Rhasspy"]
    end
    
    Sat1 -->|"Audio & Intents<br>siteId: satellite1"| MQTTBroker
    Sat2 -->|"Audio & Intents<br>siteId: satellite2"| MQTTBroker
    MQTTBroker -->|"Forward Messages"| MainRhasspy
    MainRhasspy -->|"Process Intents"| Integration
    Integration -->|"Send Responses"| MQTTBroker
    MQTTBroker -->|"Forward Responses<br>to specific siteId"| Sat1
    MQTTBroker -->|"Forward Responses<br>to specific siteId"| Sat2
```

In multi-site setups, the `siteId` field in MQTT messages is critical for routing responses to the correct device.

Sources: [docs/services.md:28-49](), [docs/reference.md:41-56]()

## Integration Best Practices

1. **Use MQTT for real-time systems**: The MQTT/Hermes protocol provides the most responsive experience
2. **Consider Caching**: Cache responses to improve performance
3. **Implement Error Handling**: Have fallback mechanisms if communication fails
4. **Secure Your Connections**: Use authentication for MQTT and HTTPS for HTTP APIs
5. **Monitor Performance**: Large MQTT payloads (like audio) can affect system performance
6. **Test Thoroughly**: Test all possible intents and slot combinations
7. **Provide Feedback**: Always give users feedback (visual or audio) when processing commands

---

# Page: Tutorials

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/img/multiple-instances/udpmultisink.png](docs/img/multiple-instances/udpmultisink.png)
- [docs/img/multiple-instances/udpmultisink.svg](docs/img/multiple-instances/udpmultisink.svg)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [docs/tutorials.md](docs/tutorials.md)
- [requirements.txt](requirements.txt)

</details>



This page provides practical, hands-on tutorials for setting up and using Rhasspy voice assistant in various configurations. From basic setup for beginners to advanced multi-device deployments, these tutorials will help you get the most out of your offline voice assistant.

For information about installation methods, see [Installation](#3). For details about the individual components that make up Rhasspy, see [Core Components](#4).

## Getting Started Guide

This guide will help you set up Rhasspy immediately after installation. It assumes you have already installed Rhasspy using one of the supported installation methods.

### Initial Service Setup

When you first start Rhasspy and visit the web interface, you'll see the Test Page with a service bar. By default, Rhasspy does not start any services automatically.

**Rhasspy Voice Processing Pipeline**

```mermaid
graph LR
    User((User)) -- "Voice Command" --> WW["Wake Word Detection"]
    WW -- "Audio Stream" --> ASR["Speech to Text"]
    ASR -- "Transcribed Text" --> NLU["Intent Recognition"]
    NLU -- "Intent + Slots" --> DM["Dialogue Manager"]
    DM -- "Response Text" --> TTS["Text to Speech"]
    TTS -- "Audio Response" --> User
```

To get started, go to the Settings page and enable the following services:

1. Audio Recording (PyAudio)
2. Speech to Text (Pocketsphinx)
3. Intent Recognition (Fsticuffs)
4. Text to Speech (Espeak)
5. Audio Playing (aplay)
6. Dialogue Management (Rhasspy)

After clicking "Save Settings", Rhasspy will restart. You will likely see a notification that Rhasspy needs to download profile files. Click "Download" and wait for the process to complete.

### Testing Your Microphone

Once the required files are downloaded:

1. Expand the "Audio Recording" section in Settings
2. Select your microphone from the dropdown list
3. Use the "Test" button to verify your microphone is working

### Training for Voice Commands

Rhasspy needs to know what voice commands to recognize:

1. Go to the "Sentences" page
2. Review the default voice commands or add your own
3. Click "Save Sentences" to train Rhasspy

### Testing Voice Commands

To verify your setup is working:

1. Go to the "Testing" page
2. Click the "Wake Up" button
3. When prompted, speak a voice command like "turn on the living room lamp"
4. Rhasspy should display the recognized intent and slots

### Integration with Node-RED

You can connect Rhasspy to Node-RED using websockets to process intents:

**Rhasspy to Node-RED Integration Flow**

```mermaid
sequenceDiagram
    User->>Rhasspy: "Turn on the light"
    Rhasspy->>Rhasspy: Process voice command
    Rhasspy->>Node-RED: Send intent JSON via websocket
    Node-RED->>Smart Device: Send control command
    Smart Device->>Node-RED: Return status
    Node-RED->>Rhasspy: Send response text
    Rhasspy->>User: Speak response
```

To set up this integration:

1. In Node-RED, create a new flow with a websocket input node
2. Configure it to connect to `ws://localhost:12101/api/events/intent`
3. Add a debug node to view incoming intents
4. Deploy your flow and test by speaking commands to Rhasspy

### Creating a Simple Skill

You can create a basic Python skill to handle Rhasspy intents:

```python
import json
import paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, rc):
    client.subscribe("hermes/intent/#")
    client.subscribe("hermes/nlu/intentNotRecognized")

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload)
    if msg.topic == "hermes/nlu/intentNotRecognized":
        sentence = "I didn't understand that command"
    else:
        # Process the recognized intent
        intent_name = payload["intent"]["intentName"]
        print(f"Recognized intent: {intent_name}")
        sentence = payload["input"]
    
    site_id = payload["siteId"]
    client.publish("hermes/tts/say", json.dumps({"text": sentence, "siteId": site_id}))

# Set up MQTT client
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883)
client.loop_forever()
```

Sources: docs/tutorials.md:9-293, README.md:63-76

## From Scratch on a Raspberry Pi

This guide walks you through setting up Rhasspy on a Raspberry Pi from a clean installation.

### Hardware Requirements

To run Rhasspy effectively on a Raspberry Pi, you'll need:

- Raspberry Pi 3B+ or 4 (recommended)
- 32 GB SD card
- Good power supply
- Microphone (PlayStation Eye, ReSpeaker, etc.)
- Speaker (3.5mm or USB)

### Setting Up the Raspberry Pi OS

1. Download Raspberry Pi OS Lite
2. Use Raspberry Pi Imager to flash the OS to your SD card
3. Before ejecting, enable SSH by creating an empty file named `ssh` in the boot partition
4. Create `wpa_supplicant.conf` in the boot partition for WiFi connectivity:

```
ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev
update_config=1
country=US

network={
 ssid="YourWiFiName"
 psk="YourWiFiPassword"
}
```

5. Insert the SD card into your Pi and power it on
6. Find your Pi's IP address and connect via SSH: `ssh pi@<IP_ADDRESS>` (default password: `raspberry`)

### Installing Microphone Drivers

For ReSpeaker microphone arrays:

```bash
sudo apt-get update
sudo apt-get install --yes git
git clone https://github.com/respeaker/seeed-voicecard
cd seeed-voicecard
sudo ./install.sh
sudo reboot
```

Verify your microphone is detected:

```bash
arecord -L
```

### Installing Rhasspy via Docker

1. Install Docker:

```bash
curl -sSL https://get.docker.com | sh
sudo usermod -aG docker pi
sudo reboot
```

2. Pull and run the Rhasspy Docker image:

```bash
docker pull rhasspy/rhasspy

docker run -d \
   -p 12101:12101 \
   --name rhasspy \
   --restart unless-stopped \
   -v "$HOME/.config/rhasspy/profiles:/profiles" \
   -v "/etc/localtime:/etc/localtime:ro" \
   --device /dev/snd:/dev/snd \
   rhasspy/rhasspy \
   --user-profiles /profiles \
   --profile en
```

3. Access the Rhasspy web interface at `http://<PI_IP_ADDRESS>:12101`

Continue with the [Getting Started Guide](#getting-started-guide) to configure Rhasspy.

Sources: docs/tutorials.md:296-528, docs/installation.md:3-33

## Server with Satellites

This tutorial explains how to set up a distributed Rhasspy system with a central server handling processing and satellite devices for audio input/output.

### Architecture Overview

In this architecture:

- **Base Station (Server)**: Handles resource-intensive processing (speech-to-text, intent recognition, text-to-speech)
- **Satellites**: Handle wake word detection, audio input, and audio output

**Multi-Site Architecture**

```mermaid
graph TD
    subgraph "Central Server"
        MQTT["MQTT Broker"]
        DM["Dialogue Manager"]
        ASR["Speech to Text"]
        NLU["Intent Recognition"]
        TTS["Text to Speech"]
    end
    
    subgraph "Satellite 1"
        S1_WW["Wake Word Detection"]
        S1_Audio["Audio Input/Output"]
        S1_WW -- "Wake Word Detected" --> MQTT
        MQTT -- "Audio Stream Request" --> S1_Audio
        S1_Audio -- "Audio Stream" --> MQTT
        MQTT -- "Audio Response" --> S1_Audio
    end
    
    subgraph "Satellite 2"
        S2_WW["Wake Word Detection"]
        S2_Audio["Audio Input/Output"]
        S2_WW -- "Wake Word Detected" --> MQTT
        MQTT -- "Audio Stream Request" --> S2_Audio
        S2_Audio -- "Audio Stream" --> MQTT
        MQTT -- "Audio Response" --> S2_Audio
    end
    
    MQTT <--> DM
    MQTT <--> ASR
    MQTT <--> NLU
    MQTT <--> TTS
```

You can implement this setup using either HTTP or MQTT communication.

### HTTP-Based Setup

With this method, satellites communicate with the base station through HTTP API calls.

#### Base Station Configuration

1. Install Rhasspy on a device with good processing power
2. Configure these services in Settings:
   - Speech to Text (Kaldi, DeepSpeech, or Pocketsphinx)
   - Intent Recognition (Fsticuffs)
   - Text to Speech (any option)
3. Disable wake word, audio input, and audio output services

#### Satellite Configuration

1. Install Rhasspy on each satellite device
2. Enable:
   - Wake Word Detection (Porcupine, Snowboy, etc.)
   - Audio Recording (PyAudio)
   - Audio Playing (aplay)
   - Dialogue Management (Rhasspy)
3. For Speech to Text, select "Remote HTTP" and point to:
   ```
   URL: http://<BASE_STATION_IP>:12101/api/speech-to-text
   ```
4. For Intent Recognition, select "Remote HTTP" and point to:
   ```
   URL: http://<BASE_STATION_IP>:12101/api/text-to-intent
   ```
5. For Text to Speech, select "Remote HTTP" and point to:
   ```
   URL: http://<BASE_STATION_IP>:12101/api/text-to-speech
   ```

### MQTT-Based Setup

This approach uses a shared MQTT broker for communication between base and satellites.

1. Install Mosquitto MQTT broker:
   ```bash
   sudo apt-get install mosquitto
   sudo bash -c 'echo "allow_anonymous true" >> /etc/mosquitto/mosquitto.conf'
   sudo bash -c 'echo "listener 1883" >> /etc/mosquitto/mosquitto.conf'
   sudo systemctl restart mosquitto
   ```

2. Base Station Configuration:
   - Set MQTT to "External" with the broker's IP address
   - Configure Speech-to-Text, Intent Recognition, and Text-to-Speech
   - Set a unique Site ID (e.g., "base")

3. Satellite Configuration:
   - Set MQTT to "External" with the same broker address
   - Configure Wake Word Detection, Audio Input, and Audio Output
   - Set a unique Site ID for each satellite (e.g., "kitchen", "bedroom")

The satellites will send wake word detections and audio streams to the broker, while the base station processes this input and sends responses back to the appropriate satellite.

Sources: docs/tutorials.md:531-954, docs/reference.md:42-319

## Custom Wake Words with Raven

This tutorial explains how to create custom wake words using Rhasspy's Raven wake word system.

### Raven Overview

Raven is Rhasspy's built-in wake word system that allows you to create custom wake words without requiring an internet connection or third-party services.

**Custom Wake Word Creation Process**

```mermaid
flowchart TD
    A["Record Wake Word Samples"] --> B["Process Audio Files"]
    B --> C["Train Wake Word Model"]
    C --> D["Test Wake Word"]
    D -->|"Needs Improvement"| A
    D -->|"Satisfactory"| E["Deploy to Rhasspy"]
```

### Recording Wake Word Samples

1. Choose a 2-3 syllable phrase that's distinctive and easy to pronounce
2. Create directories for your samples:
   ```bash
   mkdir -p ~/wake-word-samples/positive
   mkdir -p ~/wake-word-samples/negative
   ```

3. Record at least 3 positive samples (speaking your wake word):
   ```bash
   arecord -r 16000 -f S16_LE -c 1 ~/wake-word-samples/positive/sample1.wav
   ```

4. Optionally record negative samples (background noise):
   ```bash
   arecord -r 16000 -f S16_LE -c 1 ~/wake-word-samples/negative/sample1.wav
   ```

### Training Your Wake Word Model

1. In Rhasspy's web interface, go to Settings
2. Select "Raven" for Wake Word
3. Click "Save Settings" to apply the change
4. Go to the "Wake" tab
5. Click "Train" and select your sample directories
6. Set initial sensitivity parameters:
   - Minimum confidence: 0.5
   - Average threshold: 0.5

### Testing and Tuning

1. After training completes, Rhasspy will use your new wake word
2. Test by saying your wake word phrase several times
3. Monitor detection reliability
4. Adjust sensitivity if needed:
   - If you get false activations, increase the minimum confidence
   - If Rhasspy doesn't detect your wake word, decrease the minimum confidence

### Tips for Better Results

- Record samples in the same environment where you'll use Rhasspy
- Include samples with different speaking styles, volumes, and distances
- Record more samples (10+ for best results) if detection is inconsistent
- Include samples from all people who will use the system
- If background noise causes false activations, add those sounds as negative samples

Once properly configured, your custom wake word will reliably activate Rhasspy while minimizing false activations.

Sources: docs/reference.md:16, docs/tutorials.md:6

## Multiple Instances of Rhasspy

This tutorial explains how to run multiple instances of Rhasspy on the same or different devices.

### Use Cases

Running multiple Rhasspy instances is useful for:
- Supporting different languages in different rooms
- Creating personalized voice assistants for different users
- Testing new configurations without disrupting an existing setup
- Development and debugging

### Multiple Instances on a Single Device

You can run multiple Rhasspy instances on the same device by using different ports.

**Multiple Instances Configuration**

```mermaid
graph TB
    subgraph "Single Device"
        R1["Rhasspy Instance 1<br>Port: 12101<br>Profile: en"]
        R2["Rhasspy Instance 2<br>Port: 12102<br>Profile: de"]
        
        MIC["Microphone"] --> AUDIO["Audio System"]
        AUDIO --> R1
        AUDIO --> R2
    end
    
    U1((User 1)) --> R1
    U2((User 2)) --> R2
```

#### Docker Setup

1. Start the first instance (default port 12101):
   ```bash
   docker run -d \
      -p 12101:12101 \
      --name rhasspy1 \
      -v "$HOME/.config/rhasspy/profiles1:/profiles" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
   ```

2. Start the second instance (port 12102):
   ```bash
   docker run -d \
      -p 12102:12101 \
      --name rhasspy2 \
      -v "$HOME/.config/rhasspy/profiles2:/profiles" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile de
   ```

3. Access each instance at their respective URLs:
   - First instance: http://localhost:12101
   - Second instance: http://localhost:12102

#### Audio Sharing

For multiple instances to share the same audio hardware, you'll need to configure PulseAudio:

1. Create two virtual audio sinks:
   ```bash
   pactl load-module module-null-sink sink_name=rhasspy1
   pactl load-module module-null-sink sink_name=rhasspy2
   ```

2. Create UDP streaming modules:
   ```bash
   pactl load-module module-simple-protocol-sink sink_name=udp1 format=s16le channels=1 rate=16000 sink=rhasspy1
   pactl load-module module-simple-protocol-sink sink_name=udp2 format=s16le channels=1 rate=16000 sink=rhasspy2
   ```

3. Configure each Rhasspy instance to use its corresponding audio sink

### Multiple Instances on Different Devices

To run Rhasspy across multiple devices, use the [Server with Satellites](#server-with-satellites) approach with these key differences:

1. Ensure each instance has a unique Site ID
2. Configure a shared MQTT broker accessible to all devices
3. Make sure all devices can reach each other on the network

This approach allows you to create a distributed voice assistant system throughout your home with each device potentially serving a different purpose or supporting a different language.

Sources: docs/tutorials.md:7, docs/img/multiple-instances/udpmultisink.svg

---

# Page: Multiple Instances

# Multiple Instances

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO.md](TODO.md)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/img/multiple-instances/udpmultisink.png](docs/img/multiple-instances/udpmultisink.png)
- [docs/img/multiple-instances/udpmultisink.svg](docs/img/multiple-instances/udpmultisink.svg)
- [docs/installation.md](docs/installation.md)
- [docs/training.md](docs/training.md)
- [docs/tutorials.md](docs/tutorials.md)
- [requirements.txt](requirements.txt)

</details>



This page explains how to run multiple instances of Rhasspy on the same machine or across different machines. This is useful for running Rhasspy in different languages, testing different configurations, or serving different areas of your home. For information about setting up a dedicated base and satellite configuration, see [Master/Satellite Setup](#8.2).

## Overview

Rhasspy allows you to run multiple instances simultaneously. This capability is particularly useful in scenarios such as:

1. Testing different configurations without affecting your production setup
2. Running instances with different languages (e.g., English in the living room, German in the kitchen)
3. Creating specialized voice assistants for different rooms or purposes
4. Development and testing of new features

## Basic Configuration

### Using Different Ports

To run multiple instances on the same machine, you need to assign different HTTP ports to each instance:

```bash
# First instance (default port)
rhasspy --profile en

# Second instance on a different port
rhasspy --profile de --http-port 12102
```

For Docker installations:

```bash
# First instance on default port 12101
docker run -d -p 12101:12101 \
    --name rhasspy1 \
    -v "$HOME/.config/rhasspy/profiles:/profiles" \
    --device /dev/snd:/dev/snd \
    rhasspy/rhasspy \
    --user-profiles /profiles \
    --profile en

# Second instance on port 12102
docker run -d -p 12102:12101 \
    --name rhasspy2 \
    -v "$HOME/.config/rhasspy/profiles2:/profiles" \
    --device /dev/snd:/dev/snd \
    rhasspy/rhasspy \
    --user-profiles /profiles \
    --profile de
```

Sources: [docs/installation.md:19-33](), [docs/installation.md:34-54]()

### Using Separate Profile Directories

Each Rhasspy instance should have its own profile directory to avoid configuration conflicts:

```bash
# First instance with default profile directory
rhasspy --profile en

# Second instance with custom profile directory
rhasspy --profile de --user-profiles /path/to/alternate/profiles
```

In Docker, you can mount different host directories to each container:

```bash
# First instance
docker run -d -p 12101:12101 \
    -v "$HOME/.config/rhasspy/profiles_en:/profiles" \
    --device /dev/snd:/dev/snd \
    rhasspy/rhasspy \
    --user-profiles /profiles \
    --profile en

# Second instance
docker run -d -p 12102:12101 \
    -v "$HOME/.config/rhasspy/profiles_de:/profiles" \
    --device /dev/snd:/dev/snd \
    rhasspy/rhasspy \
    --user-profiles /profiles \
    --profile de
```

Sources: [docs/installation.md:35-54](), [docs/installation.md:84-101]()

## Sharing Audio Between Instances

A common challenge when running multiple instances is managing audio input. If you want multiple instances to listen to the same microphone, you have several options.

### UDP Audio Streaming Architecture

The most flexible approach is to use UDP audio streaming to broadcast audio from a single microphone to multiple Rhasspy instances.

#### UDP Multi-Sink Architecture

```mermaid
graph TD
    subgraph "Outside Docker"
        Mic["Microphone"] --> AudioInput["Audio Input"]
        AudioInput --> GStreamer["gstreamer udpmultisink"]
        GStreamer --> |"UDP/11111"| Port1["Port 11111"]
        GStreamer --> |"UDP/22222"| Port2["Port 22222"]
    end
    
    subgraph "Inside Docker"
        Port1 --> Instance1["Rhasspy Instance 1<br>Wake Word"]
        Port2 --> Instance2["Rhasspy Instance 2<br>Wake Word"]
    end
```

Sources: [docs/img/multiple-instances/udpmultisink.svg]()

### Setting Up UDP Audio Streaming

To set up UDP audio streaming with GStreamer:

1. Install GStreamer and required plugins:
   ```bash
   sudo apt-get install gstreamer1.0-tools gstreamer1.0-plugins-good
   ```

2. Create a script to start the UDP audio stream:
   ```bash
   #!/bin/bash
   
   gst-launch-1.0 -v \
       alsasrc device=hw:1,0 ! \
       audioconvert ! \
       audioresample ! \
       audio/x-raw,rate=16000,channels=1,format=S16LE ! \
       tee name=t \
       t. ! queue ! udpsink host=localhost port=11111 \
       t. ! queue ! udpsink host=localhost port=22222
   ```

3. Configure each Rhasspy instance to use UDP audio input:
   - In the web interface, go to Settings > Audio Recording
   - Select "UDP Audio"
   - For the first instance, set port to 11111
   - For the second instance, set port to 22222

Sources: [docs/img/multiple-instances/udpmultisink.svg](), [docs/tutorials.md:420-428]()

### Docker Networking for UDP

When using Docker, you need to handle the UDP port mapping correctly:

```mermaid
graph TD
    subgraph "Host System"
        GStreamer["gstreamer udpmultisink"] --> |"UDP/11111"| HostPort1["Host Port 11111"]
        GStreamer --> |"UDP/22222"| HostPort2["Host Port 22222"]
    end
    
    subgraph "Docker Network"
        HostPort1 --> |"Port Mapping"| ContainerPort1["Container Port 12345"]
        HostPort2 --> |"Port Mapping"| ContainerPort2["Container Port 12345"]
        
        ContainerPort1 --> Instance1["Rhasspy Instance 1"]
        ContainerPort2 --> Instance2["Rhasspy Instance 2"]
    end
```

In your Docker run commands, map the external UDP ports to the internal port:

```bash
# First instance
docker run -d -p 12101:12101 -p 11111:12345/udp \
    --name rhasspy1 \
    -v "$HOME/.config/rhasspy/profiles_en:/profiles" \
    rhasspy/rhasspy \
    --user-profiles /profiles \
    --profile en

# Second instance
docker run -d -p 12102:12101 -p 22222:12345/udp \
    --name rhasspy2 \
    -v "$HOME/.config/rhasspy/profiles_de:/profiles" \
    rhasspy/rhasspy \
    --user-profiles /profiles \
    --profile de
```

Then configure each Rhasspy instance to listen for UDP audio on port 12345 (internal container port).

Sources: [docs/img/multiple-instances/udpmultisink.svg](), [docs/installation.md:21-54]()

## Example Configurations

### Multi-Language Setup

This example demonstrates how to set up two Rhasspy instances for different languages:

```mermaid
graph TD
    subgraph "Host System"
        Mic["Microphone"] --> AudioStream["GStreamer Audio Stream"]
        AudioStream --> |"UDP/11111"| EnInstance["English Instance<br>http://localhost:12101"]
        AudioStream --> |"UDP/22222"| DeInstance["German Instance<br>http://localhost:12102"]
    end
    
    subgraph "Integration"
        EnInstance --> |"English Intents"| SmartHome["Smart Home Platform"]
        DeInstance --> |"German Intents"| SmartHome
    end
```

#### Implementation Steps:

1. Start two Rhasspy instances with different profiles and ports:
   ```bash
   # Start English instance
   docker run -d -p 12101:12101 -p 11111:12345/udp \
       --name rhasspy_en \
       -v "$HOME/.config/rhasspy/profiles_en:/profiles" \
       --device /dev/snd:/dev/snd \
       rhasspy/rhasspy \
       --user-profiles /profiles \
       --profile en
   
   # Start German instance
   docker run -d -p 12102:12101 -p 22222:12345/udp \
       --name rhasspy_de \
       -v "$HOME/.config/rhasspy/profiles_de:/profiles" \
       --device /dev/snd:/dev/snd \
       rhasspy/rhasspy \
       --user-profiles /profiles \
       --profile de
   ```

2. Set up UDP audio streaming with GStreamer as described earlier.

3. Configure different wake words for each instance to avoid both responding at once.

4. Train each instance with appropriate sentences for its language.

Sources: [docs/tutorials.md:531-546](), [docs/installation.md:21-54]()

## Troubleshooting

### Audio Issues

**Problem**: Multiple instances try to access the same microphone simultaneously, causing conflicts.

**Solution**: Use UDP audio streaming as described above, or assign different hardware devices to each instance.

### Port Conflicts

**Problem**: "Address already in use" error when starting a Rhasspy instance.

**Solution**: Check for existing processes using the port:
```bash
sudo netstat -tuln | grep 12101
```
Either stop the conflicting process or choose a different port.

### Container Networking Issues

**Problem**: UDP audio streaming to Docker containers doesn't work.

**Solution**: 
- Ensure your UDP ports are correctly mapped in the Docker run command
- Try using the `--network host` option instead of port mapping for simpler networking
- Check if any firewall is blocking UDP traffic

Sources: [docs/installation.md:103-111](), [docs/tutorials.md:203-215]()

## Integration with Smart Home Platforms

Multiple Rhasspy instances can be integrated with platforms like Home Assistant or Node-RED. Each instance can be configured to send its recognized intents to the same platform but handle different types of commands:

```mermaid
graph TD
    GStreamer["Audio Distribution"] --> |"Audio"| Instance1["Rhasspy Instance 1<br>(Kitchen Commands)"]
    GStreamer --> |"Audio"| Instance2["Rhasspy Instance 2<br>(Living Room Commands)"]
    GStreamer --> |"Audio"| Instance3["Rhasspy Instance 3<br>(Bedroom Commands)"]
    
    Instance1 --> |"MQTT/HTTP"| HomeAutomation["Home Automation Platform"]
    Instance2 --> |"MQTT/HTTP"| HomeAutomation
    Instance3 --> |"MQTT/HTTP"| HomeAutomation
```

Configure each instance with a different site ID when using MQTT to ensure proper message routing.

Sources: [docs/tutorials.md:157-167](), [docs/tutorials.md:183-199]()

---

# Page: Master/Satellite Setup

# Master/Satellite Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/img/mqtt-external.svg](docs/img/mqtt-external.svg)
- [docs/img/mqtt-internal.svg](docs/img/mqtt-internal.svg)
- [docs/img/multiple-instances/udpmultisink.png](docs/img/multiple-instances/udpmultisink.png)
- [docs/img/multiple-instances/udpmultisink.svg](docs/img/multiple-instances/udpmultisink.svg)
- [docs/index.md](docs/index.md)
- [docs/reference.md](docs/reference.md)
- [docs/services.md](docs/services.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/tutorials.md](docs/tutorials.md)

</details>



This document explains how to set up a Rhasspy system with one base (master) station and one or more satellite devices. This configuration allows you to distribute Rhasspy's workload across multiple devices, with satellites handling audio input/output and wake word detection, while the more resource-intensive tasks run on a powerful central server. For information about running completely independent Rhasspy instances, see [Multiple Instances](#8.1).

## Overview

A master/satellite setup divides Rhasspy's services across devices:

- **Satellites** (typically Raspberry Pi devices) handle:
  - Wake word detection
  - Audio recording (microphone input)
  - Audio playback (speaker output)

- **Base Station** (more powerful computer) handles:
  - Speech-to-text processing
  - Intent recognition
  - Text-to-speech generation
  - Intent handling

This architecture offers several advantages:
- Reduced computing requirements for satellite devices
- Centralized management of voice commands and training
- Consistent voice recognition quality across all satellites
- Multiple listening points throughout your home

Sources: `docs/tutorials.md:531-547`

## Communication Methods

Rhasspy supports two methods for connecting satellites to the base station:

```mermaid
flowchart TD
    subgraph "Communication Methods"
        HTTP["HTTP API Connection"]
        MQTT["Shared MQTT Broker"]
    end
    
    HTTP --> |"Simpler setup\nNo shared broker needed"| Benefits1
    MQTT --> |"Lower latency\nMore flexible\nMore scalable"| Benefits2
    
    subgraph "Benefits"
        Benefits1["Easy to configure"]
        Benefits2["Better performance"]
    end
```

1. **HTTP API** - Satellites make HTTP requests to the base station for speech-to-text, intent recognition, and text-to-speech services
2. **Shared MQTT Broker** - Both satellites and the base station connect to the same MQTT broker for message exchange

Sources: `docs/tutorials.md:552-554`

## HTTP-Based Setup

In this setup, satellites operate as independent Rhasspy instances that make HTTP requests to the base station for specific services.

```mermaid
flowchart TD
    User((User)) -- "Speaks" --> Sat["Satellite"]
    Sat -- "Wake word detected" --> Sat
    Sat -- "Records audio" --> Sat
    Sat -- "Audio WAV data\nPOST to /api/speech-to-text" --> Base["Base Station"]
    Base -- "Transcription text" --> Sat
    Sat -- "Text\nPOST to /api/text-to-intent" --> Base
    Base -- "Intent JSON" --> Sat
    Sat -- "Text\nPOST to /api/text-to-speech" --> Base
    Base -- "Audio WAV" --> Sat
    Sat -- "Plays audio" --> User
    
    subgraph "Satellite Services"
        SatWake["Wake Word Detection"]
        SatAudio["Audio Recording/Playback"]
        SatDialogue["Dialogue Manager"]
    end
    
    subgraph "Base Station Services"
        BaseSTT["Speech to Text"]
        BaseNLU["Intent Recognition"]
        BaseTTS["Text to Speech"]
    end
```

### Configuration Steps

1. **Start the base station**:
   ```bash
   docker run -it \
       -p 12101:12101 \
       -v "$HOME/.config/rhasspy/profiles:/profiles" \
       rhasspy/rhasspy \
       --profile en \
       --user-profiles /profiles
   ```

2. **Start the satellite**:
   ```bash
   docker run -it \
       -p 12101:12101 \
       -v "$HOME/.config/rhasspy/profiles:/profiles" \
       --device /dev/snd \
       rhasspy/rhasspy \
       --profile en \
       --user-profiles /profiles
   ```

3. **Configure the satellite**:
   - Set Speech-to-Text, Intent Recognition, and Text-to-Speech to "Remote HTTP"
   - Set Dialogue Management to "Rhasspy"
   - Enable Audio Recording, Wake Word, and Audio Playing
   - Configure HTTP endpoints to point to base station (e.g., `http://base-station-ip:12101/api/speech-to-text`)

4. **Configure the base station**:
   - Enable Speech-to-Text, Intent Recognition, and Text-to-Speech 
   - Train your profile on the base station

The satellite will use its local wake word detection and audio services, but will send audio to the base station for transcription and intent recognition.

Sources: `docs/tutorials.md:555-611`

## MQTT-Based Setup

With a shared MQTT broker, Rhasspy services communicate directly using the Hermes protocol. This provides lower latency and is more flexible than HTTP.

```mermaid
flowchart TD
    subgraph "Central Server"
        MQTT[("MQTT Broker\n(mosquitto)")]
        DM["Dialogue Manager"]
        ASR["Speech to Text"]
        NLU["Intent Recognition"]
        TTS["Text to Speech"]
    end
    
    subgraph "Satellite 1"
        S1_WW["Wake Word Detection\nsite_id: satellite1"]
        S1_Audio["Audio Input/Output"]
        S1_WW -- "hermes/hotword/+/detected" --> MQTT
        MQTT -- "hermes/asr/startListening" --> S1_Audio
        S1_Audio -- "hermes/audioServer/satellite1/audioFrame" --> MQTT
        MQTT -- "hermes/tts/say" --> S1_Audio
    end
    
    subgraph "Satellite 2"
        S2_WW["Wake Word Detection\nsite_id: satellite2"]
        S2_Audio["Audio Input/Output"]
        S2_WW -- "hermes/hotword/+/detected" --> MQTT
        MQTT -- "hermes/asr/startListening" --> S2_Audio
        S2_Audio -- "hermes/audioServer/satellite2/audioFrame" --> MQTT
        MQTT -- "hermes/tts/say" --> S2_Audio
    end
    
    MQTT <--> DM
    MQTT <--> ASR
    MQTT <--> NLU
    MQTT <--> TTS
```

### Configuration Steps

1. **Set up the MQTT broker**:
   - If you don't have one, install mosquitto: `sudo apt-get install mosquitto`

2. **Start the base station with external MQTT**:
   ```bash
   docker run -it \
       -p 12101:12101 \
       --network host \
       -v "$HOME/.config/rhasspy/profiles:/profiles" \
       rhasspy/rhasspy \
       --profile en \
       --user-profiles /profiles \
       --mqtt-host <MQTT-BROKER-IP> \
       --mqtt-port 1883
   ```

3. **Start satellites with external MQTT and unique site IDs**:
   ```bash
   docker run -it \
       -p 12102:12101 \
       --network host \
       -v "$HOME/.config/rhasspy/profiles:/profiles" \
       --device /dev/snd \
       rhasspy/rhasspy \
       --profile en \
       --user-profiles /profiles \
       --mqtt-host <MQTT-BROKER-IP> \
       --mqtt-port 1883 \
       --set-site-id satellite1
   ```

4. **Configure base station**:
   - Set MQTT to "External" and specify broker host/port
   - Enable Speech-to-Text, Intent Recognition, Text-to-Speech, and Dialogue Management
   - Train your profile

5. **Configure satellites**:
   - Set MQTT to "External" and specify broker host/port
   - Enable only Wake Word Detection, Audio Recording, and Audio Playing
   - Disable all other services

Each satellite will now use its own site ID in MQTT messages, allowing the base station to distinguish between them.

Sources: `docs/tutorials.md:613-676`, `docs/services.md:28-49`

## Site IDs Explained

In the Hermes protocol, each physical device or location is identified by a `siteId`. This allows the system to know which satellite detected a wake word or where to play audio responses.

```mermaid
flowchart LR
    subgraph "MQTT Topics with siteId"
        Topic1["hermes/hotword/+/detected\n(contains siteId)"]
        Topic2["hermes/audioServer/&lt;siteId&gt;/audioFrame"]
        Topic3["hermes/tts/say\n(contains siteId for playback location)"]
    end
    
    subgraph "Device Identification"
        SiteID1["Base Station\nsiteId: default"]
        SiteID2["Kitchen Satellite\nsiteId: kitchen"]
        SiteID3["Living Room Satellite\nsiteId: living_room"]
    end
```

- The default site ID is "default"
- Each satellite should have a unique site ID
- Most Hermes messages contain a site ID to route information correctly
- Services can be configured to listen for specific site IDs

Sources: `docs/services.md:25-26`

## UDP Audio Streaming

When using many satellites, the MQTT broker can become congested with audio data. UDP audio streaming can improve performance by bypassing MQTT for audio streams until needed.

```mermaid
flowchart TD
    subgraph "With UDP Audio Streaming"
        WakeS["Wake Word Service"] -- "UDP" --> ASRS["ASR Service"]
        ASRS -- "Only when needed" --> MQTTs["MQTT Broker"] 
    end
    
    subgraph "Without UDP Audio Streaming"
        Wake["Wake Word Service"] --> MICw["Microphone Service"]
        MICw -- "Constant audio streaming" --> MQTTw["MQTT Broker"]
        MQTTw --> ASRw["ASR Service"]
    end
```

To enable UDP audio streaming, add these settings to your profile:

```json
"microphone": {
  "system": "...",
  "udp": {
    "host": "localhost",
    "port": 12202
  }
},
"wake": {
  "system": "...",
  "udp": {
    "host": "localhost",
    "port": 12202
  }
}
```

Sources: `docs/services.md:47-48`

## Example Master/Satellite Setup with Home Assistant

Here's a complete example of setting up a master/satellite configuration with Home Assistant integration:

```mermaid
flowchart TD
    HASS["Home Assistant"] <--> |"MQTT messages"| MQTT[("MQTT Broker")]
    
    subgraph "Base Station"
        MQTT <--> Base["Rhasspy Base\nsiteId: default"]
        Base --> |"Training"| Sentences["Voice Commands\nsentences.ini"]
        Base --> |"Runs"| ASR["Speech to Text"]
        Base --> |"Runs"| NLU["Intent Recognition"]
        Base --> |"Runs"| TTS["Text to Speech"]
    end
    
    subgraph "Kitchen Satellite"
        Kitchen["Rhasspy Satellite\nsiteId: kitchen"]
        Kitchen --> |"Runs"| KitchenWW["Wake Word Detection"]
        Kitchen --> |"Runs"| KitchenMic["Microphone Service"]
        Kitchen --> |"Runs"| KitchenSpk["Speaker Service"]
        
        KitchenWW --> |"hotword detected"| MQTT
        KitchenMic --> |"audio frames"| MQTT
        MQTT --> |"play audio"| KitchenSpk
    end
    
    subgraph "Bedroom Satellite"
        Bedroom["Rhasspy Satellite\nsiteId: bedroom"]
        Bedroom --> |"Runs"| BedroomWW["Wake Word Detection"]
        Bedroom --> |"Runs"| BedroomMic["Microphone Service"]
        Bedroom --> |"Runs"| BedroomSpk["Speaker Service"]
        
        BedroomWW --> |"hotword detected"| MQTT
        BedroomMic --> |"audio frames"| MQTT
        MQTT --> |"play audio"| BedroomSpk
    end
```

This setup allows you to:
- Train voice commands only on the base station
- Detect wake words from multiple rooms
- Send intents to Home Assistant for automation
- Play responses on the satellite that detected the wake word

Sources: `docs/tutorials.md:531-770`, `docs/services.md:1-49`

## Troubleshooting

### Docker Networking Issues

When running Rhasspy in Docker and trying to connect to services on the host machine (like a MQTT broker), you need to use `--network host` in your Docker command:

```bash
docker run -d \
    -p 12101:12101 \
    --network host \
    --restart unless-stopped \
    -v "$HOME/.config/rhasspy/profiles:/profiles" \
    --device /dev/snd:/dev/snd \
    rhasspy/rhasspy \
    --user-profiles /profiles \
    --profile en
```

### Audio Device Problems

If your satellite can't access the microphone or speakers, verify:
- The `--device /dev/snd` parameter is included in your Docker command
- Your user has permissions to access audio devices
- Your microphone and speakers are properly connected
- The correct audio input/output devices are selected in Rhasspy's web interface

### MQTT Connection Issues

If satellites can't connect to the MQTT broker:
- Verify the broker is running (`sudo systemctl status mosquitto`)
- Check firewall settings to allow port 1883
- Verify the correct IP address is used in the MQTT settings
- Check if authentication is required for your MQTT broker

Sources: `docs/tutorials.md:203-217`, `docs/tutorials.md:695-770`

---

# Page: Custom Wake Words

# Custom Wake Words

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/audio-input.md](docs/audio-input.md)
- [docs/img/multiple-instances/udpmultisink.png](docs/img/multiple-instances/udpmultisink.png)
- [docs/img/multiple-instances/udpmultisink.svg](docs/img/multiple-instances/udpmultisink.svg)
- [docs/index.md](docs/index.md)
- [docs/intent-recognition.md](docs/intent-recognition.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/tutorials.md](docs/tutorials.md)
- [docs/wake-word.md](docs/wake-word.md)

</details>



This document explains how to create and use custom wake words with Rhasspy. Wake words, also known as hotwords, are specific phrases that activate Rhasspy's listening mode, signaling it to start processing voice commands. For information about configuring existing wake words without customization, see [Wake Word](4.1).

## Overview of Wake Word Systems

Rhasspy supports multiple wake word detection systems, each with different capabilities, performance characteristics, and methods for customization. The following table summarizes the key characteristics of each system:

| System | Performance | Customization Method | Offline Capable |
|--------|-------------|---------------------|----------------|
| Raven | Moderate | Recording templates | Yes, completely offline |
| Porcupine | Excellent | Picovoice Console (valid for 30 days) | Yes, after creation |
| Snowboy | Good | Training with audio samples | No, requires initial online service |
| Mycroft Precise | Moderate | Training with ML model | Yes, completely offline |
| Pocketsphinx | Poor | Simple text configuration | Yes, completely offline |

## Wake Word Detection Pipeline

When a wake word is detected, it triggers a series of events in Rhasspy that ultimately lead to command processing.

```mermaid
graph LR
    User((User)) -- "Speaks wake word" --> WakeWord["Wake Word Detection"]
    AudioInput["Audio Input"] -- "Raw audio stream" --> WakeWord
    WakeWord -- "hermes/hotword/{wakewordId}/detected" --> DialogueManager["Dialogue Manager"]
    DialogueManager -- "hermes/asr/startListening" --> ASR["Speech to Text"]
    ASR -- "hermes/asr/textCaptured" --> NLU["Intent Recognition"]
    NLU -- "hermes/intent/{intentName}" --> DialogueManager
    DialogueManager -- "hermes/tts/say" --> TTS["Text to Speech"]
    TTS -- "Audio response" --> User
```

Sources: [docs/wake-word.md](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md), [README.md](https://github.com/rhasspy/rhasspy/blob/master/README.md)

## Creating Custom Wake Words

### Raven (Recommended for Most Users)

Raven is based on the Snips Personal Wakeword Detector and works by comparing incoming audio to pre-recorded templates. This is the easiest system to customize since it doesn't require machine learning expertise.

#### Recording Templates

1. In the Rhasspy web UI, go to Settings → Wake Word → Raven
2. Set a "Wakeword ID" (default is "default")
3. Click "Record Template" and speak your desired wake word
4. Record at least 3 examples of your wake word (more is better)
5. Adjust "Probability Threshold" (0.5 is default, lower values increase sensitivity)

Technically, these templates are stored as WAV files in your profile directory under `raven/[wakewordId]/` (e.g., `raven/default/example1.wav`).

#### Multiple Wake Words with Raven

To support multiple wake words, add this to your profile configuration:

```json
"wake": {
  "system": "raven",
  "raven": {
    "keywords": {
      "default": {
        "probability_threshold": 0.4
      },
      "other-keyword": {
        "average_templates": false,
        "minimum_matches": 2
      }
    }
  }
}
```

Each keyword will have templates stored in `raven/<keyword-name>/` in your profile directory.

```mermaid
graph TD
    subgraph "Raven Wake Word System"
        AudioInput["Audio Input"] --> FeatureExtraction["MFCC Feature Extraction"]
        FeatureExtraction --> TemplateMatching["Template Matching"]
        
        subgraph "Profile Directory"
            Templates["raven/default/*.wav
                       raven/other-keyword/*.wav"]
        end
        
        Templates --> TemplateMatching
        TemplateMatching --> Threshold["Probability Threshold Check"]
        Threshold --> WakeDetection["Wake Word Detection Event"]
    end
    
    WakeDetection -- "hermes/hotword/{wakewordId}/detected" --> DialogueManager["Dialogue Manager Service"]
```

Sources: [docs/wake-word.md:32-107](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md)

### Porcupine

Porcupine offers excellent performance but requires using the Picovoice Console to generate custom wake words. The generated models are only valid for 30 days, after which you'll need to regenerate them.

1. Visit the [Picovoice Console](https://console.picovoice.ai/)
2. Generate a custom keyword file (.ppn)
3. Place the file in the `porcupine` directory inside your profile
4. Configure your profile:

```json
"wake": {
  "system": "porcupine",
  "porcupine": {
    "keyword_path": "porcupine/your-custom-keyword.ppn",
    "sensitivity": 0.5
  }
}
```

Sources: [docs/wake-word.md:110-134](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md)

### Snowboy

Snowboy requires online training but produces good quality models.

1. Clone the [seasalt-ai/snowboy](https://github.com/seasalt-ai/snowboy) repository
2. Use their tools to create a personal model (.pmdl)
3. Place the model in the `snowboy` directory in your profile
4. Configure your profile:

```json
"wake": {
  "system": "snowboy",
  "snowboy": {
    "model": "snowboy/your-model.pmdl",
    "sensitivity": "0.5",
    "audio_gain": 1,
    "apply_frontend": false
  }
}
```

You can also use multiple wake word models with different settings by modifying the configuration as shown in the documentation.

Sources: [docs/wake-word.md:136-194](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md)

### Mycroft Precise

Mycroft Precise requires more technical skill but allows for completely offline training of custom wake words.

1. Follow the [Mycroft training instructions](https://github.com/MycroftAI/mycroft-precise/wiki/Training-your-own-wake-word)
2. Place both the `.pb` and `.pb.params` files in the `precise` directory of your profile
3. Configure your profile:

```json
"wake": {
  "system": "precise",
  "precise": {
    "model": "precise/your-model.pb",
    "sensitivity": 0.5,
    "trigger_level": 3
  }
}
```

Sources: [docs/wake-word.md:198-222](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md)

### Pocketsphinx

Pocketsphinx is the simplest to configure but has the poorest performance.

1. Edit your profile configuration:

```json
"wake": {
  "system": "pocketsphinx",
  "pocketsphinx": {
    "keyphrase": "your custom wake phrase",
    "threshold": 1e-30
  }
}
```

2. Train your profile after changing the keyphrase
3. Adjust `threshold` as needed (smaller values make detection less likely)

Sources: [docs/wake-word.md:224-244](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md)

## Technical Implementation

The wake word detection systems in Rhasspy communicate with other components using the MQTT protocol, following the Hermes specification. Each wake word system is implemented as a separate service:

```mermaid
graph TD
    subgraph "Code Repositories"
        RavenRepo["rhasspy-wake-raven-hermes"]
        PorcupineRepo["rhasspy-wake-porcupine-hermes"]
        SnowboyRepo["rhasspy-wake-snowboy-hermes"]
        PreciseRepo["rhasspy-wake-precise-hermes"]
        PocketsphinxRepo["rhasspy-wake-pocketsphinx-hermes"]
    end
    
    subgraph "MQTT Topics"
        WakeDetected["hermes/hotword/{wakewordId}/detected"]
        ToggleOn["hermes/hotword/toggleOn"]
        ToggleOff["hermes/hotword/toggleOff"]
        GetHotwords["rhasspy/hotword/getHotwords"]
        HotwordsList["rhasspy/hotword/hotwords"]
    end
    
    RavenRepo --> WakeDetected
    PorcupineRepo --> WakeDetected
    SnowboyRepo --> WakeDetected
    PreciseRepo --> WakeDetected
    PocketsphinxRepo --> WakeDetected
    
    RavenRepo --> HotwordsList
    PorcupineRepo --> HotwordsList
    SnowboyRepo --> HotwordsList
    PreciseRepo --> HotwordsList
    PocketsphinxRepo --> HotwordsList
    
    GetHotwords --> HotwordsList
    ToggleOn --> WakeActivation["Enable Wake Detection"]
    ToggleOff --> WakeDeactivation["Disable Wake Detection"]
```

Sources: [docs/reference.md:294-333](https://github.com/rhasspy/rhasspy/blob/master/docs/reference.md)

### UDP Audio Streaming for Satellite Setups

When using Rhasspy in a master/satellite configuration, you can optimize network usage by only streaming audio over MQTT after wake word detection. This is done by setting both `microphone.<SYSTEM>.udp_audio` and `wake.<WAKE_SYSTEM>.udp_audio` to the same port number.

This configuration causes the microphone service to stream audio over UDP until an `asr/startListening` message is received (triggered by wake word detection), after which it switches to MQTT streaming for command processing.

Sources: [docs/wake-word.md:106-107](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md), [docs/wake-word.md:132-134](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md), [docs/wake-word.md:192-194](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md), [docs/wake-word.md:220-222](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md), [docs/wake-word.md:246-248](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md)

## Best Practices for Custom Wake Words

1. **Length and Distinctiveness**: 
   - Choose wake words with 3-4 syllables for better recognition
   - Avoid common words that might trigger false activations
   - Use phonetically distinct sounds to improve accuracy

2. **Multiple Templates/Samples**:
   - Record at least 3-5 templates for Raven, more for better accuracy
   - For trained systems (Precise, Snowboy), use 10+ positive samples
   - Include samples with different intonations and speaking speeds

3. **Environmental Adaptation**:
   - Record templates in the same environment where they'll be used
   - Create templates with typical background noise levels
   - Consider recording multiple sets for different conditions

4. **Sensitivity Tuning**:
   - Start with default sensitivity values and adjust gradually
   - Lower values (e.g., 0.3) increase sensitivity but may cause false positives
   - Higher values (e.g., 0.7) reduce sensitivity but may cause missed detections
   - For Pocketsphinx, smaller threshold values (e.g., 1e-40) make detection less likely

5. **System Selection**:
   - For beginners: Raven provides the easiest customization experience
   - For best performance: Porcupine, but with 30-day model expiration
   - For completely offline solution: Mycroft Precise or Raven

Sources: [docs/wake-word.md](https://github.com/rhasspy/rhasspy/blob/master/docs/wake-word.md), [docs/tutorials.md:3-6](https://github.com/rhasspy/rhasspy/blob/master/docs/tutorials.md)

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.debian](Dockerfile.debian)
- [Dockerfile.nobuildx](Dockerfile.nobuildx)
- [Makefile.in](Makefile.in)
- [VERSION](VERSION)
- [configure](configure)
- [configure.ac](configure.ac)
- [debian/control.in](debian/control.in)
- [docs/command-listener.md](docs/command-listener.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/master-plan.md](docs/master-plan.md)
- [docs/profiles.md](docs/profiles.md)
- [mkdocs.yml](mkdocs.yml)
- [scripts/build-debian.sh](scripts/build-debian.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)
- [setup.py.in](setup.py.in)

</details>



This page provides information for developers who want to contribute to or extend Rhasspy. It covers the overall development environment, build system, code organization, and packaging process. For more specific information, see the following related pages:

- [Building from Source](#9.1) - Detailed instructions for building Rhasspy from source code
- [Build System](#9.2) - In-depth documentation of the build system architecture and dependencies
- [Creating Packages](#9.3) - Comprehensive guide to creating Docker images, Debian packages, and other distributions
- [Contributing](#9.4) - Guidelines and best practices for contributing to Rhasspy

## Development Environment Setup

To set up a development environment for Rhasspy, you'll need the following prerequisites:

- Python 3.7 or later
- GNU Make
- Autoconf
- C/C++ compiler (for certain dependencies)
- SWIG (for certain components like Pocketsphinx)
- Various system libraries (libatlas, portaudio, etc.)

The basic setup process is:

```bash
# Clone the repository
git clone https://github.com/rhasspy/rhasspy.git
cd rhasspy

# Configure the build
./configure

# Build Rhasspy and its dependencies
make

# Install in a virtual environment
make install

# Activate the virtual environment
source .venv/bin/activate
```

Sources: [configure:1-682](), [docs/contributing.md:28-39]()

## Rhasspy Code Organization

Rhasspy follows a modular architecture where each component is implemented as a separate Python module. These modules communicate via the Hermes protocol over MQTT.

Rhasspy Module Organization

```mermaid
graph TD
    RhasspyVoltron["bin/rhasspy-voltron"] --> RhasspyServerHermes["rhasspy-server-hermes"]
    RhasspyVoltron --> RhasspyProfile["rhasspy-profile"]
    RhasspyVoltron --> RhasspySupervisor["rhasspy-supervisor"]
    
    RhasspyServerHermes --> RhasspyHermes["rhasspy-hermes"]
    
    subgraph "Core Pipeline"
    AudioInput["Audio Input"] --> WakeWord["Wake Word Detection"]
    WakeWord --> SpeechToText["Speech to Text"]
    SpeechToText --> IntentRecognition["Intent Recognition"]
    IntentRecognition --> DialogueManagement["Dialogue Management"]
    DialogueManagement --> TextToSpeech["Text to Speech"]
    TextToSpeech --> AudioOutput["Audio Output"]
    end
    
    AudioInput --> RhasspyMicrophoneCli["rhasspy-microphone-cli-hermes"]
    AudioInput --> RhasspyMicrophonePyaudio["rhasspy-microphone-pyaudio-hermes"]
    
    AudioOutput --> RhasspySpeakersCli["rhasspy-speakers-cli-hermes"]
    
    WakeWord --> RhasspyWakeSnowboy["rhasspy-wake-snowboy-hermes"]
    WakeWord --> RhasspyWakePorcupine["rhasspy-wake-porcupine-hermes"]
    WakeWord --> RhasspyWakePrecise["rhasspy-wake-precise-hermes"]
    WakeWord --> RhasspyWakePocketsphinx["rhasspy-wake-pocketsphinx-hermes"]
    WakeWord --> RhasspyWakeRaven["rhasspy-wake-raven-hermes"]
    
    SpeechToText --> RhasspyAsrPocketsphinx["rhasspy-asr-pocketsphinx-hermes"]
    SpeechToText --> RhasspyAsrKaldi["rhasspy-asr-kaldi-hermes"]
    SpeechToText --> RhasspyAsrDeepspeech["rhasspy-asr-deepspeech-hermes"]
    SpeechToText --> RhasspyAsrVosk["rhasspy-asr-vosk-hermes"]
    
    IntentRecognition --> RhasspyNlu["rhasspy-nlu-hermes"]
    IntentRecognition --> RhasspyFuzzywuzzy["rhasspy-fuzzywuzzy-hermes"]
    IntentRecognition --> RhasspySnipsNlu["rhasspy-snips-nlu-hermes"]
    IntentRecognition --> RhasspyRasaNlu["rhasspy-rasa-nlu-hermes"]
    IntentRecognition --> RhasspyRemoteHttp["rhasspy-remote-http-hermes"]
    
    DialogueManagement --> RhasspyDialogue["rhasspy-dialogue-hermes"]
    DialogueManagement --> RhasspyHomeassistant["rhasspy-homeassistant-hermes"]
    
    TextToSpeech --> RhasspyTtsCli["rhasspy-tts-cli-hermes"]
    TextToSpeech --> RhasspyTtsWavenet["rhasspy-tts-wavenet-hermes"]
    TextToSpeech --> RhasspyTtsLarynx["rhasspy-tts-larynx-hermes"]
```

Sources: [.dockerignore:1-317](), [Dockerfile:254-289](), [Makefile.in:109-133]()

The main components of Rhasspy are:

- **rhasspy-voltron**: Main entry point that coordinates all components
- **rhasspy-server-hermes**: Web server and API
- **rhasspy-profile**: Handles profile settings and configuration
- **rhasspy-supervisor**: Manages Rhasspy services
- **rhasspy-hermes**: Implements the Hermes MQTT protocol

Each functional category (wake word detection, speech-to-text, etc.) has multiple implementation options, each in its own module. For example, wake word detection can be provided by Snowboy, Porcupine, Precise, Pocketsphinx, or Raven.

## Build System Architecture

Rhasspy uses a combination of Autoconf and Make for its build system. The build system handles downloading and building various dependencies as well as installing the Rhasspy modules.

Build System Architecture

```mermaid
graph TD
    ConfigureAC["configure.ac"] --> AutoConf["autoconf"]
    MacroDir["m4/"] --> AutoConf
    AutoConf --> ConfigureScript["configure script"]
    
    ConfigureScript -- "generates" --> Makefile["Makefile"]
    MakefileIn["Makefile.in"] -- "template for" --> Makefile
    
    Makefile -- "make all" --> Dependencies["External Dependencies"]
    Dependencies --> OpenGRM["opengrm"]
    Dependencies --> Phonetisaurus["phonetisaurus"]
    Dependencies --> Precise["precise"]
    Dependencies --> Pocketsphinx["pocketsphinx"]
    Dependencies --> Kaldi["kaldi"]
    Dependencies --> Julius["julius"]
    Dependencies --> Snowboy["snowboy"]
    Dependencies --> DeepSpeech["deepspeech"]
    Dependencies --> KenLM["kenlm"]
    Dependencies --> NanoTTS["nanotts"]
    
    Makefile -- "make install" --> InstallInit["install-init"]
    Makefile -- "make install" --> InstallDeps["install-dependencies"]
    Makefile -- "make install" --> InstallRhasspy["install-rhasspy"]
    
    InstallInit --> VirtualEnv["Python virtual environment"]
    InstallDeps --> DependencyInstalls["Install all dependencies"]
    InstallRhasspy --> SetupPyInstall["pip install ."]
```

Sources: [configure.ac:1-681](), [Makefile.in:42-190](), [setup.py.in:1-181]()

The build process follows these steps:

1. **Configure**: The `configure` script is generated from `configure.ac` using Autoconf. When run, it creates `Makefile` from `Makefile.in` and other files from their templates. It automatically detects the system architecture and sets appropriate options.

2. **Make**: Running `make` downloads and builds external dependencies based on configuration options. The dependency handling is defined in `Makefile.in`.

3. **Install**: Running `make install` sets up a virtual environment (if enabled), installs all dependencies, and installs the Rhasspy Python modules.

### Configuration Options

The `configure` script supports many options to customize the build:

| Option | Purpose |
|--------|---------|
| `--enable-in-place` | Use Python modules directly from source |
| `--disable-virtualenv` | Don't create a Python virtual environment |
| `--disable-wake` | Disable all wake word systems |
| `--disable-speech-to-text` | Disable all speech-to-text systems |
| `--disable-training` | Disable training tools |
| `--disable-precise` | Don't install Mycroft Precise wake word system |
| `--disable-kaldi` | Don't install Kaldi speech-to-text system |
| `--disable-snowboy` | Don't install Snowboy wake word system |

Additional environment variables:

- `RHASSPY_LANGUAGE`: Recommend settings for a specific language 
- `RHASSPY_WAKE_SYSTEM`: Only enable a specific wake word system
- `RHASSPY_SPEECH_SYSTEM`: Only enable a specific speech-to-text system

Sources: [configure.ac:250-618]()

## Packaging

Rhasspy can be packaged in several formats for distribution. The main packaging methods are Docker images and Debian packages.

Package Creation Workflow

```mermaid
graph TD
    SourceCode["Rhasspy Source Code"] --> DockerPackage["Docker Image"]
    SourceCode --> DebianPackage["Debian Package"]
    SourceCode --> VenvInstall["Virtual Env Install"]
    
    DockerPackage --> BuildDockerScript["scripts/build-docker.sh"]
    DebianPackage --> BuildDebianScript["scripts/build-debian.sh"]
    VenvInstall --> ConfigureMakeInstall["./configure && make && make install"]
    
    BuildDockerScript --> DockerfileMain["Dockerfile"]
    BuildDebianScript --> DockerfileDebian["Dockerfile.debian"]
    
    DockerfileMain --> DockerHub["Docker Hub: rhasspy/rhasspy"]
    DockerfileDebian --> DebOutput["dist/rhasspy_*.deb"]
```

Sources: [scripts/build-docker.sh:1-87](), [scripts/build-debian.sh:1-156](), [Dockerfile:1-294](), [Dockerfile.debian:1-204]()

### Docker Images

Docker images are built using the `scripts/build-docker.sh` script, which uses the main `Dockerfile` in the repository. The build process has two main stages:

1. **Build Stage**: Compiles all necessary dependencies and Python modules
2. **Run Stage**: Contains only what's needed to run Rhasspy

The Docker build supports multiple architectures:

| Architecture | Target Platform |
|--------------|-----------------|
| amd64        | x86_64 PCs/servers |
| armv7        | Raspberry Pi 2/3/4 (32-bit) |
| arm64        | Raspberry Pi 3/4 (64-bit) |
| armv6        | Raspberry Pi 0/1 |

By default, the build script uses Docker BuildX to create multi-architecture images. You can build for a single architecture by setting the `NOBUILDX` environment variable:

```bash
NOBUILDX=1 TARGETARCH=amd64 scripts/build-docker.sh
```

Sources: [Dockerfile:18-42](), [scripts/build-docker.sh:15-87]()

### Debian Packages

Debian packages are built using the `scripts/build-debian.sh` script, which uses `Dockerfile.debian`. This creates `.deb` packages for multiple architectures in the specified output directory.

```bash
scripts/build-debian.sh dist/
```

After building, the packages will be available in the `dist/` directory with names like `rhasspy_<version>_<arch>.deb`.

Sources: [scripts/build-debian.sh:9-156](), [debian/control.in:1-10]()

## Cross-Platform Development

Rhasspy supports multiple hardware platforms, and the build system automatically adapts to different target architectures. The `configure.ac` file contains architecture-specific configuration that enables or disables components based on the target platform.

For example, on a Raspberry Pi Zero (armv6), Precise is disabled by default, while Porcupine and Snowboy are enabled.

```
architecture: armv6
wake:
  mycroft precise: no
  porcupine: yes
  snowboy: yes
  raven: yes
  pocketsphinx: yes (source)
```

Sources: [configure.ac:110-246]()

## Development Workflow

A typical development workflow for contributing to Rhasspy:

1. **Fork and clone** the repository
2. **Set up** the development environment with `./configure --enable-in-place`
3. **Build** with `make`
4. **Install** with `make install`
5. **Activate** the virtual environment: `source .venv/bin/activate`
6. **Make changes** to the code
7. **Test changes**: Run checks and tests
8. **Create a pull request** from your fork

Key development practices:

- Discuss significant work in the issue tracker before starting
- Work on one conceptual piece at a time in separate branches
- Keep each commit focused on solving one problem
- Run checks and tests before committing changes
- Treat code, tests, and documentation as one unit

Sources: [docs/contributing.md:63-89]()

## Versioning and Release Process

Rhasspy uses semantic versioning. The current version is stored in the `VERSION` file at the root of the repository. This version is used when building Docker images and Debian packages.

Sources: [VERSION:1-2](), [scripts/build-debian.sh:17-19](), [scripts/build-docker.sh:34-36]()

## Getting Help

If you encounter issues or have questions while developing for Rhasspy:

- Check existing [issues on GitHub](https://github.com/rhasspy/rhasspy/issues)
- Join the [Rhasspy community](https://community.rhasspy.org)
- Look for issues labeled "help wanted" or "good first issue" if you're new to the project

Sources: [docs/contributing.md:91-97]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.debian](Dockerfile.debian)
- [Dockerfile.nobuildx](Dockerfile.nobuildx)
- [Makefile.in](Makefile.in)
- [VERSION](VERSION)
- [configure](configure)
- [configure.ac](configure.ac)
- [debian/control.in](debian/control.in)
- [scripts/build-debian.sh](scripts/build-debian.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)
- [scripts/download-dependencies.sh](scripts/download-dependencies.sh)
- [scripts/ensure-checkout.sh](scripts/ensure-checkout.sh)
- [setup.py.in](setup.py.in)

</details>



This document provides detailed instructions for building Rhasspy from source code. Building from source is useful for development, customization, or when you need specific features not available in the pre-built packages. For installing pre-built packages, see [Docker Installation](#3.1), [Debian Package Installation](#3.2), or [Virtual Environment Installation](#3.3).

## Prerequisites

Before building Rhasspy, ensure you have the following dependencies installed:

| Dependency Type | Required Packages |
|----------------|-------------------|
| Build Tools | Python 3.7+, build-essential, swig |
| Audio Libraries | portaudio19-dev |
| Math Libraries | libatlas-base-dev, libopenblas-dev, gfortran, liblapack-dev |
| Other | curl, ca-certificates, git |

On Debian/Ubuntu systems, you can install these with:

```bash
sudo apt-get update
sudo apt-get install --no-install-recommends --yes \
    python3 python3-dev python3-setuptools python3-pip python3-venv \
    build-essential swig libatlas-base-dev portaudio19-dev \
    gfortran libopenblas-dev liblapack-dev cython \
    curl ca-certificates git
```

Sources: [Dockerfile:30-35]()

## Getting the Source Code

Clone the Rhasspy repository and its submodules:

```bash
git clone https://github.com/rhasspy/rhasspy.git
cd rhasspy
```

Rhasspy is comprised of multiple repositories. You can use the provided script to ensure all repositories are properly checked out:

```bash
./scripts/ensure-checkout.sh
```

Sources: [scripts/ensure-checkout.sh:1-20]()

## Build System Architecture

Rhasspy uses a combination of autoconf, automake, and custom scripts for its build system. This allows it to support multiple architectures and customize the build process.

### Build System Overview

```mermaid
graph TD
    subgraph "Configuration"
        configure["/configure Script"]
        configure_ac["configure.ac"]
        makefile_in["Makefile.in"]
        setup_py_in["setup.py.in"]
    end
    
    subgraph "Build Process"
        makefile["Makefile"]
        make_command["make Command"]
        make_install["make install"]
    end
    
    subgraph "Component Builds"
        opengrm["OpenGRM"]
        phonetisaurus["Phonetisaurus"]
        precise["Mycroft Precise"]
        pocketsphinx["Pocketsphinx"]
        kaldi["Kaldi"]
        julius["Julius"]
        deepspeech["DeepSpeech"]
        kenlm["KenLM"]
        nanotts["nanoTTS"]
        larynx["Larynx"]
    end
    
    configure_ac --> configure
    configure --> makefile
    makefile_in --> makefile
    configure --> setup_py_in
    
    makefile --> make_command
    make_command --> make_install
    
    make_command --> opengrm & phonetisaurus & precise & pocketsphinx & kaldi & julius & deepspeech & kenlm & nanotts & larynx
```

Sources: [Makefile.in:1-542](), [configure.ac:1-725]()

## Configuration Options

Rhasspy provides numerous configuration options through its `configure` script. Key options include:

| Option | Description |
|--------|-------------|
| `--enable-in-place` | Use Python modules directly from source rather than installing them |
| `--disable-virtualenv` | Don't create a Python virtual environment at the prefix location |
| `--disable-precompiled-binaries` | Build dependencies from source instead of using prebuilt binaries |
| `--prefix=DIR` | Install to a specific directory (default: `$PWD/.venv`) |

You can also enable/disable specific components:

```bash
# Wake word systems
--disable-precise        # Mycroft Precise
--disable-porcupine      # Picovoice Porcupine
--disable-snowboy        # Snowboy
--disable-pocketsphinx   # CMU Pocketsphinx

# Speech-to-text systems
--disable-kaldi          # Kaldi
--disable-deepspeech     # Mozilla DeepSpeech
--disable-julius         # Julius

# Intent recognition
--disable-fuzzywuzzy     # FuzzyWuzzy
--enable-snips           # Snips NLU

# Text-to-speech
--disable-nanotts        # nanoTTS
--disable-wavenet        # Google Wavenet
--disable-larynx         # Larynx
```

Sources: [configure.ac:250-390]()

## Build Process

### Basic Building from Source

1. Configure the build:

```bash
./configure --enable-in-place
```

2. Build the system:

```bash
make
```

3. Install Rhasspy:

```bash
make install
```

The build process includes downloading or building dependencies, setting up a Python virtual environment (by default), and installing Rhasspy modules.

### Architecture-Specific Considerations

Rhasspy's build system automatically detects the architecture and enables/disables components accordingly:

```mermaid
flowchart TD
    subgraph "Architecture Detection"
        detect["Host Architecture Detection"]
        armv6["ARM v6 (Pi 0/1)"]
        armv7["ARM v7 (Pi 2/3/4)"]
        arm64["ARM 64-bit (Pi 3/4)"]
        amd64["x86_64 (PC/Server)"]
    end
    
    subgraph "Component Availability"
        wake["Wake Word Detection"]
        stt["Speech-to-Text"]
        tts["Text-to-Speech"]
    end
    
    detect --> armv6 & armv7 & arm64 & amd64
    
    armv6 --> |"Limited"| wake
    armv6 --> |"Limited"| stt
    armv6 --> |"Basic"| tts
    
    armv7 --> |"Full"| wake
    armv7 --> |"Full"| stt
    armv7 --> |"Full"| tts
    
    arm64 --> |"Full"| wake
    arm64 --> |"Full"| stt
    arm64 --> |"Full"| tts
    
    amd64 --> |"Full"| wake
    amd64 --> |"Full"| stt
    amd64 --> |"Full"| tts
```

For example, on a Raspberry Pi Zero (armv6), certain components like Kaldi and DeepSpeech are disabled by default due to hardware limitations.

Sources: [configure.ac:110-246]()

### Building with Docker

To build Rhasspy's Docker image:

```bash
./scripts/build-docker.sh
```

This script builds Docker images for multiple architectures using Docker buildx. You can control the build with environment variables:

| Variable | Description |
|----------|-------------|
| `PLATFORMS` | Comma-separated list of platforms (default: linux/amd64,linux/arm/v7,linux/arm64,linux/arm/v6) |
| `DOCKER_REGISTRY` | Docker registry to push to (default: docker.io) |
| `NOBUILDX` | Set to build for a single architecture without buildx |

Sources: [scripts/build-docker.sh:1-87](), [Dockerfile:1-294]()

### Building Debian Packages

To build Debian packages:

```bash
./scripts/build-debian.sh dist/
```

This creates `.deb` packages for multiple architectures in the specified directory. Like the Docker build, you can control the build with environment variables such as `PLATFORMS` and `NOBUILDX`.

Sources: [scripts/build-debian.sh:1-156](), [Dockerfile.debian:1-204]()

## Component Building

Rhasspy consists of many modular components that can be built individually. The main components include:

| Component Type | Examples |
|----------------|----------|
| Wake Word Detection | Mycroft Precise, Porcupine, Snowboy, Pocketsphinx, Raven |
| Speech-to-Text | Kaldi, Pocketsphinx, DeepSpeech, Julius, Vosk |
| Intent Recognition | FuzzyWuzzy, Snips NLU |
| Text-to-Speech | nanoTTS, Wavenet, Larynx |
| Training Tools | OpenGRM, Phonetisaurus, KenLM |

### Building Individual Components

Each component has specific build targets in the Makefile:

```bash
# Building specific components
make opengrm            # Build OpenGRM
make phonetisaurus      # Build Phonetisaurus
make precise            # Build Mycroft Precise
make pocketsphinx       # Build Pocketsphinx
make kaldi              # Build Kaldi
make julius             # Build Julius
make deepspeech         # Build DeepSpeech
make kenlm              # Build KenLM
make nanotts            # Build nanoTTS
make larynx             # Build Larynx
```

Components can be configured to use prebuilt binaries (default) or build from source using the `--disable-precompiled-binaries` configuration option.

Sources: [Makefile.in:136-507]()

## Package Structure

The Rhasspy build creates a structured installation with the following components:

```mermaid
graph TD
    subgraph "Rhasspy Installation"
        venv[".venv Virtual Environment"]
        bin["bin/"]
        etc["etc/"]
        share["share/rhasspy/"]
    end
    
    subgraph "Python Modules"
        server["rhasspy-server-hermes"]
        wake["rhasspy-wake-*"]
        asr["rhasspy-asr-*"]
        nlu["rhasspy-nlu-*"]
        tts["rhasspy-tts-*"]
        hermes["rhasspy-hermes"]
        profile["rhasspy-profile"]
    end
    
    venv --> bin & etc & share
    venv --> server & wake & asr & nlu & tts & hermes & profile
```

Each Rhasspy module is installed either as a Python package (normal install) or used directly from the source code (in-place install).

Sources: [setup.py.in:1-181](), [Makefile.in:170-202]()

## Troubleshooting

When building from source, you may encounter these common issues:

1. **Missing Dependencies**: Ensure you have all required packages installed. The configure script checks for critical dependencies.

2. **Architecture-Specific Issues**: Some components are disabled on certain architectures. Check the configuration output to see which components are enabled.

3. **Proxy Issues**: If building behind a proxy, you may need to configure apt and pip to use the proxy. The build scripts support the `PROXY`, `APT_PROXY_HOST`, and `PYPI_PROXY_HOST` environment variables.

4. **Disk Space**: Building all components, especially Kaldi, requires significant disk space. Ensure you have at least 10GB free.

5. **Memory Constraints**: Building on devices with limited RAM (like Raspberry Pi) may fail. Consider using the `--disable-precompiled-binaries` option only for components you need to modify.

Sources: [configure.ac:622-678](), [scripts/build-debian.sh:26-61]()

## Version Information

When building from source, the version information is stored in the `VERSION` file. The current version is 2.5.11.

Sources: [VERSION:1-2]()

For information about creating packages from your builds, see [Creating Packages](#9.3).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.debian](Dockerfile.debian)
- [Dockerfile.nobuildx](Dockerfile.nobuildx)
- [Makefile.in](Makefile.in)
- [VERSION](VERSION)
- [configure](configure)
- [configure.ac](configure.ac)
- [debian/control.in](debian/control.in)
- [scripts/build-appimage.sh](scripts/build-appimage.sh)
- [scripts/build-debian.sh](scripts/build-debian.sh)
- [scripts/build-dists.sh](scripts/build-dists.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)
- [setup.py.in](setup.py.in)

</details>



This document describes the build system used for Rhasspy, explaining how it is configured, builds dependencies, and creates distribution packages. For information about building Rhasspy from source, see [Building from Source](#9.1).

## Overview

Rhasspy uses a sophisticated build system that supports multiple architectures, optional components, and various distribution formats. The system is based on GNU Autoconf and Make, with additional scripts for building Docker images, Debian packages, and AppImage packages.

```mermaid
graph TD
    subgraph "Build Configuration"
        CONFIGURE["configure"]
        CONFAC["configure.ac"]
        MAKIN["Makefile.in"]
        SETUPIN["setup.py.in"]
        
        CONFAC -- "generates" --> CONFIGURE
        CONFIGURE -- "processes" --> MAKIN
        CONFIGURE -- "processes" --> SETUPIN
        MAKIN -- "generates" --> MAKEFILE["Makefile"]
        SETUPIN -- "generates" --> SETUPPY["setup.py"]
    end
    
    subgraph "Build Process"
        MAKEFILE -- "runs" --> DEPS["Dependencies"]
        MAKEFILE -- "runs" --> INSTALL["Installation"]
        DEPS -- "downloads/builds" --> COMPONENTS["Optional Components"]
        COMPONENTS --> INSTALL
    end
    
    subgraph "Distribution Building"
        DOCKER["Docker Image"]
        DEB["Debian Package"]
        APPIMG["AppImage"]
        PYPI["Python Package"]
        
        INSTALL --> DOCKER
        INSTALL --> DEB
        INSTALL --> APPIMG
        INSTALL --> PYPI
    end
```

Sources: [configure.ac](), [Makefile.in](), [setup.py.in](), [Dockerfile]()

## Build Configuration

The build process begins with the configuration step, which determines which components to build and how to build them.

### Configure Script

The configure script is generated from `configure.ac` using GNU Autoconf. It accepts various options to customize the build:

```mermaid
graph LR
    subgraph "Configure Options"
        ARCH["--host=ARCH<br>Target architecture"]
        COMP["--enable/disable-COMPONENT<br>Optional components"]
        PREFIX["--prefix=DIR<br>Installation directory"]
        VENV["--enable/disable-virtualenv<br>Python virtual environment"]
        INPLACE["--enable-in-place<br>Development mode"]
        PREBUILT["--enable/disable-precompiled-binaries<br>Use prebuilt dependencies"]
    end
    
    CONFIGURE["./configure"] --> BUILD["Build Configuration"]
    ARCH --> CONFIGURE
    COMP --> CONFIGURE
    PREFIX --> CONFIGURE
    VENV --> CONFIGURE
    INPLACE --> CONFIGURE
    PREBUILT --> CONFIGURE
```

Sources: [configure.ac](), [configure]()

The configure script detects the system architecture and sets appropriate defaults for components based on the architecture. It then processes command-line options to override these defaults.

Key configuration options include:

| Option | Description |
|--------|-------------|
| `--enable-in-place` | Install for development (Python modules used from source) |
| `--disable-precompiled-binaries` | Build dependencies from source instead of downloading |
| `--disable-virtualenv` | Don't create Python virtual environment |
| `--prefix=DIR` | Set installation directory (default: `.venv`) |

Each optional component has corresponding enable/disable options:

```
# Wake Word Detection:
--disable-wake              Disable all wake word systems
--disable-precise           Disable Mycroft Precise
--disable-porcupine         Disable Picovoice Porcupine
--disable-snowboy           Disable Snowboy
--disable-raven             Disable Rhasspy Raven

# Speech to Text:
--disable-speech-to-text    Disable all speech to text systems
--disable-pocketsphinx      Disable Pocketsphinx
--disable-kaldi             Disable Kaldi
--disable-deepspeech        Disable Mozilla DeepSpeech
--disable-julius            Disable Julius
--disable-vosk              Disable Vosk

# Other components:
--disable-fuzzywuzzy        Disable Fuzzywuzzy intent recognition
--enable-snips              Enable Snips NLU intent recognition
--disable-training          Disable training tools (OpenGRM, Phonetisaurus, KenLM)
```

Sources: [configure.ac:245-389]()

### Architecture Detection

The build system automatically detects the host architecture and sets appropriate defaults for components:

```mermaid
graph TD
    subgraph "Architecture Detection"
        DETECT["Detect CPU Architecture"]
        DETECT --> ARMV6["armv6l<br>(Raspberry Pi 0/1)"]
        DETECT --> ARMV7["armv7l<br>(Raspberry Pi 2/3/4)"]
        DETECT --> ARM64["aarch64<br>(64-bit ARM)"]
        DETECT --> AMD64["x86_64<br>(Standard PC)"]
    end
    
    subgraph "Component Defaults"
        ARMV6 --> DEF6["Limited Components:<br>No Precise, Kaldi, DeepSpeech,<br>Larynx, Vosk"]
        ARMV7 --> DEF7["Standard Components:<br>All Enabled"]
        ARM64 --> DEF64["Standard Components:<br>No Snowboy"]
        AMD64 --> DEFPC["All Components Enabled"]
    end
```

Sources: [configure.ac:110-246]()

## Build Process

After configuration, the build process is managed by the generated Makefile.

### Dependencies and Components

The Makefile handles building or downloading optional components based on the configuration:

```mermaid
graph TD
    subgraph "Main Build Targets"
        ALL["all"]
        INSTALL["install"]
        
        ALL --> INIT["download-init build-init"]
        INIT --> COMPONENTS["Optional Components"]
        INSTALL --> INSTALLDIRS["installdirs"]
        INSTALLDIRS --> INSTALLINIT["install-init"]
        INSTALLINIT --> INSTALLDEPS["install-dependencies"]
        INSTALLDEPS --> INSTALLRHASSPY["install-rhasspy"]
    end
    
    subgraph "Optional Components"
        OPENGRM["opengrm"]
        PHONETISAURUS["phonetisaurus"]
        PRECISE["precise"]
        POCKETSPHINX["pocketsphinx"]
        KALDI["kaldi"]
        JULIUS["julius"]
        SNOWBOY["snowboy"]
        DEEPSPEECH["deepspeech"]
        KENLM["kenlm"]
        NANOTTS["nanotts"]
    end
    
    COMPONENTS --> OPENGRM & PHONETISAURUS & PRECISE & POCKETSPHINX & KALDI & JULIUS & SNOWBOY & DEEPSPEECH & KENLM & NANOTTS
```

Sources: [Makefile.in:134-167]()

For each component, there are conditional rules that either download pre-built binaries or build from source:

```mermaid
graph LR
    subgraph "Component Build Process"
        CONFIG["Configuration<br>--enable-COMPONENT<br>--enable/disable-precompiled-binaries"]
        CONFIG --> ENABLED{"Component<br>Enabled?"}
        ENABLED -- "Yes" --> PREBUILT{"Use<br>Prebuilt?"}
        PREBUILT -- "Yes" --> DOWNLOAD["Download<br>Prebuilt Binary"]
        PREBUILT -- "No" --> BUILD["Build<br>From Source"]
        ENABLED -- "No" --> SKIP["Skip<br>Component"]
    end
```

Sources: [Makefile.in:214-507]()

### Installation Process

The installation process is handled by the `install` target, which:

1. Creates a Python virtual environment (if enabled)
2. Installs dependencies and components
3. Installs Rhasspy Python modules
4. Installs additional files (scripts, web interface, etc.)

```mermaid
graph TD
    subgraph "Installation Process"
        INSTALL["install"]
        INSTALL --> VENV["Create Virtual Environment<br>(if enabled)"]
        VENV --> PREINSTALL["Install Pre-requirements<br>(numpy, scipy, etc.)"]
        PREINSTALL --> INSTALLDEPS["Install Components<br>(opengrm, phonetisaurus, etc.)"]
        INSTALLDEPS --> INSTALLRHASSPY["Install Rhasspy<br>(Python modules)"]
        INSTALLRHASSPY --> INSTALLFILES["Install Additional Files<br>(scripts, web interface, etc.)"]
    end
```

Sources: [Makefile.in:138-202]()

## Distribution Building

Rhasspy provides scripts for building various distribution formats.

### Docker Images

Docker images are built using `scripts/build-docker.sh`, which supports multi-architecture builds with Docker Buildx:

```mermaid
graph TD
    subgraph "Docker Build Process"
        BUILDSH["scripts/build-docker.sh"]
        BUILDSH --> BUILDX{"Use<br>Buildx?"}
        
        BUILDX -- "Yes" --> MULTI["Multi-platform Build<br>(buildx build)"]
        BUILDX -- "No" --> SINGLE["Single-platform Build<br>(docker build)"]
        
        MULTI --> PUSH["Push to Docker Registry"]
        SINGLE --> TAG["Create Docker Tag"]
    end
```

Sources: [scripts/build-docker.sh](), [Dockerfile](), [Dockerfile.nobuildx]()

The Dockerfile uses a multi-stage build process:
1. **Build stage**: Sets up the build environment, installs dependencies, and builds Rhasspy
2. **Run stage**: Creates a minimal image with only the necessary runtime dependencies

### Debian Packages

Debian packages are built using `scripts/build-debian.sh`, which creates architecture-specific packages:

```mermaid
graph TD
    subgraph "Debian Package Build"
        DEBSH["scripts/build-debian.sh"]
        DEBSH --> DOCKERFILE["Dockerfile.debian"]
        DOCKERFILE --> BUILD["Build Docker Image"]
        BUILD --> EXTRACT["Extract .deb File"]
        EXTRACT --> OUTPUT["Copy to Output Directory"]
    end
```

Sources: [scripts/build-debian.sh](), [Dockerfile.debian](), [debian/control.in]()

### AppImage Packages

AppImage packages are built using `scripts/build-appimage.sh`, which creates self-contained executables:

```mermaid
graph TD
    subgraph "AppImage Build"
        APPSH["scripts/build-appimage.sh"]
        APPSH --> DOCKERFILE["Dockerfile.appimage"]
        DOCKERFILE --> BUILD["Build Docker Image"]
        BUILD --> EXTRACT["Extract .AppImage File"]
        EXTRACT --> OUTPUT["Copy to Output Directory"]
    end
```

Sources: [scripts/build-appimage.sh]()

### Python Packages

Python packages are built using `scripts/build-dists.sh`, which creates source distributions for Rhasspy modules:

```mermaid
graph TD
    subgraph "Python Package Build"
        DISTSH["scripts/build-dists.sh"]
        DISTSH --> LOOP["For Each Rhasspy Module"]
        LOOP --> SETUP["Run setup.py sdist"]
        SETUP --> DIST["Create .tar.gz in dist/"]
        LOOP --> NEXT["Next Module"]
    end
```

Sources: [scripts/build-dists.sh]()

## Version Management

Rhasspy uses a single `VERSION` file at the project root to manage the version number for all distribution formats:

```mermaid
graph LR
    VERSION["VERSION File<br>(e.g., 2.5.11)"]
    VERSION --> DOCKER["Docker Image Tag"]
    VERSION --> DEB["Debian Package Version"]
    VERSION --> APPIMG["AppImage Version"]
    VERSION --> PYPI["Python Package Version"]
```

Sources: [VERSION](), [scripts/build-docker.sh:11-12](), [scripts/build-debian.sh:17-18](), [scripts/build-appimage.sh:17-18]()

## Cross-Architecture Support

Rhasspy supports building for multiple architectures, with platform-specific optimizations and component availability:

| Architecture | Docker Tag | Debian Arch | Key Components |
|--------------|------------|-------------|----------------|
| x86_64 | amd64 | amd64 | All components supported |
| ARMv7 | arm/v7 | armhf | All components supported |
| ARM64 | arm64 | arm64 | All except Snowboy |
| ARMv6 | arm/v6 | armel | Limited (No Precise, Kaldi, DeepSpeech, Larynx, Vosk) |

Sources: [configure.ac:110-246](), [Dockerfile:12-16](), [scripts/build-docker.sh:15]()

## Development Workflow

For development, Rhasspy supports an "in-place" installation mode that uses Python modules directly from source:

```mermaid
graph TD
    subgraph "Development Workflow"
        CONFIGURE["./configure --enable-in-place"]
        CONFIGURE --> MAKE["make"]
        MAKE --> INSTALL["make install"]
        INSTALL --> DEVELOP["Development Environment<br>(Python modules used from source)"]
    end
```

Sources: [configure.ac:250-253](), [setup.py.in:118-134]()

---

# Page: Creating Packages

# Creating Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.debian](Dockerfile.debian)
- [Dockerfile.nobuildx](Dockerfile.nobuildx)
- [Makefile.in](Makefile.in)
- [scripts/build-appimage.sh](scripts/build-appimage.sh)
- [scripts/build-debian.sh](scripts/build-debian.sh)
- [scripts/build-dists.sh](scripts/build-dists.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)
- [scripts/download-dependencies.sh](scripts/download-dependencies.sh)
- [scripts/ensure-checkout.sh](scripts/ensure-checkout.sh)

</details>



This page documents the process of creating distribution packages for Rhasspy, including Docker images, Debian packages, and AppImage files. These packages make Rhasspy available across different architectures and platforms. For information about building Rhasspy from source, see [Building from Source](#9.1), and for the overall build system information, see [Build System](#9.2).

## Package Types Overview

Rhasspy supports multiple package formats to accommodate different deployment scenarios:

| Package Type | Description | Primary Use Case |
|-------------|-------------|-----------------|
| Docker images | Container images with all dependencies | Cloud/server deployment, container orchestration |
| Debian packages (.deb) | Native packages for Debian-based systems | Direct installation on Debian/Ubuntu/Raspberry Pi OS |
| AppImage | Self-contained executable bundles | Portable installation that works across Linux distributions |
| Python packages | Source and wheel distributions | Integration with other Python projects, development |

## Multi-Architecture Support

Rhasspy packages are built for multiple CPU architectures to support various devices:

| Architecture | Description | Example Devices |
|--------------|-------------|----------------|
| amd64 (x86_64) | 64-bit Intel/AMD processors | Desktop computers, servers |
| armv7 | 32-bit ARM (ARMv7) | Raspberry Pi 3, 4 |
| arm64 (aarch64) | 64-bit ARM | Raspberry Pi 4 (64-bit OS), newer ARM devices |
| armv6 | 32-bit ARM (ARMv6) | Raspberry Pi Zero, Raspberry Pi 1 |

```mermaid
graph TD
    subgraph "Package Creation"
        Source["Source Code"] --> Build["Build Process"]
        Build --> Docker["Docker Images"]
        Build --> Debian["Debian Packages"]
        Build --> AppImage["AppImage Files"]
        Build --> PyPI["Python Packages"]
    end

    subgraph "Target Architectures"
        Docker --> AMD64_D["amd64"]
        Docker --> ARMV7_D["armv7"]
        Docker --> ARM64_D["arm64"]
        Docker --> ARMV6_D["armv6"]
        
        Debian --> AMD64_DEB["amd64"]
        Debian --> ARMV7_DEB["armhf"]
        Debian --> ARM64_DEB["arm64"]
        Debian --> ARMV6_DEB["armel"]
        
        AppImage --> AMD64_A["amd64"]
        AppImage --> ARMV7_A["armhf"]
        AppImage --> ARM64_A["arm64"]
    end
```

Sources: [Dockerfile:6-7](), [build-docker.sh:15](), [Dockerfile.debian:44-51]()

## Building Docker Images

Rhasspy Docker images use a multi-stage build process to optimize image size while supporting multiple architectures.

### Docker Build Process

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        Start["Start Build"] --> Download["Download Dependencies"]
        Download --> BuildStage["Build Stage:\nCompile Components"]
        BuildStage --> RunStage["Run Stage:\nMinimal Runtime Environment"]
        RunStage --> Tag["Tag Image"]
        Tag --> Push["Push to Registry"]
    end

    subgraph "Architecture-Specific Builds"
        BuildStage --> AMD64["build-amd64"]
        BuildStage --> ARMV7["build-armv7"]
        BuildStage --> ARM64["build-arm64"]
        BuildStage --> ARMV6["build-armv6"]
    end
```

Sources: [Dockerfile:18-80](), [build-docker.sh]()

### Docker Image Structure

The Docker image is built in two stages:

1. **Build Stage**: Compiles and prepares all components with build dependencies
   - Installs build tools and libraries
   - Builds architecture-specific components
   - Creates Python virtual environment with all dependencies

2. **Run Stage**: Contains only runtime dependencies for a smaller final image
   - Minimal Debian base image
   - Python runtime environment
   - Prebuilt binaries and models
   - Rhasspy source code

### Building Docker Images

To build Docker images for all architectures:

```bash
scripts/build-docker.sh
```

This script uses Docker Buildx to create multi-architecture images. To build for a single architecture without Buildx:

```bash
NOBUILDX=1 TARGETARCH=amd64 scripts/build-docker.sh
```

The created images are tagged with the version from the VERSION file and optionally with 'latest'.

Sources: [build-docker.sh:15-87](), [Dockerfile:1-294]()

## Building Debian Packages

Debian packages (.deb) allow for native installation on Debian-based Linux distributions.

### Debian Package Build Process

```mermaid
flowchart TD
    subgraph "Debian Package Process"
        Start["Start Build"] --> Python["Build Python 3.7"]
        Python --> RhasspySource["Copy Rhasspy Source"]
        RhasspySource --> Install["Install Dependencies"]
        Install --> Package["Create Package Structure"]
        Package --> Control["Generate Control File"]
        Control --> Build["Build .deb Package"]
    end

    subgraph "Architecture Packages"
        Build --> AMD64_DEB["rhasspy_VERSION_amd64.deb"]
        Build --> ARMHF_DEB["rhasspy_VERSION_armhf.deb"]
        Build --> ARM64_DEB["rhasspy_VERSION_arm64.deb"]
        Build --> ARMEL_DEB["rhasspy_VERSION_armel.deb"]
    end
```

Sources: [Dockerfile.debian](), [build-debian.sh]()

### Debian Package Structure

The Debian package contains:

- Python interpreter and runtime
- Rhasspy source code and dependencies
- Pre-built binaries for external components
- System integration files

The package is created using Docker to ensure consistent builds across architectures.

### Building Debian Packages

To build Debian packages for all supported architectures:

```bash
scripts/build-debian.sh dist/
```

To build for a specific architecture:

```bash
NOBUILDX=1 TARGETARCH=amd64 scripts/build-debian.sh dist/
```

The resulting packages will be placed in the specified directory with names like `rhasspy_2.5.0_amd64.deb`.

Sources: [build-debian.sh:1-156](), [Dockerfile.debian:1-204]()

## Building AppImage Packages

AppImage provides a distribution-independent package format for Linux.

### AppImage Build Process

AppImage packages are self-contained executable files that include all dependencies. The build process is similar to the Debian package build but produces an AppImage file instead.

To build AppImage packages:

```bash
scripts/build-appimage.sh dist/
```

This creates AppImage files for supported architectures (amd64, armv7, arm64).

Sources: [build-appimage.sh:1-146]()

## Building Python Packages

Rhasspy consists of multiple Python packages that can be built and distributed individually.

### Python Package Structure

```mermaid
graph TD
    subgraph "Rhasspy Python Packages"
        Core["rhasspy-voltron\n(Main Package)"]
        
        Core --> Server["rhasspy-server-hermes"]
        Core --> Profile["rhasspy-profile"]
        Core --> Supervisor["rhasspy-supervisor"]
        
        subgraph "Speech Components"
            Server --> Wake["rhasspy-wake-*-hermes"]
            Server --> ASR["rhasspy-asr-*-hermes"]
            Server --> NLU["rhasspy-nlu-hermes"]
            Server --> TTS["rhasspy-tts-*-hermes"]
        end
        
        subgraph "Speech Recognition"
            ASR --> ASR_Kaldi["rhasspy-asr-kaldi"]
            ASR --> ASR_Pocketsphinx["rhasspy-asr-pocketsphinx"]
            ASR --> ASR_Deepspeech["rhasspy-asr-deepspeech"]
        end
        
        subgraph "Wake Word Detection"
            Wake --> Wake_Snowboy["rhasspy-wake-snowboy-hermes"]
            Wake --> Wake_Porcupine["rhasspy-wake-porcupine-hermes"]
            Wake --> Wake_Precise["rhasspy-wake-precise-hermes"]
            Wake --> Wake_Raven["rhasspy-wake-raven-hermes"]
        end
    end
```

Sources: [.dockerignore:37-316](), [build-dists.sh:1-66]()

### Building Python Packages

To build source distributions for all Rhasspy components:

```bash
scripts/build-dists.sh
```

This script creates source distributions (.tar.gz) for each component listed in the RHASSPY_DIRS file. The packages are placed in the `dist/` directory.

To copy the built packages to each component's download directory (for local installation):

```bash
scripts/build-dists.sh --copy
```

Sources: [build-dists.sh:1-66]()

## Package Dependencies Management

Rhasspy packages depend on several external components that are either downloaded pre-built or compiled during the build process.

### Pre-built Dependencies

```mermaid
flowchart TD
    subgraph "Pre-built Dependencies"
        OpenGrm["OpenGrm\nLanguage Modeling"]
        Phonetisaurus["Phonetisaurus\nG2P Conversion"]
        Precise["Mycroft Precise\nWake Word Detection"]
        Pocketsphinx["PocketSphinx\nSpeech Recognition"]
        Kaldi["Kaldi\nSpeech Recognition"]
        Julius["Julius\nSpeech Recognition"]
        DeepSpeech["Mozilla DeepSpeech\nSpeech Recognition"]
        KenLM["KenLM\nLanguage Modeling"]
        NanoTTS["NanoTTS\nText-to-Speech"]
        Snowboy["Snowboy\nWake Word Detection"]
    end

    Download["download-dependencies.sh"] --> OpenGrm & Phonetisaurus & Precise & Pocketsphinx & Kaldi & Julius & DeepSpeech & KenLM & NanoTTS & Snowboy
    
    subgraph "Build Process"
        Dependencies["Downloaded Dependencies"] --> BuildStage["Build Stage"]
        BuildStage --> Package["Package Creation"]
    end
```

Sources: [Makefile.in:42-507](), [download-dependencies.sh:1-88]()

### Downloading Dependencies

The `scripts/download-dependencies.sh` script fetches pre-built binaries for various architectures:

```bash
scripts/download-dependencies.sh
```

This places the dependencies in the `download/` directory, organized by architecture.

Sources: [download-dependencies.sh:1-88](), [Makefile.in:42-120]()

## CI/CD Pipeline for Package Releases

Rhasspy uses GitHub Actions for continuous integration and delivery of packages. When a new version is tagged, the CI system automatically:

1. Builds Docker images for all architectures
2. Creates Debian packages for all architectures
3. Generates AppImage packages
4. Publishes packages to the appropriate registries and repositories

## Common Issues and Troubleshooting

### Cross-Compilation Challenges

When building for different architectures, you may encounter architecture-specific issues. Using Docker's buildx feature helps mitigate many of these problems by providing proper cross-compilation environments.

### Dependency Version Conflicts

Rhasspy packages specific versions of dependencies to ensure compatibility. If you encounter issues with dependencies, check the version requirements in the Makefile.in file.

### Proxy Configuration

If building behind a proxy, the build scripts support APT and PyPI proxies:

```bash
PROXY=1 PROXY_HOST=192.168.1.10 scripts/build-docker.sh
```

This configures the build process to use the specified proxy servers for APT and PyPI.

Sources: [build-debian.sh:26-61](), [Dockerfile.nobuildx:108-111]()

## Conclusion

Creating packages for Rhasspy involves building for multiple architectures and package formats. The build system is designed to handle the complexity of cross-compilation and dependency management. By following the instructions in this document, you can create Docker images, Debian packages, AppImage files, and Python packages for Rhasspy.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/command-listener.md](docs/command-listener.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/img/rhasspy25-noborder.png](docs/img/rhasspy25-noborder.png)
- [docs/img/rhasspy25-noborder.svg](docs/img/rhasspy25-noborder.svg)
- [docs/img/rhasspy25.png](docs/img/rhasspy25.png)
- [docs/img/rhasspy25.svg](docs/img/rhasspy25.svg)
- [docs/license.md](docs/license.md)
- [docs/master-plan.md](docs/master-plan.md)
- [docs/profiles.md](docs/profiles.md)
- [mkdocs.yml](mkdocs.yml)
- [scripts/download-dependencies.sh](scripts/download-dependencies.sh)
- [scripts/ensure-checkout.sh](scripts/ensure-checkout.sh)

</details>



This document provides guidelines for contributing to the Rhasspy project through code contributions, issue reporting, and other means of support. It outlines the development workflow, environment setup, and best practices for contributing to Rhasspy's ecosystem.

## Purpose and Scope

This guide covers how to contribute to Rhasspy's development, including issue reporting, code contributions, and language support. For information about building Rhasspy from source, see [Building from Source](#9.1). For detailed build system information, see [Build System](#9.2). For information about creating distribution packages, see [Creating Packages](#9.3).

## Project Structure Overview

### Repository Organization

Rhasspy's code is divided across multiple GitHub repositories, with each component having its own repository. This modular design allows contributors to focus on specific components.

```mermaid
graph TD
    MainRepo["rhasspy/rhasspy (Main Repository)"]
    
    subgraph "Core Components"
        Voltron["rhasspy-voltron"]
        ServerHermes["rhasspy-server-hermes"]
    end
    
    subgraph "Voice Processing"
        WakeComponents["rhasspy-wake-* (Wake Word Detection)"]
        AsrComponents["rhasspy-asr-* (Speech to Text)"]
        NluComponents["rhasspy-nlu-* (Intent Recognition)"]
        TtsComponents["rhasspy-tts-* (Text to Speech)"]
    end
    
    subgraph "Support Modules"
        Profile["rhasspy-profile"]
        Silence["rhasspy-silence"]
        Hermes["rhasspy-hermes"]
    end
    
    MainRepo --> Voltron
    Voltron --> ServerHermes
    Voltron --> WakeComponents & AsrComponents & NluComponents & TtsComponents
    ServerHermes --> Hermes
    WakeComponents & AsrComponents & NluComponents & TtsComponents --> Profile
    AsrComponents --> Silence
```

Sources: [docs/contributing.md:1-5]()

## Ways to Contribute

### Opening Issues

You don't have to be a developer to contribute to Rhasspy. You can help by opening an issue if:

* You encounter a bug
* You see something that can be improved
* You want to propose a new feature

If the issue applies to Rhasspy in general, open your issue in the main rhasspy repository. If it applies to a specific component, open it in that component's repository. If you're not sure, use the main repository.

Always check first if someone else has already opened a relevant issue to avoid duplication.

```mermaid
graph TD
    StartPoint["Identify Issue or Feature Request"]
    CheckExisting["Check Existing Issues"]
    IsSpecific["Is it specific to a component?"]
    ComponentRepo["Open Issue in Component Repository"]
    MainRepo["Open Issue in Main rhasspy Repository"]
    
    StartPoint --> CheckExisting
    CheckExisting --> IsSpecific
    IsSpecific -- "Yes" --> ComponentRepo
    IsSpecific -- "No or Unsure" --> MainRepo
```

Sources: [docs/contributing.md:5-16]()

### Other Ways to Contribute

There are many ways to contribute as a non-developer:

* Help with any of the supported language profiles, including:
  * Testing acoustic models and default pronunciation dictionaries
  * Translating sample voice commands
  * Providing example WAV files with transcriptions for performance testing
* Contributing to Mozilla Common Voice
* Assisting other Rhasspy community members

Sources: [docs/contributing.md:17-26]()

## Development Environment Setup

### Initial Setup

To start developing for Rhasspy:

1. Fork the repository you want to contribute to
2. Clone your fork to your local machine
3. Set up the development environment

```bash
git clone https://github.com/<your_username>/<repository>.git
cd <repository>
./configure
make
make install
source .venv/bin/activate
```

For the main Rhasspy repository, the `ensure-checkout.sh` script clones any missing sub-repositories:

```bash
./scripts/ensure-checkout.sh
```

```mermaid
graph TD
    ForkRepo["Fork Repository"]
    CloneRepo["Clone Repository"]
    RunConfigure["Run ./configure"]
    RunMake["Run make"]
    RunInstall["Run make install"]
    ActivateEnv["Activate Virtual Environment"]
    ReadyToDev["Ready for Development"]
    
    ForkRepo --> CloneRepo
    CloneRepo --> RunConfigure
    RunConfigure --> RunMake
    RunMake --> RunInstall
    RunInstall --> ActivateEnv
    ActivateEnv --> ReadyToDev
```

Sources: [docs/contributing.md:28-39](), [scripts/ensure-checkout.sh:1-19]()

### Running Checks and Tests

To verify your development environment is set up correctly, run the repository's tests:

```bash
make test
```

You should also run code style checks:

```bash
make check
```

If `make check` reports formatting issues, you can automatically fix them:

```bash
make reformat
```

For repositories with documentation, generate it with:

```bash
make docs
```

Sources: [docs/contributing.md:41-61]()

## Development Workflow

### Development Practices

Before starting significant work:

1. **Propose your idea** in the repository's issue tracker to gather feedback
2. **Work in branches** to keep different features separate
3. **Make focused commits** that solve one problem at a time
4. **Maintain functionality** - commits should not leave the project in a broken state
5. **Run checks regularly** - test your code often
6. **Treat code, tests, and documentation as one unit** - update all three when adding features

```mermaid
graph LR
    IdeaProposal["Propose Idea"]
    Feedback["Get Feedback"]
    Implementation["Implement in Branch"]
    Tests["Write Tests"]
    Documentation["Document Changes"]
    CodeQuality["Check Code Quality"]
    PullRequest["Create Pull Request"]
    
    IdeaProposal --> Feedback
    Feedback --> Implementation
    Implementation --> Tests
    Implementation --> Documentation
    Tests --> CodeQuality
    Documentation --> CodeQuality
    CodeQuality --> PullRequest
```

Sources: [docs/contributing.md:63-75]()

### Contribution Process

A typical workflow for contributing to Rhasspy:

1. Synchronize your fork with the upstream repository
2. Create a new branch: `git checkout -b <branch-name>`
3. Make your changes, including tests and documentation
4. Run all checks: `make check && make test && make docs`
5. Fix any issues identified by the checks
6. Add changed files: `git add <files>`
7. Commit your changes: `git commit`
8. Push to your fork: `git push origin <branch-name>`
9. Create a pull request from your fork

```mermaid
graph TD
    SyncFork["Synchronize Fork"]
    CreateBranch["Create New Branch"]
    MakeChanges["Make Changes"]
    RunChecks["Run Checks and Tests"]
    FixIssues["Fix Any Issues"]
    AddFiles["Add Changed Files"]
    CommitChanges["Commit Changes"]
    PushChanges["Push to Fork"]
    CreatePR["Create Pull Request"]
    
    SyncFork --> CreateBranch
    CreateBranch --> MakeChanges
    MakeChanges --> RunChecks
    RunChecks -- "Issues Found" --> FixIssues
    FixIssues --> RunChecks
    RunChecks -- "No Issues" --> AddFiles
    AddFiles --> CommitChanges
    CommitChanges --> PushChanges
    PushChanges --> CreatePR
```

Sources: [docs/contributing.md:77-89]()

## Build System and Dependencies

Rhasspy uses a build system based on `configure` and `make` scripts. The `download-dependencies.sh` script downloads pre-built dependencies for different architectures:

```bash
./scripts/download-dependencies.sh
```

This script fetches dependencies for multiple architectures (amd64, armv7, arm64, armv6) to support cross-platform builds.

```mermaid
graph TD
    ConfigureScript["./configure Script"]
    MakefileSystem["Makefile"]
    SetupPy["setup.py"]
    
    subgraph "PrebuiltDependencies"
        Julius["Julius"]
        Kaldi["Kaldi"]
        OpenGrm["OpenGrm"]
        Phonetisaurus["Phonetisaurus"]
        KenLM["KenLM"]
        PocketSphinx["PocketSphinx"]
        Precise["Precise"]
        Snowboy["Snowboy"]
        NanoTTS["NanoTTS"]
    end
    
    subgraph "RhasspyServices"
        RhasspyVoltron["rhasspy-voltron"]
        RhasspyServer["rhasspy-server-hermes"]
        RhasspyASR["rhasspy-asr-*"]
        RhasspyNLU["rhasspy-nlu-*"]
        RhasspyTTS["rhasspy-tts-*"]
        RhasspyWake["rhasspy-wake-*"]
    end
    
    ConfigureScript --> MakefileSystem
    ConfigureScript --> SetupPy
    MakefileSystem --> Julius & Kaldi & OpenGrm & Phonetisaurus & KenLM & PocketSphinx & Precise & Snowboy & NanoTTS
    MakefileSystem --> RhasspyVoltron
    RhasspyVoltron --> RhasspyServer & RhasspyASR & RhasspyNLU & RhasspyTTS & RhasspyWake
```

Sources: [scripts/download-dependencies.sh:1-87]()

## Finding Issues to Work On

Look at the issues in the project's issue tracker, especially these categories:

* **help wanted**: Issues that could use extra assistance
* **good first issue**: Issues suitable for newcomers to the project

Sources: [docs/contributing.md:91-97]()

## License of Contributions

By submitting patches to Rhasspy, you agree to allow them to be redistributed under the project's MIT license according to the normal forms and usages of the open source community.

It is your responsibility to ensure you have all the necessary rights to contribute to the project.

Sources: [docs/contributing.md:98-102](), [docs/license.md:1-30]()

---

# Page: License and Credits

# License and Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/command-listener.md](docs/command-listener.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/img/rhasspy25-noborder.png](docs/img/rhasspy25-noborder.png)
- [docs/img/rhasspy25-noborder.svg](docs/img/rhasspy25-noborder.svg)
- [docs/img/rhasspy25.png](docs/img/rhasspy25.png)
- [docs/img/rhasspy25.svg](docs/img/rhasspy25.svg)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)
- [docs/master-plan.md](docs/master-plan.md)
- [docs/profiles.md](docs/profiles.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document provides comprehensive information about the licensing of Rhasspy and its components, as well as credits to the tools, libraries, and people that contribute to the Rhasspy ecosystem. For information about contributing to the project, see [Contributing](#9.4).

## Rhasspy License

Rhasspy itself is licensed under the MIT license, which is a permissive open-source license that allows for free use, modification, distribution, and private use of the software.

### MIT License

Copyright 2020-2021 Michael Hansen

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

Sources: [docs/license.md]()

## Rhasspy Component Architecture and Licensing

### Component Licensing Diagram

```mermaid
graph TD
    subgraph "Rhasspy Core Components"
        RhasspyCore["rhasspy (MIT)"]
        RhasspyProfile["rhasspy-profile (MIT)"]
        RhasspyServer["rhasspy-server-hermes (MIT)"]
        RhasspyHermes["rhasspy-hermes (MIT)"]
        RhasspySupervisor["rhasspy-supervisor (MIT)"]
    end

    subgraph "Speech to Text"
        ASR["rhasspy-asr (MIT)"]
        ASR_Kaldi["rhasspy-asr-kaldi (MIT)"]
        ASR_DeepSpeech["rhasspy-asr-deepspeech (MIT)"]
        ASR_Pocketsphinx["rhasspy-asr-pocketsphinx (MIT)"]
    end

    subgraph "Wake Word Detection"
        Wake_Porcupine["rhasspy-wake-porcupine (MIT)"]
        Wake_Snowboy["rhasspy-wake-snowboy (MIT)"]
        Wake_Precise["rhasspy-wake-precise (MIT)"]
        Wake_Raven["rhasspy-wake-raven (MIT)"]
    end

    subgraph "Intent Recognition"
        NLU["rhasspy-nlu (MIT)"]
        Fuzzywuzzy["rhasspy-fuzzywuzzy (MIT)"]
        Snips_NLU["rhasspy-snips-nlu (MIT)"]
        Rasa_NLU["rhasspy-rasa-nlu (MIT)"]
    end

    subgraph "Text to Speech"
        TTS_CLI["rhasspy-tts-cli (MIT)"]
        TTS_Wavenet["rhasspy-tts-wavenet (MIT)"]
        TTS_Larynx["rhasspy-tts-larynx (MIT)"]
    end

    RhasspyCore --- RhasspyProfile
    RhasspyCore --- RhasspyServer
    RhasspyCore --- RhasspySupervisor
    RhasspyCore --- RhasspyHermes

    RhasspyHermes --- ASR
    RhasspyHermes --- NLU
    RhasspyHermes --- TTS_CLI
    RhasspyHermes --- Wake_Porcupine
    RhasspyHermes --- Wake_Snowboy
    RhasspyHermes --- Wake_Precise
    RhasspyHermes --- Wake_Raven

    ASR --- ASR_Kaldi
    ASR --- ASR_DeepSpeech
    ASR --- ASR_Pocketsphinx

    NLU --- Fuzzywuzzy
    NLU --- Snips_NLU
    NLU --- Rasa_NLU
```

Rhasspy is composed of multiple components, each residing in its own repository. All Rhasspy components are licensed under the MIT license. The diagram above illustrates the main components of Rhasspy and their relationships.

Sources: [README.md:151-196](), [docs/reference.md:130-136]()

## Rhasspy Repositories

All Rhasspy repositories are licensed under the MIT license. The main repositories include:

| Repository | Purpose |
| --- | --- |
| rhasspy | Main repository for Rhasspy, integrating all components |
| rhasspy-asr | Base package for speech recognition |
| rhasspy-asr-deepspeech | Speech recognition using Mozilla DeepSpeech |
| rhasspy-asr-kaldi | Speech recognition using Kaldi |
| rhasspy-asr-pocketsphinx | Speech recognition using Pocketsphinx |
| rhasspy-dialogue-hermes | Dialogue management with Hermes MQTT |
| rhasspy-fuzzywuzzy | Intent recognition using fuzzy string matching |
| rhasspy-hermes | Python classes for Hermes MQTT protocol |
| rhasspy-nlu | Natural language understanding for Rhasspy |
| rhasspy-profile | Profile management for Rhasspy |
| rhasspy-server-hermes | Web server for Rhasspy |
| rhasspy-tts-cli-hermes | Command-line text to speech for Hermes MQTT |
| rhasspy-wake-porcupine | Porcupine wake word service |
| rhasspy-wake-raven | Wake word detection using Raven |

A complete list of repositories can be found in the main Rhasspy repository on GitHub. All repositories follow the MIT license.

Sources: [README.md:151-196]()

## Third-Party Dependencies and Their Licenses

### Dependencies Licensing Diagram

```mermaid
graph TD
    subgraph "Rhasspy Components"
        Rhasspy["Rhasspy Core (MIT)"]
    end

    subgraph "License Categories"
        MIT["MIT License Components"]
        Apache["Apache 2.0 Components"]
        GPL["GPL Components"]
        LGPL["LGPL Components"]
        Other["Other Licenses"]
    end

    Rhasspy --- MIT
    Rhasspy --- Apache
    Rhasspy --- GPL
    Rhasspy --- LGPL
    Rhasspy --- Other

    MIT --- MIT_List["Larynx, Raven, Phonetisaurus, gruut, OpenTTS"]
    Apache --- Apache_List["Kaldi, Porcupine, Snowboy, SnipsNLU, RasaNLU, PicoTTS, NanoTTS, OpenGrm"]
    GPL --- GPL_List["eSpeak (GPL 3.0), Mycroft Precise (GPL 3.0), Fuzzywuzzy (GPL 2.0)"]
    LGPL --- LGPL_List["MaryTTS (LGPL 3.0), num2words (LGPL 3.0), KenLM (LGPL 2.1)"]
    Other --- Other_List["Pocketsphinx (BSD), Flite (BSD), DeepSpeech (MPL 2.0), Mozilla TTS (MPL 2.0), Wavenet (Proprietary)"]
```

Rhasspy relies on various third-party tools and libraries to provide its functionality. The diagram above illustrates the major categories of third-party dependencies by license type.

Sources: [docs/reference.md:10-37](), [docs/speech-to-text.md:5-32](), [docs/text-to-speech.md:6-36](), [docs/master-plan.md:43-187]()

### License Details by Component Type

#### Speech Recognition

- **CMU Pocketsphinx** - BSD-like license
- **Kaldi** - Apache 2.0 license
- **Mozilla DeepSpeech** - Mozilla Public License 2.0

#### Text to Speech

- **eSpeak** - GPL 3.0
- **flite** - BSD-like license
- **PicoTTS** - Apache 2.0 license
- **NanoTTS** - Apache 2.0 license
- **MaryTTS** - LGPL 3.0
- **Mozilla TTS** - Mozilla Public License 2.0
- **Larynx** - MIT License
- **Google Wavenet** - Proprietary (requires Google Cloud account)

#### Wake Word Detection

- **Porcupine** - Apache 2.0 license
- **Snowboy** - Apache 2.0 license
- **Mycroft Precise** - GPL 3.0
- **Raven** - MIT License

#### Natural Language Understanding

- **Fuzzywuzzy** - GPL 2.0
- **Snips NLU** - Apache 2.0 license
- **Rasa NLU** - Apache 2.0 license
- **OpenGrm** - Apache 2.0 license
- **KenLM** - LGPL 2.1

#### Other Tools

- **Phonetisaurus** - MIT License
- **gruut** - MIT License
- **num2words** - LGPL 3.0

Sources: [docs/reference.md:10-37](), [docs/speech-to-text.md:5-32](), [docs/text-to-speech.md:6-36](), [docs/master-plan.md:43-187]()

## Compatibility Matrix

The table below shows which speech-to-text and text-to-speech tools are available for each supported language:

| Language | Speech-to-Text Options | Text-to-Speech Options |
| --- | --- | --- |
| English (en) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, flite, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Larynx, Wavenet |
| German (de) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Larynx, Wavenet |
| French (fr) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Larynx, Wavenet |
| Spanish (es) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, PicoTTS, NanoTTS, OpenTTS, Larynx, Wavenet |
| Italian (it) | Kaldi, Pocketsphinx, DeepSpeech | eSpeak, PicoTTS, NanoTTS, MaryTTS, OpenTTS, Larynx, Wavenet |
| Dutch (nl) | Kaldi, Pocketsphinx | eSpeak, OpenTTS, Larynx, Wavenet |
| Russian (ru) | Kaldi, Pocketsphinx | eSpeak, MaryTTS, OpenTTS, Larynx, Wavenet |

This table represents the officially supported components. For a full list of supported languages and components, see [Supported Languages](#1.2).

Sources: [docs/reference.md:10-37](), [docs/speech-to-text.md:5-32](), [docs/text-to-speech.md:6-36]()

## Language Resources

Rhasspy uses various language resources for different languages. These resources may have their own licenses:

- **Acoustic Models** - Typically derived from open-source datasets like Mozilla Common Voice, VoxForge, etc.
- **Language Models** - Trained on open-source text corpora
- **Pronunciation Dictionaries** - Derived from resources like Wiktionary, CMU Dictionary, etc.

Each language profile in Rhasspy may have specific credits for the resources used in that language.

Sources: [docs/master-plan.md:42-127]()

## Acknowledgements

Rhasspy would not be possible without the contributions of many individuals and organizations. Special thanks to:

- **Michael Hansen** - Creator and maintainer of Rhasspy
- **All Rhasspy Contributors** - For their code, bug reports, ideas, and feedback
- **The Open Source Community** - For creating and maintaining the tools and libraries that Rhasspy builds upon
- **The Mozilla Foundation** - For their work on DeepSpeech and TTS
- **Snips.AI** - For the Hermes protocol used in Rhasspy's component communication
- **Home Assistant Community** - For their integration and feedback

Sources: [README.md:146-149](), [docs/contributing.md](), [docs/index.md:147-150]()

## License Implications for Users

When using Rhasspy, it's important to be aware of the licensing implications of the components you choose to use:

1. **Rhasspy Core Components**: All MIT licensed, allowing for free use, modification, and distribution
2. **GPL Components** (like eSpeak, Precise, Fuzzywuzzy): Require that any modifications or derivative works also be released under the GPL
3. **LGPL Components** (like MaryTTS, KenLM): Allow linking with non-(L)GPL software, but modifications to the LGPL code itself must be released under LGPL
4. **Proprietary Components** (Google Wavenet): May have usage restrictions and require an account or payment

Depending on your use case, you may want to select components with compatible licenses. For purely personal use, these distinctions are generally not an issue.

Sources: [docs/license.md](), [docs/contributing.md:98-102]()

---

This document provides an overview of the licenses and credits for Rhasspy and its dependencies. If you notice any inaccuracies or omissions, please consider contributing to this documentation.