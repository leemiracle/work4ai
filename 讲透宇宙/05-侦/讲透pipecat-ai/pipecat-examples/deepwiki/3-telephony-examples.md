<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-examples · page 3 Telephony Examples · fetched 2026-11-25 -->

# Telephony Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phone-chatbot/daily-pstn-dial-in/Dockerfile](phone-chatbot/daily-pstn-dial-in/Dockerfile)
- [phone-chatbot/daily-pstn-dial-in/README.md](phone-chatbot/daily-pstn-dial-in/README.md)
- [phone-chatbot/daily-pstn-dial-in/bot.py](phone-chatbot/daily-pstn-dial-in/bot.py)
- [phone-chatbot/daily-pstn-dial-in/env.example](phone-chatbot/daily-pstn-dial-in/env.example)
- [phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml](phone-chatbot/daily-pstn-dial-in/pcc-deploy.toml)
- [phone-chatbot/daily-pstn-dial-in/pyproject.toml](phone-chatbot/daily-pstn-dial-in/pyproject.toml)
- [twilio-chatbot/inbound/Dockerfile](twilio-chatbot/inbound/Dockerfile)
- [twilio-chatbot/inbound/README.md](twilio-chatbot/inbound/README.md)
- [twilio-chatbot/inbound/bot.py](twilio-chatbot/inbound/bot.py)
- [twilio-chatbot/inbound/env.example](twilio-chatbot/inbound/env.example)
- [twilio-chatbot/inbound/pcc-deploy.toml](twilio-chatbot/inbound/pcc-deploy.toml)
- [twilio-chatbot/inbound/pyproject.toml](twilio-chatbot/inbound/pyproject.toml)
- [twilio-chatbot/outbound/Dockerfile](twilio-chatbot/outbound/Dockerfile)
- [twilio-chatbot/outbound/README.md](twilio-chatbot/outbound/README.md)
- [twilio-chatbot/outbound/bot.py](twilio-chatbot/outbound/bot.py)
- [twilio-chatbot/outbound/env.example](twilio-chatbot/outbound/env.example)
- [twilio-chatbot/outbound/pcc-deploy.toml](twilio-chatbot/outbound/pcc-deploy.toml)
- [twilio-chatbot/outbound/pyproject.toml](twilio-chatbot/outbound/pyproject.toml)
- [twilio-chatbot/outbound/server.py](twilio-chatbot/outbound/server.py)
- [twilio-chatbot/outbound/server_utils.py](twilio-chatbot/outbound/server_utils.py)

</details>



This page provides an overview of the telephony integration examples that demonstrate how to build voice AI applications over traditional phone networks (PSTN). These examples show three distinct approaches to handling phone calls: receiving inbound calls via Twilio, making outbound calls via Twilio, and receiving calls through Daily's PSTN capabilities.

For multi-platform client examples using WebRTC, see [Simple Chatbot Example](#2). For cloud deployment patterns, see [Cloud Deployment Examples](#4).

## Overview of Telephony Integration Types

The repository contains three telephony examples, each demonstrating a different integration pattern:

| Example | Direction | Transport | Primary Use Case |
|---------|-----------|-----------|------------------|
| **Twilio Inbound** | Inbound | Twilio Media Streams → FastAPI WebSocket | Customer support hotlines, IVR systems |
| **Twilio Outbound** | Outbound | FastAPI server initiates call → Twilio Media Streams | Appointment reminders, surveys, proactive notifications |
| **Daily PSTN Dial-in** | Inbound | Daily telephony → Daily room with SIP | Conference lines, dial-in meetings |

Sources: [twilio-chatbot/inbound/README.md:1-24](), [twilio-chatbot/outbound/README.md:1-22](), [phone-chatbot/daily-pstn-dial-in/README.md:1-14]()

## Common Architecture Patterns

All telephony examples share a common Pipecat pipeline structure but differ in their transport and call initiation mechanisms:

### Telephony Call Flow Comparison

```mermaid
graph TB
    subgraph "Twilio Inbound Flow"
        TI1["Caller dials<br/>Twilio number"]
        TI2["Twilio fetches TwiML<br/>from TwiML Bin"]
        TI3["TwiML instructs:<br/>Connect to WebSocket"]
        TI4["Twilio Media Streams<br/>establishes WebSocket"]
        TI5["bot.py (FastAPIWebsocketTransport)<br/>handles call"]
        
        TI1 --> TI2
        TI2 --> TI3
        TI3 --> TI4
        TI4 --> TI5
    end
    
    subgraph "Twilio Outbound Flow"
        TO1["POST /dialout<br/>with to_number"]
        TO2["server.py calls<br/>Twilio REST API"]
        TO3["Twilio initiates call<br/>to recipient"]
        TO4["Twilio fetches TwiML<br/>from POST /twiml"]
        TO5["TwiML instructs:<br/>Connect to WebSocket"]
        TO6["Twilio Media Streams<br/>establishes WebSocket"]
        TO7["bot.py (FastAPIWebsocketTransport)<br/>handles call"]
        
        TO1 --> TO2
        TO2 --> TO3
        TO3 --> TO4
        TO4 --> TO5
        TO5 --> TO6
        TO6 --> TO7
    end
    
    subgraph "Daily PSTN Flow"
        DP1["Caller dials<br/>Daily number"]
        DP2["Daily calls webhook<br/>/daily-dialin-webhook"]
        DP3["Webhook creates<br/>Daily room with SIP"]
        DP4["Caller on hold<br/>with music"]
        DP5["bot.py (DailyTransport)<br/>joins room"]
        DP6["Daily forwards call<br/>to room"]
        
        DP1 --> DP2
        DP2 --> DP3
        DP3 --> DP4
        DP4 --> DP5
        DP5 --> DP6
    end
```

Sources: [twilio-chatbot/inbound/README.md:16-23](), [twilio-chatbot/outbound/README.md:6-15](), [phone-chatbot/daily-pstn-dial-in/README.md:6-14]()

## Pipeline Configuration for Telephony

All telephony examples use specialized pipeline configurations optimized for phone networks:

### Audio Sample Rate

Telephony networks use 8 kHz audio sampling, which all examples configure explicitly:

```python
PipelineParams(
    audio_in_sample_rate=8000,
    audio_out_sample_rate=8000,
    enable_metrics=True,
    enable_usage_metrics=True,
)
```

This contrasts with WebRTC examples that typically use 16 kHz or higher.

Sources: [twilio-chatbot/inbound/bot.py:138-144](), [twilio-chatbot/outbound/bot.py:73-79](), [phone-chatbot/daily-pstn-dial-in/bot.py:84-92]()

### Standard Pipeline Structure

All telephony examples follow the same pipeline pattern:

```mermaid
graph LR
    A["transport.input()"] --> B["DeepgramSTTService"]
    B --> C["LLMContextAggregatorPair.user()"]
    C --> D["LLM Service<br/>(OpenAI/Google)"]
    D --> E["CartesiaTTSService"]
    E --> F["transport.output()"]
    F --> G["LLMContextAggregatorPair.assistant()"]
```

Sources: [twilio-chatbot/inbound/bot.py:124-135](), [twilio-chatbot/outbound/bot.py:60-69](), [phone-chatbot/daily-pstn-dial-in/bot.py:72-82]()

## Transport Layer Components

### Twilio Examples: TwilioFrameSerializer

Both Twilio examples use `TwilioFrameSerializer` to handle Twilio's Media Streams protocol:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `TwilioFrameSerializer` | Serializes/deserializes audio frames for Twilio's WebSocket protocol | `stream_sid`, `call_sid`, `account_sid`, `auth_token` |
| `FastAPIWebsocketTransport` | WebSocket transport for Twilio Media Streams | `audio_in_enabled`, `audio_out_enabled`, `add_wav_header=False` |
| `SileroVADAnalyzer` | Voice activity detection for interruption handling | Default parameters |

The serializer initialization pattern:

```python
serializer = TwilioFrameSerializer(
    stream_sid=call_data["stream_id"],
    call_sid=call_data["call_id"],
    account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
    auth_token=os.getenv("TWILIO_AUTH_TOKEN", ""),
)
```

Sources: [twilio-chatbot/inbound/bot.py:184-189](), [twilio-chatbot/outbound/bot.py:111-116]()

### Daily PSTN Example: DailyDialinSettings

The Daily PSTN example uses `DailyDialinSettings` to configure SIP dial-in capabilities:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `DailyDialinSettings` | Configures Daily's SIP dial-in integration | `call_id`, `call_domain` |
| `DailyTransport` | WebRTC transport with dial-in support | `api_key`, `api_url`, `dialin_settings` |
| `DailyDialinRequest` | Type-safe representation of dial-in webhook data | `dialin_settings`, `daily_api_key`, `daily_api_url` |

The dial-in configuration pattern:

```python
request = DailyDialinRequest.model_validate(runner_args.body)

daily_dialin_settings = DailyDialinSettings(
    call_id=request.dialin_settings.call_id,
    call_domain=request.dialin_settings.call_domain,
)

transport = DailyTransport(
    runner_args.room_url,
    runner_args.token,
    "Daily PSTN Dial-in Bot",
    params=DailyParams(
        api_key=request.daily_api_key,
        api_url=request.daily_api_url,
        dialin_settings=daily_dialin_settings,
        # ... additional params
    ),
)
```

Sources: [phone-chatbot/daily-pstn-dial-in/bot.py:129-150]()

## Call Metadata and Personalization

All telephony examples provide access to call metadata that can be used to personalize conversations:

### Twilio Inbound: REST API Lookup

The inbound example demonstrates fetching call information via Twilio's REST API:

```python
async def get_call_info(call_sid: str) -> dict:
    """Fetch call information from Twilio REST API"""
    # Returns: from_number, to_number, status, etc.
```

This allows looking up customer information based on the caller's phone number.

Sources: [twilio-chatbot/inbound/bot.py:40-80](), [twilio-chatbot/inbound/bot.py:177-182]()

### Twilio Outbound: TwiML Parameters

The outbound example passes call metadata via TwiML stream parameters:

```python
# In server_utils.py generate_twiml():
stream.parameter(name="to_number", value=twiml_request.to_number)
stream.parameter(name="from_number", value=twiml_request.from_number)

# In bot.py:
body_data = call_data.get("body", {})
to_number = body_data.get("to_number")
from_number = body_data.get("from_number")
```

Sources: [twilio-chatbot/outbound/server_utils.py:189-192](), [twilio-chatbot/outbound/bot.py:105-109]()

### Daily PSTN: Dial-in Request

The Daily example receives caller information in the dial-in webhook request:

```python
request = DailyDialinRequest.model_validate(runner_args.body)
if request.dialin_settings.From:
    logger.info(f"Handling call from: {request.dialin_settings.From}")
```

Sources: [phone-chatbot/daily-pstn-dial-in/bot.py:129-155]()

## Deployment Patterns

### Telephony Deployment Architecture

```mermaid
graph TB
    subgraph "Local Development"
        LD1["ngrok tunnel<br/>port 7860"]
        LD2["Local server<br/>bot.py + FastAPI"]
        LD3["TwiML Bin points to<br/>ngrok URL"]
        
        LD1 --> LD2
        LD3 -.configures.-> LD1
    end
    
    subgraph "Pipecat Cloud - Twilio"
        PC1["TwiML Bin<br/>wss://api.pipecat.daily.co/ws/twilio"]
        PC2["Pipecat Cloud<br/>WebSocket router"]
        PC3["Dockerized bot<br/>AGENT_NAME.ORGANIZATION_NAME"]
        PC4["Parameter:<br/>_pipecatCloudServiceHost"]
        
        PC1 --> PC4
        PC4 --> PC2
        PC2 --> PC3
    end
    
    subgraph "Pipecat Cloud - Daily PSTN"
        PD1["Daily phone number<br/>webhook config"]
        PD2["Pipecat Cloud<br/>/v1/public/webhooks/{org}/{agent}/dialin"]
        PD3["Pipecat Cloud<br/>creates Daily room"]
        PD4["Dockerized bot<br/>joins room"]
        
        PD1 --> PD2
        PD2 --> PD3
        PD3 --> PD4
    end
    
    subgraph "Hybrid - Outbound"
        HO1["server.py deployed<br/>on Cloud Run/EC2"]
        HO2["POST /dialout<br/>initiates call"]
        HO3["Twilio API<br/>makes call"]
        HO4["Bot on Pipecat Cloud<br/>or local server"]
        
        HO1 --> HO2
        HO2 --> HO3
        HO3 --> HO4
    end
```

Sources: [twilio-chatbot/inbound/README.md:79-117](), [twilio-chatbot/inbound/README.md:134-165](), [twilio-chatbot/outbound/README.md:129-161](), [phone-chatbot/daily-pstn-dial-in/README.md:119-142]()

### Key Deployment Differences

| Aspect | Twilio Inbound/Outbound | Daily PSTN |
|--------|-------------------------|------------|
| **Local Testing** | ngrok + TwiML Bin configuration | ngrok + webhook endpoint |
| **Production Bot** | Pipecat Cloud or self-hosted | Pipecat Cloud or self-hosted |
| **Production Server** | Outbound needs separate server deployment | Webhook handled by Pipecat Cloud |
| **Configuration** | `_pipecatCloudServiceHost` parameter in TwiML | Webhook URL in Daily phone number config |
| **Transport Setup** | `parse_telephony_websocket()` detects Twilio | `DailyDialinRequest` from runner args |

Sources: [twilio-chatbot/inbound/README.md:64-80](), [twilio-chatbot/outbound/README.md:66-80](), [phone-chatbot/daily-pstn-dial-in/README.md:85-117]()

## Environment Configuration

All telephony examples require similar environment variables but with different platform-specific credentials:

### Common AI Service Keys

| Variable | Service | Used For |
|----------|---------|----------|
| `DEEPGRAM_API_KEY` | Deepgram | Speech-to-text (STT) |
| `CARTESIA_API_KEY` | Cartesia | Text-to-speech (TTS) |
| `OPENAI_API_KEY` or `GOOGLE_API_KEY` | OpenAI or Google | Language model (LLM) |

### Platform-Specific Credentials

**Twilio Examples:**
- `TWILIO_ACCOUNT_SID` - Account identifier
- `TWILIO_AUTH_TOKEN` - Authentication token
- `LOCAL_SERVER_URL` (outbound only) - ngrok or deployed server URL

**Daily PSTN Example:**
- `DAILY_API_KEY` - Daily API credentials

Sources: [twilio-chatbot/inbound/env.example:1-6](), [twilio-chatbot/outbound/env.example:1-14](), [phone-chatbot/daily-pstn-dial-in/env.example:1-7]()

## Event Handlers

All telephony examples implement event handlers to manage call lifecycle:

### Twilio Event Handlers

```python
@transport.event_handler("on_client_connected")
async def on_client_connected(transport, client):
    # Twilio inbound: Start recording and initiate conversation
    await audiobuffer.start_recording()
    messages.append({"role": "system", "content": "Please introduce yourself to the user."})
    await task.queue_frames([LLMRunFrame()])

@transport.event_handler("on_client_disconnected")
async def on_client_disconnected(transport, client):
    # Clean up and cancel task
    await task.cancel()
```

Sources: [twilio-chatbot/inbound/bot.py:147-157](), [twilio-chatbot/outbound/bot.py:82-90]()

### Daily PSTN Event Handlers

```python
@transport.event_handler("on_first_participant_joined")
async def on_first_participant_joined(transport, participant):
    logger.debug(f"First participant joined: {participant['id']}")
    await task.queue_frames([LLMRunFrame()])

@transport.event_handler("on_dialin_error")
async def on_dialin_error(transport, data):
    logger.error(f"Dial-in error: {data}")
    await task.cancel()
```

Sources: [phone-chatbot/daily-pstn-dial-in/bot.py:94-107]()

## Code Entity Reference

### Key Classes and Functions by Example

**Twilio Inbound ([twilio-chatbot/inbound/bot.py]()):
- `get_call_info()` [40-80]() - Fetches call metadata from Twilio REST API
- `run_bot()` [99-169]() - Main bot runtime with FastAPI WebSocket transport
- `bot()` [172-203]() - Entry point using Pipecat runner

**Twilio Outbound ([twilio-chatbot/outbound/]()):
- `server.py`:
  - `/dialout` endpoint [34-57]() - Initiates outbound call via Twilio API
  - `/twiml` endpoint [60-80]() - Generates TwiML for WebSocket connection
  - `/ws` endpoint [83-105]() - WebSocket handler for bot
- `server_utils.py`:
  - `DialoutRequest` [16-28]() - Request model for outbound calls
  - `make_twilio_call()` [88-122]() - Calls Twilio REST API
  - `generate_twiml()` [168-205]() - Creates TwiML with stream parameters
  - `get_websocket_url()` [145-165]() - Environment-aware URL generation
- `bot.py`:
  - `run_bot()` [36-94]() - Bot runtime implementation
  - `bot()` [97-131]() - Entry point with metadata extraction

**Daily PSTN ([phone-chatbot/daily-pstn-dial-in/bot.py]()):
- `run_bot()` [36-110]() - Bot runtime with Daily transport
- `bot()` [113-161]() - Entry point with dial-in request parsing

Sources: All file paths cited above

## Dependencies and Package Requirements

All telephony examples use the Pipecat framework with telephony-specific extensions:

### Common Dependencies

```toml
pipecat-ai[websocket,cartesia,deepgram,runner]>=0.0.91
```

### Platform-Specific Dependencies

**Twilio Examples:**
- `twilio` package for REST API calls (outbound only)
- `silero` for voice activity detection
- `google` or `openai` for LLM service

**Daily PSTN Example:**
- `pipecat-ai[daily,...]` for Daily transport
- `local-smart-turn-v3` for turn-taking analysis
- `openai` for LLM service

Sources: [twilio-chatbot/inbound/pyproject.toml:7-8](), [twilio-chatbot/outbound/pyproject.toml:7-11](), [phone-chatbot/daily-pstn-dial-in/pyproject.toml:6-9]()

---

