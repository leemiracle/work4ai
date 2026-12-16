<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · extra page Realtime Provider Backends · fetched 2026-11-25 -->

# Realtime Provider Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/realtime/azure.md](docs/realtime/azure.md)
- [docs/realtime/deployment.md](docs/realtime/deployment.md)
- [docs/realtime/elevenlabs.md](docs/realtime/elevenlabs.md)
- [docs/realtime/history.md](docs/realtime/history.md)
- [docs/realtime/openai.md](docs/realtime/openai.md)
- [docs/realtime/overview.md](docs/realtime/overview.md)
- [pydantic_ai_slim/pydantic_ai/models/openai/_responses_websocket.py](pydantic_ai_slim/pydantic_ai/models/openai/_responses_websocket.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_core.py](pydantic_ai_slim/pydantic_ai/realtime/_core.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_inferred_lifecycle.py](pydantic_ai_slim/pydantic_ai/realtime/_inferred_lifecycle.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_openai_lifecycle.py](pydantic_ai_slim/pydantic_ai/realtime/_openai_lifecycle.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_openai_webrtc.py](pydantic_ai_slim/pydantic_ai/realtime/_openai_webrtc.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_utils.py](pydantic_ai_slim/pydantic_ai/realtime/_utils.py)
- [pydantic_ai_slim/pydantic_ai/realtime/azure.py](pydantic_ai_slim/pydantic_ai/realtime/azure.py)
- [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs.py](pydantic_ai_slim/pydantic_ai/realtime/elevenlabs.py)
- [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py](pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py)
- [pydantic_ai_slim/pydantic_ai/realtime/model.py](pydantic_ai_slim/pydantic_ai/realtime/model.py)
- [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py](pydantic_ai_slim/pydantic_ai/realtime/openai_live.py)
- [pydantic_ai_slim/pydantic_ai/realtime/profiles.py](pydantic_ai_slim/pydantic_ai/realtime/profiles.py)
- [pydantic_ai_slim/pydantic_ai/realtime/settings.py](pydantic_ai_slim/pydantic_ai/realtime/settings.py)
- [tests/realtime/cassettes/test_azure_voice_live_ws/test_cascade_model_speaks_with_azure_voice.yaml](tests/realtime/cassettes/test_azure_voice_live_ws/test_cascade_model_speaks_with_azure_voice.yaml)
- [tests/realtime/cassettes/test_azure_voice_live_ws/test_cascade_reasoning_model_settings_are_adapted.yaml](tests/realtime/cassettes/test_azure_voice_live_ws/test_cascade_reasoning_model_settings_are_adapted.yaml)
- [tests/realtime/cassettes/test_azure_voice_live_ws/test_gpt_realtime_2_is_served_by_voice_live.yaml](tests/realtime/cassettes/test_azure_voice_live_ws/test_gpt_realtime_2_is_served_by_voice_live.yaml)
- [tests/realtime/cassettes/test_azure_voice_live_ws/test_openai_audio_settings_apply_on_voice_live.yaml](tests/realtime/cassettes/test_azure_voice_live_ws/test_openai_audio_settings_apply_on_voice_live.yaml)
- [tests/realtime/cassettes/test_connect_errors/test_recorded_client_secret_rejection.yaml](tests/realtime/cassettes/test_connect_errors/test_recorded_client_secret_rejection.yaml)
- [tests/realtime/cassettes/test_elevenlabs_ws/test_parallel_tool_calls_get_one_reply.yaml](tests/realtime/cassettes/test_elevenlabs_ws/test_parallel_tool_calls_get_one_reply.yaml)
- [tests/realtime/cassettes/test_parity_ws/test_continuous_microphone_conversation_parity[openai-live].yaml](tests/realtime/cassettes/test_parity_ws/test_continuous_microphone_conversation_parity[openai-live].yaml)
- [tests/realtime/conftest.py](tests/realtime/conftest.py)
- [tests/realtime/conversation.py](tests/realtime/conversation.py)
- [tests/realtime/simulation/_live.py](tests/realtime/simulation/_live.py)
- [tests/realtime/test_azure.py](tests/realtime/test_azure.py)
- [tests/realtime/test_azure_voice_live_ws.py](tests/realtime/test_azure_voice_live_ws.py)
- [tests/realtime/test_connect_errors.py](tests/realtime/test_connect_errors.py)
- [tests/realtime/test_elevenlabs.py](tests/realtime/test_elevenlabs.py)
- [tests/realtime/test_elevenlabs_agents.py](tests/realtime/test_elevenlabs_agents.py)
- [tests/realtime/test_elevenlabs_agents_ws.py](tests/realtime/test_elevenlabs_agents_ws.py)
- [tests/realtime/test_elevenlabs_ws.py](tests/realtime/test_elevenlabs_ws.py)
- [tests/realtime/test_inferred_lifecycle.py](tests/realtime/test_inferred_lifecycle.py)
- [tests/realtime/test_openai_lifecycle.py](tests/realtime/test_openai_lifecycle.py)
- [tests/realtime/test_openai_live.py](tests/realtime/test_openai_live.py)
- [tests/realtime/test_openai_live_ws.py](tests/realtime/test_openai_live_ws.py)
- [tests/realtime/test_parity_ws.py](tests/realtime/test_parity_ws.py)
- [tests/realtime/test_session_core.py](tests/realtime/test_session_core.py)
- [tests/realtime/test_webrtc.py](tests/realtime/test_webrtc.py)
- [tests/realtime/test_ws_cassettes.py](tests/realtime/test_ws_cassettes.py)
- [tests/realtime/ws_cassettes.py](tests/realtime/ws_cassettes.py)

</details>



This page documents how the realtime provider adapters connect provider-specific voice protocols to Pydantic AI’s shared realtime model, settings, and session interfaces. It covers OpenAI Realtime and GPT-Live, Google Gemini Live, xAI, ElevenLabs, and Azure Voice Live. [docs/realtime/overview.md:5-21](), [pydantic_ai_slim/pydantic_ai/realtime/settings.py:63-75]()

---

## 1. OpenAI Realtime and GPT-Live Backends

Pydantic AI has separate adapters for OpenAI’s native Realtime API and GPT-Live: `OpenAIRealtimeModel` handles the `gpt-realtime` family, while `OpenAILiveModel` handles GPT-Live. GPT-Live is a separate protocol, not a model served through the Realtime API. [docs/realtime/openai.md:7-19](), [docs/realtime/openai.md:42-56]()

### Setup and Configuration

Install the `openai-realtime` optional group, which includes the OpenAI package and realtime WebSocket transport. Configure `OPENAI_API_KEY`; a custom `OpenAIProvider` can supply a custom key or base URL. The realtime WebSocket connection is opened separately, so a custom provider `httpx` client is not used for it. [docs/realtime/openai.md:23-40]()

```bash
pip/uv-add "pydantic-ai-slim[openai-realtime]"
```

Model-name routing distinguishes the protocols: an `openai:` or `gateway/openai:` model name starting with `gpt-live` selects `OpenAILiveModel`; other OpenAI names select `OpenAIRealtimeModel`. An `azure:` prefix selects `AzureRealtimeModel` instead. [docs/realtime/openai.md:42-79]()

**Diagram: OpenAI model-name routing from user choice to code entities**

```mermaid
graph TD
    NL_LIVE["User selects openai:gpt-live-1"] --> INFER["infer_realtime_model"]
    NL_RT["User selects openai:gpt-realtime"] --> INFER
    INFER --> ROUTE{"Model name"}
    ROUTE -->|"gpt-live prefix"| LIVE["OpenAILiveModel"]
    ROUTE -->|"other OpenAI name"| REALTIME["OpenAIRealtimeModel"]
    LIVE --> LIVE_CONN["OpenAILiveConnection"]
    LIVE --> RESP["OpenAIResponsesModel delegated backend"]
    REALTIME --> RT_CONN["OpenAIRealtimeConnection"]
```

Sources: [docs/realtime/openai.md:42-79](), [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:89-105](), [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:112-119](), [tests/realtime/test_openai_live.py:166-170]()

### GPT-Live Architecture and Delegation

GPT-Live is audio-driven: it has no user-turn event for text. Text turns are sent to the delegated Responses backend as user messages and run with `response.create`; where they fit, text can also be added to Live as silent context through `session.thinking.append`, capped at 500 tokens. Live speaks onto the session’s audio timeline, which advances while audio flows; `openai_live_idle_audio` can provide silence when the microphone is not streaming. [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:9-15]()

GPT-Live has no `response.done` equivalent or transcript-done event. The connection synthesizes `ResponseDone` after the model has been quiet for `openai_live_turn_silence_ms` and no delegated work remains. Its profile reports `synthesizes_turn_boundary=True` to indicate that this boundary is inferred. [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:16-20]()

Work is delegated either to the application (`client`) or to a Responses backend (`responses`). The adapter configures Responses delegation so the agent’s tools are advertised to that backend; calls arrive nested in `response.event`, and results return as Responses input items. [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:21-25]()

The backend model is chosen from the configured `openai_live_delegation` model, a model suffix after `+`, the agent’s own compatible OpenAI model, or the automatic backend model. Pin a backend when its behavior must remain stable. [docs/realtime/openai.md:87-111]()

Usage has two meters: GPT-Live reports its audio duration in seconds, while the delegated Responses backend reports token usage. The backend’s token usage is mapped with the same logic used for direct Responses calls, including cache and reasoning breakdowns. [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:27-29](), [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:52-53]()

**Diagram: GPT-Live data flow from spoken request to delegated tool result**

```mermaid
sequenceDiagram
    participant User as "User audio"
    participant Conn as "OpenAILiveConnection"
    participant Live as "GPT-Live protocol"
    participant Backend as "OpenAIResponsesModel"
    participant Tool as "Agent tool"

    User->>Conn: "send_audio"
    Conn->>Live: "Audio on session timeline"
    Live->>Conn: "response.event with delegated call"
    Conn->>Backend: "Responses input items"
    Backend->>Tool: "ToolCallPart"
    Tool-->>Backend: "ToolReturnPart"
    Backend-->>Conn: "Delegated response and token usage"
    Conn->>Live: "Responses result"
    Live-->>Conn: "Audio and transcript timeline fragments"
    Conn-->>User: "AudioDelta and inferred ResponseDone"
```

Sources: [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:9-29](), [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:52-53](), [tests/realtime/test_openai_live_ws.py:99-149]()

---

## 2. Google Gemini Live Backend

The shared realtime settings document provider-specific differences for Gemini: `TurnDetection` maps sensitivity and timing controls to Gemini’s VAD settings, while provider-specific `google_vad` can override the common turn-detection setting. Gemini does not report speech-end boundaries for retained input audio; the retained user part covers audio sent since the preceding response completed through the current response completion. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:38-60](), [pydantic_ai_slim/pydantic_ai/realtime/settings.py:22-30]()

The shared settings also identify Gemini as supporting `async_tool_calls` for Gemini native-audio models and `gemini-3.8-live`. The supplied code excerpts do not include the Gemini adapter implementation or its provider-specific settings/profile definitions, so this section is limited to the shared settings contract. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:95-112]()

**Diagram: Gemini provider behavior represented by shared settings**

```mermaid
graph TD
    NL_VAD["User configures turn detection"] --> COMMON["RealtimeModelSettings.turn_detection"]
    COMMON --> GEMINI["Gemini VAD mapping"]
    NL_ASYNC["User configures async tool calls"] --> ASYNC["RealtimeModelSettings.async_tool_calls"]
    ASYNC --> SUPPORT["Gemini native-audio and gemini-3.8-live support"]
    GEMINI --> RETENTION["Gemini input-audio retention boundary"]
```

Sources: [pydantic_ai_slim/pydantic_ai/realtime/settings.py:38-60](), [pydantic_ai_slim/pydantic_ai/realtime/settings.py:95-112]()

---

## 3. Azure Voice Live Backend

`AzureRealtimeModel` supports Azure OpenAI’s GA realtime protocol and Azure AI Voice Live. The `azure_voice_live` setting selects Voice Live; the model profile can constrain which API serves a model and whether Voice Live runs it as a cascade. Cascade models use Azure speech-to-text, a chat model, then Azure text-to-speech. [pydantic_ai_slim/pydantic_ai/realtime/azure.py:72-102]()

### Setup and Settings

Azure OpenAI realtime uses the `openai-realtime` optional dependency group. Set `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_API_KEY`, and use the `azure:` prefix followed by the deployment name. `AzureProvider.for_realtime()` accepts a bare resource endpoint or its `/openai/v1` form. [docs/realtime/azure.md:12-25](), [docs/realtime/azure.md:45-50]()

Azure uses `OpenAIRealtimeModelSettings` for shared OpenAI realtime settings, including voice, input noise reduction, output speed, turn detection, and truncation. Voice Live additionally supports `azure_voice_live_temperature`; the GA realtime API does not take a temperature setting. [docs/realtime/azure.md:58-73]()

The `input_transcription_model` setting resolves against deployments in the Azure resource. The documented default is `gpt-realtime-whisper`; a missing deployment causes a transcription error. Set the field to `None` to disable transcription. [docs/realtime/azure.md:75-85]()

Azure Voice Live routing is profile-aware. `azure_realtime_apis` can identify Voice-Live-only or GA-only models; unclassified names default to GA unless `azure_voice_live=True` is set. Cascade models reject OpenAI semantic VAD, so the adapter maps that setting to Voice Live’s `azure_semantic_vad`. [pydantic_ai_slim/pydantic_ai/realtime/azure.py:78-102]()

**Diagram: Azure deployment and protocol selection**

```mermaid
graph TD
    NL_DEPLOY["User selects azure deployment name"] --> MODEL["AzureRealtimeModel"]
    MODEL --> PROFILE["AzureRealtimeModelProfile.azure_realtime_apis"]
    PROFILE -->|"GA only or default"| GA["Azure OpenAI GA realtime"]
    PROFILE -->|"Voice Live only"| VL["Azure AI Voice Live"]
    NL_SETTING["azure_voice_live=True"] --> SELECT["AzureRealtimeModelSettings"]
    SELECT --> VL
    VL --> CASCADE{"azure_voice_live_cascade"}
    CASCADE -->|"true"| PIPELINE["Speech-to-text then chat model then text-to-speech"]
    CASCADE -->|"false"| NATIVE["Native-audio Voice Live"]
```

Sources: [pydantic_ai_slim/pydantic_ai/realtime/azure.py:72-102](), [pydantic_ai_slim/pydantic_ai/realtime/azure.py:105-147](), [docs/realtime/azure.md:58-85]()

Azure also supports browser WebRTC with a server-side sideband connection. `answer_webrtc_offer` relays the offer with `webrtcfilter=on`; the filtered browser event stream is a privacy-safe subset, while the server-side session continues to report its realtime events. [docs/realtime/azure.md:87-121]()

Sources: [docs/realtime/azure.md:87-121]()

---

## 4. ElevenLabs Agents Backend

`ElevenLabsAgentsRealtimeModel` wraps a pre-provisioned ElevenLabs hosted agent addressed by `agent_id`. Unlike adapters that configure a model directly, this backend connects to the hosted agent’s conversation WebSocket and applies per-conversation overrides where the agent permits them. The provider runs a cascaded ASR, configurable LLM, TTS, and turn-taking pipeline. [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:1-7]()

### Setup and Configuration

Install the `elevenlabs-agents-realtime` optional group, which supplies the WebSocket dependency. REST preflight uses Pydantic AI’s HTTP client; an ElevenLabs SDK is not required. [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:26-29]()

Instructions, LLM choice, first message, language, voice, TTS settings, and text-only mode can be sent through `conversation_initiation_client_data.conversation_config_override`. Each override is controlled by a corresponding permission in the hosted agent’s settings; preflight raises `UserError` if a required override is not allowed. The raw `elevenlabs_agents_config_override` escape hatch skips this check. If Pydantic AI supplies no instructions, the hosted agent’s prompt is inherited. [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:9-17]()

Client tools are workspace entities referenced by the agent rather than declarations sent inline. By default, preflight errors if the Pydantic AI session’s tool definitions do not match the hosted agent’s client tools. `elevenlabs_agents_tool_sync='sync'` opts into creating or updating workspace tools and updating the agent’s `tool_ids` through REST. Turn-taking, VAD, ASR configuration, audio formats, and platform settings remain owned by the ElevenLabs agent configuration. [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:18-24]()

The adapter exposes `ElevenLabsAgentsRealtimeModel`, `ElevenLabsAgentsRealtimeModelSettings`, `ElevenLabsAgentsRealtimeConnection`, and `ElevenLabsAgentsTTSSettings`. It maps provider frames into shared codec events such as `AudioDelta`, `InputTranscript`, `OutputTranscript`, `ToolCall`, and `ToolResult`. [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:114-143]()

**Diagram: ElevenLabs hosted-agent preflight and session flow**

```mermaid
sequenceDiagram
    participant App as "Pydantic AI application"
    participant Model as "ElevenLabsAgentsRealtimeModel"
    participant REST as "ElevenLabs REST preflight"
    participant Agent as "Hosted ElevenLabs agent"
    participant WS as "ElevenLabsAgentsRealtimeConnection"

    App->>Model: "Create realtime session"
    Model->>REST: "Check overrides and client tools"
    REST->>Agent: "Read agent configuration"
    Agent-->>REST: "Permissions and tool_ids"
    REST-->>Model: "Validated or synchronized configuration"
    Model->>WS: "Connect to agent conversation WebSocket"
    WS->>Agent: "Audio and conversation frames"
    Agent-->>WS: "Audio, transcript, and client tool-call frames"
    WS-->>App: "Shared realtime codec events"
```

Sources: [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:1-24](), [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:114-143](), [tests/realtime/test_elevenlabs_agents.py:1-7]()

---

## 5. xAI Realtime Backend

The shared settings contract describes xAI’s provider-specific behavior without the supplied excerpts showing its adapter implementation. Common turn-detection fields map to xAI server-VAD settings; `max_tokens` and `parallel_tool_calls` are accepted but ignored. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:38-60](), [pydantic_ai_slim/pydantic_ai/realtime/settings.py:77-93]()

For audio retention, xAI reports detected speech-segment endings, so retained input audio is normally grouped from the previous speech-end boundary through the current one. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:22-30]()

Sources: [pydantic_ai_slim/pydantic_ai/realtime/settings.py:22-30](), [pydantic_ai_slim/pydantic_ai/realtime/settings.py:38-60](), [pydantic_ai_slim/pydantic_ai/realtime/settings.py:77-93]()

---

## 6. Shared Realtime Settings and Profiles

`RealtimeModelSettings` defines the common settings vocabulary for realtime providers. Providers may ignore settings they cannot apply; `parallel_tool_calls=False` can raise `UnsupportedSettingWarning`, and a forced `tool_choice` can raise `UserError` before a connection is opened. Provider-specific settings extend this common type. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:63-75]()

| Setting or type | Purpose and provider notes |
|---|---|
| `AudioRetention` | Controls whether history retains transcripts only, input audio, output audio, or both. Transcripts are always retained when audio is retained. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:11-34]() |
| `TurnDetection` | Shared VAD controls: `sensitivity`, `prefix_padding_ms`, and `silence_duration_ms`. Provider-specific settings can override the common mapping. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:38-60]() |
| `max_tokens` | Supported by OpenAI, Azure OpenAI, Gemini, and Eleven Realtime; ignored by xAI, GPT-Live, and ElevenLabs Agents. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:77-82]() |
| `parallel_tool_calls` | Supported by OpenAI and Azure; GPT-Live applies it to the delegated backend unless delegation settings override it. Other providers may ignore it or warn when `False` cannot be honored. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:84-93]() |
| `async_tool_calls` | Relevant to profiles with optional asynchronous tool execution. Gemini native-audio models and `gemini-3.8-live` are listed as supporting this setting. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:95-112]() |
| `tool_choice` | Resolved when the session is created and applies to every response; the session has no output tools, so `ToolOrOutput` constrains function tools while leaving the model free to speak. [pydantic_ai_slim/pydantic_ai/realtime/settings.py:114-123]() |

A `RealtimeModelProfile` communicates provider capabilities to callers, including whether the model supports session seeding, images, manual turn control, interruptions, output truncation, WebRTC, and asynchronous tool calls. Provider-specific profile types can add constraints; for example, Azure’s profile records serving API constraints and cascade behavior. [tests/realtime/test_openai_live.py:173-190](), [pydantic_ai_slim/pydantic_ai/realtime/azure.py:78-102]()

`SessionCore` keeps provider-independent conversation state. It applies connection events and caller commands synchronously, assembles messages from identified entities, and exposes history when preceding entities are final. Provider adapters therefore translate their wire events into shared codec and lifecycle events rather than defining separate conversation-history models. [pydantic_ai_slim/pydantic_ai/realtime/_core.py:1-27]()

**Diagram: Provider wire behavior mapped into shared realtime settings and session entities**

```mermaid
graph LR
    OPENAI["OpenAIRealtimeModel and OpenAILiveModel"] --> CODEC["Realtime codec and lifecycle events"]
    GEMINI["Gemini Live provider behavior"] --> SETTINGS["RealtimeModelSettings"]
    XAI["xAI provider behavior"] --> SETTINGS
    AZURE["AzureRealtimeModel and AzureRealtimeModelProfile"] --> SETTINGS
    ELEVEN["ElevenLabsAgentsRealtimeModel"] --> CODEC
    SETTINGS --> SESSION["RealtimeSession"]
    CODEC --> CORE["SessionCore.apply"]
    SESSION --> CORE
    CORE --> HISTORY["ModelMessage history and usage"]
```

Sources: [pydantic_ai_slim/pydantic_ai/realtime/settings.py:38-112](), [pydantic_ai_slim/pydantic_ai/realtime/azure.py:40-47](), [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:114-130](), [pydantic_ai_slim/pydantic_ai/realtime/_core.py:1-27]()

---

