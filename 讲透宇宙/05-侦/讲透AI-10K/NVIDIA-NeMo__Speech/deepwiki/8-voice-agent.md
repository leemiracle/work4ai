<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 8 Voice Agent · fetched 2026-11-19 -->

# Voice Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml](examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml)
- [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py)
- [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py](nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py)
- [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py](nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py)
- [nemo/collections/asr/parts/utils/streaming_utils.py](nemo/collections/asr/parts/utils/streaming_utils.py)
- [tests/collections/asr/inference/test_cache_aware_rnnt_state.py](tests/collections/asr/inference/test_cache_aware_rnnt_state.py)
- [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py](tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py)
- [tests/collections/asr/test_asr_rnnt_encdec_model.py](tests/collections/asr/test_asr_rnnt_encdec_model.py)

</details>



The **NeMo Voice Agent** is a fully open-source, locally deployable conversational pipeline. It integrates NVIDIA NeMo’s Speech-to-Text (STT) and Text-to-Speech (TTS) services with Large Language Models (LLMs) from HuggingFace or vLLM to create a seamless, low-latency voice interaction experience [examples/voice_agent/README.md:1-3]().

The system is built upon the **Pipecat** framework, utilizing a modular architecture that handles streaming audio, turn-taking logic, and tool calling [examples/voice_agent/server/server.py:33-51]().

For a detailed walkthrough of pipeline implementation and deployment configuration, see the child pages:
- [Voice Agent Architecture and Services](#8.1)
- [Voice Agent Deployment and Configuration](#8.2)

---

## System Architecture

The Voice Agent operates as a WebSocket server that manages a real-time pipeline of speech and language services. The `PipelineRunner` orchestrates the flow of data between various `FrameProcessor` entities [examples/voice_agent/server/server.py:34-35](). The server is designed for indefinite operation, disabling standard session and idle timeouts for continuous availability [examples/voice_agent/server/server.py:131-140]().

### Voice Agent Pipeline Flow
The following diagram illustrates the relationship between the physical audio stream and the code entities managing the conversation, bridging natural language spaces to concrete code components.

"Voice Agent Data Flow"
```mermaid
graph LR
    subgraph "Client Space (Browser/App)"
        A["Microphone"] --> B["@pipecat-ai/client-js"]
        B --> C["WebSocket Transport"]
    end

    subgraph "Server Space (Python/NeMo)"
        C <--> D["WebsocketServerTransport"]
        D --> E["NemoSTTService"]
        E --> F["NeMoTurnTakingService"]
        F --> G["OpenAILLMService"]
        G --> H["BaseNemoTTSService"]
        H --> D
        
        F -.-> I["NemoDiarService"]
    end

    subgraph "Model Space"
        E --> E1["NemoStreamingASRService"]
        G --> G1["vLLM / HuggingFace"]
        H --> H1["FastPitch / Kokoro"]
    end
```
**Sources:** [examples/voice_agent/server/server.py:165-215](), [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:68-116](), [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:42-58]()

---

## Core Services

### Speech-to-Text (STT) & Diarization
The `NemoSTTService` handles streaming audio transcription using cache-aware models like `parakeet_realtime_eou_120m-v1` [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:41-75](). It supports End-of-Utterance (EOU) detection directly within the ASR model to reduce latency [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:89-92]().
*   **Diarization:** The `NemoDiarService` uses models like `SortFormer` to identify up to 4 distinct speakers in a conversation [examples/voice_agent/server/server_configs/default.yaml:28-31]().
*   **Audio Logging:** An `AudioLogger` can be enabled to record session audio and transcriptions for debugging and evaluation [nemo/agents/voice_agent/pipecat/services/nemo/audio_logger.py:42-43]().

### Turn-Taking and Backchanneling
The `NeMoTurnTakingService` manages the conversation flow. It distinguishes between actual user speech and "backchannel" phrases (e.g., "uh-huh", "yeah") defined in `backchannel_phrases.yaml` to prevent unnecessary LLM interruptions [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:42-68](). It buffers user speech and uses a `bot_stop_delay` to synchronize the transition between bot and user turns [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:69-79]().

### LLM Integration
The agent supports two primary backends for LLMs:
1.  **vLLM:** Recommended for performance and tool-calling support. It can be automatically started on initialization using `start_vllm_on_init` [examples/voice_agent/server/server_configs/llm_configs/nemotron_nano_v2.yaml:5-10, 42]().
2.  **HuggingFace:** `HuggingFaceLLMLocalService` provides a local fallback for models not yet optimized for vLLM [nemo/agents/voice_agent/pipecat/services/nemo/llm.py:101-121]().

### Text-to-Speech (TTS)
The `BaseNemoTTSService` manages audio generation. It supports NVIDIA models like `FastPitch` and `HifiGAN`, as well as third-party models like `Kokoro` [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:43-59](). To maintain low latency, TTS generation occurs in a dedicated background thread `_tts_processor` to avoid blocking the main asyncio loop [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:49-51, 142-180](). Text is segmented into sentences by the `SimpleSegmentedTextAggregator` to allow incremental synthesis [nemo/agents/voice_agent/pipecat/utils/text/simple_text_aggregator.py:141-152]().

For deep technical details, see [Voice Agent Architecture and Services](#8.1).

**Sources:** [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:41-92](), [examples/voice_agent/server/server_configs/default.yaml:28-31](), [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:42-79](), [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:43-180]()

---

## Configuration and Tool Calling

### Configuration Management
The `ConfigManager` handles the loading and merging of global server settings with model-specific YAML files [nemo/agents/voice_agent/utils/config_manager.py:26-39](). It utilizes a `model_registry.yaml` to resolve model identifiers to their specific configuration requirements [nemo/agents/voice_agent/utils/config_manager.py:52-65]().

### Tool Calling
The agent utilizes `ToolCallingMixin` to allow LLMs to interact with external environments [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:42-46](). Tool calling is typically enabled via the vLLM backend [examples/voice_agent/server/server_configs/llm_configs/nemotron_nano_v2.yaml:5-10](). Examples include:
*   Fetching weather data via `tool_get_city_weather` [examples/voice_agent/server/server.py:53]().
*   Adjusting agent behavior such as speaking speed or voice accents [examples/voice_agent/README.md:45]().

### Code Entity Mapping
This diagram maps high-level configuration concepts to the underlying Python classes and configuration files.

"Configuration to Code Mapping"
```mermaid
classDiagram
    class ConfigManager {
        +server_config: OmegaConf
        +model_registry: Dict
        +_configure_stt()
        +_configure_llm()
    }
    class NemoSTTService {
        +NemoStreamingASRService _model
        +run_stt(audio)
    }
    class BaseNemoTTSService {
        +_tts_queue: Queue
        +_generate_audio(text)
    }
    class NeMoTurnTakingService {
        +backchannel_phrases: List
        +is_backchannel(text)
    }

    ConfigManager ..> NemoSTTService : "Configures"
    ConfigManager ..> NeMoTurnTakingService : "Provides backchannel.yaml"
    NemoSTTService --|> STTService : "Inherits"
    BaseNemoTTSService --|> ToolCallingMixin : "Enables Tools"
```
**Sources:** [nemo/agents/voice_agent/utils/config_manager.py:26-120](), [nemo/agents/voice_agent/pipecat/services/nemo/stt.py:68-102](), [nemo/agents/voice_agent/pipecat/services/nemo/turn_taking.py:42-68](), [nemo/agents/voice_agent/pipecat/services/nemo/tts.py:46-74]()

---

## Detailed Child Pages

- **[Voice Agent Architecture and Services](#8.1)**: Deep dive into the Pipecat pipeline, including `NemoSTTService`, `NemoDiarService`, `NeMoTurnTakingService`, and `SimpleSegmentedTextAggregator`. Explains the WebSocket server implementation and the client-side package structure.
- **[Voice Agent Deployment and Configuration](#8.2)**: Covers `examples/voice_agent` (server, client, tests), YAML configuration of ASR/TTS/LLM backends, and running the agent end-to-end.

---

