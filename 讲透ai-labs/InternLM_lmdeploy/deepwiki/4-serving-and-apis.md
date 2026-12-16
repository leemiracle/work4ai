<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 4 Serving and APIs · fetched 2026-11-19 -->

# Serving and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/benchmark_chat_completion.py](benchmark/benchmark_chat_completion.py)
- [benchmark/benchmark_generate.py](benchmark/benchmark_generate.py)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/launch_server.py](lmdeploy/serve/openai/launch_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/parsers/__init__.py](lmdeploy/serve/parsers/__init__.py)
- [lmdeploy/serve/parsers/reasoning_parser/__init__.py](lmdeploy/serve/parsers/reasoning_parser/__init__.py)
- [lmdeploy/serve/parsers/reasoning_parser/reasoning_parser.py](lmdeploy/serve/parsers/reasoning_parser/reasoning_parser.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [lmdeploy/utils.py](lmdeploy/utils.py)
- [tests/test_lmdeploy/serve/parsers/test_parser_config.py](tests/test_lmdeploy/serve/parsers/test_parser_config.py)
- [tests/test_lmdeploy/test_utils.py](tests/test_lmdeploy/test_utils.py)

</details>



## Overview

This document provides a high-level overview of the serving and API interfaces available in LMDeploy, illustrating the main ways to interact with LMDeploy language models. The serving layer supports diverse usage modes including:

- **Interactive terminal-based usage** via the `lmdeploy chat` CLI command.
- **Programmatic access** through the Python `pipeline` API for embedding inference workflows directly in Python code.
- **HTTP REST API** using an OpenAI-compatible server, enabling standard client-server model serving.
- **Distributed multi-node serving** via a proxy server for load balancing and multi-model orchestration.

This page links to dedicated child pages with in-depth technical details:
- [Pipeline API and Command-line Interface](#4.1)
- [OpenAI-compatible API Server](#4.2)
- [Proxy Server and Multi-Model Serving](#4.3)

For lower-level details on inference engines, model loading, and deployment, see other sections.

Sources: [lmdeploy/serve/openai/api_server.py:1-41](), [lmdeploy/cli/serve.py:16-25](), [lmdeploy/cli/cli.py:15-20]()

---

## System Architecture Overview

The LMDeploy serving architecture links user-facing entry points with underlying code entities as follows:

```mermaid
graph TB
    subgraph "Client_Space"
        CLI["CLI: lmdeploy chat"]
        SDK["Python: lmdeploy.pipeline"]
        HTTP["HTTP: OpenAI SDK / HTTP requests"]
    end
    
    subgraph "Serving_Layer_(Code_Entities)"
        ChatMain["lmdeploy.cli.chat:main"]
        PipelineAPI["lmdeploy:pipeline"]
        FastAPIApp["lmdeploy.serve.openai.api_server:app"]
        
        subgraph "Internal_Management"
            ServerCtx["ServerContext"]
            Session["Session"]
            Protocol["lmdeploy.serve.openai.protocol"]
        end
    end
    
    subgraph "Engine_Space_(Code_Entities)"
        AsyncEngine["lmdeploy.serve.core:AsyncEngine"]
        TM["lmdeploy.turbomind:TurboMind"]
        PT["lmdeploy.pytorch.engine:Engine"]
    end
    
    CLI --> ChatMain
    SDK --> PipelineAPI
    HTTP --> FastAPIApp
    
    ChatMain --> PipelineAPI
    FastAPIApp -- "uses" --> ServerCtx
    ServerCtx --> AsyncEngine
    PipelineAPI --> AsyncEngine
    
    AsyncEngine --> TM
    AsyncEngine --> PT
    
    ServerCtx -- "manages" --> Session
    FastAPIApp -- "validates_with" --> Protocol
```

This diagram illustrates the mapping between natural language concepts and concrete code entities such as the `AsyncEngine` serving core, the `TurboMind` and `Pytorch` inference engines, and the HTTP API server built on FastAPI.

Sources: [lmdeploy/serve/openai/api_server.py:51-96](), [lmdeploy/cli/cli.py:165-174](), [lmdeploy/serve/openai/protocol.py:171-208](), [lmdeploy/turbomind/turbomind.py:108-121]()

---

## Entry Points

### 4.1 Pipeline API and Command-line Interface

The Pipeline API and CLI offer synchronous and interactive methods for working with LMDeploy models without running a standalone server.

- The Python `pipeline` function initializes a `Pipeline` object that abstracts configuration of backend engines, model loading, session and request management, and inference [lmdeploy/api.py:74-82]().
- The `lmdeploy chat` CLI command provides an interactive terminal-based interface supporting chat-style interaction, including multimodal inputs via `/image` commands [lmdeploy/cli/chat.py:10-47]().
- CLI argument parsing and configuration helpers are implemented in `lmdeploy/cli/utils.py`.

**CLI Chat Command Usage:**

```bash
lmdeploy chat <model_path> [--backend turbomind|pytorch] [options]
```

**Pipeline API Flow:**

```mermaid
graph LR
    CLI["cli.py:CLI.chat"]
    ChatMain["lmdeploy.cli.chat:main"]
    BuildPipe["lmdeploy.cli.chat:build_pipe"]
    Pipeline["lmdeploy:pipeline"]

    CLI --> ChatMain
    ChatMain --> BuildPipe
    BuildPipe --> Pipeline
```

`build_pipe` sets up either a `TurbomindEngineConfig` or `PytorchEngineConfig` based on backend choice and user flags [lmdeploy/cli/chat.py:94-127]().

**Config Helpers in CLI Utils:**

| Helper Function           | Purpose                                        | Code Location               |
|---------------------------|-----------------------------------------------|-----------------------------|
| `get_chat_template()`     | Load chat template config by name or JSON     | [lmdeploy/cli/utils.py:67-89]() |
| `get_lora_adapters()`     | Parse LoRA adapter specification string        | [lmdeploy/cli/utils.py:38-64]() |
| `get_speculative_config()`| Parse speculative decoding config from args   | [lmdeploy/cli/utils.py:91-101]() |

For detailed usage, configuration options, and offline batch inference patterns, see the child page: [Pipeline API and Command-line Interface](#4.1).

Sources: [lmdeploy/cli/cli.py:23-82](), [lmdeploy/cli/chat.py:146-199](), [lmdeploy/cli/utils.py:38-101](), [lmdeploy/api.py:10-25]()

---

### 4.2 OpenAI-compatible API Server

The API server implements HTTP REST endpoints conforming closely to the OpenAI API, enabling seamless integration with existing clients and tools.

- The server runtime stores shared state in a `ServerContext` instance, holding the inference `AsyncEngine`, health monitors, response parsers, and session manager [lmdeploy/serve/openai/api_server.py:54-99]().
- Routes are organized into routers created by functions like `create_openai_router()`, which handle requests for chat completions, raw completions, and model metadata [lmdeploy/serve/openai/api_server.py:36-40]().
- Request and response data models use Pydantic classes defined in `lmdeploy.serve.openai.protocol` for validation and serialization.
- The server supports concurrency limiting middleware, request validation handling, CORS configuration, and optional proxy registration for distributed setups.

**Core API Endpoints:**

| Endpoint                  | HTTP Method | Request Model (Pydantic) | Response Model            |
|---------------------------|-------------|--------------------------|---------------------------|
| `/v1/chat/completions`    | POST        | `ChatCompletionRequest`  | `ChatCompletionResponse`  |
| `/v1/completions`         | POST        | `CompletionRequest`      | `CompletionResponse`      |
| `/v1/models`              | GET         | -                        | `ModelList`               |

For details on request validation, streaming responses, and authentication middleware, see the child page: [OpenAI-compatible API Server](#4.2).

Sources: [lmdeploy/serve/openai/api_server.py:51-187](), [lmdeploy/serve/openai/protocol.py:10-198](), [lmdeploy/cli/serve.py:28-34]()

---

### 4.3 Proxy Server and Multi-Model Serving

LMDeploy supports large-scale distributed serving via a proxy server that manages routing and load balancing across multiple API server nodes:

- API servers register with the proxy at startup, providing metadata including hosted models and their engine roles (prefill, decode, etc.) [lmdeploy/serve/openai/api_server.py:114-146]().
- The proxy enables multi-model serving, distributed execution, and dynamic scaling by routing client requests to optimal nodes.
- Disaggregated serving architectures use `EngineRole` definitions to separate prefill and decode computations across nodes [lmdeploy/messages.py:11-12]().

Migration and coordination between disaggregated nodes utilize migration protocols (e.g. `MigrationRequest`), and engines coordinate KV cache state via `kv_transfer_config` options [lmdeploy/pytorch/config.py:130-140]().

For comprehensive explanation of multi-node serving, load balancing, and metrics integration, refer to the child page: [Proxy Server and Multi-Model Serving](#4.3).

Sources: [lmdeploy/serve/openai/api_server.py:114-146](), [lmdeploy/messages.py:10-30](), [lmdeploy/pytorch/config.py:117-140]()

---

## Configuration Summary

Serving requests are controlled primarily via `GenerationConfig` parameters, which influence sampling, response formatting, and output controls. Key parameters include:

| Category           | Parameters & Description                                        |
|--------------------|----------------------------------------------------------------|
| **Sampling**       | `temperature`, `top_p`, `top_k`, `min_p`, `do_sample` - control sampling strategy and diversity. |
| **Penalties**       | `repetition_penalty`, `repetition_ngram_size` - discourage repeated tokens or ngrams. |
| **Constraints**     | `max_new_tokens`, `stop_words`, `bad_words`, `stop_token_ids`, `bad_token_ids` - constrain output generation length and tokens. |
| **Output Options**  | `logprobs`, `response_format` (e.g. text, JSON schema, regex), `output_logits` - customize output verbosity and format. |

These settings are used by the serving engines (`TurboMind`, `PytorchEngine`) to generate responses adhering to client requests.

Sources: [lmdeploy/messages.py:78-149](), [lmdeploy/serve/openai/protocol.py:171-205]()

---

# References to Child Pages

- **4.1 Pipeline API and Command-line Interface**  
  Details the Python pipeline interface, CLI commands `lmdeploy chat`, `lmdeploy serve`, `lmdeploy lite`, configuration parsing, and batch inference workflows.

- **4.2 OpenAI-compatible API Server**  
  Describes the REST API design, FastAPI server implementation, protocol models, endpoints, streaming, tool calling parsers, and request validation.

- **4.3 Proxy Server and Multi-Model Serving**  
  Covers the proxy server architecture for multi-node deployment, load balancing, routing requests to multiple models, distributed cache coordination, and metrics integration.

For full technical specifics and usage patterns, consult these dedicated sections.

---

This completes the overview of LMDeploy's serving frontends and APIs, mapping them to key codebase components and their roles in inference serving.

# End of Section 4

---

