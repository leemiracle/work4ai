<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 7 Integration · fetched 2026-11-25 -->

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

