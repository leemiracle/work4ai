<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 8 Inference · fetched 2026-11-26 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



This page gives an overview of how LLaMA Factory exposes trained and pre-trained models for inference: the engine abstraction layer, the `ChatModel` wrapper, the OpenAI-compatible HTTP API, and tool calling support. It covers the components in `src/llamafactory/chat/`. For detailed engine internals see [Inference Engines](#8.1); for the `ChatModel` Python API see [ChatModel Interface](#8.2); for the HTTP server see [OpenAI-style API](#8.3); for tool/function calling see [Tool Calling and Function Use](#8.4).

---

## System Overview

The inference layer sits between the CLI/API entry points and the underlying model backends. All inference requests go through a `ChatModel` instance, which delegates to one of four concrete `BaseEngine` implementations depending on the `infer_backend` argument.

**Inference Architecture**

```mermaid
graph TD
    CLI["llamafactory-cli chat"]
    API["llamafactory-cli api"]
    WEBCHAT["llamafactory-cli webchat"]
    PYAPI["Python: ChatModel(args)"]

    CM["ChatModel\nchat_model.py"]

    subgraph Engines["Inference Engines (chat/)"]
        HFE["HuggingfaceEngine\nhf_engine.py"]
        VLLM["VllmEngine\nvllm_engine.py"]
        SGL["SGLangEngine\nsglang_engine.py"]
        KT["KTransformersEngine\nkt_engine.py"]
    end

    subgraph Backend["Underlying Backends"]
        HFM["model.generate\n(transformers)"]
        VBK["AsyncLLMEngine\n(vllm)"]
        SBK["HTTP subprocess\n(sglang)"]
        KBK["KTransformers runtime"]
    end

    CLI --> CM
    API --> CM
    WEBCHAT --> CM
    PYAPI --> CM

    CM --> HFE
    CM --> VLLM
    CM --> SGL
    CM --> KT

    HFE --> HFM
    VLLM --> VBK
    SGL --> SBK
    KT --> KBK
```

Sources: [src/llamafactory/chat/chat_model.py:39-75](), [src/llamafactory/chat/base_engine.py:39-98](), [src/llamafactory/launcher.py:136-167]()

---

## Entry Points

Three CLI commands invoke the inference stack:

| Command | Launcher target | Description |
|---|---|---|
| `llamafactory-cli chat` | `run_chat()` in `chat_model.py` | Interactive CLI chat loop |
| `llamafactory-cli api` | `run_api()` in `api/app.py` | OpenAI-compatible HTTP server |
| `llamafactory-cli webchat` | `run_web_demo()` in `webui/interface.py` | Gradio single-model chat demo |

All three commands parse inference arguments via `get_infer_args()` and instantiate a `ChatModel` (or equivalent) with the resulting argument objects.

Sources: [src/llamafactory/launcher.py:136-167](), [src/llamafactory/chat/chat_model.py:163-171]()

---

## Backend Abstraction

### `BaseEngine` and `Response`

`BaseEngine` ([src/llamafactory/chat/base_engine.py:39-98]()) is the abstract base class all engine implementations must satisfy. `Response` is a plain dataclass returned by every `chat()` call.

```mermaid
classDiagram
    class Response {
        +str response_text
        +int response_length
        +int prompt_length
        +str finish_reason
    }

    class BaseEngine {
        <<abstract>>
        +EngineName name
        +model
        +tokenizer
        +bool can_generate
        +Template template
        +dict generating_args
        +chat(messages, system, tools, images, videos, audios) list~Response~
        +stream_chat(messages, system, tools, images, videos, audios) AsyncGenerator
        +get_scores(batch_input) list~float~
    }

    class HuggingfaceEngine {
        +asyncio.Semaphore semaphore
        +chat()
        +stream_chat()
        +get_scores()
    }

    class VllmEngine {
        +AsyncLLMEngine model
        +LoRARequest lora_request
        +chat()
        +stream_chat()
        +get_scores()
    }

    class SGLangEngine {
        +str base_url
        +server_process
        +chat()
        +stream_chat()
        +get_scores()
    }

    class KTransformersEngine {
        +chat()
        +stream_chat()
        +get_scores()
    }

    BaseEngine <|-- HuggingfaceEngine
    BaseEngine <|-- VllmEngine
    BaseEngine <|-- SGLangEngine
    BaseEngine <|-- KTransformersEngine
    BaseEngine ..> Response
```

Sources: [src/llamafactory/chat/base_engine.py:31-98](), [src/llamafactory/chat/hf_engine.py:44-70](), [src/llamafactory/chat/vllm_engine.py:46-109](), [src/llamafactory/chat/sglang_engine.py:46-128]()

### Backend Selection

`ChatModel.__init__()` reads `model_args.infer_backend` (an `EngineName` enum value) and imports the corresponding engine class:

| `infer_backend` value | Engine class | Required package |
|---|---|---|
| `huggingface` | `HuggingfaceEngine` | `transformers` (always available) |
| `vllm` | `VllmEngine` | `vllm` |
| `sglang` | `SGLangEngine` | `sglang[all]` |
| `ktransformers` | `KTransformersEngine` | `ktransformers` |

Sources: [src/llamafactory/chat/chat_model.py:47-75]()

---

## ChatModel

`ChatModel` ([src/llamafactory/chat/chat_model.py:39-171]()) is the single public class most callers use directly. It wraps a `BaseEngine` and exposes both synchronous and asynchronous methods.

The synchronous methods (`chat`, `stream_chat`, `get_scores`) run the underlying async engine methods on a dedicated background event loop thread (`_thread`), so they can be called from regular (non-async) Python code.

**ChatModel method pairs**

| Sync method | Async counterpart | Returns |
|---|---|---|
| `chat()` | `achat()` | `list[Response]` |
| `stream_chat()` | `astream_chat()` | `Generator[str]` / `AsyncGenerator[str]` |
| `get_scores()` | `aget_scores()` | `list[float]` |

**Programmatic usage example**

```python
from llamafactory.chat import ChatModel

model = ChatModel({
    "model_name_or_path": "Qwen/Qwen3-4B-Instruct",
    "template": "qwen3",
    "infer_backend": "huggingface",
})

responses = model.chat([{"role": "user", "content": "Hello"}])
print(responses[0].response_text)

for token in model.stream_chat([{"role": "user", "content": "Hello"}]):
    print(token, end="", flush=True)
```

Sources: [src/llamafactory/chat/chat_model.py:39-162](), [src/llamafactory/chat/chat_model.py:77-79]()

---

## Generation Parameters

Decoding hyperparameters are defined in the `GeneratingArguments` dataclass. These are passed to the engine constructor and stored as `engine.generating_args` (a plain dict).

| Field | Default | Description |
|---|---|---|
| `do_sample` | `True` | Enable sampling; `False` uses greedy decoding |
| `temperature` | `0.95` | Sampling temperature |
| `top_p` | `0.7` | Nucleus sampling threshold |
| `top_k` | `50` | Top-k filtering |
| `max_new_tokens` | `1024` | Maximum tokens to generate |
| `repetition_penalty` | `1.0` | Repetition penalty (1.0 = no penalty) |
| `skip_special_tokens` | `True` | Strip special tokens from output |

Per-request overrides can be passed as `**input_kwargs` to any engine method and take precedence over the defaults.

Sources: [src/llamafactory/chat/hf_engine.py:121-133](), [src/llamafactory/chat/vllm_engine.py:138-148](), [src/llamafactory/chat/hf_engine.py:62]()

---

## Inference Request Flow

The following diagram shows the path a single chat request takes from the caller to a response, using the HuggingFace engine as the representative example.

**HuggingfaceEngine request flow**

```mermaid
sequenceDiagram
    participant Caller
    participant ChatModel
    participant HuggingfaceEngine
    participant Template
    participant Model

    Caller->>ChatModel: chat(messages, system, tools, images)
    ChatModel->>ChatModel: "asyncio.run_coroutine_threadsafe(achat, _loop)"
    ChatModel->>HuggingfaceEngine: "await engine.chat(...)"
    HuggingfaceEngine->>HuggingfaceEngine: "acquire semaphore"
    HuggingfaceEngine->>Template: "mm_plugin.process_messages()"
    Template-->>HuggingfaceEngine: processed messages
    HuggingfaceEngine->>Template: "encode_oneturn(tokenizer, paired_messages)"
    Template-->>HuggingfaceEngine: prompt_ids
    HuggingfaceEngine->>Template: "mm_plugin.process_token_ids()"
    Template-->>HuggingfaceEngine: multimodal token IDs
    HuggingfaceEngine->>Model: "model.generate(gen_kwargs)"
    Model-->>HuggingfaceEngine: generate_output
    HuggingfaceEngine->>HuggingfaceEngine: "tokenizer.batch_decode(response_ids)"
    HuggingfaceEngine-->>ChatModel: "list[Response]"
    ChatModel-->>Caller: "list[Response]"
```

Sources: [src/llamafactory/chat/chat_model.py:81-95](), [src/llamafactory/chat/hf_engine.py:72-117](), [src/llamafactory/chat/hf_engine.py:230-260]()

---

## Engine Comparison

| Feature | `HuggingfaceEngine` | `VllmEngine` | `SGLangEngine` | `KTransformersEngine` |
|---|---|---|---|---|
| Streaming | `TextIteratorStreamer` in a thread | Async token iteration | HTTP chunked streaming | — |
| Concurrency | `asyncio.Semaphore` (default: 1) | Built-in async batching | HTTP server subprocess | — |
| LoRA adapter | Loaded by `load_model()` | `LoRARequest` at generation time | `--lora-paths` at server start | — |
| `get_scores()` | Supported (reward model) | Not supported | Not supported | — |
| Multimodal | `mm_plugin.process_messages()` | `multi_modal_data` dict | `mm_plugin.process_messages()` | — |
| Extra install | None | `pip install vllm` | `pip install sglang[all]` | `pip install ktransformers` |

The `can_generate` flag on each engine is `True` when `finetuning_args.stage == "sft"` and `False` for reward models. `chat()` and `stream_chat()` require `can_generate=True`; `get_scores()` requires `can_generate=False`.

Sources: [src/llamafactory/chat/hf_engine.py:53-60](), [src/llamafactory/chat/vllm_engine.py:63](), [src/llamafactory/chat/sglang_engine.py:74](), [src/llamafactory/chat/hf_engine.py:70](), [src/llamafactory/chat/vllm_engine.py:106-109](), [src/llamafactory/chat/sglang_engine.py:102]()

---

## OpenAI-Style API

Running `llamafactory-cli api` starts a FastAPI HTTP server that wraps a `ChatModel` and exposes endpoints matching the OpenAI Chat Completions protocol. Clients can use the standard `openai` Python client or `curl` against `http://localhost:8000`.

Key endpoints:
- `POST /v1/chat/completions` — streaming and non-streaming chat
- `POST /v1/score/evaluation` — reward model scoring

For full documentation see [OpenAI-style API](#8.3).

Sources: [src/llamafactory/launcher.py:136-139]()

---

## Tool Calling

When a `tools` argument is provided to any engine method, the engine forwards it to the underlying template system. Model-specific formatting and response parsing is handled by the `ToolUtils` abstraction layer. Each supported model family has a corresponding `ToolUtils` subclass (e.g., `Llama3ToolUtils`, `QwenToolUtils`, `GLM4ToolUtils`).

For full documentation see [Tool Calling and Function Use](#8.4).

Sources: [src/llamafactory/chat/hf_engine.py:81-107](), [src/llamafactory/chat/vllm_engine.py:115-135]()

---

## Batch Inference Script

For offline batch evaluation without the HTTP API, `scripts/vllm_infer.py` provides a standalone script that uses vLLM directly. It loads a dataset via `get_dataset()`, runs `LLM.generate()` with `SamplingParams`, and writes predictions to a `.jsonl` file.

```bash
python scripts/vllm_infer.py \
    --model_name_or_path Qwen/Qwen3-4B-Instruct-2507 \
    --template qwen3_nothink \
    --dataset alpaca_en_demo
```

Sources: [scripts/vllm_infer.py:47-280]()

---

