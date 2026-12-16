<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · extra page Realtime Provider Backends · fetched 2026-11-13 -->

# Realtime Provider Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/realtime/azure.md](docs/realtime/azure.md)
- [docs/realtime/deployment.md](docs/realtime/deployment.md)
- [docs/realtime/elevenlabs.md](docs/realtime/elevenlabs.md)
- [docs/realtime/openai.md](docs/realtime/openai.md)
- [docs/realtime/overview.md](docs/realtime/overview.md)
- [pydantic_ai_slim/pydantic_ai/profiles/elevenlabs.py](pydantic_ai_slim/pydantic_ai/profiles/elevenlabs.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_elevenlabs_audio_tags.py](pydantic_ai_slim/pydantic_ai/realtime/_elevenlabs_audio_tags.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_inferred_lifecycle.py](pydantic_ai_slim/pydantic_ai/realtime/_inferred_lifecycle.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_lifecycle.py](pydantic_ai_slim/pydantic_ai/realtime/_lifecycle.py)
- [pydantic_ai_slim/pydantic_ai/realtime/_openai_webrtc.py](pydantic_ai_slim/pydantic_ai/realtime/_openai_webrtc.py)
- [pydantic_ai_slim/pydantic_ai/realtime/azure.py](pydantic_ai_slim/pydantic_ai/realtime/azure.py)
- [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs.py](pydantic_ai_slim/pydantic_ai/realtime/elevenlabs.py)
- [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py](pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py)
- [pydantic_ai_slim/pydantic_ai/realtime/lifecycle.py](pydantic_ai_slim/pydantic_ai/realtime/lifecycle.py)
- [pydantic_ai_slim/pydantic_ai/realtime/model.py](pydantic_ai_slim/pydantic_ai/realtime/model.py)
- [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py](pydantic_ai_slim/pydantic_ai/realtime/openai_live.py)
- [tests/realtime/cassettes/test_azure_voice_live_ws/test_cascade_model_speaks_with_azure_voice.yaml](tests/realtime/cassettes/test_azure_voice_live_ws/test_cascade_model_speaks_with_azure_voice.yaml)
- [tests/realtime/cassettes/test_azure_voice_live_ws/test_cascade_reasoning_model_settings_are_adapted.yaml](tests/realtime/cassettes/test_azure_voice_live_ws/test_cascade_reasoning_model_settings_are_adapted.yaml)
- [tests/realtime/cassettes/test_azure_voice_live_ws/test_gpt_realtime_2_is_served_by_voice_live.yaml](tests/realtime/cassettes/test_azure_voice_live_ws/test_gpt_realtime_2_is_served_by_voice_live.yaml)
- [tests/realtime/cassettes/test_azure_voice_live_ws/test_openai_audio_settings_apply_on_voice_live.yaml](tests/realtime/cassettes/test_azure_voice_live_ws/test_openai_audio_settings_apply_on_voice_live.yaml)
- [tests/realtime/cassettes/test_azure_ws/test_webrtc_hang_up_ends_the_call.yaml](tests/realtime/cassettes/test_azure_ws/test_webrtc_hang_up_ends_the_call.yaml)
- [tests/realtime/cassettes/test_azure_ws_sideband/test_webrtc_hang_up_ends_the_call.yaml](tests/realtime/cassettes/test_azure_ws_sideband/test_webrtc_hang_up_ends_the_call.yaml)
- [tests/realtime/cassettes/test_elevenlabs_agents_ws/test_speech_timestamps_time_each_word.yaml](tests/realtime/cassettes/test_elevenlabs_agents_ws/test_speech_timestamps_time_each_word.yaml)
- [tests/realtime/cassettes/test_elevenlabs_agents_ws_and_http/test_speech_timestamps_time_each_word.yaml](tests/realtime/cassettes/test_elevenlabs_agents_ws_and_http/test_speech_timestamps_time_each_word.yaml)
- [tests/realtime/cassettes/test_elevenlabs_ws/test_parallel_tool_calls_get_one_reply.yaml](tests/realtime/cassettes/test_elevenlabs_ws/test_parallel_tool_calls_get_one_reply.yaml)
- [tests/realtime/cassettes/test_openai_live_ws/test_a_question_asked_while_a_tool_runs_is_delegated_once_the_round_settles.yaml](tests/realtime/cassettes/test_openai_live_ws/test_a_question_asked_while_a_tool_runs_is_delegated_once_the_round_settles.yaml)
- [tests/realtime/simulation/_cassette_replay.py](tests/realtime/simulation/_cassette_replay.py)
- [tests/realtime/simulation/_conformance.py](tests/realtime/simulation/_conformance.py)
- [tests/realtime/simulation/_findings.py](tests/realtime/simulation/_findings.py)
- [tests/realtime/simulation/_gemini.py](tests/realtime/simulation/_gemini.py)
- [tests/realtime/simulation/_invariants.py](tests/realtime/simulation/_invariants.py)
- [tests/realtime/simulation/_live.py](tests/realtime/simulation/_live.py)
- [tests/realtime/simulation/_openai_server.py](tests/realtime/simulation/_openai_server.py)
- [tests/realtime/simulation/_openai_simulation.py](tests/realtime/simulation/_openai_simulation.py)
- [tests/realtime/simulation/_simulation.py](tests/realtime/simulation/_simulation.py)
- [tests/realtime/simulation/_truth.py](tests/realtime/simulation/_truth.py)
- [tests/realtime/simulation/test_conformance.py](tests/realtime/simulation/test_conformance.py)
- [tests/realtime/simulation/test_invariants.py](tests/realtime/simulation/test_invariants.py)
- [tests/realtime/simulation/test_simulation.py](tests/realtime/simulation/test_simulation.py)
- [tests/realtime/test_azure.py](tests/realtime/test_azure.py)
- [tests/realtime/test_azure_voice_live_ws.py](tests/realtime/test_azure_voice_live_ws.py)
- [tests/realtime/test_azure_ws.py](tests/realtime/test_azure_ws.py)
- [tests/realtime/test_elevenlabs.py](tests/realtime/test_elevenlabs.py)
- [tests/realtime/test_elevenlabs_agents.py](tests/realtime/test_elevenlabs_agents.py)
- [tests/realtime/test_elevenlabs_agents_ws.py](tests/realtime/test_elevenlabs_agents_ws.py)
- [tests/realtime/test_elevenlabs_ws.py](tests/realtime/test_elevenlabs_ws.py)
- [tests/realtime/test_openai_live.py](tests/realtime/test_openai_live.py)
- [tests/realtime/test_openai_live_ws.py](tests/realtime/test_openai_live_ws.py)
- [tests/realtime/test_webrtc.py](tests/realtime/test_webrtc.py)

</details>



This page details the specific implementations, configurations, data flows, and profiles for various Realtime Voice and Audio Session provider backends within Pydantic AI. It covers OpenAI Realtime and GPT-Live, Google Gemini Live, Azure Voice Live, ElevenLabs Agents, and xAI backends, explaining how they map high-level user voice interactions onto provider-specific protocols and underlying code entities. [docs/realtime/openai.md:7-16](), [docs/realtime/azure.md:7-11](), [docs/realtime/elevenlabs.md:7-14]()

---

## 1. OpenAI Realtime and GPT-Live Backends

Pydantic AI connects an agent to two distinct OpenAI voice model families, each managed by a separate protocol adapter class [docs/realtime/openai.md:7-17]():
- [`OpenAILiveModel`][pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:127]() connects to the GPT-Live API (`/live/sessions`), where audio drives the session and "thinking" / tool execution is delegated to a backend model [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:9-30](), [docs/realtime/openai.md:44-46]().
- [`OpenAIRealtimeModel`][pydantic_ai_slim/pydantic_ai/realtime/openai.py]() connects to the `gpt-realtime` family over OpenAI's Realtime API (`/realtime`) [docs/realtime/openai.md:14-16](), [docs/realtime/openai.md:44-48]().

### Setup and Configuration
Install `pydantic-ai-slim` with the `openai-realtime` optional group, which bundles the `websockets` transport and `openai` package [docs/realtime/openai.md:25-31]():
```bash
pip/uv-add "pydantic-ai-slim[openai-realtime]"
```
Authentication relies on `OPENAI_API_KEY` and [`OpenAIProvider`][pydantic_ai_slim/pydantic_ai/providers/openai.py]() [docs/realtime/openai.md:33-37]().

### GPT-Live Architecture & Delegation
Unlike the Realtime API, GPT-Live sessions have no explicit `response.done` event or user-text turn event; transcripts arrive as timeline fragments, and turn boundaries are inferred when the model is quiet for `openai_live_turn_silence_ms` [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:9-20](). Tasks and tool calls are delegated to an underlying Responses model (`OpenAIResponsesModel`) configured with the agent's instructions and tools [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:21-30](), [docs/realtime/openai.md:81-123]().

Diagram: Natural Language Space to Code Entity Space for OpenAI/Live Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["User requests GPT-Live session"]
        NL2["User requests gpt-realtime session"]
    end

    subgraph "CodeEntitySpace"
        E1["infer_realtime_model()"] --> E2{"Model Prefix/Name Check"}
        E2 -- "gpt-live-*" --> E3["OpenAILiveModel (openai_live.py)"]
        E2 -- "gpt-realtime*" --> E4["OpenAIRealtimeModel (openai.py)"]
        E3 --> E5["OpenAILiveConnection"]
        E3 --> E6["OpenAIResponsesModel (Delegated Backend)"]
        E4 --> E7["OpenAIRealtimeConnection"]
    end

    NL1 --> E1
    NL2 --> E1

    style NL1 fill:#fff,stroke:#333,stroke-width:2px
    style NL2 fill:#fff,stroke:#333,stroke-width:2px
    style E3 fill:#fff,stroke:#333,stroke-width:2px
    style E4 fill:#fff,stroke:#333,stroke-width:2px
    style E5 fill:#fff,stroke:#333,stroke-width:2px
    style E6 fill:#fff,stroke:#333,stroke-width:2px
    style E7 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [docs/realtime/openai.md:44-68](), [pydantic_ai_slim/pydantic_ai/realtime/openai_live.py:1-133]()

---

## 2. Google Gemini Live Backend

[`GoogleRealtimeModel`][pydantic_ai_slim/pydantic_ai/realtime/google.py:155]() connects Pydantic AI agents to Gemini Live via the `google-genai` SDK, supporting native 16 kHz PCM audio input, 24 kHz output, live video frames (`BinaryImage`), and provider-native tools [docs/realtime/gemini.md:1-15]().

### Setup and Configuration
Install the Google realtime optional group [docs/realtime/gemini.md:13-18]():
```bash
pip/uv-add "pydantic-ai-slim[google-realtime]"
```
Use `provider='google'` for the Gemini Developer API or `provider='google-cloud'` for Vertex AI [docs/realtime/gemini.md:20-27]().

### Extended Thinking & Tool Mode
Models like `gemini-3.8-live-extended-thinking` perform background reasoning while speaking [docs/realtime/gemini.md:52-72](). They require a `thinking_level`, enforce asynchronous tool execution (`async_tool_call_mode='always'`), and treat conversational fillers as ongoing interactions rather than hard turn completions [docs/realtime/gemini.md:52-72]().

Diagram: Natural Language Space to Code Entity Space for Gemini Live Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_AUDIO["User Speaks into Microphone (16 kHz PCM)"]
        NL_TEXT["User Sends Text Prompt"]
    end

    subgraph "CodeEntitySpace"
        CE_AUDIO["RealtimeSession.send_audio()"] --> CE_CONN["GoogleRealtimeConnection"]
        CE_TEXT["RealtimeSession.send()"] --> CE_CONN
        CE_CONN --> SDK["google.genai.live.AsyncSession"]
        SDK <--> API["Gemini Live WebSocket API"]
        API --> SDK
        SDK --> CE_MAP["GoogleRealtimeConnection._map_event()"]
        CE_MAP --> EVENT["RealtimeSession Event Stream"]
        EVENT --> SPK["AudioDelta / Speaker Output (24 kHz)"]
        EVENT --> TRN["InputTranscript / OutputTranscript"]
        EVENT --> TC["ToolCall -> ToolManager Execution"]
    end

    NL_AUDIO --> CE_AUDIO
    NL_TEXT --> CE_TEXT

    style NL_AUDIO fill:#fff,stroke:#333,stroke-width:2px
    style NL_TEXT fill:#fff,stroke:#333,stroke-width:2px
    style CE_CONN fill:#fff,stroke:#333,stroke-width:2px
    style SDK fill:#fff,stroke:#333,stroke-width:2px
    style CE_MAP fill:#fff,stroke:#333,stroke-width:2px
    style EVENT fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [docs/realtime/gemini.md:1-117](), [pydantic_ai_slim/pydantic_ai/realtime/google.py:1-160]()

---

## 3. Azure Voice Live Backend

[`AzureRealtimeModel`][pydantic_ai_slim/pydantic_ai/realtime/azure.py:42]() connects to Azure OpenAI's GA realtime protocol or Azure AI Voice Live [docs/realtime/azure.md:7-11](), [pydantic_ai_slim/pydantic_ai/realtime/azure.py:72-76]().

### Setup and Settings
Azure realtime shares the OpenAI realtime dependency stack [docs/realtime/azure.md:14-19]():
```bash
pip/uv-add "pydantic-ai-slim[openai-realtime]"
```
Configure `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_API_KEY`, using the `azure:` prefix followed by your deployment name [docs/realtime/azure.md:21-25]().

[`AzureRealtimeModelSettings`][pydantic_ai_slim/pydantic_ai/realtime/azure.py:44]() extends OpenAI settings with Azure-specific controls:
- `azure_voice_live`: Opts into Azure AI Voice Live protocol [docs/realtime/azure.md:8-9](), [pydantic_ai_slim/pydantic_ai/realtime/azure.py:72-76]().
- `azure_voice_live_temperature`: Controls generation temperature on Voice Live [docs/realtime/azure.md:71-73]().
- `azure_voice_live_voice`: Specifies the voice identifier for Voice Live [docs/realtime/azure.md:65-73]().
- `input_transcription_model`: Maps user audio transcription to deployed models like `gpt-realtime-whisper` [docs/realtime/azure.md:75-86]().

Sources: [docs/realtime/azure.md:1-124](), [pydantic_ai_slim/pydantic_ai/realtime/azure.py:1-220]()

---

## 4. ElevenLabs Agents Backend

Pydantic AI integrates with ElevenLabs conversational AI workflows via specialized realtime bindings [docs/realtime/elevenlabs.md:1-15]() and [`ElevenLabsAgentsRealtimeModel`][pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py]().

### Overview and Setup
ElevenLabs Conversational AI agents provide speech-to-speech interaction leveraging ElevenLabs' voice models. Configuration is managed through provider profiles and settings classes tailored to ElevenLabs' WebSocket and HTTP agent endpoints [docs/realtime/elevenlabs.md:27-58]().
- Uses audio stream codecs and turn management specific to ElevenLabs agent sessions.
- Supports integration of Pydantic AI agent tools executed locally on your server while ElevenLabs manages the voice synthesis and dialogue state machine [docs/realtime/elevenlabs.md:77-102]().

Sources: [docs/realtime/elevenlabs.md:1-123](), [pydantic_ai_slim/pydantic_ai/realtime/elevenlabs_agents.py:1-100]()

---

## 5. xAI Realtime Backend

Pydantic AI supports xAI voice models through dedicated realtime model adapters (`XaiMachine` / xAI WebSocket protocols), integrating low-latency audio streaming with the agent's toolsets and execution loop [tests/realtime/simulation/_openai_simulation.py:48]().
- Operates over WebSocket transports with authentication via `XAI_API_KEY`.
- Maps xAI audio frames and transcript events into Pydantic AI's unified `RealtimeSession` event stream [pydantic_ai_slim/pydantic_ai/realtime/model.py:1-80]().

Sources: [tests/realtime/simulation/_openai_simulation.py:40-50](), [pydantic_ai_slim/pydantic_ai/realtime/model.py:1-80]()

---

## 6. Shared Realtime Settings and Profiles

All realtime backends inherit from a common settings and profile architecture defined in `pydantic_ai.realtime.settings` and `pydantic_ai.realtime.profiles`.

### `RealtimeModelSettings`
The shared settings class configures cross-provider parameters [pydantic_ai_slim/pydantic_ai/realtime/settings.py]():
- `max_tokens`: Generation token limits per response.
- `parallel_tool_calls`: Enables or disables concurrent tool execution.
- `async_tool_calls`: Controls whether conversation continues during tool execution.
- `audio_retention`: Determines how conversation audio is stored in history (`transcript_only`, `input_audio`, `output_audio`, `all`).
- `turn_detection`: Configures VAD sensitivity, prefix padding, and silence duration.

Sources: [pydantic_ai_slim/pydantic_ai/realtime/settings.py:1-276](), [pydantic_ai_slim/pydantic_ai/realtime/profiles.py:1-150]()

---

