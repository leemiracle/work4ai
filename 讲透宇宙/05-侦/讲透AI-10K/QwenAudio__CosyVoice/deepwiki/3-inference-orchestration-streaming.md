<!-- source: DeepWiki mcp.deepwiki.com · repo QwenAudio/CosyVoice · page 3 Inference Orchestration & Streaming · fetched 2026-11-19 -->

# Inference Orchestration & Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cosyvoice/cli/cosyvoice.py](cosyvoice/cli/cosyvoice.py)
- [cosyvoice/cli/model.py](cosyvoice/cli/model.py)

</details>



Inference orchestration in CosyVoice is managed by the `CosyVoiceModel` class and its specialized variants. This layer acts as the conductor for the multi-stage pipeline, coordinating the asynchronous generation of speech tokens by the LLM, the transformation of these tokens into acoustic features via Flow Matching, and the final synthesis into waveforms using the HiFTNet vocoder. The system is designed for high-throughput streaming, utilizing threaded execution and per-request state management to minimize first-chunk latency.

### Pipeline Orchestration Logic

The orchestration follows a producer-consumer pattern. When `tts()` is invoked, it spawns a dedicated thread (`llm_job`) to run the LLM. This thread populates a session-specific queue with speech tokens, while the main thread consumes these tokens in chunks to drive the Flow and HiFT modules.

#### System Orchestration Flow
The following diagram illustrates how the CLI-level `CosyVoice` class interacts with the `CosyVoiceModel` orchestration layer and the underlying neural components.

```mermaid
graph TD
    subgraph "CLI Layer (cosyvoice/cli/cosyvoice.py)"
        CV["CosyVoice"] -- "calls" --> TTS["CosyVoiceModel.tts()"]
    end

    subgraph "Orchestration Layer (cosyvoice/cli/model.py)"
        TTS -- "spawns" --> LLM_JOB["llm_job thread"]
        TTS -- "loops" --> T2W["token2wav processing"]
        
        LLM_JOB -- "populates" --> ST_DICT["tts_speech_token_dict[uuid]"]
        T2W -- "reads from" --> ST_DICT
    end

    subgraph "Neural Pipeline"
        LLM_JOB -- "executes" --> LLM_MOD["self.llm.inference()"]
        T2W -- "executes" --> FLOW["self.flow.inference()"]
        FLOW -- "executes" --> HIFT["self.hift.inference()"]
    end

    subgraph "State Management (UUID Caches)"
        FC["flow_cache_dict"]
        HC["hift_cache_dict"]
        MO["mel_overlap_dict"]
    end

    T2W -. "manages" .-> FC
    T2W -. "manages" .-> HC
    T2W -. "manages" .-> MO
```
**Sources:** [cosyvoice/cli/model.py:29-63](), [cosyvoice/cli/model.py:101-131](), [cosyvoice/cli/cosyvoice.py:85-88]()

---

### CosyVoiceModel: Threaded Pipeline & Cache Management

The `CosyVoiceModel` class maintains several internal dictionaries keyed by `uuid` to handle concurrent requests and streaming state. This includes caches for the Flow Matching ODE solver and the HiFTNet source-filter state, ensuring that audio chunks are generated with seamless transitions.

*   **Threaded Execution**: The `llm_job` function runs the LLM inference (either standard or `bistream` for CosyVoice2/3) and handles silent token filtering [cosyvoice/cli/model.py:101-125]().
*   **Token Accumulation**: The main `tts()` loop monitors `self.tts_speech_token_dict` and waits until enough tokens (defined by `token_min_hop_len`) are available to process a chunk [cosyvoice/cli/model.py:145-165]().
*   **Streaming Overlap**: To prevent artifacts between chunks, the system uses a Hamming window for fade-in/out transitions managed via `mel_overlap_dict` and `mel_window` [cosyvoice/cli/model.py:44-46]().

For a deep dive into the threading implementation, Hamming fade logic, and version-specific handling for FSQ tokens, see **[CosyVoiceModel: Threaded Pipeline & Cache Management](#3.1)**.

**Sources:** [cosyvoice/cli/model.py:29-63](), [cosyvoice/cli/model.py:145-180]()

---

### Optimization Backends: JIT, TensorRT & vLLM

To achieve production-grade Real-Time Factor (RTF), CosyVoice supports multiple hardware acceleration paths. These are integrated directly into the `CosyVoiceModel` initialization and loading routines.

| Backend | Component Target | Code Entity |
| :--- | :--- | :--- |
| **TorchScript JIT** | LLM & Flow Encoder | `load_jit()` [cosyvoice/cli/model.py:75-82]() |
| **TensorRT** | Flow Decoder Estimator | `load_trt()` [cosyvoice/cli/model.py:83-93]() |
| **vLLM** | CosyVoice2/3 LLM | `export_cosyvoice2_vllm` [cosyvoice/utils/file_utils.py:25]() |

#### Backend Integration Mapping
This diagram shows how different optimization flags in the CLI layer map to specific model loading logic and backend wrappers.

```mermaid
graph LR
    START["CosyVoice.__init__"] --> JIT_CHECK{"load_jit?"}
    START --> TRT_CHECK{"load_trt?"}

    JIT_CHECK -- "True" --> LJ["CosyVoiceModel.load_jit()"]
    LJ -- "loads" --> TS_ZIP["*.zip (TorchScript)"]

    TRT_CHECK -- "True" --> LT["CosyVoiceModel.load_trt()"]
    LT -- "wraps" --> TRT_WRAP["TrtContextWrapper"]
    TRT_WRAP -- "executes" --> TRT_PLAN["*.plan (TensorRT Engine)"]

    subgraph "Accelerated Entities"
        TS_ZIP --> LLM_ENC["llm.text_encoder"]
        TRT_PLAN --> FLOW_EST["flow.decoder.estimator"]
    end
```

For details on exporting models to these formats and the performance implications of PagedAttention via vLLM, see **[Optimization Backends: JIT, TensorRT & vLLM](#3.2)**.

**Sources:** [cosyvoice/cli/model.py:75-93](), [cosyvoice/cli/cosyvoice.py:54-62](), [cosyvoice/utils/common.py:26]()

---

### Request Lifecycle & UUID Management

Every inference request is assigned a unique `uuid` [cosyvoice/cli/model.py:136](). This identifier is used to isolate the state of the streaming pipeline across the following dictionaries:

*   `tts_speech_token_dict`: Stores generated tokens from the LLM [cosyvoice/cli/model.py:58]().
*   `llm_end_dict`: Boolean flag indicating if the LLM has finished for a specific request [cosyvoice/cli/model.py:59]().
*   `flow_cache_dict` / `hift_cache_dict`: Stores the internal hidden states required for causal (streaming) inference in the Flow and Vocoder modules [cosyvoice/cli/model.py:61-62]().

The system uses a `threading.Lock()` to ensure thread-safe access to these dictionaries during the concurrent execution of `llm_job` and the main synthesis loop [cosyvoice/cli/model.py:56]().

**Sources:** [cosyvoice/cli/model.py:56-62](), [cosyvoice/cli/model.py:136-140]()

---

