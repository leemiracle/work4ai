<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 5 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [graphgen/bases/base_llm_wrapper.py](graphgen/bases/base_llm_wrapper.py)
- [graphgen/common/init_llm.py](graphgen/common/init_llm.py)
- [graphgen/models/llm/__init__.py](graphgen/models/llm/__init__.py)
- [graphgen/models/llm/api/openai_client.py](graphgen/models/llm/api/openai_client.py)
- [graphgen/models/llm/local/hf_wrapper.py](graphgen/models/llm/local/hf_wrapper.py)
- [graphgen/models/llm/local/sglang_wrapper.py](graphgen/models/llm/local/sglang_wrapper.py)
- [graphgen/models/llm/local/tgi_wrapper.py](graphgen/models/llm/local/tgi_wrapper.py)
- [graphgen/models/llm/local/trt_wrapper.py](graphgen/models/llm/local/trt_wrapper.py)
- [graphgen/models/llm/local/vllm_wrapper.py](graphgen/models/llm/local/vllm_wrapper.py)
- [tests/integration_tests/models/llm/local/test_hf_wrapper.py](tests/integration_tests/models/llm/local/test_hf_wrapper.py)

</details>



## Purpose and Scope

This document describes GraphGen's LLM integration system, which provides a unified interface for interacting with various language model backends. The system abstracts away backend-specific details, enabling GraphGen to work seamlessly with cloud APIs (OpenAI, Azure OpenAI, Ollama) and local inference engines (vLLM, SGLang, HuggingFace Transformers).

For configuration details of individual LLM backends, see [Backend Configuration](#5.1). For information about the dual-model architecture and role separation, see [Synthesizer and Trainee Roles](#5.2). For rate limiting and error handling mechanisms, see [Rate Limiting and Retry Logic](#5.5).

---

## Architecture Overview

GraphGen's LLM integration uses a multi-layered architecture that separates configuration, initialization, distributed execution, and backend-specific implementations.

### High-Level LLM Integration Flow

```mermaid
graph TB
    EnvVars["Environment Variables<br/>SYNTHESIZER_*, TRAINEE_*"]
    InitLLM["init_llm()<br/>graphgen/common/init_llm.py"]
    Factory["LLMFactory.create_llm()"]
    RayActor["LLMServiceActor<br/>Ray remote actor"]
    Proxy["LLMServiceProxy<br/>Local interface"]
    Backend["Concrete LLM Backend<br/>OpenAIClient, VLLMWrapper, etc."]
    
    Operators["Pipeline Operators<br/>build_kg, quiz, generate"]
    
    EnvVars --> InitLLM
    InitLLM --> Factory
    Factory --> RayActor
    RayActor --> Backend
    RayActor --> Proxy
    Proxy --> Operators
```

**Sources:** [graphgen/common/init_llm.py:1-180](), [.env.example:1-58]()

### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `BaseLLMWrapper` | [graphgen/bases/base_llm_wrapper.py:11-75]() | Abstract base class defining the interface for all LLM backends |
| `LLMFactory` | [graphgen/common/init_llm.py:109-152]() | Factory class that instantiates LLM wrappers as Ray actors |
| `LLMServiceActor` | [graphgen/common/init_llm.py:11-70]() | Ray actor wrapper that hosts the actual LLM instance |
| `LLMServiceProxy` | [graphgen/common/init_llm.py:72-107]() | Client-side proxy that delegates to the Ray actor |
| `init_llm()` | [graphgen/common/init_llm.py:166-180]() | Entry point function that reads configuration and creates LLM instances |

---

## Base LLM Interface

All LLM backends implement the `BaseLLMWrapper` abstract class, which defines three core methods:

### BaseLLMWrapper Methods

```mermaid
classDiagram
    class BaseLLMWrapper {
        <<abstract>>
        +system_prompt: str
        +temperature: float
        +max_tokens: int
        +top_p: float
        +top_k: int
        +tokenizer: BaseTokenizer
        +generate_answer(text, history)* str
        +generate_topk_per_token(text, history)* List~Token~
        +generate_inputs_prob(text, history)* List~Token~
        +filter_think_tags(text, think_tag) str
    }
    
    class OpenAIClient {
        +model: str
        +api_key: str
        +base_url: str
        +generate_answer()
        +generate_topk_per_token()
    }
    
    class VLLMWrapper {
        +engine: AsyncLLMEngine
        +tensor_parallel_size: int
        +generate_answer()
        +generate_topk_per_token()
    }
    
    class SGLangWrapper {
        +engine: sgl.Engine
        +tp_size: int
        +generate_answer()
        +generate_topk_per_token()
    }
    
    class HuggingFaceWrapper {
        +model: AutoModelForCausalLM
        +tokenizer: AutoTokenizer
        +generate_answer()
        +generate_topk_per_token()
        +generate_inputs_prob()
    }
    
    BaseLLMWrapper <|-- OpenAIClient
    BaseLLMWrapper <|-- VLLMWrapper
    BaseLLMWrapper <|-- SGLangWrapper
    BaseLLMWrapper <|-- HuggingFaceWrapper
```

**Sources:** [graphgen/bases/base_llm_wrapper.py:11-75](), [graphgen/models/llm/api/openai_client.py:31-183](), [graphgen/models/llm/local/vllm_wrapper.py:10-158](), [graphgen/models/llm/local/sglang_wrapper.py:8-141](), [graphgen/models/llm/local/hf_wrapper.py:7-148]()

### Method Descriptions

| Method | Purpose | Usage |
|--------|---------|-------|
| `generate_answer()` | Generate a text completion from a prompt | Primary method for KG construction and QA generation |
| `generate_topk_per_token()` | Get top-k token probabilities for next token | Used in quiz generation for trainee model evaluation |
| `generate_inputs_prob()` | Get probabilities for each token in input sequence | Used for confidence calculation and loss computation |

**Sources:** [graphgen/bases/base_llm_wrapper.py:39-58]()

---

## LLM Factory and Initialization

### Configuration Loading

The `init_llm()` function loads configuration from environment variables based on a prefix pattern:

```mermaid
graph LR
    EnvPrefix["Environment Variable Prefix<br/>SYNTHESIZER_* or TRAINEE_*"]
    LoadEnv["_load_env_group(prefix)"]
    ConfigDict["Configuration Dictionary<br/>{backend, model, api_key, ...}"]
    Factory["LLMFactory.create_llm()"]
    
    EnvPrefix --> LoadEnv
    LoadEnv --> ConfigDict
    ConfigDict --> Factory
```

**Sources:** [graphgen/common/init_llm.py:154-180]()

The `_load_env_group()` function [graphgen/common/init_llm.py:154-163]() collects all environment variables with a given prefix, strips the prefix, and converts keys to lowercase:

```
SYNTHESIZER_BACKEND=openai_api  →  {backend: "openai_api"}
SYNTHESIZER_MODEL=gpt-4o-mini   →  {model: "gpt-4o-mini"}
SYNTHESIZER_API_KEY=sk-...      →  {api_key: "sk-..."}
```

### Ray Actor Creation

The `LLMFactory.create_llm()` method [graphgen/common/init_llm.py:120-152]() creates a Ray actor for distributed LLM access:

```mermaid
sequenceDiagram
    participant Operator
    participant Factory as LLMFactory
    participant Ray
    participant Actor as LLMServiceActor
    participant Proxy as LLMServiceProxy
    
    Operator->>Factory: create_llm(model_type, backend, config)
    Factory->>Ray: get_actor(actor_name)
    
    alt Actor exists
        Ray-->>Factory: existing actor handle
    else Actor doesn't exist
        Factory->>Ray: remote(LLMServiceActor).options(name, num_gpus).remote()
        Ray->>Actor: __init__(backend, config)
        Actor->>Actor: Instantiate concrete backend
        Ray-->>Factory: new actor handle
        Factory->>Actor: ready()
    end
    
    Factory->>Proxy: new LLMServiceProxy(actor_handle)
    Factory-->>Operator: proxy instance
```

**Sources:** [graphgen/common/init_llm.py:120-152]()

### Actor Naming Convention

Ray actors are named using the pattern `Actor_LLM_{model_type}`:
- Synthesizer: `Actor_LLM_synthesizer`
- Trainee: `Actor_LLM_trainee`

This naming ensures that actors are reused across pipeline stages, avoiding redundant initialization.

**Sources:** [graphgen/common/init_llm.py:131-146]()

---

## Backend Implementations

### API-Based Backends

API-based backends communicate with remote LLM services over HTTP/HTTPS:

```mermaid
graph TB
    subgraph "API Backends"
        OpenAI["OpenAIClient<br/>graphgen/models/llm/api/openai_client.py"]
        Azure["OpenAIClient<br/>(Azure mode)"]
        Ollama["OllamaClient<br/>graphgen/models/llm/api/ollama_client.py"]
        HTTP["HTTPClient<br/>graphgen/models/llm/api/http_client.py"]
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI API<br/>api.openai.com"]
        AzureAPI["Azure OpenAI<br/>*.openai.azure.com"]
        OllamaAPI["Ollama Server<br/>localhost:11434"]
        CustomAPI["Custom HTTP API"]
    end
    
    OpenAI --> OpenAIAPI
    Azure --> AzureAPI
    Ollama --> OllamaAPI
    HTTP --> CustomAPI
```

**Sources:** [graphgen/common/init_llm.py:22-35](), [.env.example:8-30]()

#### OpenAI and Azure OpenAI

The `OpenAIClient` [graphgen/models/llm/api/openai_client.py:31-183]() supports both OpenAI and Azure OpenAI APIs through a `backend` parameter:

| Backend | Client Class | Required Configuration |
|---------|--------------|------------------------|
| `openai_api` | `AsyncOpenAI` | `api_key`, optional `base_url` |
| `azure_openai_api` | `AsyncAzureOpenAI` | `api_key`, `base_url`, `api_version`, `model` (deployment name) |

**Configuration Example (Azure):**
```
SYNTHESIZER_BACKEND=azure_openai_api
SYNTHESIZER_MODEL=<deployment-name>
SYNTHESIZER_BASE_URL=https://<resource-name>.openai.azure.com/...
SYNTHESIZER_API_KEY=<api-key>
SYNTHESIZER_API_VERSION=2024-02-15-preview
```

**Sources:** [graphgen/models/llm/api/openai_client.py:69-88](), [.env.example:17-24]()

#### Retry Logic

The `OpenAIClient` uses the `tenacity` library for automatic retry with exponential backoff [graphgen/models/llm/api/openai_client.py:112-118]():

```
@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    retry=retry_if_exception_type((RateLimitError, APIConnectionError, APITimeoutError))
)
```

This ensures transient failures (rate limits, connection errors, timeouts) are automatically retried up to 5 times with exponentially increasing wait times between 4 and 10 seconds.

**Sources:** [graphgen/models/llm/api/openai_client.py:6-11](), [graphgen/models/llm/api/openai_client.py:112-177]()

### Local Inference Backends

Local inference backends run models directly on available GPUs or CPUs:

```mermaid
graph TB
    subgraph "Local Inference Backends"
        vLLM["VLLMWrapper<br/>graphgen/models/llm/local/vllm_wrapper.py"]
        SGLang["SGLangWrapper<br/>graphgen/models/llm/local/sglang_wrapper.py"]
        HF["HuggingFaceWrapper<br/>graphgen/models/llm/local/hf_wrapper.py"]
        TGI["TGIWrapper<br/>graphgen/models/llm/local/tgi_wrapper.py"]
        TRT["TensorRTWrapper<br/>graphgen/models/llm/local/trt_wrapper.py"]
    end
    
    subgraph "Inference Engines"
        vLLMEngine["vLLM AsyncLLMEngine"]
        SGLEngine["SGLang Engine"]
        Transformers["HuggingFace Transformers"]
        TGIServer["TGI Server (HTTP)"]
        TRTEngine["TensorRT-LLM"]
    end
    
    vLLM --> vLLMEngine
    SGLang --> SGLEngine
    HF --> Transformers
    TGI --> TGIServer
    TRT --> TRTEngine
```

**Sources:** [graphgen/common/init_llm.py:36-50]()

#### vLLM Backend

The `VLLMWrapper` [graphgen/models/llm/local/vllm_wrapper.py:10-158]() uses vLLM's asynchronous engine for high-throughput inference:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `model` | HuggingFace model ID or path | Required |
| `tensor_parallel_size` | Number of GPUs for tensor parallelism | 1 |
| `gpu_memory_utilization` | Fraction of GPU memory to use | 0.9 |
| `temperature` | Sampling temperature | 0.6 |
| `timeout` | Request timeout in seconds | 600 |

**Key Implementation Details:**
- Uses `AsyncLLMEngine` [graphgen/models/llm/local/vllm_wrapper.py:28-46]() for non-blocking inference
- Supports chat template formatting [graphgen/models/llm/local/vllm_wrapper.py:48-57]()
- Implements request ID tracking for cancellation [graphgen/models/llm/local/vllm_wrapper.py:71-96]()
- Returns top-k logprobs for token probability extraction [graphgen/models/llm/local/vllm_wrapper.py:98-150]()

**Sources:** [graphgen/models/llm/local/vllm_wrapper.py:10-158](), [.env.example:50-57]()

#### SGLang Backend

The `SGLangWrapper` [graphgen/models/llm/local/sglang_wrapper.py:8-141]() uses SGLang's offline engine:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `model` | HuggingFace model ID or path | Required |
| `tp_size` | Tensor parallelism size | 1 |
| `temperature` | Sampling temperature | 0.0 |
| `topk` | Number of top logprobs to return | 5 |

**Key Implementation Details:**
- Initializes `sgl.Engine` for offline inference [graphgen/models/llm/local/sglang_wrapper.py:39]()
- Extracts logprobs from engine metadata [graphgen/models/llm/local/sglang_wrapper.py:74-96]()
- Uses tokenizer for decoding top-k candidates [graphgen/models/llm/local/sglang_wrapper.py:81-92]()

**Sources:** [graphgen/models/llm/local/sglang_wrapper.py:8-141](), [.env.example:39-48]()

#### HuggingFace Backend

The `HuggingFaceWrapper` [graphgen/models/llm/local/hf_wrapper.py:7-148]() provides direct access to HuggingFace Transformers:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `model` | HuggingFace model ID or path | Required |
| `torch_dtype` | Model dtype | "auto" |
| `device_map` | Device placement strategy | "auto" |
| `trust_remote_code` | Allow remote code execution | True |

**Key Implementation Details:**
- Loads model with `AutoModelForCausalLM` [graphgen/models/llm/local/hf_wrapper.py:49-54]()
- Supports greedy and sampling-based generation [graphgen/models/llm/local/hf_wrapper.py:80-97]()
- Implements per-token probability extraction via repeated forward passes [graphgen/models/llm/local/hf_wrapper.py:125-147]()
- Returns scores and logprobs for analysis [graphgen/models/llm/local/hf_wrapper.py:99-123]()

**Sources:** [graphgen/models/llm/local/hf_wrapper.py:7-148](), [.env.example:32-37]()

---

## Token Probability Extraction

GraphGen uses token probabilities for two purposes:
1. **Quiz Generation**: Evaluating trainee model confidence on quiz questions
2. **Loss Calculation**: Computing comprehension loss scores for graph partitioning

### Token Data Structure

The `Token` datatype [graphgen/bases/datatypes.py]() encapsulates token-level information:

```
Token(
    text: str,              # The token string
    prob: float,            # Probability of this token
    top_candidates: List[Token]  # Top-k alternative tokens
)
```

### Token Probability Methods

```mermaid
graph TB
    subgraph "Token Probability APIs"
        TopK["generate_topk_per_token()<br/>Get top-k next token predictions"]
        InputProb["generate_inputs_prob()<br/>Get probabilities for input tokens"]
    end
    
    subgraph "Use Cases"
        Quiz["Quiz Evaluation<br/>Measure trainee confidence"]
        Loss["Comprehension Loss<br/>Identify knowledge gaps"]
    end
    
    TopK --> Quiz
    InputProb --> Loss
```

**Sources:** [graphgen/bases/base_llm_wrapper.py:46-58](), [graphgen/bases/datatypes.py]()

### Implementation Comparison

| Backend | `generate_topk_per_token` | `generate_inputs_prob` | Notes |
|---------|---------------------------|------------------------|-------|
| OpenAI | ✅ Supported | ❌ Not implemented | Uses `logprobs=True` and `top_logprobs` parameter [graphgen/models/llm/api/openai_client.py:119-139]() |
| vLLM | ✅ Supported | ❌ Not implemented | Uses `SamplingParams(logprobs=topk)` [graphgen/models/llm/local/vllm_wrapper.py:98-150]() |
| SGLang | ✅ Supported | ❌ Not implemented | Returns `output_token_logprobs` and `output_top_logprobs` [graphgen/models/llm/local/sglang_wrapper.py:115-133]() |
| HuggingFace | ✅ Supported | ✅ Supported | Uses `output_scores=True` for topk, repeated inference for input probs [graphgen/models/llm/local/hf_wrapper.py:99-147]() |
| Ollama | ❌ Not supported | ❌ Not supported | Ollama API doesn't expose logprobs [.env.example:30]() |

**Sources:** [graphgen/bases/base_llm_wrapper.py:46-58](), [graphgen/models/llm/api/openai_client.py:119-139](), [graphgen/models/llm/local/vllm_wrapper.py:98-150](), [graphgen/models/llm/local/sglang_wrapper.py:115-133](), [graphgen/models/llm/local/hf_wrapper.py:99-147]()

### OpenAI Token Extraction Example

The `get_top_response_tokens()` function [graphgen/models/llm/api/openai_client.py:18-28]() parses OpenAI's logprobs response:

```
response.choices[0].logprobs.content → List of token_prob objects
token_prob.logprob → Log probability of the token
token_prob.token → Token string
token_prob.top_logprobs → List of top alternative tokens
```

Each token is converted to a `Token` object with exponential transformation (`prob = exp(logprob)`) [graphgen/models/llm/api/openai_client.py:22-27]().

**Sources:** [graphgen/models/llm/api/openai_client.py:18-28]()

---

## Ray Actor Architecture

### Actor Lifecycle

The Ray actor architecture enables distributed LLM access with GPU isolation:

```mermaid
sequenceDiagram
    participant P1 as Pipeline Stage 1
    participant P2 as Pipeline Stage 2
    participant Proxy as LLMServiceProxy
    participant Actor as LLMServiceActor (GPU)
    participant Backend as Concrete Backend
    
    Note over P1,P2: Both stages share the same actor
    
    P1->>Proxy: generate_answer("text1")
    Proxy->>Actor: generate_answer.remote("text1")
    Actor->>Backend: await generate_answer("text1")
    Backend-->>Actor: "response1"
    Actor-->>Proxy: "response1"
    Proxy-->>P1: "response1"
    
    P2->>Proxy: generate_answer("text2")
    Proxy->>Actor: generate_answer.remote("text2")
    Actor->>Backend: await generate_answer("text2")
    Backend-->>Actor: "response2"
    Actor-->>Proxy: "response2"
    Proxy-->>P2: "response2"
```

**Sources:** [graphgen/common/init_llm.py:11-107]()

### GPU Allocation

The `num_gpus` configuration parameter controls GPU allocation for the Ray actor [graphgen/common/init_llm.py:137-146]():

```python
num_gpus = float(config.pop("num_gpus", 0))
actor_handle = (
    ray.remote(LLMServiceActor)
    .options(name=actor_name, num_gpus=num_gpus, get_if_exists=True)
    .remote(backend, config)
)
```

**GPU Allocation Examples:**
- `num_gpus=0`: CPU-only execution
- `num_gpus=1`: Single GPU allocation
- `num_gpus=0.5`: Half GPU allocation (allows 2 actors per GPU)
- `num_gpus=2`: Two GPUs for tensor parallelism

**Sources:** [graphgen/common/init_llm.py:137-146]()

### Proxy Pattern

The `LLMServiceProxy` [graphgen/common/init_llm.py:72-107]() provides a synchronous interface to the async Ray actor:

```mermaid
graph LR
    Operator["Operator<br/>(async code)"]
    Proxy["LLMServiceProxy"]
    Remote["Actor.method.remote()"]
    Await["await object_ref"]
    Actor["LLMServiceActor<br/>(on GPU node)"]
    
    Operator --> Proxy
    Proxy --> Remote
    Remote --> Await
    Await --> Actor
```

**Key Methods:**
- `generate_answer()` [graphgen/common/init_llm.py:82-86]()
- `generate_topk_per_token()` [graphgen/common/init_llm.py:88-94]()
- `generate_inputs_prob()` [graphgen/common/init_llm.py:96-102]()

Each method creates a Ray object reference via `.remote()` and awaits the result.

**Sources:** [graphgen/common/init_llm.py:72-107]()

---

## Backend Selection Logic

The `LLMServiceActor.__init__()` method [graphgen/common/init_llm.py:16-51]() instantiates the appropriate backend based on the `backend` parameter:

```mermaid
graph TB
    Backend{backend parameter}
    
    Backend -->|"http_api"| HTTP["HTTPClient"]
    Backend -->|"openai_api"| OpenAI["OpenAIClient<br/>(OpenAI mode)"]
    Backend -->|"azure_openai_api"| Azure["OpenAIClient<br/>(Azure mode)"]
    Backend -->|"ollama_api"| Ollama["OllamaClient"]
    Backend -->|"huggingface"| HF["HuggingFaceWrapper"]
    Backend -->|"sglang"| SGLang["SGLangWrapper"]
    Backend -->|"vllm"| vLLM["VLLMWrapper"]
    Backend -->|"other"| Error["NotImplementedError"]
    
    HTTP --> Instance["self.llm_instance"]
    OpenAI --> Instance
    Azure --> Instance
    Ollama --> Instance
    HF --> Instance
    SGLang --> Instance
    vLLM --> Instance
```

**Sources:** [graphgen/common/init_llm.py:16-51]()

### Tokenizer Injection

All backends receive a tokenizer instance via the configuration dictionary [graphgen/common/init_llm.py:18-20]():

```python
tokenizer_model = os.environ.get("TOKENIZER_MODEL", "cl100k_base")
tokenizer = Tokenizer(model_name=tokenizer_model)
config["tokenizer"] = tokenizer
```

This ensures consistent token counting across all backends, regardless of their native tokenization.

**Sources:** [graphgen/common/init_llm.py:18-20](), [.env.example:1-2]()

---

## Configuration Reference

### Environment Variable Patterns

| Variable Pattern | Purpose | Example |
|------------------|---------|---------|
| `TOKENIZER_MODEL` | Global tokenizer model | `cl100k_base` |
| `SYNTHESIZER_BACKEND` | Backend for content generation | `openai_api` |
| `SYNTHESIZER_MODEL` | Model for content generation | `gpt-4o-mini` |
| `SYNTHESIZER_API_KEY` | API key for synthesizer | `sk-...` |
| `SYNTHESIZER_BASE_URL` | API endpoint URL | `https://api.openai.com` |
| `SYNTHESIZER_NUM_GPUS` | GPU allocation for local backends | `1` |
| `TRAINEE_BACKEND` | Backend for evaluation | `openai_api` |
| `TRAINEE_MODEL` | Model for evaluation | `gpt-4o-mini` |
| `TRAINEE_API_KEY` | API key for trainee | `sk-...` |

**Sources:** [.env.example:1-58]()

### Backend-Specific Configuration

#### OpenAI API
```
SYNTHESIZER_BACKEND=openai_api
SYNTHESIZER_MODEL=gpt-4o-mini
SYNTHESIZER_API_KEY=sk-...
SYNTHESIZER_BASE_URL=  # Optional, defaults to OpenAI endpoint
```

#### Azure OpenAI API
```
SYNTHESIZER_BACKEND=azure_openai_api
SYNTHESIZER_MODEL=<deployment-name>
SYNTHESIZER_BASE_URL=https://<resource>.openai.azure.com/...
SYNTHESIZER_API_KEY=...
SYNTHESIZER_API_VERSION=2024-02-15-preview
```

#### vLLM
```
SYNTHESIZER_BACKEND=vllm
SYNTHESIZER_MODEL=Qwen/Qwen2.5-0.5B-Instruct
SYNTHESIZER_NUM_GPUS=1
SYNTHESIZER_TENSOR_PARALLEL_SIZE=1  # Optional
SYNTHESIZER_GPU_MEMORY_UTILIZATION=0.9  # Optional
```

#### SGLang
```
SYNTHESIZER_BACKEND=sglang
SYNTHESIZER_MODEL=Qwen/Qwen2.5-0.5B-Instruct
SYNTHESIZER_TP_SIZE=1
SYNTHESIZER_NUM_GPUS=1
```

#### HuggingFace
```
SYNTHESIZER_BACKEND=huggingface
SYNTHESIZER_MODEL=Qwen/Qwen2.5-0.5B-Instruct
```

**Sources:** [.env.example:8-58]()

---

## Think Tag Filtering

The `filter_think_tags()` static method [graphgen/bases/base_llm_wrapper.py:60-74]() removes thinking tags from model outputs:

```python
# Removes paired tags: 
paired_pattern = re.compile(rf"<{think_tag}>.*?</{think_tag}>", re.DOTALL)

# Removes orphan closing tags: everything before </think>
orphan_pattern = re.compile(rf"^.*?</{think_tag}>", re.DOTALL)
```

This is useful for models that use chain-of-thought reasoning but should only return the final answer.

**Example:**
```
Input:  "The answer is 42"
Output: "The answer is 42"
```

**Sources:** [graphgen/bases/base_llm_wrapper.py:60-74]()

---

## Usage in Pipeline Operators

LLM instances are initialized at the start of pipeline execution and passed to operators that need them:

### Operator LLM Usage Pattern

```mermaid
graph TB
    Init["init_llm('synthesizer')"]
    Synth["synthesizer: LLMServiceProxy"]
    
    BuildKG["build_kg operator"]
    Quiz["quiz operator"]
    Generate["generate operator"]
    
    Init --> Synth
    Synth --> BuildKG
    Synth --> Quiz
    Synth --> Generate
    
    InitTrainee["init_llm('trainee')"]
    Trainee["trainee: LLMServiceProxy"]
    Judge["judge operator"]
    
    InitTrainee --> Trainee
    Trainee --> Judge
```

**Sources:** [graphgen/common/init_llm.py:166-180]()

### Example: Knowledge Graph Builder

The `build_kg` operator receives the synthesizer LLM for entity and relation extraction:

```python
async def process(self, input_data, synthesizer):
    # Extract entities
    entity_prompt = self.create_entity_prompt(chunk_text)
    entities = await synthesizer.generate_answer(entity_prompt)
    
    # Extract relations
    relation_prompt = self.create_relation_prompt(entities)
    relations = await synthesizer.generate_answer(relation_prompt)
```

### Example: Quiz Operator

The `quiz` operator uses both synthesizer (for question generation) and trainee (for evaluation):

```python
async def process(self, kg_data, synthesizer, trainee):
    # Generate quiz questions
    question = await synthesizer.generate_answer(quiz_prompt)
    
    # Evaluate trainee confidence
    tokens = await trainee.generate_topk_per_token(question)
    confidence = calculate_confidence(tokens)
```

**Sources:** Inferred from system architecture

---

