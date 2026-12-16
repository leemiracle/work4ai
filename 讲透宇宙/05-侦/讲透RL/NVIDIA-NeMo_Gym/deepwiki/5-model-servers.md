<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 5 Model Servers · fetched 2026-12-07 -->

# Model Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/prefix_pass_k/README.md](benchmarks/prefix_pass_k/README.md)
- [benchmarks/prefix_pass_k/deepswe_post_trained.yaml](benchmarks/prefix_pass_k/deepswe_post_trained.yaml)
- [benchmarks/prefix_pass_k/post_trained_model.yaml](benchmarks/prefix_pass_k/post_trained_model.yaml)
- [benchmarks/prefix_pass_k/pro_post_trained.yaml](benchmarks/prefix_pass_k/pro_post_trained.yaml)
- [benchmarks/prefix_pass_k/verified_post_trained.yaml](benchmarks/prefix_pass_k/verified_post_trained.yaml)
- [fern/versions/latest/pages/about/release-notes.mdx](fern/versions/latest/pages/about/release-notes.mdx)
- [fern/versions/latest/pages/model-server/anthropic-messages.mdx](fern/versions/latest/pages/model-server/anthropic-messages.mdx)
- [fern/versions/latest/pages/model-server/index.mdx](fern/versions/latest/pages/model-server/index.mdx)
- [fern/versions/v0.3.0/pages/about/release-notes.mdx](fern/versions/v0.3.0/pages/about/release-notes.mdx)
- [fern/versions/v0.5.0/pages/about/release-notes.mdx](fern/versions/v0.5.0/pages/about/release-notes.mdx)
- [responses_api_agents/prefix_pass_k_agent/README.md](responses_api_agents/prefix_pass_k_agent/README.md)
- [responses_api_agents/prefix_pass_k_agent/app.py](responses_api_agents/prefix_pass_k_agent/app.py)
- [responses_api_agents/prefix_pass_k_agent/configs/prefix_pass_k_agent.yaml](responses_api_agents/prefix_pass_k_agent/configs/prefix_pass_k_agent.yaml)
- [responses_api_agents/prefix_pass_k_agent/tests/test_app.py](responses_api_agents/prefix_pass_k_agent/tests/test_app.py)
- [responses_api_models/base_model/README.md](responses_api_models/base_model/README.md)
- [responses_api_models/base_model/app.py](responses_api_models/base_model/app.py)
- [responses_api_models/base_model/tests/test_app.py](responses_api_models/base_model/tests/test_app.py)
- [tests/unit_tests/core/test_failure_kinds.py](tests/unit_tests/core/test_failure_kinds.py)

</details>



Model servers provide stateless LLM inference endpoints that generate text, reasoning, and function calls. They integrate with various inference backendpoints (OpenAI API, Azure OpenAI, vLLM, LiteLLM) and handle API format conversion between NeMo Gym's Responses API and standard Chat Completions or Anthropic Messages APIs.

This is a **parent page** providing a high-level overview. For detailed technical implementations, refer to the child pages:
- **Hosted Provider Model Servers**: See [Hosted Provider Model Servers](#5.1) (`openai_model`, `azure_openai_model`, `litellm_model`, inference providers, switchyard routing, retry policies, concurrency limiting, and `NeMoGymAsyncOpenAI`).
- **vLLM Model Server and API Conversion**: See [vLLM Model Server and API Conversion](#5.2) (`vllm_model`, `ChatCompletionsConverter`, Anthropic converter, streaming SSE synthesis, reasoning parsers, and custom tool bridging).
- **Local and Specialized Model Servers**: See [Local and Specialized Model Servers](#5.3) (`local_vllm_model`, `local_vllm_model_proxy`, `genrm_model`, `base_model`, `agentic_if_text`, multi-GPU placement, and Ray configuration).
- **Model Call Capture and Training Tokens**: See [Model Call Capture and Training Tokens](#5.4) (`token_capture` subsystem, prompt/generation token IDs, and logprobs for on-policy RL).

---

## Role in NeMo Gym Architecture

Model servers act as the bridge between high-level agent orchestration and low-level LLM inference. Agents send requests in the Responses API format; model servers handle any necessary conversion, query the underlying LLM endpoint (often via standard Chat Completions), and return standardized responses [fern/versions/latest/pages/model-server/index.mdx:7-10]().

```mermaid
graph TB
    Agent["Agent Server<br/>(responses_api_agents/simple_agent/app.py)"]
    ModelServer["Model Server<br/>(VLLMModel / SimpleModelServer)"]
    OpenAI["OpenAI API<br/>api.openai.com"]
    vLLM["vLLM Server<br/>Local inference"]
    
    Agent -->|"POST /v1/responses<br/>NeMoGymResponseCreateParams"| ModelServer
    ModelServer -->|"Returns NeMoGymResponse<br/>with output items"| Agent
    
    ModelServer -->|"OpenAI format"| OpenAI
    ModelServer -->|"Chat Completions API"| vLLM
```

**Diagram: Model Server Request Flow**

Model servers are configured via YAML files and referenced by agents through the global configuration system. Each model server runs as an independent FastAPI process [fern/versions/latest/pages/model-server/index.mdx:13-59]().

Sources: [responses_api_models/base_model/app.py:16-38](), [fern/versions/latest/pages/model-server/index.mdx:7-10]()

---

## API Format Standards

### Responses API
The Responses API is the primary communication format within NeMo Gym. It supports multi-turn interactions with explicit reasoning, messages, and function calls as distinct output items [fern/versions/latest/pages/model-server/index.mdx:9-10]().

**Key types defined in `nemo_gym/openai_utils.py`:**
- `NeMoGymResponseCreateParamsNonStreaming`: Request parameters.
- `NeMoGymResponse`: The standard response container.
- `NeMoGymResponseOutputItem`: Union of output types including messages, tool calls, and reasoning items.

### Chat Completions and Anthropic Messages Dialects
Every model server also exposes conversion dialects on the same server, allowing Anthropic-native harnesses (like Claude Code via `POST /v1/messages`) or Chat Completion clients to run seamlessly against any backend [fern/versions/latest/pages/model-server/index.mdx:83-95]().

Sources: [fern/versions/latest/pages/model-server/index.mdx:7-10](), [fern/versions/latest/pages/model-server/anthropic-messages.mdx:3-11]()

---

## Model Server Implementations

Model servers span cloud providers, self-hosted vLLM engines, local gym-managed runtimes, and specialized text/reward models:

- **Cloud Providers**: `openai_model`, `azure_openai_model`, and `litellm_model` leverage hosted inference APIs [fern/versions/latest/pages/model-server/index.mdx:13-33]().
- **vLLM & Local Backends**: `vllm_model`, `local_vllm_model`, and `local_vllm_model_proxy` support high-throughput self-hosted and Ray-managed inference [fern/versions/latest/pages/model-server/index.mdx:35-51]().
- **Specialized Servers**: `base_model` handles raw pretrained checkpoints using transcripts, steer prompts, and prefill fences [responses_api_models/base_model/app.py:16-38](); `genrm_model` provides generative reward model scoring; `agentic_if_text` handles instruction-following evaluation [fern/versions/latest/pages/model-server/index.mdx:13-59]().

For deeper configuration and provider specifications, see:
- [Hosted Provider Model Servers](#5.1)
- [vLLM Model Server and API Conversion](#5.2)
- [Local and Specialized Model Servers](#5.3)

Sources: [fern/versions/latest/pages/model-server/index.mdx:13-59](), [responses_api_models/base_model/app.py:16-38]()

---

## Model Call Capture and Training Tokens

For on-policy reinforcement learning (such as GRPO) and rigorous evaluation auditing, model servers capture model interactions and attach training metadata [fern/versions/latest/pages/model-server/index.mdx:11-12](). 

This subsystem records prompt/generation token IDs, log probabilities, and latency metrics via the `token_capture` sink ledger [fern/versions/latest/pages/model-server/index.mdx:71-82]().

For detailed coverage of Sinks, fingerprints, lineage ledgers, and external capture streaming, see [Model Call Capture and Training Tokens](#5.4).

Sources: [fern/versions/latest/pages/model-server/index.mdx:11-12](), [fern/versions/latest/pages/model-server/index.mdx:71-82]()

---

