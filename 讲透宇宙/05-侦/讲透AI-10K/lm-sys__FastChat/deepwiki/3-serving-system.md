<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 3 Serving System · fetched 2026-11-19 -->

# Serving System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/cli.py](fastchat/serve/cli.py)
- [fastchat/serve/controller.py](fastchat/serve/controller.py)
- [fastchat/serve/huggingface_api.py](fastchat/serve/huggingface_api.py)
- [fastchat/serve/inference.py](fastchat/serve/inference.py)
- [fastchat/serve/model_worker.py](fastchat/serve/model_worker.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/test_message.py](fastchat/serve/test_message.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)

</details>



The FastChat Serving System provides the infrastructure to deploy, manage, and interact with large language models (LLMs) at scale. It enables hosting models as API services through a distributed architecture that supports features like model routing, load balancing, and streaming responses.

## Overview

The Serving System follows a controller-worker architecture that allows for efficient model deployment and scaling. It consists of several key components that work together to serve model inference requests:

```mermaid
graph TD
    subgraph "Presentation Layer"
        Client1["User/API Client"] --> API["openai_api_server.py"]
        Client2["User"] --> CLI["cli.py"]
    end
    
    subgraph "Coordination Layer"
        API --> Controller["controller.py"]
        CLI --> DirectLoading["inference.py"]
    end
    
    subgraph "Worker Layer"
        Controller --> MW1["model_worker.py"]
        Controller --> MW2["vllm_worker.py"]
        Controller --> MW3["multi_model_worker.py"]
        DirectLoading --> LocalModel["load_model"]
    end
    
    subgraph "Model Space"
        MW1 --> Model1["ModelAdapter"]
        MW2 --> Model2["AsyncLLMEngine"] 
        MW3 --> Model3["BaseModelWorker"]
    end
```

Sources:
- [fastchat/serve/controller.py:1-4]()
- [fastchat/serve/model_worker.py:1-3]()
- [fastchat/serve/vllm_worker.py:1-5]()
- [fastchat/serve/openai_api_server.py:1-9]()
- [fastchat/serve/cli.py:1-15]()

## Key Components

### Controller
The `Controller` serves as the central coordination unit. It manages a registry of available model workers and routes requests based on model availability and load. For details, see [Controller](#3.1).

Key features:
- Worker registration via `register_worker` [fastchat/serve/controller.py:75-102]().
- Health monitoring via `receive_heart_beat` [fastchat/serve/controller.py:209-217]().
- Request routing with `DispatchMethod` (LOTTERY, SHORTEST_QUEUE) [fastchat/serve/controller.py:34-45]().

```mermaid
classDiagram
    class Controller {
        +worker_info: Dict~str, WorkerInfo~
        +dispatch_method: DispatchMethod
        +register_worker(worker_name, check_heart_beat, worker_status, multimodal)
        +get_worker_address(model_name)
        +receive_heart_beat(worker_name, queue_length)
        +remove_stale_workers_by_expiration()
    }
    
    class WorkerInfo {
        +model_names: List~str~
        +speed: int
        +queue_length: int
        +last_heart_beat: float
    }
    
    Controller "1" --> "*" WorkerInfo : tracks
```

Sources:
- [fastchat/serve/controller.py:48-68]()
- [fastchat/serve/controller.py:156-207]()

### Model Workers
Model Workers are responsible for loading models and processing inference requests. FastChat supports multiple worker types to accommodate different inference engines. For details, see [Model Workers](#3.2).

- **ModelWorker**: The standard worker using Hugging Face Transformers [fastchat/serve/model_worker.py:38-65]().
- **VLLMWorker**: Optimized inference using the vLLM engine [fastchat/serve/vllm_worker.py:31-52]().

Sources:
- [fastchat/serve/model_worker.py:77-91]()
- [fastchat/serve/vllm_worker.py:15-18]()

### OpenAI API Server
The `openai_api_server.py` provides FastAPI endpoints compatible with the OpenAI API specification, including `/v1/chat/completions` and `/v1/embeddings` [fastchat/serve/openai_api_server.py:1-5](). For details, see [OpenAI API Server](#3.3).

```mermaid
flowchart TD
    Req["ChatCompletionRequest"] --> Server["openai_api_server.py"]
    Server --> Check["check_model()"]
    Check --> GetAddr["controller/get_worker_address"]
    GetAddr --> Forward["worker/worker_generate_stream"]
    Forward --> Resp["ChatCompletionResponse"]
```

Sources:
- [fastchat/serve/openai_api_server.py:142-152]()
- [fastchat/serve/openai_api_server.py:411-483]()

## Request Flow

The system handles requests by first resolving a worker address through the controller and then communicating directly with the model worker for generation.

```mermaid
sequenceDiagram
    participant C as Client
    participant S as OpenAI API Server
    participant L as Controller
    participant W as Model Worker
    
    C->>S: POST /v1/chat/completions
    S->>L: GET /get_worker_address {model}
    L-->>S: return worker_addr
    S->>W: POST /worker_generate_stream
    W-->>S: yield {text, usage}
    S-->>C: stream SSE chunks
```

Sources:
- [fastchat/serve/openai_api_server.py:421-440]()
- [fastchat/serve/test_message.py:23-53]()

## Inference Process

The core generation logic resides in `inference.py`, which handles the token-by-token generation loop, logits processing, and stop sequence detection. For details, see [Inference Process](#3.4).

Key functions:
- `generate_stream`: The main generator function for model inference [fastchat/serve/inference.py:62-70]().
- `prepare_logits_processor`: Configures temperature, top-p, and penalties [fastchat/serve/inference.py:45-58]().

Sources:
- [fastchat/serve/inference.py:89-121]()
- [fastchat/serve/inference.py:185-193]()

## Command-Line Interface

The CLI provides a direct way to interact with models without the full distributed stack. It uses the `ChatIO` abstraction to handle input/output formatting [fastchat/serve/cli.py:36-40]().

- `SimpleChatIO`: Basic terminal I/O [fastchat/serve/cli.py:40-41]().
- `RichChatIO`: Enhanced terminal output using the `rich` library [fastchat/serve/cli.py:77-84]().

Sources:
- [fastchat/serve/cli.py:116-146]()
- [fastchat/serve/inference.py:337-340]()

---

