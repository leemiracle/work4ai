<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 6 User Interfaces · fetched 2026-11-25 -->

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

