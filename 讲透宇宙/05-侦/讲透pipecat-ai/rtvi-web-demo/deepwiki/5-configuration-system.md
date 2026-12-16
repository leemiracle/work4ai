<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 5 Configuration System · fetched 2026-11-25 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Configuration/ModelSelect.tsx](src/components/Configuration/ModelSelect.tsx)
- [src/components/Configuration/VoiceSelect.tsx](src/components/Configuration/VoiceSelect.tsx)
- [src/components/Configuration/index.tsx](src/components/Configuration/index.tsx)
- [src/config.ts](src/config.ts)

</details>



The Configuration System in the RTVI Web Demo provides a framework for customizing and controlling the behavior of the voice conversation experience. This system allows users to select different language models, voices, and adjust other parameters that affect how the AI agent communicates and responds.

## Purpose and Scope

This document covers the configuration architecture, components, and update mechanisms that enable runtime customization of the RTVI demo. The configuration system primarily focuses on:

- Selecting and configuring the Large Language Model (LLM)
- Configuring Text-to-Speech (TTS) voices
- Managing default settings and predefined options
- Handling runtime configuration updates

For information about the Voice Activity Detection (VAD) settings, see [Voice Activity Detection](#6.1).

## Configuration Architecture

The configuration system consists of three main parts:

1. **Configuration Definitions**: Constants, types, and default values defined in the config file
2. **Configuration UI Components**: React components that provide user interfaces for changing settings
3. **Configuration Update Mechanism**: Logic to apply configuration changes to the RTVI client

```mermaid
flowchart TD
    subgraph "Configuration Definitions"
        configFile["config.ts"]
        llmModels["LLM Models"]
        ttsVoices["TTS Voices"]
        defaultConfig["Default Config"]
    end
    
    subgraph "Configuration UI Components"
        configComponent["Configuration Component"]
        modelSelect["ModelSelect Component"]
        voiceSelect["VoiceSelect Component"]
    end
    
    subgraph "RTVI Client"
        client["RTVIClient"]
        llmHelper["LLMHelper"]
    end
    
    configFile --> llmModels
    configFile --> ttsVoices
    configFile --> defaultConfig
    
    llmModels --> modelSelect
    ttsVoices --> voiceSelect
    
    modelSelect --> configComponent
    voiceSelect --> configComponent
    
    configComponent -- "updateConfig()" --> client
    client -- "getHelper()" --> llmHelper
    llmHelper -- "appendToMessages()" --> client
```

Sources:
- [src/config.ts:1-83]()
- [src/components/Configuration/index.tsx:1-74]()
- [src/components/Configuration/ModelSelect.tsx:1-30]()
- [src/components/Configuration/VoiceSelect.tsx:1-30]()

## Configuration Data Structure

The configuration system uses several key data structures to represent configuration options:

```mermaid
classDiagram
    class Voice {
        +string label
        +string id
    }
    
    class LLMModel {
        +string label
        +string id
    }
    
    class Language {
        +string language
        +string model_id
        +string code
        +string voice
    }
    
    class RTVIClientConfigOption {
        +string service
        +array options
    }
    
    RTVIClientConfigOption -- LLMModel: configures
    RTVIClientConfigOption -- Voice: configures
    Language -- Voice: references
```

### Configuration Types

| Type | Description | Properties | Example |
|------|-------------|------------|---------|
| `Voice` | Represents a TTS voice option | `label`, `id` | `{ label: "Default", id: "79a125e8-cd45-4c13-8a67-188112f4dd22" }` |
| `LLMModel` | Represents an LLM model option | `label`, `id` | `{ label: "LLama3 70b", id: "llama-3.1-70b-versatile" }` |
| `Language` | Represents a supported language | `language`, `model_id`, `code`, `voice` | `{ language: "English", model_id: "sonic-english", code: "en", voice: "79a125e8-cd45-4c13-8a67-188112f4dd22" }` |

Sources:
- [src/config.ts:16-31]()
- [src/config.ts:33-58]()

## Configuration Constants

The configuration system defines several important constants:

### System Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `BOT_READY_TIMEOUT` | 30 seconds | Maximum time to wait for the bot to become ready |
| `LATENCY_MIN` | 300ms | Minimum latency threshold for metrics |
| `LATENCY_MAX` | 3000ms | Maximum latency threshold for metrics |

### Voice Activity Detection Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `VAD_POSITIVE_SPEECH_THRESHOLD` | 0.8 | Threshold to determine speech detection |
| `VAD_NEGATIVE_SPEECH_THRESHOLD` | 0.65 | Threshold to determine speech end |
| `VAD_MIN_SPEECH_FRAMES` | 5 | Minimum frames required to trigger speech detection |
| `VAD_REDEMPTION_FRAMES` | 3 | Frames to wait before ending speech detection |
| `VAD_PRESPEECH_PAD_FRAMES` | 1 | Frames to include before speech start |

Sources:
- [src/config.ts:7-14]()

## Default Configuration

The system provides default configuration values for the LLM service:

```mermaid
flowchart TD
    subgraph "Default Configuration"
        defaultConfig["defaultConfig"]
        llmService["Service: llm"]
        modelOption["Option: model\nValue: meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"]
        messagesOption["Option: initial_messages\nValue: system prompt"]
        runOnConfig["Option: run_on_config\nValue: true"]
    end
    
    defaultConfig --> llmService
    llmService --> modelOption
    llmService --> messagesOption
    llmService --> runOnConfig
```

The default LLM prompt sets up the AI assistant's persona and behavior guidelines:

```
You are a assistant called ExampleBot. You can ask me anything.
Keep responses brief and legible.
Your responses will converted to audio. Please do not include any special characters in your response other than '!' or '?'.
Start by briefly introducing yourself.
```

Sources:
- [src/config.ts:60-82]()

## Configuration Components

The configuration UI is built using three main React components:

1. **Configuration**: The parent component that coordinates configuration changes
2. **ModelSelect**: Component for selecting the LLM model
3. **VoiceSelect**: Component for selecting the TTS voice

### Configuration Component

The main `Configuration` component manages the user interface for changing configuration settings and handles the logic for applying those changes to the RTVI client. It takes a `showAllOptions` prop to conditionally display advanced options.

Key responsibilities:
- Accessing the RTVI client and LLM helper
- Providing methods to update configuration
- Rendering model and voice selection components
- Optionally triggering immediate LLM responses after configuration changes

Sources:
- [src/components/Configuration/index.tsx:10-71]()

### ModelSelect Component

The `ModelSelect` component renders a dropdown for selecting the LLM model. It:
- Receives an `onSelect` callback function
- Renders options based on the `llmModels` array from the configuration
- Triggers the callback when a selection is made

Sources:
- [src/components/Configuration/ModelSelect.tsx:12-27]()

### VoiceSelect Component

The `VoiceSelect` component renders a dropdown for selecting the TTS voice. It:
- Receives an `onSelect` callback function
- Renders options based on the `ttsVoices` array from the configuration
- Triggers the callback when a selection is made

Sources:
- [src/components/Configuration/VoiceSelect.tsx:12-27]()

## Configuration Update Flow

The configuration update process is a key functionality that allows runtime changes to the RTVI system behavior:

```mermaid
sequenceDiagram
    participant User
    participant ConfigUI as "Configuration UI"
    participant RTVIClient
    participant LLMHelper
    participant Backend as "RTVI Backend"
    
    User->>ConfigUI: Select new model/voice
    ConfigUI->>RTVIClient: updateConfig(serviceConfig, shouldInterrupt)
    Note over RTVIClient: Determine if interrupt needed
    RTVIClient->>Backend: Send configuration update
    
    alt Configuration change with immediate response
        ConfigUI->>LLMHelper: appendToMessages(message, runImmediately)
        LLMHelper->>RTVIClient: Process message
        RTVIClient->>Backend: Execute LLM request
        Backend->>RTVIClient: LLM response
        RTVIClient->>User: Audio/visual response
    end
```

The configuration update process follows these steps:

1. User selects a new model or voice in the UI
2. The relevant handler method (`handleModelChange` or `handleVoiceChange`) is called
3. The `updateConfig` method constructs a configuration object and sends it to the RTVI client
4. If appropriate, an immediate LLM response is triggered to acknowledge the change

For model changes, the system:
- Updates the LLM service configuration with the new model ID
- If the client is in "ready" state, sends a message to the LLM to acknowledge the change

For voice changes, the system:
- Updates the TTS service configuration with the new voice ID
- Prompts the LLM to ask the user about the new voice

Sources:
- [src/components/Configuration/index.tsx:16-61]()

## Integration with Application Flow

The Configuration system is part of the initial setup phase of the application:

```mermaid
flowchart LR
    splash["Splash Screen"] --> configure["Configure Component"]
    configure --> session["Session Component"]
    
    subgraph "Configure Component"
        deviceSelect["Device Selection"]
        configComponent["Configuration Component"]
        connectButton["Connect Button"]
    end
    
    deviceSelect --> configComponent
    configComponent --> connectButton
    connectButton --> session
```

The configuration UI is shown during the setup phase, before the user connects to the RTVI backend and starts a conversation. Once the user has configured the settings and clicked "Connect", the application transitions to the Session phase where the conversation with the AI agent takes place.

Sources:
- [src/components/Configuration/index.tsx:10-71]()

## Summary

The Configuration System provides a flexible framework for customizing the RTVI Web Demo experience. Through a combination of predefined options and UI components, users can select different LLM models and TTS voices, and the system handles applying these changes to the RTVI client, potentially with immediate feedback from the AI assistant to acknowledge the changes.

This system enables seamless customization without requiring application restarts, enhancing the interactive nature of the demo while maintaining a clean separation between configuration definition, UI representation, and runtime application.

---

